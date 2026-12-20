# 앨범 표지(362~366) 와 설명(367~371)
import sys; sys.path.insert(0,'tools')
import numpy as np, cv2
from cardui import load,line,HV
import cardr
OUT=[]
# 표지: 로고는 유지, (원문) 부분만
def purple(r): return (r[...,0]>r[...,1]+45)&(r[...,2]>r[...,1]+25)
def blue(r): return (r.mean(-1)>70)&(r[...,2]>r[...,0]+18)
def white(r): return r.min(-1)>150
COV={362:((376,121,440,141),'앨범',purple,(176,48,128)),363:((60,62,164,90),'앨범',purple,(176,48,128)),
364:((38,50,140,79),'앨범',purple,(176,48,128)),365:((258,135,430,161),'프라이즈 앨범',blue,(84,120,156)),366:((250,50,436,76),'프라이빗 앨범',white,(248,248,240))}
for f,(b,t,fn,c) in COV.items():
    T=load(f,0); x0,y0,x1,y1=b; r=T.rgb(); m=np.zeros(T.idx.shape,bool); m[y0:y1,x0:x1]=fn(r[y0:y1,x0:x1])
    ys,xs=np.nonzero(m); col=np.median(r[m],0); T.inpaint(m,4 if f==362 else 2,3)
    h=y1-y0
    line(T,t,(x0+2,y0+2,x1-2,y1-2),HV,h-3,col,ital=.2); OUT.append(T)
# 설명문
REG='이 「레귤러 %d」 앨범에는 %s번까지의 카드를 넣을 수 있다. 획득한 카드의 종류가 모이면 아직 얻지 못한 카드의 뒷면도 볼 수 있게 되니 열심히 모아 컴플리트하자! 또한 추가되는 미니게임(스크램블 플리퍼)을 클리어하면 네가 갖고 싶었던 카드를 손에 넣을 수 있다!'
TX={367:('레귤러 카드에 대하여',REG%(1,'1~33')),368:('레귤러 카드에 대하여',REG%(2,'34~66')),369:('레귤러 카드에 대하여',REG%(3,'67~99')),
370:('프라이즈 카드에 대하여','프라이즈 카드는 모두 21종류다! 이 카드 중에는 스토리 모드의 새 스테이지나 사용할 수 있는 캐릭터, 게임 모드 등이 추가되는 것이 들어 있으니, 카드 뒷면에 적힌 힌트를 참고해서 열심히 모으자!'),
371:('프라이빗 앨범에 대하여','레귤러 카드 중에서 네 마음에 드는 카드를 이 프라이빗 앨범으로 옮길 수 있다! 레귤러 카드를 보면서 옮기고 싶은 카드의 번호를 골라 △버튼을 누르면 끝! 프라이빗 앨범 안의 레귤러 카드를 원래 앨범으로 되돌리고 싶을 때는, 되돌릴 카드의 번호를 골라 △버튼을 누르자!')}
for f,(h,b) in TX.items():
    T=load(f,0); L=T.rgb().mean(-1); lt=f==370; y0=56 if lt else 14
    m=np.zeros(T.idx.shape,bool); box=(slice(y0,160),slice(10,409))
    loc=cv2.medianBlur(T.rgb().mean(-1).astype(np.uint8),31).astype(float)
    if lt: m[box]=(L>95)[box]
    else: m[box]=(T.rgb().max(-1)<75)[box]
    T.inpaint(m,2,4)
    col=(224,224,224) if lt else (0,0,0)
    if not lt: col=(8,8,8)
    line(T,'●'+h,(12,y0+2,408,y0+21),HV,17,col,align='l')
    s=15; F=cardr.font('NanumSquareNeo-dEb',s); W=cardr.wrap(b,F,374); y=y0+24; lh=20
    assert y+lh*len(W)<=166,(f,len(W))
    for ln in W:
        C=cardr.cover([ln],F,s,20,378,20)
        from cardui import put
        put(T,C,28,y,col); y+=lh
    OUT.append(T)
