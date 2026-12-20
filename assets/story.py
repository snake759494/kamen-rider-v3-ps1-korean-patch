"""스토리 모드 표지 (25~28) : 編 / 1号編 / ストーリー 배지"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','tools'))
import draw as D, numpy as np
OUT=[]
def badge(I):
    box=(266,209,315,225)
    m=I.rgbmask(box,lambda r,g,b:((r>180)&(g>180)&(b<120))|((r<40)&(g<40)&(b<40)))
    I.inpaint_mask(m,grow=0)
    I.text(['스토리'],'H',I.nearest((248,240,0)),box=(267,209,314,225),outline=I.nearest((0,0,0)),ow=1)
for f in (25,26,27,28):
    I=D.Img(f,0)
    badge(I)
    if f in (25,26):
        box=(251,27,269,45) if f==25 else (233,27,250,45)
        m=I.rgbmask(box,lambda r,g,b:(r>150)&(g>150)&(b>150))
        I.inpaint_mask(m,grow=0)
        I.text(['편'],'H',I.nearest((248,248,248)),box=box)
    else:
        box=(222,22,290,48)
        m=I.rgbmask(box,lambda r,g,b:(r>170)&(g>170)&(b>170))
        I.inpaint_mask(m,grow=1)
        I.text(['%d호편'%(f-26)],'H',I.nearest((248,248,248)),box=(230,26,284,45))
    OUT.append(I)
