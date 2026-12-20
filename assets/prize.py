# 카드 99~119: 리셋 카드(빨강), 프라이즈 카드 1~19
import sys, hashlib
sys.path.insert(0,'tools')
import numpy as np, cv2, cardr
from v3lib import *
D=file_data(354); TS=tims(D)
COL=np.array(clut_colors(D,TS[1],0))[:,:3].astype(float)

class Card:
    def __init__(s,n):
        s.n=n; s.t=TS[2*n+1]; s.idx=np.array(indices(D,s.t)); s.orig=s.idx.copy()
        s.cols=np.array(clut_colors(D,s.t,0))[:,:3].astype(float); s.lum=s.cols.mean(1)
    def textmask(s,box,mode='dark',maxsz=26,thr=None):
        x0,y0,x1,y1=box; L=s.lum[s.idx[y0:y1,x0:x1]]
        m=(L<(thr or 75)) if mode=='dark' else (L>(thr or 195))
        nl,lab,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=8)
        keep=np.zeros(nl,bool)
        for i in range(1,nl):
            if st[i,2]<=maxsz and st[i,3]<=maxsz: keep[i]=True
        mm=np.zeros(s.idx.shape,bool); mm[y0:y1,x0:x1]=keep[lab]; return mm
    def big(s,maxsz=40):
        """큰 어두운 덩어리(실루엣·숫자 원) = 건드리지 않을 곳"""
        m=(s.lum[s.orig]<75).astype(np.uint8); nl,lab,st,_=cv2.connectedComponentsWithStats(m,connectivity=8)
        return np.isin(lab,[i for i in range(1,nl) if max(st[i,2],st[i,3])>maxsz])
    def inpaint(s,mask,grow=2,avoid=(),keep=True):
        m=cv2.dilate(mask.astype(np.uint8),np.ones((2*grow+1,)*2,np.uint8))
        if keep: B=cv2.dilate((s.big()&~mask).astype(np.uint8),np.ones((3,3),np.uint8))>0; m[B&~mask]=0
        # 실루엣 색이 번져 들어오지 않도록 재료에서 제외하고 가까운 배경으로 채움
        rgb=s.cols[s.idx]; hole=m>0
        if keep:
            from scipy.ndimage import distance_transform_edt
            bad=hole|B; i=distance_transform_edt(bad,return_distances=False,return_indices=True); rgb=rgb[tuple(i)]
        res=cv2.inpaint(rgb.astype(np.uint8),m,4,cv2.INPAINT_TELEA).astype(float)
        allowed=np.array([v for v in range(15) if v not in avoid and s.lum[v]>0 or v==1])
        ys,xs=np.nonzero(m); px=res[ys,xs]
        dd=((px[:,None,:]-s.cols[allowed][None])**2).sum(2); s.idx[ys,xs]=allowed[dd.argmin(1)]
    def ink(s,box):
        """원본 밝은 글자의 대표 색 번호"""
        x0,y0,x1,y1=box; v=s.orig[y0:y1,x0:x1].ravel(); v=v[s.lum[v]>190]; return int(np.bincount(v).argmax())
    def flat(s,mask,v,grow=1):
        m=cv2.dilate(mask.astype(np.uint8),np.ones((2*grow+1,)*2,np.uint8))>0; s.idx[m]=v
    def draw(s,text,box,font='SeoulHangangEB',size=17,lv=None,align='c',lh=1.28,vc=True,halo=None):
        cov,sz,L=cardr.fit(text,font,box,size,9,lh=lh,align=align)
        if vc:
            r=np.nonzero(cov.max(1)>0.1)[0]
            if len(r): cov=np.roll(cov,(cov.shape[0]-(r[-1]-r[0]+1))//2-r[0],0)
        if halo is not None:
            h=cv2.dilate((cov>.3).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))>0; s.idx[box[1]:box[3],box[0]:box[2]][h]=halo
        cardr.stamp(s.idx,cov,box,lv or DK)
    def vdraw(s,cols,x0,x1,y0,size=18,lv=None,font='SeoulHangangEB'):
        """세로쓰기: cols 오른쪽부터"""
        n=len(cols); cw=(x1-x0)/n
        F=cardr.font(font,size*4)
        for i,c in enumerate(cols):
            cx=x1-cw*(i+0.5); y=y0
            for ch in c:
                if ch==' ': y+=size*0.5; continue
                im=np.zeros((size*4+8,size*4+8),np.uint8)
                from PIL import Image,ImageDraw
                P=Image.fromarray(im); dr=ImageDraw.Draw(P)
                dr.text(((size*4+8-F.getlength(ch))/2,0),ch,font=F,fill=255)
                cov=np.array(P.resize((size+2,size+2),Image.BOX)).astype(float)/255
                bx=int(round(cx-(size+2)/2)); box=(bx,int(y),bx+size+2,int(y)+size+2)
                cardr.stamp(s.idx,cov,box,lv or DK); y+=size*1.02
    def result(s):
        k=hashlib.md5(bytes(D[s.t['pix']:s.t['end']])).hexdigest()
        nd=put_indices(D,s.t,s.idx); return k,bytes(nd[s.t['pix']:s.t['end']])

