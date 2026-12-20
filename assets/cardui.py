# 옵션 그림(353/120~131), 카드 모드 UI(352/355/356/358/360/361), 앨범(362~371)
import sys; sys.path.insert(0,'tools')
import numpy as np, cv2, f8
from PIL import Image, ImageDraw, ImageFont
from v3lib import *
OUT=[]
def load(f,k):
    """CLUT 없는 TIM은 회색 램프로"""
    D=file_data(f); t=tims(D)[k]
    T=f8.T.__new__(f8.T); T.D,T.t=D,t; T.idx=np.array(indices(D,t))
    if t['cluts']:
        c=np.array(clut_colors(D,t,0)); T.pal=c[:,:3].astype(float); T.ok=c[:,4]!=0
    else:
        T.pal=np.repeat(np.arange(16)[:,None]*17.,3,1); T.ok=np.ones(16,bool)
    return T
def cover(text,font,size,ital=0):
    """4배 초과표본 글자 범위 (여백 제거)"""
    F=ImageFont.truetype('fonts/%s.ttf'%font,size*4)
    im=Image.new('L',(int(F.getlength(text))+size*4,size*8),0); ImageDraw.Draw(im).text((size,size),text,font=F,fill=255)
    if ital: im=im.transform((im.width+int(im.height*ital),im.height),Image.AFFINE,(1,ital,-im.height*ital,0,1,0),Image.BICUBIC)
    a=np.array(im); ys,xs=np.nonzero(a>60); return a[ys.min():ys.max()+1,xs.min():xs.max()+1]
def scale(a,w,h): return np.array(Image.fromarray(a).resize((max(1,int(w)),max(1,int(h))),Image.BOX)).astype(float)/255
def put(T,cov,x,y,col,hard=False):
    """col: 색 또는 f(행비율)->색. hard면 반투명 없이"""
    h,w=cov.shape; H,W=T.idx.shape
    for j in range(h):
        c=np.array(col(j/h) if callable(col) else col,float)
        for i in np.nonzero(cov[j]>(0.5 if hard else 0.12))[0]:
            Y,X=y+j,x+i
            if 0<=Y<H and 0<=X<W:
                v=1. if hard else cov[j,i]
                T.idx[Y,X]=T.near(c*v+T.pal[T.idx[Y,X]]*(1-v))
def line(T,text,box,font,size,col,align='c',ital=0,outline=None,shadow=None,hard=False,ow=1):
    x0,y0,x1,y1=box; a=cover(text,font,size,ital); w,h=a.shape[1]/4,a.shape[0]/4
    k=min(1,(x1-x0)/w); c=scale(a,w*k,min(h,y1-y0)); h,w=c.shape
    x=x0 if align=='l' else x1-w if align=='r' else x0+(x1-x0-w)//2; y=y0+(y1-y0-h)//2
    if shadow: dx,dy,sc=shadow; put(T,c,x+dx,y+dy,sc,hard)
    if outline is not None:
        o=cv2.dilate(np.pad(c,ow),np.ones((2*ow+1,)*2)); put(T,o,x-ow,y-ow,outline,hard)
    put(T,c,x,y,col,hard)
def vert(T,text,cx,y0,y1,font,size,col,shadow=None,center=True):
    n=sum(.4 if c==' ' else 1 for c in text); adv=min(size*1.08,(y1-y0)/n); size=int(min(size,adv/1.0))
    y=y0+((y1-y0)-adv*n)/2 if center else y0
    for ch in text:
        if ch==' ': y+=adv*.4; continue
        a=cover(ch,font,size); c=scale(a,a.shape[1]/4,a.shape[0]/4); h,w=c.shape
        Y=int(y+(adv-h)/2); X=int(round(cx-w/2))
        if shadow: put(T,c,X+shadow[0],Y+shadow[1],shadow[2])
        put(T,c,X,Y,col); y+=adv

