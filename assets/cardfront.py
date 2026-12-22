# 카드 앞면(353): 퀴즈 카드
import sys; sys.path.insert(0,'tools')
import numpy as np, cv2, f8
from PIL import Image, ImageDraw, ImageFont
OUT=[]
QZ={31:(1,['V3가 「역 더블 타이푼」을','쓴 뒤엔 한동안 변신을','할 수 없는데, 얼마나','기다려야 할까?'],['①3분','②24시간','③3시간']),
32:(2,['요로이 원수를 연기한','나카무라 후미야 씨는','어떤 단체 소속인데,','그 단체는 무엇일까?'],['①타치바나 레이싱 클럽','②오노 검우회','③소년 가면라이더대']),
63:(3,['V3가 타고 있는','오토바이의 이름은?'],['①사이클론','②허리케인','③타이푼']),
64:(4,['유키 조지는 요로이','원수에게서 엽서를','받았는데, 그건 어떤','엽서일까?'],['①연하장','②여름 문안 엽서','③러브레터']),
65:(5,['소년 가면라이더대가','활동할 때 자주 쓰는','탈것은 무엇일까?'],['①전철','②스케이트보드','③자전거']),
96:(6,['라이더대 비밀 본부가','있는 타치바나 토베에의','가게는 무엇을 팔고','있을까?'],['①스포츠 용품','②골동품','③오토바이']),
97:(7,['데스트론 설날 파티에','초대받은 카자미 시로가','거기서 받은 세뱃돈은?'],['①자반 연어','②금붕어','③실러캔스']),
98:(8,['V3 호퍼는','얼마나 높은 곳까지','쏘아 올릴 수 있을까?'],['①5킬로미터','②500미터','③50미터'])}
# 8장의 배경 사진이 같으므로, 글자에 가리지 않은 장들의 중앙값으로 배경 복원
def _txt(r):
    r=r.astype(int); return (r[...,1]-r[...,0]>=18)&(r[...,1]<125)
def _bg():
    R=np.stack([f8.T(353,k).rgb()[23:139].astype(float) for k in QZ]); med=np.median(R,0)
    FIX=np.zeros(med.shape[:2],bool); FIX[10:27,6:48]=True   # ①②③ 은 여덟 장 모두 같은 자리
    M=np.stack([cv2.dilate((_txt(x)&((np.abs(x-med).sum(-1)>40)|FIX)).astype(np.uint8),np.ones((5,5),np.uint8))>0 for x in R])
    Z=np.where(M[...,None],np.nan,R); import warnings; warnings.simplefilter('ignore'); b=np.nanmedian(Z,0); h=np.isnan(b[...,0]); print('quiz bg hole',int(h.sum())) if h.any() else None
    b[h]=0; return cv2.inpaint(b.astype(np.uint8),h.astype(np.uint8),3,cv2.INPAINT_TELEA)
