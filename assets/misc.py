"""전투 대형 글자(색 번호 규칙 준수), 노란 설명 띠, 메달·장 표시, 누락됐던 작은 글자"""
import sys; sys.path.insert(0,'tools')
import re,numpy as np,cv2
from rgbt import *
OUT=[]
def ital_fit(text,box,ital,font=HV):
    x0,y0,x1,y1=box; a=ink(text,font,96,ital); k=(y1-y0)/a.shape[0]; w=min(x1-x0,a.shape[1]*k*1.0); return rs(a,w,y1-y0),x0+(x1-x0-w)/2,y0
def canvas(r,c,x,y):
    f=np.zeros(r.idx.shape); h,w=c.shape; x,y=int(round(x)),int(round(y)); f[y:y+h,x:x+w]=c[:r.H-y,:r.W-x]; return f
K=cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3))
def big(f,k,t):
    """1·2=테두리, 3~12=번짐, 13·14·15=몸통 위/중간/아래"""
    r=R(f,k); ys,xs=np.nonzero(r.o); x0,y0,x1,y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1
    c,x,y=ital_fit(t,(x0+1,y0+1,x1-1,y1-1),.25); f=canvas(r,c,x,y); r.idx[:]=0
    r.idx[cv2.dilate((f>.3).astype(np.uint8),K)>0]=1
    m=f>.3; r.idx[m]=np.clip(2+np.round(f[m]*11),3,12)
    h=y1-y0; yy=np.arange(r.H)[:,None]-y0; body=np.where(yy<h*.5,13,np.where(yy<h*.75,14,15)); b=f>.93; r.idx[b]=np.broadcast_to(body,r.idx.shape)[b]
    r.quant=lambda:r; OUT.append(r)
def ramp(f,k,t,ital=0):
    """2=어두운 테두리, 14=몸통"""
    r=R(f,k); ys,xs=np.nonzero(r.o); b=(xs.min()+1,ys.min()+1,xs.max(),ys.max()); c,x,y=ital_fit(t,b,ital); f=canvas(r,c,x,y); r.idx[:]=0
    r.idx[cv2.dilate((f>.3).astype(np.uint8),K)>0]=2; m=f>.25; r.idx[m]=np.clip(2+np.round(f[m]*13),3,14); r.quant=lambda:r; OUT.append(r)
big(343,0,'파이트!'); big(343,1,'패배!'); big(343,3,'녹아웃!'); big(343,4,'승리!')
ramp(343,27,'<변신불능>'); ramp(343,28,'클리어카운트▶')
# 노란 설명 띠 (17/12~20)
YEL={12:'TV의 그 장면을 재현!!',13:'컴퓨터와 대결!!',14:'둘이서 사이좋게!!',15:'팀을 짜서 대전!!',16:'어디까지 이길까!?',17:'전투원이 주인공!!',18:'노력하면 이긴다!!',19:'오야상 대활약!!',20:'V3·괴인 정보 가득 컴플리트하자!!'}
for k,t in YEL.items():
    r=R(17,k); n=np.isin(r.o,[11,12,13,14]); ys=np.nonzero(n.sum(1)>=2)[0]; y0,y1=ys[0],ys[-1]+1
    # 글자 줄 안의 투명(들쭉날쭉한 끝) 화소는 건드리지 않음
    r.rgb[y0:y1][r.o[y0:y1]!=15]=r.pal[7]
    c=re.findall(r'!!|!\?|.',t); u=sum(.45 if z==' ' else .6 if z=='·' else 1 for z in c); p=min(12,(y1-y0)/u)
    y=y0+((y1-y0)-p*u)/2
    for z in c:
        if z==' ': y+=p*.45; continue
        a=ink(z,HV); 
        if z=='·': q=rs(a,3,3); r.put(q,6-1.5,y+1,(16,40,136)); y+=p*.6; continue
        w=min(11,a.shape[1]*(p*.95)/a.shape[0]) if z in('!!','!?') or z.isascii() else 11
        q=rs(a,w,min(10.6,p*.97)); r.put(np.clip(q*1.15,0,1),(12-q.shape[1])/2,y+(p-q.shape[0])/2,(16,40,136)); y+=p
    OUT.append(r)
# 라이더 메달 / 장
G1=lambda p:np.array((248,208,8))*(1-p)+np.array((248,246,190))*p
G2=lambda p:np.array((128,112,20))*(1-p)+np.array((64,40,0))*p
NV=(0,8,40)
def medal(f,k,bg,col,o1,o2,t='라이더 메달',ital=.2,pad=1,sh=1):
    r=R(f,k); r.blank(bg); x0,y0,x1,y1=r.obox(); p=pad+(1 if o2 else 0); c,x,y=ital_fit(t,(x0+p,y0+p,x1-p-sh,y1-p-sh),ital)
    if o2: r.glyphs(c,x,y,o2,outline=o2,ow=2,shadow=(sh,sh,o2) if sh else None)
    elif sh: r.glyphs(c,x,y,o1,outline=o1,ow=1,shadow=(sh,sh,o1))
    r.glyphs(c,x,y,col,outline=o1,ow=1); OUT.append(r)
medal(17,26,15,G1,NV,None)
medal(29,3,0,G2,(244,244,244),(16,16,16))
medal(29,5,15,(222,34,110),(248,248,248),NV,t='장',ital=0)
R23=R(17,23); red=np.median(R23.rgb[(R23.rgb[...,0]>180)&(R23.rgb[...,1]<110)],0)
medal(17,23,int(R23.o[0,-1]),red,(248,248,248),NV,t='장',ital=0)
# 타이틀로 돌아가기 (22/4, 23/10)
r=R(22,4); r.blank(15); r.line('타이틀로 돌아가기',(2,0,78,12),EB,(248,248,248),h=10,ital=.15,outline=(16,16,16),minsq=.5); OUT.append(r)
# 23/10: 검은 판(양끝 톱니)은 유지
r=R(23,10); box=(8,0,96,16); sub=r.o[:,8:96]; r.rgb[:,8:96]=r.pal[15]; r.line('타이틀로 돌아가기',(9,1,95,15),EB,(248,248,248),h=12,ital=.15,minsq=.5); OUT.append(r)
# 키즈
r=R(21,54); r.blank(0,(0,21,32,32)); r.line('키즈',(1,22,31,32),HV,(248,248,248),h=10); OUT.append(r)
# 콤보 (346/5)
r=R(346,5); r.blank(14); _a=ink('콤보',HV,96); _c=rs(_a,26,9); r.glyphs((_c>.5).astype(float),2,1,(248,248,248),outline=(80,80,80)); OUT.append(r)
# 최고 콤보 (347/0)
r=R(347,0); r.blank(0); x0,y0,x1,y1=r.obox(); r.line('최고 콤보',(x0+1,y0+1,x1-1,y1-1),HV,(248,248,244),outline=(60,60,60)); OUT.append(r)
