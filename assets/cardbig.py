# 카드 확대 앞면(354 짝수 TIM): 퀴즈 8장, 옵션 12장, 프라이즈 캡션 21장
import sys; sys.path.insert(0,'tools')
import re,numpy as np,cv2
from rgbt import *
OUT=[]
def cells(t): return re.findall(r'\d{2,}|!\?|.',t)
def median_bg(Rs,masks,x0,y0,x1,y1):
    S=np.stack([r.rgb[y0:y1,x0:x1] for r in Rs]); M=np.stack([m[y0:y1,x0:x1] for m in masks])
    A=np.where(M[...,None],np.nan,S)
    import warnings
    with warnings.catch_warnings(): warnings.simplefilter('ignore'); bg=np.nanmedian(A,0)
    hole=np.isnan(bg[...,0]); bg=np.nan_to_num(bg)
    return cv2.inpaint(bg.astype(np.uint8),hole.astype(np.uint8),3,cv2.INPAINT_TELEA).astype(float)
dil=lambda m,n:cv2.dilate(m.astype(np.uint8),np.ones((n,n),np.uint8))>0
# ---- 퀴즈
QK=[62,64,126,128,130,192,194,196]
QT=[(['V3가 「역 더블 타이푼」을','쓴 뒤엔 한동안','변신을 할 수 없는데,','얼마나 기다려야 할까?'],['3분','24시간','3시간']),
(['요로이 원수를 연기한','나카무라 후미야 씨는','어떤 단체 소속인데,','그 단체는 무엇일까?'],['타치바나 레이싱 클럽','오노 검우회','소년 가면라이더대']),
(['V3가 타고 있는','오토바이의','이름은?'],['사이클론','허리케인','타이푼']),
(['유키 조지는 요로이 원수','에게서 엽서를 받았는데,','그건 어떤 엽서일까?'],['연하장','여름 문안 엽서','러브레터']),
(['소년 가면라이더대가','활동할 때 자주 쓰는','탈것은 무엇일까?'],['전철','스케이트보드','자전거']),
(['라이더대 비밀 본부가 있는','타치바나 토베에의 가게는','무엇을 팔고 있을까?'],['스포츠 용품','골동품','오토바이']),
(['데스트론 설날 파티에','초대받은 카자미 시로가','거기서 받은 세뱃돈은?'],['자반 연어','금붕어','실러캔스']),
(['V3 호퍼는','얼마나 높은 곳까지','쏘아 올릴 수 있을까?'],['5킬로미터','500미터','50미터'])]
Q=[R(354,k) for k in QK]; GR=(24,60,32); CR=(236,236,212)
gm=[(r.rgb[...,1]-r.rgb[...,0]>=14)&(r.rgb.max(-1)<110) for r in Q]
# 둥근 숫자는 원본 것을 그대로 둔다
num=(slice(80,112),slice(18,102))
bg=median_bg(Q,[dil(m,7) for m in gm],0,56,252,342)
for i,(r,(q,a)) in enumerate(zip(Q,QT)):
    keep=r.rgb[num].copy(); tri=r.rgb[315:338,5:26].copy()
    ch=dil(gm[i],7); ch[:56]=False; r.rgb[56:][ch[56:]]=bg[ch[56:]]
    r.rgb[num]=keep; r.rgb[315:338,5:26]=tri
    hd=r.rgb[2:50].reshape(-1,3); g=np.median(hd[hd.sum(-1)<200],0); r.rgb[3:50,3:249]=g
    r.line('퀴즈 카드 %d'%(i+1),(9,6,241,47),HV,(224,236,228),h=38,minsq=.6)
    for c,x in zip(q,(218,191.5,165.5,139.5)):
        n=cells(c); u=sum(.45 if z==' ' else .6 if z in '「」' else .5 if z in ',.' else 1 for z in n); p=min(18.5,238/u)
        r.vert(n,x,67,p,18.5,min(18.5,p*.98),HV,GR,outline=CR,ow=1)
    for c,x in zip(a,(88.5,61.5,35.5)):
        n=cells(c); u=sum(.45 if z==' ' else 1 for z in n); p=min(18.5,180/u)
        r.vert(n,x,124,p,18.5,min(18.5,p*.98),HV,GR,outline=CR,ow=1)
    r.line('버튼을 누르면 정답을 알 수 있어!',(27,318,243,335),HV,GR,h=15,align='l',minsq=.6)
    OUT.append(r)
