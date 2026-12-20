"""카드/패널 한글 렌더 유틸 (4bpp 인덱스 이미지에 직접 그림)"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
_F={}
def font(name,size):
    k=(name,size)
    if k not in _F: _F[k]=ImageFont.truetype('fonts/%s.ttf'%name,size)
    return _F[k]
def tw(f,s):
    F=ImageFont.truetype(f.path,f.size*4); return F.getlength(s)/4+1
def wrap(text,f,width):
    lines=[]
    for para in text.split('\n'):
        ind=''
        if para.startswith('★') or para.startswith('●'): ind='　'
        elif para.startswith(' '): para=para[1:]; ind='　'; para='　'+para
        cur=''; first=True
        words=para.split(' ')
        for wi,w in enumerate(words):
            cand=(cur+' '+w) if cur.strip() else (cur+w)
            if tw(f,cand)<=width: cur=cand; continue
            if cur.strip(): lines.append(cur); cur=ind+w
            else: cur=cand
            while tw(f,cur)>width:   # 단어가 너무 길면 글자 단위로 자름
                k=len(cur)
                while k>1 and tw(f,cur[:k])>width: k-=1
                lines.append(cur[:k]); cur=ind+cur[k:]
        lines.append(cur)
    return lines
def cover(lines,f,size,lh,w,h,align='l'):
    im=Image.new('L',(w*4,h*4),0); d=ImageDraw.Draw(im)
    F=font(f.path.split('/')[-1][:-4],size*4)
    y=0
    for ln in lines:
        x=0 if align=='l' else (w*4-F.getlength(ln))/2
        d.text((x,y),ln,font=F,fill=255); y+=lh*4
    return np.array(im.resize((w,h),Image.BOX)).astype(float)/255
def fit(text,fname,box,smax,smin=10,lh=1.3,align='l'):
    x0,y0,x1,y1=box; W,H=x1-x0,y1-y0
    for s in range(smax,smin-1,-1):
        f=font(fname,s); L=wrap(text,f,W)
        if len(L)*s*lh-(lh-1)*s<=H+1: break
    return cover(L,f,s,s*lh,W,H,align),s,L
def stamp(idx,cov,box,levels):
    """levels: [(thr,index)] 높은 thr 먼저"""
    x0,y0,x1,y1=box; sub=idx[y0:y1,x0:x1]
    for thr,v in sorted(levels,reverse=True):
        m=(cov>=thr)&~getattr(sub,'_done',np.zeros(sub.shape,bool))
    out=sub.copy(); done=np.zeros(sub.shape,bool)
    for thr,v in sorted(levels,reverse=True):
        m=(cov>=thr)&~done; out[m]=v; done|=m
    idx[y0:y1,x0:x1]=out
