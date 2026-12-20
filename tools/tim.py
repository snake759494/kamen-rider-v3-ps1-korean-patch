import struct
from PIL import Image
def c15(v,stp=True):
    r=(v&31)<<3;g=((v>>5)&31)<<3;b=((v>>10)&31)<<3
    a=0 if v==0 else 255
    return (r,g,b,a)
def parse(d,o=0):
    """returns dict or None"""
    if len(d)<o+8: return None
    m,fl=struct.unpack_from('<II',d,o)
    if m!=0x10 or fl&~0xB or (fl&3)==3: return None
    bpp=fl&3; p=o+8; cluts=None
    if fl&8:
        L,cx,cy,cw,ch=struct.unpack_from('<IHHHH',d,p)
        if L!=12+cw*ch*2 or cw==0 or ch==0: return None
        cluts=[[struct.unpack_from('<H',d,p+12+2*(j*cw+i))[0] for i in range(cw)] for j in range(ch)]
        clutpos=(cx,cy,cw,ch,p);p+=L
    else: clutpos=None
    if len(d)<p+12: return None
    L,x,y,w,h=struct.unpack_from('<IHHHH',d,p)
    if L!=12+w*h*2 or w==0 or h==0 or w>1024 or h>512: return None
    if p+L>len(d): return None
    return dict(o=o,bpp=bpp,cluts=cluts,clutpos=clutpos,x=x,y=y,w=w,h=h,pix=p+12,end=p+L)
def render(d,t,ci=0):
    if t['cluts'] is None and t['bpp']<2: t=dict(t,cluts=[[ (i*(31//(15 if t['bpp']==0 else 255) if t['bpp']==0 else 1)*0x421)&0x7fff or 1 for i in range(256)]])
    w=t['w']*(4,2,1)[t['bpp']] if t['bpp']<2 else t['w']
    h=t['h'];im=Image.new('RGBA',(w,h));px=im.load();p=t['pix']
    for y in range(h):
        row=d[p+y*t['w']*2:p+(y+1)*t['w']*2]
        for x in range(w):
            if t['bpp']==0: v=(row[x>>1]>>((x&1)*4))&15; c=c15(t['cluts'][ci][v])
            elif t['bpp']==1: c=c15(t['cluts'][ci][row[x]])
            else: c=c15(struct.unpack_from('<H',row,x*2)[0])
            px[x,y]=c
    return im
def scan(d):
    o=0;out=[]
    while o<len(d)-8:
        t=parse(d,o)
        if t: out.append(t); o=t['end']; o=(o+3)&~3
        else: o+=4
    return out
