"""8bpp/4bpp TIM 직접 편집 (인페인트 + 픽셀폰트 가로/세로쓰기)"""
import sys, hashlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from v3lib import *
class T:
    def __init__(s,f,k):
        s.D=file_data(f); s.t=tims(s.D)[k]; s.idx=np.array(indices(s.D,s.t))
        s.pal=np.array(clut_colors(s.D,s.t,0))[:,:3].astype(float)
        s.ok=np.ones(len(s.pal),bool)
    def rgb(s): return s.pal[s.idx]
    def near(s,c):
        d=((s.pal-np.array(c,float))**2).sum(1); d[~s.ok]=1e18; return int(d.argmin())
    def inpaint(s,mask,grow=1,r=4):
        m=cv2.dilate(mask.astype(np.uint8),np.ones((2*grow+1,)*2,np.uint8))
        res=cv2.inpaint(s.rgb().astype(np.uint8),m,r,cv2.INPAINT_TELEA).astype(float)
        ys,xs=np.nonzero(m); P=s.pal.copy(); P[~s.ok]=1e9
        dd=((res[ys,xs][:,None,:]-P[None])**2).sum(2); s.idx[ys,xs]=dd.argmin(1)
    def fill(s,box,v): x0,y0,x1,y1=box; s.idx[y0:y1,x0:x1]=v
    def _glyph(s,ch,font,size,thr=0.5):
        F=ImageFont.truetype('fonts/%s.ttf'%font,size)
        im=Image.new('L',(size*2,size*2),0); ImageDraw.Draw(im).text((0,0),ch,font=F,fill=255)
        a=np.array(im)>=thr*255
        return a, F.getlength(ch)
    def mark(s,a,x,y,fill,outline=None):
        h,w=a.shape; H,W=s.idx.shape
        if outline is not None:
            o=cv2.dilate(a.astype(np.uint8),np.ones((3,3),np.uint8))>0
            for yy,xx in zip(*np.nonzero(o)):
                Y,X=y+yy,x+xx
                if 0<=Y<H and 0<=X<W: s.idx[Y,X]=outline
        for yy,xx in zip(*np.nonzero(a)):
            Y,X=y+yy,x+xx
            if 0<=Y<H and 0<=X<W: s.idx[Y,X]=fill
    def htext(s,text,box,font,size,fill,outline=None,align='c',thr=0.5):
        x0,y0,x1,y1=box
        F=ImageFont.truetype('fonts/%s.ttf'%font,size)
        im=Image.new('L',(int(F.getlength(text))+size,size*2),0); ImageDraw.Draw(im).text((0,0),text,font=F,fill=255)
        a=np.array(im)>=thr*255; ys,xs=np.nonzero(a); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]
        h,w=a.shape
        if w>x1-x0:   # 가로 압축
            a=np.array(Image.fromarray(a.astype(np.uint8)*255).resize((x1-x0,h),Image.BOX))>=110; h,w=a.shape
        x=x0+((x1-x0-w)//2 if align=='c' else 0); y=y0+(y1-y0-h)//2
        s.mark(a,x,y,fill,outline)
    def vtext(s,cols,xr,y0,colw,adv,font,size,fill,outline=None):
        for i,c in enumerate(cols):
            cx=xr-colw*i-colw//2; y=y0
            for ch in c:
                if ch==' ': y+=adv//2; continue
                a,_=s._glyph(ch,font,size); ys,xs=np.nonzero(a)
                if len(ys)==0: y+=adv; continue
                a=a[:,xs.min():xs.max()+1]; top=0
                if ch in ',.、。': s.mark(a[ys.min():ys.max()+1],cx+1,y,fill,outline); y+=adv//2; continue
                a=a[ys.min():ys.max()+1] if ch not in '-~' else a[ys.min():ys.max()+1]
                h,w=a.shape
                if ch in 'ー-~': a=a.T; h,w=a.shape
                s.mark(a,cx-w//2,y+(adv-h)//2,fill,outline); y+=adv
    def result(s):
        k=hashlib.md5(bytes(s.D[s.t['pix']:s.t['end']])).hexdigest()
        nd=put_indices(s.D,s.t,s.idx); return k,bytes(nd[s.t['pix']:s.t['end']])
