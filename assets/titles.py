"""시어터 모드 / 에피소드 제목 (22, 23, 24)"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','tools'))
import draw as D, numpy as np
OUT=[]
EP_V3=['라이더 3호, 그 이름은 V3!','변신 불능! 더블 타이푼의 비밀','더블 라이더, 비밀의 유품','닥터 G, 악마의 정체는?',
 '되살아나는 마녀 스밀로돈','공포! 죽음을 부르는 박쥐 바이러스','카마쿠비가메는 누구를 쫓나?','데스트론 최대의 작전',
 '사투! 데스트론 요새','데스트론 최후의 날']
EP_RM=['수수께끼의 남자, 그 이름은 라이더맨!','라이더맨이여 어디로 가는가? (전편)','라이더맨이여 어디로 가는가? (후편)',
 '복수의 귀신! 라이더맨','라이더맨이여 영원히']
EP_SP=['출현! 수수께끼의 조직 데스트론','더블 라이더의 유언장','V3 위기일발! 더블 라이더 등장!']
def LIST(k,lines):
    I=D.Img(23,k);I.idx[:]=0
    for n,l in enumerate(lines):
        I.text([l],'EB',14,box=(0,n*16,I.w,n*16+16),outline=5,ow=1,aa=[(0.25,12)],ital=0.12,squeeze_min=0.5)
    OUT.append(I)
LIST(11,EP_V3);LIST(12,EP_RM);LIST(13,EP_SP)
def A(f,k,t,**kw):
    I=D.Img(f,k);D.auto(I,t,**kw);OUT.append(I);return I
A(23,4,'제',fkey='EB');A(23,6,'화',fkey='EB');A(23,7,'최종화',fkey='EB');A(23,8,'특별편',fkey='EB');A(23,9,'계속하기',fkey='EB')
A(22,2,'시어터 모드',ital=0.1,outline=True)
CARDS=[['라이더 3호','그 이름은 V3!'],['변신 불능!','더블 타이푼의 비밀'],['더블 라이더','비밀의 유품'],['닥터 G','악마의 정체는?'],
 ['되살아나는 마녀','스밀로돈'],['공포!','죽음을 부르는 박쥐 바이러스'],['카마쿠비가메는','누구를 쫓나?'],['데스트론','최대의 작전'],
 ['사투!','데스트론 요새'],['데스트론','최후의 날'],['수수께끼의 남자','그 이름은 라이더맨!'],['라이더맨이여','어디로 가는가? (전편)'],
 ['라이더맨이여','어디로 가는가? (후편)'],['복수의 귀신!','라이더맨'],['라이더맨이여','영원히'],['출현!','수수께끼의 조직 데스트론'],
 ['더블 라이더의','유언장'],['V3 위기일발','더블 라이더 등장!']]
for k in range(21):
    I=D.Img(24,k);ys=np.nonzero((I.orig!=14).any(1))[0];xs=np.nonzero((I.orig!=14).any(0))[0]
    h=ys[-1]-ys[0]+1;yc=(ys[0]+ys[-1]+1)/2+(3 if h>100 else 4);xc=(xs[0]+xs[-1]+1)/2;H=min(134,h-8) if h>100 else 124
    I.idx[:]=14;hw=int(min(xc,I.w-xc))-6
    I.text(CARDS[k if k<18 else k-3],'H',2,box=(int(xc)-hw,int(yc-H/2),int(xc)+hw,int(yc+H/2)),aa=[(0.12,11),(0.3,7)],spacing=0.3,squeeze_min=0.5,ital=0.08)
    OUT.append(I)