# ---------- 353/120~131
HV='NanumSquareNeo-eHv'
P=[load(353,k) for k in range(120,132)]
def band(T,txt):
    r=T.rgb()[:,78:112]; m=np.zeros(T.idx.shape,bool); L=r.mean(-1)
    t=(L>66).astype(np.uint8); t[:, :1]=0
    s=cv2.dilate(t,np.ones((5,5),np.uint8),anchor=(3,3))>0    # 글자+우하단 그림자
    bg=np.array([40,40,40]); good=~s&(np.abs(r-bg).sum(-1)<40)
    src=T.idx[:,78:112]; vals=src[good]; rng=np.random.RandomState(1)
    src[s]=rng.choice(vals,int(s.sum()))
    vert(T,txt,95,8,146,HV,23,(236,236,236),shadow=(2,2,(8,8,8)))
for T,t in zip(P[:4],('옵션','메모리 카드','사운드','컨트롤러')): band(T,t); OUT.append(T)
R=np.stack([T.rgb()[:,:77] for T in P[4:]]); L=R.mean(-1)
ex=np.stack([cv2.dilate(((l>205)|(l<24)).astype(np.uint8),np.ones((5,5),np.uint8)) for l in L])>0
M=np.ma.array(R,mask=np.repeat(ex[...,None],3,-1)); med=np.ma.median(M,axis=0); hole=med.mask.any(-1) if med.mask.shape else np.zeros(L[0].shape,bool)
med=cv2.inpaint(med.filled(0).clip(0,255).astype(np.uint8),hole.astype(np.uint8),3,cv2.INPAINT_TELEA).astype(float)
TT=[('장렬!','쉴 틈 없는 싸움'),('거대한','마스크의 괴이'),('뭐냐!?','마의 2차원 대전'),('열혈!','오버 액션'),('너는','명카메라맨!'),('공포의','잔상 영사 작전'),('당해도','쓰러지지 마라!'),('맹렬!','오버 가드')]
for T,(a,b),e in zip(P[4:],TT,ex):
    for y,x in zip(*np.nonzero(e)): T.idx[y,x]=T.near(med[y,x])
    band(T,'숨겨진 옵션')
    sh=(2,2,(16,16,16)); c=(232,232,208)
    vert(T,a,54,8,146,HV,22,c,shadow=sh,center=False); vert(T,b,24,8,146,HV,22,c,shadow=sh)
    OUT.append(T)

# ---------- 352/0 (=356/0) 메뉴 낱말 아틀라스: 원래 낱말 구간 안에 배치
T=load(352,0); T.ok[:]=False; T.ok[[2,3,4]]=True
tri=T.idx[42:56,0:13].copy(); T.idx[:]=4; T.idx[42:56,0:13]=tri
W=[[(0,72,'카드 뽑기'),(72,145,'카드 보기'),(145,206,'옵션'),(207,256,'중복')],
   [(0,71,'레귤러 1'),(72,143,'레귤러 2'),(144,215,'레귤러 3'),(216,256,'뒤로')],
   [(0,53,'프라이즈'),(54,123,'프라이빗'),(124,203,'메인 메뉴'),(204,249,'스타트')],
   [(16,71,'미니게임'),(73,161,'라이더 메달'),(163,196,'나가기')]]
for r,ws in enumerate(W):
    for x0,x1,t in ws: line(T,t,(x0+1,r*14+1,x1-1,r*14+13),'NanumSquareNeo-eHv',12,(240,232,208),align='c')