# ---- 옵션 4 + 숨겨진 옵션 8
def band(r,t,x0):
    y0=0; b=r.rgb[:,x0:]; L=b.mean(-1); m=dil((L>70),3); m=m|np.roll(np.roll(m,5,0),5,1)
    m=dil(m,3); good=~m; rows=b[good]; rng=np.random.RandomState(1); b[m]=rows[rng.randint(0,len(rows),int(m.sum()))]
    n=cells(t); u=sum(.45 if z==' ' else 1 for z in n); p=min(62,318/u); cx=(x0+252)/2-1
    h=p*u; r.vert(n,cx,171-h/2,p,56,p*.9,HV,(236,236,240),shadow=(4,4,(10,10,10)))
for k,t in((240,'옵션'),(242,'메모리 카드'),(244,'사운드'),(246,'컨트롤러')):
    r=R(354,k); band(r,t,175); OUT.append(r)
HT=[('장렬!','쉴 틈 없는 싸움'),('거대한','마스크의 괴이'),('뭐냐!?','마의 2차원 대전'),('열혈!','오버 액션'),('너는','명카메라맨!'),('공포의','잔상 영사 작전'),('당해도','쓰러지지 마라!'),('맹렬!','오버 가드')]
Hh=[R(354,k) for k in range(248,264,2)]
ms=[]
for r in Hh:
    L=r.lum(); t=(L>198)&(r.rgb[...,0]-r.rgb[...,2]>8); nl,lab,st,_=cv2.connectedComponentsWithStats(t.astype(np.uint8)); big=np.nonzero(st[:,4]>6)[0]; t=np.isin(lab,big[big>0])
    d=dil(t,7); dk=dil((L<26)&(dil(t,15)),3); ms.append(d|dk|np.roll(np.roll(d,3,0),3,1)|np.roll(np.roll(d,5,0),5,1))
bg=median_bg(Hh,ms,0,0,174,342)
for r,(a,b),m in zip(Hh,HT,ms):
    mm=m[:,:174]; r.rgb[:,:174][mm]=bg[mm]; sh=(5,5,(14,14,12)); c=(232,232,208)
    for t,x in((a,122),(b,56.5)):
        n=cells(t); u=sum(.35 if z==' ' else 1 for z in n); p=min(50,318/u); r.vert(n,x,11,p,56,p*.92,HV,c,gap=.35,shadow=sh)
    band(r,'숨겨진 옵션',175); OUT.append(r)
# ---- 프라이즈 캡션
CAP={198:['짝수 번호 리셋 카드'],200:['홀수 번호 리셋 카드'],202:['라이더맨 편'],204:['더블 라이더 편'],206:['특별편 V3 위기일발 더블 라이더 참상!'],208:['특별편 V3 위기일발 더블 라이더 참상!'],
210:['로프 암·파워 암','라이더맨'],212:['전투원'],214:['사이탱크'],216:['가면라이더 2호'],218:['카메바주카'],220:['가면라이더 1호'],222:['데스트론 수령'],224:['스윙 암·드릴 암'],
226:['캐릭터 선택 화면 새 기능'],228:['미획득 카드 뒷면 표시 기능'],230:['V3 디지털 카드 모드'],232:['팀 대전 모드'],234:['전투원과 놀자 모드'],236:['서바이벌 모드'],238:['황혼의 특훈 모드']}
Y0={226:225,228:226,230:224}
for k,caps in CAP.items():
    r=R(354,k); C=r.base.copy(); P=r.W<300; X=6 if P else 27; TR=235 if P else 305   # 실측: 배지 43x21, 글자 오른쪽 끝 235/305
    for i,cap in enumerate(caps):
        y=(315-25*i) if P else Y0.get(k,225)
        # 배지 글자
        b=(slice(y+3,y+18),slice(X+5,X+38)); q=C[y+2:y+19,X+5:X+38].reshape(-1,3); red=np.median(q[q[:,1]<80],0)
        r.rgb[b]=red; r.line('추가',(X+7,y+3,X+37,y+18),EB,(250,250,250))
        # 캡션 글자
        m=np.zeros(r.idx.shape,bool); a=(slice(y+1,y+20),slice(X+44,TR+3)); m[a]=C[a].min(-1)>88
        r.inpaint(m,1,3); r.line(cap,(X+47,y+3,TR,y+18),EB,(250,250,250),align='r',h=14)
    OUT.append(r)
