# 카드 뒷면(354) 표준 텍스트 카드 0~98
import sys, hashlib
sys.path.insert(0,'tools'); sys.path.insert(0,'assets')
import numpy as np, cardr
from v3lib import *
from cardtext import C
BG=np.load('ext/cardbg.npy')
INK=[(0.5,1),(0.32,2),(0.19,4),(0.09,3)]
class _Card:
    def __init__(s,n,title,body): s.n,s.title,s.body=n,title,body
    def render(s):
        d=file_data(354); t=tims(d)[2*s.n+1]
        o=np.array(indices(d,t)); idx=BG.copy(); idx[:60]=o[:60]
        cov,_,_=cardr.fit(s.title,'SeoulHangangEB',(8,62,244,88),18,12,align='c')
        cardr.stamp(idx,cov,(8,62,244,88),INK)
        box=(14,92,240,336)
        cov,sz,L=cardr.fit(s.body.replace('\n★','\n\n★'),'SeoulHangangEB',box,17,11,lh=1.3)
        cardr.stamp(idx,cov,box,INK)
        s.size=sz; return d,t,idx
    def result(s):
        d,t,idx=s.render()
        k=hashlib.md5(bytes(d[t['pix']:t['end']])).hexdigest()
        nd=put_indices(d,t,idx); return k,bytes(nd[t['pix']:t['end']])
OUT=[_Card(n,a,b) for n,(a,b) in enumerate(C)]