OUT.append(T)
# ---------- 352/7 도움말 (128x256, 16줄)
T=load(352,7); T.idx[:]=15
F=ImageFont.truetype('fonts/Galmuri11.ttf',12)
# 두 줄짜리는 게임이 128px 뒤에 이어 붙여 한 줄로 표시 -> 256px 캔버스에 그려 나눔
for y,t,lim in((0,'카드 뽑기!',82),(1,'카드 넘기기',90),(2,'카드 넣기',88),(3,'메뉴 조작으로 전환하기',184),(5,'카드 꺼내기',81),(6,'앨범 표지로 돌아가기',155),
        (8,'카드를 프라이빗 앨범으로 옮기기',227),(10,'카드를 원래 앨범으로 되돌리기',197),(12,'선택한 카드가 있는 페이지 표시하기',214),(14,'이 앨범에 있는 카드의 설명',198)):
    im=Image.new('L',(256,16),0); ImageDraw.Draw(im).text((1,1),t,font=F,fill=255); a=np.array(im)>127
    assert F.getlength(t)<=lim,(t,F.getlength(t))
    for q in range(2 if lim>128 else 1):
        full=np.roll(a,1,1)&~a; sub=T.idx[(y+q)*16:(y+q)*16+16]
        sub[full[:,q*128:q*128+128]]=12; sub[a[:,q*128:q*128+128]]=4
OUT.append(T)
# ---------- 352/10 앨범 버튼
T=load(352,10); r=T.idx[8:28,22:86]; r[T.pal[r].mean(-1)>60]=8
line(T,'앨범',(22,8,86,28),HV,17,(240,232,208)); OUT.append(T)
# ---------- 352/28 로고
T=load(352,28); bg=T.idx[0,-1]; print('logo bg',bg,T.pal[bg])
T.idx[:,111:]=bg; T.idx[88:,100:]=bg
blue=lambda p:np.array((0,44,130))*(1-max(0,(p-.45)/.55))+np.array((236,228,204))*max(0,(p-.45)/.55)
def logo(T,text,box,size,col,edge,sh,sx):
    x0,y0,x1,y1=box; a=cover(text,HV,size,.22); w=min(x1-x0,a.shape[1]/4*(y1-y0)/(a.shape[0]/4)*1.05); c=scale(a,w,y1-y0)
    for d in range(1,sx+1): put(T,cv2.dilate(np.pad(c,1),np.ones((3,3))),x0-1+d,y0-1+d,sh,True)
    put(T,cv2.dilate(np.pad(c,1),np.ones((3,3))),x0-1,y0-1,edge,True); put(T,c,x0,y0,col,True)
logo(T,'디지털',(120,5,300,48),40,blue,(240,232,208),(0,0,32),8)
logo(T,'카드 모드',(112,57,322,101),40,blue,(240,232,208),(0,0,32),8)
OUT.append(T)
# ---------- 355/6
T=load(355,6); T.idx[:]=14; line(T,'카드 획득!',(2,2,118,24),HV,24,(248,248,248)); OUT.append(T)
# ---------- 358 올 / 카드 컴플리트 (368x58 을 두 줄로 나눈 구조)
T=load(358,0); T.idx[:]=15
gold=lambda p:np.array((150,100,8))*(1-p)+np.array((216,180,100))*p
logo(T,'모든',(20,4,142,48),44,gold,(224,192,120),(8,16,16),7); OUT.append(T)
T=load(358,1); C=f8.T.__new__(f8.T); C.pal,C.ok=T.pal,T.ok; C.idx=np.full((58,368),15,T.idx.dtype)
steel=lambda p:np.array((88,112,128))*(1-p)+np.array((168,200,216))*p
logo(C,'카드 컴플리트',(6,4,352,48),44,steel,(192,208,216),(8,16,16),7)
T.idx[:]=15; n=min(58,T.idx.shape[0]//2); T.idx[:58]=C.idx[:,:184]; T.idx[58:116]=C.idx[:,184:]; OUT.append(T)
# ---------- 360 / 361
for f,red,L3 in((360,1,[('대박!',(40,18,184,60),40),('새로운 앨범을',(40,64,184,81),15),('손에 넣었다!',(50,82,174,99),15)]),(361,2,[('미니게임',(38,20,186,56),34),('추가!',(50,62,174,98),34)])):
    T=load(f,0); w=2 if f==360 else 1
    m=T.idx==w; m[:14]=False; m[106:]=False; T.idx[m]=red
    for t,b,s in L3: line(T,t,b,HV,s,(240,240,216),ital=.12,hard=True)
    OUT.append(T)
