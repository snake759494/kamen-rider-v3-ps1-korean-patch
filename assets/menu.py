"""메인 메뉴 (file 17~20 공통)"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','tools'))
import draw as D, numpy as np
OUT=[]
def bbox(I,vals):
    ys,xs=np.where(np.isin(I.idx,vals));return xs.min(),ys.min(),xs.max()+1,ys.max()+1
RED={1:'스토리 모드',2:'1인 대전 모드',3:'2인 대전 모드',4:'팀 대전 모드',5:'서바이벌 모드',
     6:'전투원과 놀자 모드',7:'특훈 모드',8:'황혼의 특훈 모드',9:'V3 디지털 카드 모드',10:'옵션'}
for k,t in RED.items():
    I=D.Img(17,k); x0,y0,x1,y1=bbox(I,[2,3,4,5,6,7,8,9])
    I.replace([1,2,3,4,5,6,7,8,9],10,(0,y0,I.w,y1)); I.replace([1,13,14],10,(0,0,I.w,min(I.h,y1+3)))  # 원본 글자 둘레의 옅은 윤곽도 제거
    I.text([t.replace(' ','')],'H',9,box=(0,y0,I.w,y1),outline=2,ow=1,vert=True)
    OUT.append(I)
# (원문)
I=D.Img(17,11); I.replace([0,1,2,3,5,6,7,8,9,10,12,14],4,(3,4,17,66))
I.text(['시어터모드'],'H',14,box=(2,4,18,66),outline=0,ow=1,vert=True); OUT.append(I)
# (원문)!!
I=D.Img(17,21); I.replace([1,2,3,4,5,6,7,8,9,10],12,(3,3,25,43)); I.replace([11],12,(5,4,23,42))
I.text(['추가!!'],'H',1,box=(4,4,24,42),vert=True); OUT.append(I)
# ?(원문) -> ?깜짝 모드
I=D.Img(17,22); I.replace([0,1,2,3,10,11,12,13,14],8,(3,20,25,78)); I.replace([4,5,6,7,9],8,(7,20,21,78))
I.text(['깜짝모드'],'H',0,box=(5,28,23,78),vert=True); OUT.append(I)
# 29: 다음 회 예고 화면
I=D.Img(29,1);I.replace([1,2,3,4,5,6,7],0,(54,0,I.w,I.h-2))
I.text(['다음 회를 기대하세요.'],'H',1,box=(56,1,I.w-2,I.h-4),outline=7,ow=1,aa=[(0.25,4)]);OUT.append(I)
# 347: 특훈 결과
for k,t in {1:'필살기 피니시',2:'남은 체력',3:'종합 평가'}.items():
    I=D.Img(347,k);bg,f,e=D.roles(I);I.idx[:]=bg
    I.text([t],'H',1,box=(0,0,I.w,I.h),outline=15 if k==1 else 4,ow=1,aa=[(0.3,3)],squeeze_min=0.5);OUT.append(I)