DK=[(0.5,1),(0.32,2),(0.2,9),(0.1,4)]      # 어두운 글자 (밝은 배경)
WT=[(0.5,0),(0.3,8),(0.15,3)]               # 흰 글자 (검은 배경)
OUT=[]
def title(c,txt,lv=None,mode='dark'):
    m=c.textmask((8,64,244,96),mode); c.inpaint(m) if mode=='dark' else None
    return m

# --- 리셋 카드 (빨강)
RWT=[(0.5,0),(0.32,13),(0.18,12),(0.08,9)]
for n,kind in((99,'짝수'),(100,'홀수')):
    c=Card(n)
    m=np.zeros(c.idx.shape,bool); m[60:318,8:244]=c.cols[c.idx[60:318,8:244]][...,1]>100
    m[266:292,70:244]=False
    c.inpaint(m,2,avoid=(0,13,14),keep=False); RWT[0]=(0.5,c.ink((12,96,240,262)))
    c.draw(f'{kind} 번호 리셋 카드',(8,64,244,92),size=17,lv=RWT)
    c.draw(f'{kind} 번호 카드를 처음부터 다시 모으고 싶을 때는 이 카드를 사용해서 {kind} 번호 카드를 전부 지울 수 있다! 리셋 방법은 카드 앞면을 표시한 상태에서 방향키 위와 △버튼을 누른',(12,96,240,266),size=17,lv=RWT,align='l',lh=1.42)
    c.draw('채로',(14,269,70,289),size=16,lv=RWT)
    c.draw('버튼을 동시에 누르자!',(12,290,240,312),size=16,lv=RWT,align='l')
    OUT.append(c)

PZ='프라이즈 카드 %d'
# --- 프라이즈 1~4 (띠 구조)
for n in range(101,105):
    k=n-100; c=Card(n)
    c.inpaint(c.textmask((8,64,244,93)))
    c.draw(PZ%k,(8,66,244,94),size=18)
    for (y0,y1),tx in zip(((102,123),(177,199),(252,274)),('카드 획득 항목','추가 스테이지 이름','획득 조건 힌트')):
        W=[(0.5,c.ink((40,y0+3,212,y1-3))),(0.3,8),(0.15,3)]; c.flat(c.textmask((30,y0+2,222,y1-2),'light',thr=110),1,1)
        c.draw(tx,(30,y0+2,222,y1-1),font='NanumSquareNeo-dEb',size=14,lv=W)
    c.inpaint(c.textmask((12,128,240,172)))
    sub={101:'추가 스테이지',102:'추가 스테이지',103:'가면라이더 1호 편 추가 스테이지',104:'가면라이더 2호 편 추가 스테이지'}[n]
    c.draw('스토리 모드 내의\n'+sub,(10,130,242,171),size=15,lh=1.25)
    c.inpaint(c.textmask((12,280,240,318)))
    c.draw('스토리 모드에서\n많이 플레이하자!',(12,281,240,318),size=15,lh=1.22)
    OUT.append(c)
OUT_IDX={c.n:c for c in OUT}

