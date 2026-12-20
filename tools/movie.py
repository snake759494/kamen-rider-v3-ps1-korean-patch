"""동영상 한글화: python movie.py N  -> ext/movN.npz (바뀐 섹터).  build.py 가 패치본에 기록"""
import sys,os,time; sys.path.insert(0,os.path.dirname(__file__))
import numpy as np,cv2
from PIL import Image,ImageFont
import mvenc as E
from rgbt import ink,rs,HV,EB,BD
SRC='../Kamen Rider V3 (Japan).bin'
W,H=320,240
def lay(items):
    """[(글,상자,정렬,글자높이,글꼴,색,테두리폭,기울임)] -> (RGB, 알파, 테두리알파)"""
    rgb=np.zeros((H,W,3)); a=np.zeros((H,W)); o=np.zeros((H,W))
    for t,(x0,y0,x1,y1),al,h,f,c,ow,it in items:
        g=ink(t,f,96,it); rh=ink('한',f,96).shape[0]; w=min(x1-x0,g.shape[1]*h/rh); q=rs(g,w,g.shape[0]*h/rh); hh,ww=q.shape
        x=int(round(x0 if al=='l' else x1-ww if al=='r' else (x0+x1-ww)/2)); y=int(round((y0+y1-hh)/2))
        y=max(0,y); q=q[:H-y,:W-x]; hh,ww=q.shape
        s=a[y:y+hh,x:x+ww]; m=q>s; s[m]=q[m]; rgb[y:y+hh,x:x+ww][q>.02]=c
        if ow:
            p=np.zeros((H,W)); p[y:y+hh,x:x+ww]=q; o=np.maximum(o,cv2.GaussianBlur(cv2.dilate(p,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*ow+1,)*2)),(3,3),.5))
    return rgb,a,np.maximum(o,a)
def over(img,L,k=1.,oc=(8,8,8)):
    rgb,a,o=L; o=o[...,None]*k; a=a[...,None]*k
    return (img*(1-o)+np.array(oc)*o)*(1-a)+rgb*a
