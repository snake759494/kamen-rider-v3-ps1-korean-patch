import sys,json,collections;sys.path.insert(0,'tools')
import numpy as np, ftab, mvtr
from PIL import Image,ImageDraw,ImageFont
from v3lib import *
FREE=[8]+list(range(11,197))+[200,201]+list(range(215,254))
ESC,BLANK=254,255     # ESC: 다음 글자는 둘째 글꼴면(CLUT 0x7807)
CMD={bytes([53,42,104,38,55]):'가까이',bytes([54,42,82,105]):'잡고',bytes([221,227,42,75]):'뒤에서',bytes([61,88,55,42,75]):'올라타고',
 bytes([159,197,194,105]):'로프로',bytes([192,160,197,105]):'파워로',bytes([129,119,164,162,174,105]):'스윙으로',bytes([186,156,157,105]):'드릴로'}
def enc_cmd(b,M):
    e=lambda t:bytes(M[c][1] for c in t)
    for k,v in CMD.items():
        if b.startswith(k):
            r=b[len(k):].replace(bytes([42]),e('나')).rstrip(b'\0')
            b=(e(v)+r); assert len(b)<=8; return b.ljust(8,b'\0')
    b=b.replace(bytes([67,52,62]),e('나'))       # (원문)
    b=b.ljust(8,b'\0')
    assert not set(b)&(set(FREE)-{M['나'][1]}),list(b)
    return b
POS=json.load(open('ext/moves_pos.json'))
def names():
    S=set()
    for f in POS:
        d=file_data(int(f))
        for o in POS[f]:
            for k in(0,16): S.add(bytes(d[o+k:o+k+16]).split(b'\0')[0])
    return {s:mvtr.tr(ftab.dec(s)) for s in S if s}
def syllables():
    c=collections.Counter(); N=names(); bad=[ftab.dec(s) for s,t in N.items() if t is None]; assert not bad,bad
    for t in sorted(set(N.values())):
        c.update(t)
        if len(t)>=13: c.update({k:20 for k in t})   # 긴 이름의 글자는 첫째 면 우선
    for v in list(CMD.values())+['나']: c.update({k:10**6 for k in v})
    return [k for k,_ in sorted(c.items(),key=lambda z:(-z[1],z[0])) if '가'<=k<='힣']
FNT=ImageFont.truetype('fonts/Galmuri11-Condensed.ttf',12)
def glyph(ch):
    im=Image.new('L',(16,20),0);ImageDraw.Draw(im).text((0,0),ch,font=FNT,fill=255)
    a=np.array(im)>127;ys,xs=np.nonzero(a)
    a=a[ys.min():ys.max()+1,xs.min():xs.max()+1];h,w=a.shape
    out=np.zeros((16,8),bool);oy=max(0,(15-h)//2+1);ox=max(0,(8-w)//2)
    out[oy:oy+min(h,16-oy),ox:ox+min(w,8-ox)]=a[:16-oy,:8-ox];return out
FIXED={' ':BLANK,'1':1,'2':2,'3':3,'D':4,'G':5,'K':6,'P':7,'T':9,'V':10,'~':198,'·':199,'!':202}
def build_map():
    S=syllables();n=len(FREE);assert len(S)<=2*n,len(S)
    M={c:(0,i) for c,i in FIXED.items()}
    for j,s in enumerate(S): M[s]=(j//n,FREE[j%n])
    return M
def sheet(idx,M):
    """화소값: 5 없음, 4 첫째 면, 6 둘째 면, 7 둘 다"""
    idx=idx.copy();P={}
    for ch,(b,i) in M.items():
        if '가'<=ch<='힣': P.setdefault(i,[np.zeros((16,8),bool)]*2); P[i]=list(P[i]); P[i][b]=glyph(ch)
    for i,(a,b) in P.items():
        gy,gx=divmod(i,32); idx[gy*16:gy*16+16,gx*8:gx*8+8]=np.select([a&b,a,b],[7,4,6],5)
    return idx
def enc(s,M):
    def e(s):
        r=b''
        for c in s:
            b,i=M[c]; r+=bytes([ESC,i] if b else [i])
        return r
    b=e(s)
    if len(b)>15: b=e(s.replace(' ',''))
    if len(b)>15: print('너무 김:',s,len(b)); raise ValueError(s)
    return b
