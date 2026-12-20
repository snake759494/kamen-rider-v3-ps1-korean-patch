"""전투 HUD (343 원본 / 344 압축 사본은 해시로 동시 교체)"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','tools'))
import draw as D, numpy as np
OUT=[]
def A(f,k,t,**kw):
    I=D.Img(f,k);D.auto(I,t,**kw);D.recenter(I);OUT.append(I);return I
A(344,7,'최종')
A(344,8,'리플레이')
A(344,9,'토탈')
_t=D.Img(344,10);D.auto(_t,'최고기록',box=(0,0,77,26),erase_box=(0,0,96,26));OUT.append(_t)  # 뒤에 붙는 숫자와 간격
A(344,11,'1P측')
A(344,12,'2P측')
_t=A(344,13,'팀'); _t.idx=np.roll(_t.idx,13,1)  # '1P측 팀 승리!' 간격 맞춤
A(344,15,'푸시 스타트 버튼',ital=0.2)
A(344,16,'계속')
A(344,17,'다음 회 예고')
A(344,18,'새 시리즈')
A(344,19,'끝')
# ruby 제거
for k in (2,6):
    I=D.Img(344,k);bg,f,e=D.roles(I);I.idx[:7]=bg;OUT.append(I)

# 343 고유
A(343,34,'오토 세이브 중',fkey='B')
A(343,35,'메모리 카드를',fkey='B')
A(343,36,'뽑거나 꽂지 마세요',fkey='B')
# 훈련 모드 (345/346) : 작은 이탤릭 -> 갈무리11 Bold
from PIL import Image as _I,ImageDraw as _D,ImageFont as _F
_g11=_F.truetype('fonts/Galmuri11.ttf',12)
def bmp(t,font=_g11,gap=0):
    im=_I.new('1',(400,24)); d=_D.Draw(im); d.fontmode='1'; d.text((4,4),t,font=font,fill=1); return np.array(im)
def shear(m): return m
def rowcols(o,pal,bg,top,h):
    """원본 글자의 줄별 대표 색(번호)"""
    L=pal[:, :3].astype(float).sum(1); out=[]
    used=[c for c in np.unique(o) if c!=bg]; mid=(max(L[c] for c in used)+min(L[c] for c in used))/2
    for y in range(top,top+h):
        r=[c for c in o[min(y,len(o)-1)] if c!=bg and L[c]>mid]; out.append(max(set(r),key=lambda c:(r.count(c),L[c])) if r else (out[-1] if out else max(used,key=lambda c:L[c])))
    return out,min(used,key=lambda c:L[c])
def dots(I,t,x0,y0,x1,y1,o,bg,dx=1):
    import rgbt
    pal=rgbt.R(*I.fk).pal; ys=np.nonzero((o[y0:y1,x0:x1]!=bg).any(1))[0]; top=y0+ys[0]; 
    m=bmp(t); r=np.nonzero(m.any(1))[0]; c=np.nonzero(m.any(0))[0]; m=shear(np.pad(m[r[0]:r[-1]+1,c[0]:c[-1]+1],((0,0),(0,0))))
    if x0+dx+m.shape[1]>x1+1:
        m=bmp(t,_F.truetype('fonts/Galmuri11-Condensed.ttf',12)); r=np.nonzero(m.any(1))[0]; c=np.nonzero(m.any(0))[0]; m=shear(np.pad(m[r[0]:r[-1]+1,c[0]:c[-1]+1],((0,0),(0,0))))
    h,w=m.shape; assert x0+dx+w<=x1+1,(I.fk,t,w,x1-x0)
    hh=min(h,y1-y0); yy=min(top,y1-h) if y1-h>=y0 else y0
    col,sh=rowcols(o,pal,bg,yy,h)
    for q,(ox,oy) in enumerate(((1,1),(0,0))):
        for y,x in zip(*np.nonzero(m)):
            Y,X=yy+y+oy,x0+dx+x+ox
            if y0<=Y<y1 and X<x1: I.idx[Y,X]=sh if q==0 else col[y]
def T(f,k,t,x0=0,fill=1,edge=11,**kw):
    I=D.Img(f,k); I.fk=(f,k); bg=D.roles(I)[0]; o=I.idx.copy()
    I.idx[:,x0:]=bg; dots(I,t,x0,0,I.w,I.h,o,bg,0 if x0 else 1); OUT.append(I)
_g9=_F.truetype('fonts/Galmuri9.ttf',10)
def HUD(f,k,t,x0=9):
    """훈련 화면 목록: 몸통 9픽셀 + 사방 테두리 (원본 규격)"""
    import rgbt
    I=D.Img(f,k); bg=D.roles(I)[0]; o=I.idx.copy(); pal=rgbt.R(f,k).pal; I.idx[:,x0:]=bg
    m=bmp(t,_g9); r=np.nonzero(m.any(1))[0]; c=np.nonzero(m.any(0))[0]; m=m[r[0]:r[-1]+1,c[0]:c[-1]+1]; assert m.shape[0]<=9 and x0+2+m.shape[1]<=I.w,(t,m.shape)
    y0=1+(9-m.shape[0]); col,sh=rowcols(o[:,x0:],pal,bg,0,I.h); P=np.argwhere(m)
    for y,x in P:
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                Y,X=y0+y+dy,x0+1+x+dx
                if 0<=Y<I.h and X<I.w: I.idx[Y,X]=sh
    for y,x in P: I.idx[y0+y,x0+1+x]=col[y0+y]
    OUT.append(I)
for k,t in {2:'히트 타이밍',3:'기술 경직',4:'대미지',5:'토탈 대미지',6:'최대 콤보 대미지',7:'콤보'}.items():
    HUD(345,k,t)
for k,t in {10:'노멀 히트',11:'카운터 히트',12:'펀치',13:'가드',14:'앉기',15:'점프',16:'회피',17:'잡기',18:'필살기',
            19:'낙법',20:'플레이어가 조작',21:'컴퓨터가 조작',22:'랜덤',23:'캐릭터 콤보'}.items():
    T(345,k,t)
def MENU(f,k,lines):
    I=D.Img(f,k); I.fk=(f,k); bg=D.roles(I)[0]; o=I.idx.copy(); I.idx[:]=bg
    for n,l in enumerate(lines): dots(I,l,0,n*12,I.w,n*12+12,o,bg)
    OUT.append(I)
MENU(345,9,['기술표','상대의 행동 1','상대의 행동 2','BGM 선택','캐릭터 선택','타이틀로 돌아가기'])
MENU(346,0,['기술표','캐릭터 선택','타이틀로 돌아가기'])
import rgbt as G
def GOAL(f,k):
    """目標! -> 목표! (원본 폭·높이·색 변화 그대로)"""
    r=G.R(f,k); bg=15; ys,xs=np.nonzero(r.o!=bg); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    I=D.Img(f,k); L=r.pal[:,:3].sum(1); col,sh=rowcols(r.o,r.pal,bg,0,I.h); z=12
    gs=[G.ink(c,G.HV if c=='!' else G.EB,96) for c in '목표!']; ws=[15,15,3]; W=x1-x0-2; H=y1-y0-2; big=np.zeros((H*z,(W+12)*z),np.uint8); x=0
    for g,w in zip(gs,ws):
        q=G.rs(g,w*z,H*z); big[:,x:x+w*z]=np.maximum(big[:,x:x+w*z],(q*255).astype(np.uint8)); x+=(w+1)*z
    im=_I.fromarray(big); im=im.transform(im.size,_I.AFFINE,(1,.18,-.18*H*z,0,1,0)); m=np.array(im.resize((W+12,H),_I.BOX))>118
    m=np.pad(m,1)[:,:I.w-x0]; e=np.zeros_like(m)
    for dy in(-1,0,1):
        for dx in(-1,0,1): e|=np.roll(np.roll(m,dy,0),dx,1)
    I.idx[:]=bg; a=I.idx[y0:y0+len(m),x0:x0+m.shape[1]]; a[e]=sh
    for y,x in zip(*np.nonzero(m)): a[y,x]=col[y0+y]
    OUT.append(I)
GOAL(345,8); GOAL(346,1)
for f,k in ((345,26),(346,13)):
    I=D.Img(f,k);I.replace([1,2,3,4,5,7,8,9,10,11,12,13,14,15],6,(4,4,I.w-4,I.h-4))
    I.text(['클리어'],'H',10,box=(8,6,I.w-8,I.h-6),aa=[(0.25,9)]);OUT.append(I)
A(345,27,'메달 획득!',ital=0.15)
A(346,14,'숨겨진 옵션 획득!',ital=0.15)
A(346,15,'메달 획득!',ital=0.15)
# 일시정지 아틀라스 (344/20): (원문)(루비) / 1P2P / (원문) / ▶◀ / (원문)
I=D.Img(344,20)
bgv=15
I.fill((0,0,32,6),bgv); I.replace([0,1,2,3,4,5,6,8],bgv,(0,6,32,16)); I.text(['기술표'],'G9',0,box=(0,6,32,16))
I.replace([0,1,2,3,4,5,6,8],bgv,(0,16,56,27)); I.text(['취소'],'G11B',0,box=(0,16,56,27))
I.replace([0,1,2,3,4,5,6,8],bgv,(16,36,56,47)); I.text(['리셋'],'G11B',0,box=(16,36,56,47))
OUT.append(I)