def emit(fr,new,old,full=False,q0=None,budget=None):
    (nw,q,v),co,_=E.decode(fr[2]); B=budget or len(fr[0])*2016; z=E.mbs(new)
    if full:
        for q in [x for x in (1,2,3,4,5,6,7,8,10,12,14,17,21,26,32) if x>=(q0 or 1)]:
            bs=E.encode(E.quantize(z,q),q)
            if len(bs)<=B: STAT.append(q); return E.sectors(fr,bs)
        raise SystemExit('예산 초과')
    d=np.abs(new-old).max(-1)>.5; mb=d.reshape(H//16,16,W//16,16).any((1,3)).T.reshape(-1); ch=np.repeat(mb,6)
    c2=co.copy(); c2[ch]=E.quantize(z,q)[ch]
    for k in (64,48,40):
        bs=E.encode(c2,q,ch,k)
        if len(bs)<=B: STAT.append(k); return E.sectors(fr,bs)
    for q2 in range(q+1,40):      # 화면 전체를 조금 더 거칠게 양자화 (고주파를 자르는 것보다 손실이 고름)
        bs=E.encode(E.quantize(z,q2),q2)
        if len(bs)<=B: STAT.append(-(q2-q)); return E.sectors(fr,bs)
    raise SystemExit('예산 초과')
STAT=[]
WH=(250,250,250); YL=(255,232,90)
def sub(t,y=219,x=(12,308),h=13,c=WH,al='c'): return (t,(x[0],y,x[1],y+h+2),al,h,EB,c,2,0)
def blue(img): m=img.reshape(-1,3).mean(0); return m[2]>m[0]+80 and m[2]>120
def erase(img,box):
    """파란 필름 화면의 흰 글자를 지움"""
    x0,y0,x1,y1=box; s=img[y0:y1,x0:x1]; m=(s[...,0]>np.median(s[...,0])+22)
    m=cv2.dilate(m.astype(np.uint8),np.ones((5,5),np.uint8)); r=cv2.inpaint(s.clip(0,255).astype(np.uint8),m,3,cv2.INPAINT_TELEA).astype(float)
    rng=np.random.RandomState(0); n=rng.normal(0,s[m==0].std(0).mean()*.6,m.shape)[...,None]; out=img.copy(); out[y0:y1,x0:x1]=np.where(m[...,None]>0,r+n,s); return out
NOTICE=lay([('알림',(100,28,220,52),'c',19,HV,(244,244,236),0,0)]+[(t,(14,y,306,y+18),'c',13.5,EB,(244,244,236),0,0) for t,y in(('이 무비 카드에 수록된',81),('CM 속 상품은 「가면라이더 V3」',107),('방영 당시의 것으로, 현재는',133),('판매되고 있지 않습니다.',159))])
SPON=lay([('제',(100,18,133,52),'c',27,HV,(244,244,236),0,0),('공',(186,18,219,52),'c',27,HV,(244,244,236),0,0)])
CM={1:[((90,140),[sub('변신! V3!')]),((147,212),[sub('돌아라! 더블 타이푼!')]),((256,302),[sub('라이더 3형제!')]),((302,358),[sub('정의의 에너지, 크로스!')]),
 ((362,430),[sub('V3 더블 타이푼, 신발매!')]),((430,505),[sub('1호·2호 라이더 벨트도 있어요!',221)]),
 ((438,505),[sub('V3 벨트 신발매',189,(16,232),10,YL)]),((450,505),[sub('V3 변신 벨트 1,700엔 · 변신 벨트 1,500엔',204,(12,236),10,YL)])],
2:[((71,124),[sub('달려라! 허리케인!')]),((127,172),[sub('돌아라! 타이푼!')]),((182,243),[sub('너는 주니어 허리케인호!')]),((247,320),[sub('너는 타이푼 허리케인호다!')]),((374,495),[sub('허리케인호 오토마스크, 신발매!',222,(10,232))]),
 ((440,495),[sub('V3 허리케인 오토마스크 신발매',194,(10,232),10,YL)]),((460,495),[sub('주니어 허리케인호 2,000엔 · 타이푼 허리케인호 2,700엔',208,(10,232),10,YL)])],
3:[((112,150),[sub('펀치다!')]),((178,202),[sub('파워다!')]),((203,233),[sub('후리카케다!')]),((234,285),[sub('맛있어!')]),((247,285),[sub('신발매! 「꼬마 후리카케」',204,(40,300),11,YL)]),((304,365),[sub('너도 강해질 거야!')]),((383,462),[sub('포피의 꼬마 후리카케, 신발매!',223)]),
 ((462,505),[sub('제조원: 일본 후리카케 식품 주식회사',224,(30,300),11,YL)]),((447,505),[sub('마징가 Z',168,(5,48),10,YL),sub('가면라이더 V3',168,(246,312),10,YL)])]}
def cm(n):
    out=[]; F=E.frames(SRC,n); L=[(r,lay(i)) for r,i in CM[n]]; ref=None
    for k,fr in enumerate(F):
        (nw,q,v),co,_=E.decode(fr[2]); im=None; hit=[l for (a,b),l in L if a<=k<b]
        if k<64 or k>500:
            im=E.decode_img(co,q)
            if k<64 or blue(im) or im.mean()<60:
                lum=im[200:236,40:280].mean()/ (95 if k>500 else 95); a=min(1,max(0,im[...,2].mean()/170)); new=im
                if im[...,2].mean()<25: pass
                else:
                    b=(88,14,232,56) if k<64 else (10,20,312,184); new=erase(im,b); new=over(new,SPON if k<64 else NOTICE,a) if 0 else new*(1-(SPON if k<64 else NOTICE)[1][...,None]*a)+(SPON if k<64 else NOTICE)[0]*(SPON if k<64 else NOTICE)[1][...,None]*a
                    out+=emit(fr,new,im); continue
        if hit:
            im=E.decode_img(co,q) if im is None else im; new=im
            g=im[60:200,60:260].mean(); 
            for l in hit: new=over(new,l)
            out+=emit(fr,new,im)
    return out
def logo():
    out=[]; F=E.frames(SRC,0); L=lay([('가면라이더 V3',(20,136,190,152),'c',13,HV,(250,250,250),2,.15)]); ks=[]
    for k in range(300,560):
        (nw,q,v),co,_=E.decode(F[k][2]); im=E.decode_img(co,q); s=im[84:130,20:220]; r=((s[...,0]>120)&(s[...,1]<60)).mean(); a=min(1,r/.17)
        if a<.1: continue
        ks.append((k,round(a,2))); out+=emit(F[k],over(im,L,a),im)
    print('로고 구간',ks[:6],ks[-6:]); return out
def roll(part=None):
    from rollko import L as TX
    R=np.load('ext/roll.npy'); row=(R>110).any(1); runs=[];y=0
    while y<len(row):
        if row[y]:
            a=y
            while y<len(row) and row[y]: y+=1
            b=y
            runs+=[(a,b)] if not 24<=b-a<=27 else [(a,a+11),(a+12,b)] if a in(3184,3698,3846) else [(a,a+14),(b-11,b)]
        else: y+=1
    assert len(runs)==len(TX)+3,(len(runs),len(TX)); HH=len(R)
    K=np.zeros((HH+40,W)); 
    def put(t,cx,y0,y1,maxw,hh=None):
        f=HV if (y1-y0)>12 else EB; h=12.2 if (y1-y0)>12 else 10; f=EB if h>11 else BD
        g=ink(t,f,96); rh=ink('한',f,96).shape[0]; w=min(maxw,g.shape[1]*h/rh); q=rs(g,w,g.shape[0]*h/rh); x=int(round(cx-q.shape[1]/2)); y=int(round((y0+y1-q.shape[0])/2)); K[y:y+q.shape[0],x:x+q.shape[1]]=np.maximum(K[y:y+q.shape[0],x:x+q.shape[1]],q)
    for (a,b),t in zip(runs[1:-2],TX):
        if '|' in t: l,r=t.split('|'); put(l,104,a,b,118); put(r,232,a,b,118)
        else: put(t,160,a,b,310)
    g=rs(ink('가면라이더 V3',HV,96,.15),92,13); K[154:167,112:204]=g
    lg=(runs[0][0]-4,runs[0][1]+3); cp=(runs[-2][0]-6,runs[-1][1]+8)
    F=E.frames(SRC,4); out=[]; off=0; offs=[]; rng=range(len(F)) if part is None else range(part*840,(part+1)*840); qs=[]
    for k in rng:
        (nw,q,v),co,_=E.decode(F[k][2]); im=E.decode_img(co,q); g=im.mean(-1)
        e=int(round(max(0,1.2*(k-45)))); e=min(e,HH-H); c=[d for d in range(max(0,e-4),min(HH-H,e+4)+1)]; off=min(c,key=lambda d:np.abs(R[d:d+H:2]-g[::2]).mean()); offs.append(off)
        new=np.zeros((H,W,3))
        for a,b in(lg,cp):
            y0,y1=max(0,a-off),min(H,b-off)
            if y1>y0: new[y0:y1]=im[y0:y1]
        s=K[off:off+H]; fade=1. if off<200 and k>=20 or off>=200 else min(1,g.max()/230)
        new=np.maximum(new,s[...,None]*246*fade)
        if not s.any(): continue
        r=emit(F[k],new,im,True,4); out+=r
    print('이동량',offs[:3],offs[-3:],'단조',all(b>=a for a,b in zip(offs,offs[1:]))); return out
if __name__=='__main__':
    t=time.time(); n=int(sys.argv[1]); out=logo() if n==0 else roll(n-4) if n>=4 else cm(n)
    np.savez_compressed(f'ext/mov{n}.npz',lba=np.array([a for a,_ in out]),sec=np.frombuffer(b''.join(b for _,b in out),np.uint8).reshape(-1,2352))
    print(n,'섹터',len(out),'정리 단계',{k:STAT.count(k) for k in sorted(set(STAT))},'%.0fs'%(time.time()-t))
