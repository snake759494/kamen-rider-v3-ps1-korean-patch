"""RGB 공간에서 글자를 합성한 뒤 TIM 팔레트로 되돌리는 도구 (8bpp/4bpp/16bpp 공용)"""
import sys,os,hashlib
sys.path.insert(0,os.path.dirname(__file__))
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import v3lib as V
HV,EB,BD='NanumSquareNeo-eHv','NanumSquareNeo-dEb','NanumSquareNeo-cBd'
MJ='SeoulHangangEB'
def ink(text,font,size=64,ital=0):
    """고해상 글자 마스크(여백 제거)"""
    F=ImageFont.truetype('fonts/%s.ttf'%font,size)
    im=Image.new('L',(int(F.getlength(text))+size*2,size*2),0); ImageDraw.Draw(im).text((size//2,size//3),text,font=F,fill=255)
    if ital: im=im.transform((im.width+int(im.height*ital),im.height),Image.AFFINE,(1,ital,-im.height*ital,0,1,0),Image.BICUBIC)
    a=np.array(im); ys,xs=np.nonzero(a>60); return a[ys.min():ys.max()+1,xs.min():xs.max()+1]
def rs(a,w,h): return np.array(Image.fromarray(a).resize((max(1,round(w)),max(1,round(h))),Image.BOX)).astype(float)/255
class R:
    def __init__(s,f,k):
        s.f,s.k=f,k; s.D=V.file_data(f); T=V.tims(s.D); s.t=T[k]; s.idx=np.array(V.indices(s.D,s.t)).astype(int); s.o=s.idx.copy()
        if s.t['bpp']==2: s.rgb=np.dstack([(s.idx&31)<<3,((s.idx>>5)&31)<<3,((s.idx>>10)&31)<<3]).astype(float); s.ok=None
        else:
            e=s.t if s.t['cluts'] else next((T[j] for j in list(range(k,-1,-1))+list(range(k,len(T))) if T[j]['cluts']),s.t)
            s.pal,tr=V.palette_array(s.D,e); s.ok=~tr; s.tr=tr; s.rgb=s.pal[s.idx].astype(float)
        s.base=s.rgb.copy(); s.H,s.W=s.idx.shape
    def fill(s,m,c): s.rgb[m]=c
    def inpaint(s,m,grow=1,r=3):
        m=m.astype(np.uint8)
        if grow: m=cv2.dilate(m,np.ones((2*grow+1,)*2,np.uint8))
        s.rgb[m>0]=cv2.inpaint(s.rgb.clip(0,255).astype(np.uint8),m,r,cv2.INPAINT_TELEA)[m>0]
    def blank(s,bg,box=None):
        """투명 배경 이미지: 비우고 새로 그림 (bg=투명 번호)"""
        x0,y0,x1,y1=box or (0,0,s.W,s.H)
        if not hasattr(s,'al'): s.al=np.full(s.idx.shape,np.nan); s.bg=bg
        s.al[y0:y1,x0:x1]=0; s.rgb[y0:y1,x0:x1]=0; return s
    def obox(s,bg=None):
        """원본 글자 테두리"""
        a=s.o; bg=s.bg if bg is None else bg; ys,xs=np.nonzero(a!=bg); return xs.min(),ys.min(),xs.max()+1,ys.max()+1
    def put(s,cov,x,y,col):
        if hasattr(s,'al'):
            h,w=cov.shape; xx,yy=int(round(x)),int(round(y)); X0,Y0,X1,Y1=max(0,xx),max(0,yy),min(s.W,xx+w),min(s.H,yy+h)
            if X1>X0 and Y1>Y0: s.al[Y0:Y1,X0:X1]=np.maximum(s.al[Y0:Y1,X0:X1],cov[Y0-yy:Y1-yy,X0-xx:X1-xx])
        h,w=cov.shape; x,y=int(round(x)),int(round(y))
        X0,Y0,X1,Y1=max(0,x),max(0,y),min(s.W,x+w),min(s.H,y+h)
        if X1<=X0 or Y1<=Y0: return
        c=cov[Y0-y:Y1-y,X0-x:X1-x,None]; sub=s.rgb[Y0:Y1,X0:X1]
        if callable(col): col=np.array([col(j/max(1,h-1)) for j in range(h)],float)[Y0-y:Y1-y,None,:]
        s.rgb[Y0:Y1,X0:X1]=sub*(1-c)+np.asarray(col,float)*c
    def glyphs(s,cov,x,y,col,outline=None,ow=1,shadow=None):
        if outline is not None:
            k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*ow+1,)*2); o=cv2.dilate(np.pad(cov,ow),k)
        if shadow is not None:
            dx,dy,sc=shadow; s.put(o if outline is not None else cov,x+dx-(ow if outline is not None else 0),y+dy-(ow if outline is not None else 0),sc)
        if outline is not None: s.put(o,x-ow,y-ow,outline)
        s.put(cov,x,y,col)
    def line(s,text,box,font,col,align='c',h=None,minsq=.5,ital=0,ref='한',**kw):
        """box 높이(또는 h)에 '한' 글자 잉크 높이를 맞추고, 폭이 넘치면 가로로만 줄임"""
        x0,y0,x1,y1=box; h=h or (y1-y0); a=ink(text,font,96,ital); rh=ink(ref,font,96).shape[0]
        k=h/rh; w=a.shape[1]*k; sx=min(1,(x1-x0)/w)
        if sx<minsq: k*=sx/minsq; sx=minsq; w=a.shape[1]*k
        c=rs(a,w*sx,a.shape[0]*k); H,W=c.shape
        x=x0 if align=='l' else x1-W if align=='r' else x0+(x1-x0-W)/2
        s.glyphs(c,x,y0+(y1-y0-H)/2,col,**kw); return W
    def vert(s,cells,cx,y,pitch,gw,gh,font,col,gap=.45,**kw):
        """세로쓰기. cells: 문자열(숫자 묶음은 리스트 원소로)"""
        for ch in cells:
            if ch==' ': y+=pitch*gap; continue
            if ch in '「」':
                a=np.rot90(ink(ch,font),-1); c=rs(a,gw*.75,gh*.4)
                s.glyphs(c,cx-c.shape[1]/2,y+(pitch*.6-c.shape[0])*(1 if ch=='「' else 0),col,**kw); y+=pitch*.6; continue
            a=ink(ch,font)
            if ch in ',.':
                c=rs(a,a.shape[1]*gh/64*.8,a.shape[0]*gh/64*.8); s.glyphs(c,cx+gw*.1,y-pitch*.05,col,**kw); y+=pitch*.5; continue
            if ch in '!?' or ch=='!?': k=gh/a.shape[0]; w,h=min(gw,a.shape[1]*k),gh
            elif ch.isascii(): k=min(gh*.92/a.shape[0],gw/a.shape[1]); h=gh*.88; w=min(gw,a.shape[1]*h/a.shape[0])
            else: w,h=gw,gh; r=a.shape[1]/a.shape[0]; w=min(gw,gh*max(r,.82)*gw/gh); 
            c=rs(a,w,h); s.glyphs(c,cx-c.shape[1]/2,y+(pitch-h)/2,col,**kw); y+=pitch
        return y
    def lum(s): return s.rgb.mean(-1)
    def quant(s,clear=None):
        """바뀐 화소만 팔레트로"""
        ch=np.abs(s.rgb-s.base).sum(-1)>.01; px=s.rgb[ch].clip(0,255)
        if s.ok is None:
            q=np.minimum(31,(px/8).round()).astype(int); s.idx[ch]=q[:,0]|q[:,1]<<5|q[:,2]<<10|(s.o[ch]&0x8000)
        else:
            c=np.nonzero(s.ok)[0]; P=s.pal[c]; w=np.array([.9,1.6,.5]); out=np.zeros(len(px),int)
            for i in range(0,len(px),8192): out[i:i+8192]=c[(((px[i:i+8192,None]-P[None])**2)*w).sum(-1).argmin(1)]
            s.idx[ch]=out
        if hasattr(s,'al'): s.idx[s.al<.45]=s.bg
        return s
    def result(s):
        s.quant(); t=s.t; k=hashlib.md5(bytes(s.D[t['pix']:t['end']])).hexdigest()
        nd=V.put_indices(s.D,t,s.idx); return k,bytes(nd[t['pix']:t['end']])
    def view(s):
        s.quant()
        if s.ok is None: i=s.idx; return Image.fromarray(np.dstack([(i&31)<<3,((i>>5)&31)<<3,((i>>10)&31)<<3]).astype(np.uint8))
        a=s.pal[s.idx].astype(np.uint8); a[s.tr[s.idx]]=(90,0,90); return Image.fromarray(a)
