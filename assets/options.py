# 옵션 화면 패널 (354 홀수 TIM 120~131)
import sys, hashlib
sys.path.insert(0,'tools')
import numpy as np, cardr
from v3lib import *
from scipy.ndimage import binary_dilation, distance_transform_edt
D=file_data(354); TS=tims(D); ODD=[TS[i] for i in range(1,len(TS),2)]
def _bg():
    st=[];ex=[]
    for n in range(120,132):
        t=ODD[n]; idx=np.array(indices(D,t)); lum=np.array(clut_colors(D,t,0))[:,0][idx]
        st.append(idx); ex.append(binary_dilation(lum>=100,iterations=2))
    st=np.stack(st); ex=np.stack(ex)
    cnt=np.stack([((st==v)&~ex).sum(0) for v in range(16)])
    # 모든 장에서 글자에 가린 자리는 가장 가까운 배경으로 채움
    i=distance_transform_edt(cnt.sum(0)==0,return_distances=False,return_indices=True); return cnt.argmax(0)[tuple(i)]
BG=_bg()
LT=[(0.55,7),(0.36,10),(0.2,13),(0.1,5)]
H='숨겨진 옵션'; R2=['모든 숨겨진 옵션을','초기 설정으로 되돌리기']
INIT='초기 설정으로 되돌리기'
P={
120:[(27,45,'컴퓨터 난이도'),(55,72,[(42,'약함'),(99,'보통'),(155,'강함'),(212,'최강')]),(94,112,'2인 대전 시 세트 수'),(163,182,'캐릭터 변신'),(230,248,'대전 시 핸디캡'),(297,315,INIT)],
121:[(32,50,'세이브'),(128,144,'로드'),(222,240,'오토 세이브 기능'),(291,309,INIT)],
122:[(27,45,'사운드 모드'),(56,72,[(78,'스테레오'),(171,'모노럴')]),(163,182,'효과음 타입'),(230,249,'효과음'),(297,315,INIT)],
123:[(106,123,'아날로그 컨트롤러'),(127,145,'진동 기능'),(213,231,INIT)],
124:[(52,70,H),(75,94,'「장렬! 쉴 틈 없는 싸움」'),(110,126,'공격 후 빈틈이 없어져서'),(129,145,'빠르게 공격할 수 있는 모드')],
125:[(52,70,H),(75,94,'「거대한 마스크의 괴이」'),(110,126,'대미지를 받을 때마다'),(130,145,'마스크가 부풀어 오르는 모드')],
126:[(52,70,H),(75,94,'「뭐냐!? 마의 2차원 대전」'),(111,126,'캐릭터의 몸이'),(130,145,'종이처럼 납작해지는 모드')],
127:[(52,70,H),(74,94,'「열혈! 오버 액션」'),(111,127,'공격을 받으면 화려한'),(130,145,'리액션을 하게 되는 모드')],
128:[(52,70,H+' 5'),(75,94,'「너는 명카메라맨!」'),(110,127,'대전 중 카메라 시점을'),(130,145,'바꿀 수 있는 모드'),(166,183,'카메라 전환'),(194,211,[(66,'보통'),(126,'측면'),(188,'상단')])],
129:[(52,70,H+' 6'),(75,94,'「공포의 잔상 영사 작전」'),(111,126,'캐릭터 등 움직이는 부분의'),(130,146,'잔상이 표시되는 모드')],
130:[(52,70,H+' 7'),(75,94,'「당해도 쓰러지지 마라!」'),(110,126,'승패 조건이 대미지제에서'),(129,145,'다운했을 때에만 대미지를'),(148,164,'받게 되는 모드')],
131:[(52,70,H),(75,94,'「맹렬! 오버 가드」'),(110,126,'통상 가드가'),(130,145,'화려해지는 모드')],
}
for n in range(124,132): P[n]+= [(249,267,R2[0]),(271,289,R2[1])]
class _Panel:
    def __init__(s,n): s.n=n
    def render(s):
        t=ODD[s.n]; idx=np.array(indices(D,t))
        for y0,y1,txt in P[s.n]:
            big=not ((s.n>=124 and 108<=y0<=150) or (s.n==122 and y0==56))
            f='NanumSquareNeo-dEb' if big else 'NanumSquareNeo-cBd'
            sz=15 if big else 13
            idx[y0-1:y1+1,8:244]=BG[y0-1:y1+1,8:244]
            items=txt if isinstance(txt,list) else [(126,txt)]
            for cx,tx in items:
                hw=110 if not isinstance(txt,list) else 30
                box=(max(8,cx-hw),y0-1,min(244,cx+hw),y1+1)
                cov,_,_=cardr.fit(tx,f,box,sz,9,align='c')
                # 세로 중앙 정렬
                rows=np.nonzero(cov.max(1)>0.1)[0]
                if len(rows):
                    h=rows[-1]-rows[0]+1; off=(cov.shape[0]-h)//2-rows[0]
                    cov=np.roll(cov,off,0)
                cardr.stamp(idx,cov,box,LT)
        return t,idx
    def result(s):
        t,idx=s.render()
        k=hashlib.md5(bytes(D[t['pix']:t['end']])).hexdigest()
        nd=put_indices(D,t,idx); return k,bytes(nd[t['pix']:t['end']])
OUT=[_Panel(n) for n in range(120,132)]