# --- 프라이즈 5~11 (세로쓰기, 검은 실루엣 옆)
V5=['스토리 모드로','많이 놀면','새 캐릭터가 늘어난다!']
V6=['1인 대전 모드로','많이 놀면','새 캐릭터가 늘어난다!']
XR={105:(10,90),106:(166,242),107:(14,86),108:(158,242),109:(14,86),110:(158,242),111:(14,86),112:(134,242)}
for n in range(105,112):
    k=n-100; c=Card(n)
    c.inpaint(c.textmask((8,64,244,93))); c.draw(PZ%k,(8,66,244,94),size=18)
    xa,xb=XR[n]
    m=c.textmask((xa,96,xb,332),maxsz=34,thr=110)
    ys,xs=np.nonzero(m); c.inpaint(m)
    x0,x1,y0=xs.min(),xs.max()+1,ys.min()
    c.vdraw(V5 if n==105 else V6,x0-2,x1+2,y0,size=17)
    OUT.append(c)
# --- 프라이즈 12 (흰 세로글씨)
c=Card(112); c.inpaint(c.textmask((48,64,244,91))); c.draw(PZ%12,(8,66,244,94),size=18)
m=c.textmask((134,96,242,332),'light',maxsz=22); ys,xs=np.nonzero(m); W=[(0.5,c.ink((150,130,225,320))),(0.3,8),(0.15,3)]
c.idx[ys.min()-3:ys.max()+4,xs.min()-3:xs.max()+4]=1
c.vdraw(['이 카드를 얻으면','라이더맨 오른손의','어태치먼트가','추가된다!'],xs.min()-2,xs.max()+3,ys.min(),size=16,lv=W)
OUT.append(c)
# --- 프라이즈 13
c=Card(113); c.inpaint(c.textmask((8,64,244,93))); c.draw(PZ%13,(8,66,244,94),size=18)
c.inpaint(c.textmask((10,100,244,270)))
c.draw('이 카드를 얻으면 캐릭터의 배색을 고를 수 있게 된다! 캐릭터 선택 화면에서 1P측 또는 2P측 캐릭터를 고른 상태로 방향키 왼쪽이나 오른쪽을 누른 채 ○버튼을 눌러 보자.',(14,102,240,268),size=16,align='l',lh=1.3)
OUT.append(c)
def badge(c,ch,box):
    """폭발 무늬 안의 種/枚 만 (상자 가장자리에 닿는 바깥 배경은 제외)"""
    x0,y0,x1,y1=box; l=(c.lum[c.orig[y0:y1,x0:x1]]>110).astype(np.uint8); nl,lab,st,_=cv2.connectedComponentsWithStats(l,connectivity=4)
    g=[i for i in range(1,nl) if st[i,0]>0 and st[i,1]>0 and st[i,0]+st[i,2]<x1-x0 and st[i,1]+st[i,3]<y1-y0]
    m=np.zeros(c.idx.shape,bool); m[y0:y1,x0:x1]=np.isin(lab,g); ys,xs=np.nonzero(m)
    c.flat(m,1,1); bx=(xs.min()-2,ys.min()-2,xs.max()+3,ys.max()+3); W=[(0.5,c.ink(bx)),(0.3,8),(0.15,3)]
    BADGE.append((c.n,bx)); c.draw(ch,bx,font='NanumSquareNeo-eHv',size=xs.max()-xs.min()+3,lv=W)
BADGE=[]
# --- 프라이즈 14
c=Card(114); c.inpaint(c.textmask((8,64,244,100))); c.draw(PZ%14,(8,66,244,94),size=18)
c.inpaint(c.textmask((10,100,244,230)))
c.draw('레귤러 카드가 70종류 모이면 이 카드가 추가되어, 아직 얻지 못한 카드의 뒷면을 볼 수 있게 되니까 어떤 카드를 손에 넣지 못했는지 알아볼 수 있다!',(14,102,240,228),size=16,align='l',lh=1.25)
badge(c,'종',(142,258,198,312))
OUT.append(c)
# --- 프라이즈 15~19 (메달)
for n in range(115,120):
    k=n-100; c=Card(n); c.inpaint(c.textmask((8,64,244,100))); c.draw(PZ%k,(8,66,244,94),size=18)
    c.inpaint(c.textmask((6,183,246,242),maxsz=20))
    c.draw('라이더 메달의 총 획득 수가\n이 장수에 도달하면 새로운\n게임 모드가 추가된다!',(8,183,244,242),size=15,lh=1.3,halo=c.ink((10,100,40,180)))
    badge(c,'장',(140,258,198,312))
    OUT.append(c)