QBG=_bg()
for k,(no,q,a) in QZ.items():
    T=f8.T(353,k); rgb=T.rgb()
    green=T.near((40,96,48)); white=T.near((248,248,248)); dark=T.near((24,48,24))
    # 헤더
    band=T.idx[2:22,:]; vals,cnt=np.unique(band,return_counts=True); T.fill((0,0,112,23),vals[cnt.argmax()])
    T.htext('퀴즈 카드 %d'%no,(2,2,110,21),'NanumSquareNeo-eHv',16,white,outline=dark)
    # 본문 텍스트(초록) 제거
    import cardr
    pv=T.pal[:,:3].astype(float); use=np.unique(T.idx)
    T.idx[23:139]=use[((QBG[:,:,None,:].astype(float)-pv[use][None,None])**2).sum(-1).argmin(-1)]
    # 가로쓰기: 굵은 글자 + 밝은 테두리
    fn,sz='NanumSquareNeo-cBd',11; F=cardr.font(fn,sz); L=list(q)
    lh=14 if len(L)+len(a)<=7 else 13; y=25+max(0,(112-lh*(len(L)+len(a))-5)//2)
    for n,ln in enumerate(L+a):
        if n==len(L): y+=5
        Z=8; big=Image.new('L',(int(F.getlength(ln))*Z+6*Z,17*Z),0); ImageDraw.Draw(big).text((2*Z,2*Z),ln,font=ImageFont.truetype('fonts/%s.ttf'%fn,sz*Z),fill=255)
        bw=big.getbbox()[2]+Z*2; big=big.crop((0,0,bw,17*Z)); cov=np.array(big.resize((min(107,bw//Z),17),Image.BOX)).astype(float)/255; cov=np.clip(cov*1.25,0,1)
        hl=np.clip(cv2.GaussianBlur(cv2.dilate(cov,np.ones((3,3))),(3,3),0)*1.3,0,1)*.9; Y,X=y-2,4; h=cov.shape[0]; w=min(cov.shape[1],112-X)
        r=T.rgb()[Y:Y+h,X:X+w]; r=r*(1-hl[:,:w,None])+np.array((244,248,236))*hl[:,:w,None]; r=r*(1-cov[:,:w,None])+np.array((20,60,28))*cov[:,:w,None]
        T.idx[Y:Y+h,X:X+w]=((r[:,:,None]-pv[None,None])**2).sum(-1).argmin(-1); y+=lh
    assert y<=141,(no,y)
    # 바닥글
    r=rgb[139:152].astype(int); m=np.zeros(T.idx.shape,bool); m[139:152]=r.max(-1)<120
    T.inpaint(m,1)
    T.htext('△버튼을 누르면 정답을 알 수 있어!',(2,140,110,151),'Galmuri7',8,dark)
    OUT.append(T)

# --- 프라이즈 카드 앞면: 캡션 띠 + (원문) 배지
CAP={99:['짝수 번호 리셋 카드'],100:['홀수 번호 리셋 카드'],101:['라이더맨 편'],102:['더블 라이더 편'],
103:['특별편 더블 라이더 등장!'],104:['특별편 더블 라이더 등장!'],105:['라이더맨','로프 암·파워 암'],
106:['전투원'],107:['사이탱크'],108:['가면라이더 2호'],109:['카메바주카'],110:['가면라이더 1호'],
111:['데스트론 수령'],112:['스윙 암·드릴 암'],113:['캐릭터 선택 화면 새 기능'],114:['미획득 카드 뒷면 표시 기능'],
115:['V3 디지털 카드 모드'],116:['팀 대전 모드'],117:['전투원과 놀자 모드'],118:['서바이벌 모드'],119:['황혼의 특훈 모드']}
ROT={101,103,104,106,111,113,114,115}
def _strip_bands(T,I):
    P=T.pal; L=P[I].mean(-1); H,W=I.shape
    rows=[(L[y,int(W*.3):W-2]<70).mean()>0.3 for y in range(H)]
    bands=[];y=H-1
    while y>H-34:
        if rows[y]:
            y1=y
            while y>0 and rows[y]: y-=1
            if y1-y>=6: bands.append((y+1,y1+1))
        y-=1
    return bands  # 아래에서 위로
for k,caps in CAP.items():
    T=f8.T(353,k); I=T.idx if k not in ROT else np.rot90(T.idx,-1).copy()
    P=T.pal; H,W=I.shape
    white=T.near((248,248,248)); red=T.near((216,40,32)); blk=T.near((24,24,24))
    bands=[(100,109)] if k in ROT else [(140,149)]
    if k==105: bands.append((129,137))
    assert len(bands)>=len(caps),(k,bands)
    for (y0,y1),cap in zip(bands,caps[::-1]):
        R=P[I[y0-1:y1+1]]; L=R.mean(-1)
        isred=(R[...,0]>150)&(R[...,1]<110)
        cr=isred.sum(0)>=2; xs=np.nonzero(cr)[0]; bx1=0
        if len(xs) and xs.min()<30:
            x=xs.min()
            while x<W and (cr[x] or cr[min(W-1,x+1)] or cr[min(W-1,x+2)]): x+=1
            bx1=x
        # 캡션 영역: 흰 글자 지우기
        sub=I[y0:y1,bx1+1:W-1]; Ls=P[sub].mean(-1); dark=sub[Ls<60]
        vals,c=np.unique(dark,return_counts=True); dv=vals[c.argmax()] if len(vals) else blk
        sub[Ls>=60]=dv
        tmp=f8.T(353,k); tmp.idx=I; tmp.pal=P
        fnt,sz=('Galmuri9',10)
        import cardr
        if cardr.font('Galmuri9',10).getlength(cap)>W-bx1-8: fnt,sz=('Galmuri7',8)
        tmp.htext(cap,(bx1+3,y0,W-3,y1),fnt,sz,white,align='r' if False else 'c')
        # 배지
        if bx1:
            b0=xs.min()
            reg=I[y0-1:y1+1,b0:bx1]; Rr=P[reg]; m=(Rr.mean(-1)>170)&~((Rr[...,0]>150)&(Rr[...,1]<110))
            inner=reg[(Rr[...,0]>150)&(Rr[...,1]<110)]; v,c=np.unique(inner,return_counts=True)
            reg[m]=v[c.argmax()]
            tmp.htext('추가',(b0+1,y0-1,bx1,y1+1),'Galmuri9',10,white)
    T.idx=I if k not in ROT else np.rot90(I,1).copy()
    OUT.append(T)
