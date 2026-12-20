"""STR v2 프레임 고속 디코드/인코드(numba) + 섹터 EDC/ECC"""
import sys,os,struct; sys.path.insert(0,os.path.dirname(__file__))
import numpy as np, numba as nb
import mdec as M, cdsector as C
QT=np.array(M.QTBL,np.float64); ZZ=np.array(M.ZIGZAG,np.int64)
EL=np.zeros((64,64),np.int64); EV=np.zeros((64,64),np.int64)
DT=np.full((1<<16,3),-9,np.int32)   # 16비트 접두 -> (길이,run,level)
for c,r,l in M.AC_VLC:
    EL[r,l]=len(c); EV[r,l]=int(c,2); n=16-len(c); b=int(c,2)<<n; DT[b:b+(1<<n)]=(len(c),r,l)
b=0b10<<14; DT[b:b+(1<<14)]=(2,-1,0); b=1<<10; DT[b:b+(1<<10)]=(6,-2,0)
@nb.njit(cache=True)
def _peek(w,p,n):
    v=0
    for i in range(n):
        k=(p+i)>>4; bit=(w[k]>>(15-((p+i)&15)))&1 if k<len(w) else 0
        v=(v<<1)|bit
    return v
@nb.njit(cache=True)
def _dec(w,N,DT):
    co=np.zeros((N,64),np.int32); p=0
    for b in range(N):
        d=_peek(w,p,10); p+=10; co[b,0]=d-1024 if d>=512 else d; i=0
        while True:
            t=_peek(w,p,16); L,r,l=DT[t]
            if L<0: return co,-b-1
            p+=L
            if r==-1: break
            if r==-2:
                r=_peek(w,p,6); l=_peek(w,p+6,10); p+=16
                if l>=512: l-=1024
            else:
                if _peek(w,p,1): l=-l
                p+=1
            i+=r+1
            if i>63: return co,-b-1
            co[b,i]=l
    return co,p
def decode(bs,N=1800):
    nw,mg,q,v=struct.unpack('<4H',bs[:8]); w=np.frombuffer(bs[8:len(bs)//2*2],'<u2').astype(np.int64); co,p=_dec(w,N,DT); assert p>0,('vlc',p); return (nw,q,v),co,p
@nb.njit(cache=True)
def _enc(co,keep,kmax,EL,EV,out):
    p=0; codes=0
    def_=0
    for b in range(co.shape[0]):
        lim=64 if keep[b] else kmax
        v=co[b,0]&0x3FF
        for s in range(9,-1,-1):
            if (v>>s)&1: out[p>>4]|=1<<(15-(p&15))
            p+=1
        run=0; codes+=2
        for i in range(1,64):
            l=co[b,i]
            if i>=lim or l==0: run+=1; continue
            a=abs(l); codes+=1
            if run<64 and a<64 and EL[run,a]>0: n=EL[run,a]+1; c=(EV[run,a]<<1)|(1 if l<0 else 0)
            else: n=22; c=(1<<16)|(run<<10)|(l&0x3FF)
            for s in range(n-1,-1,-1):
                if (c>>s)&1: out[p>>4]|=1<<(15-(p&15))
                p+=1
            run=0
        out[p>>4]|=1<<(15-(p&15)); p+=2
    for s in range(9):
        out[(p+1+s)>>4]|=1<<(15-((p+1+s)&15))
    return p+10,codes
def encode(co,q,keep=None,kmax=64,ver=2):
    out=np.zeros(40000,np.int64); p,codes=_enc(co,np.ones(len(co),bool) if keep is None else keep,kmax,EL,EV,out)
    body=out[:(p+15)//16].astype('<u2').tobytes(); nw=((codes+1)//2+31)//32*32
    if (8+len(body))%4: body+=bytes(4-(8+len(body))%4)
    return struct.pack('<4H',nw,0x3800,q,ver)+body
_c=np.array([np.sqrt(.5)]+[1.]*7); B=np.array([[_c[u]*np.cos((2*x+1)*u*np.pi/16)/2 for x in range(8)] for u in range(8)])
def mbs(img):
    """(H,W,3) -> 매크로블록(열 우선) DCT 계수 (n*6,64) 지그재그 순"""
    H,W=img.shape[:2]; r,g,b=[img[...,i].astype(np.float64) for i in range(3)]
    Y=.299*r+.587*g+.114*b-128; Cb=-.1687*r-.3313*g+.5*b; Cr=.5*r-.4187*g-.0813*b
    d=lambda a:(a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4
    sp=lambda a,n:a.reshape(H//16,n,W//16,n).transpose(2,0,1,3).reshape(-1,n,n)
    Y=sp(Y,16); Cb,Cr=sp(d(Cb),8),sp(d(Cr),8)
    S=np.stack([Cr,Cb,Y[:,:8,:8],Y[:,:8,8:],Y[:,8:,:8],Y[:,8:,8:]],1).reshape(-1,8,8)
    return (B@S@B.T).reshape(-1,64)[:,ZZ]
def quantize(z,q):
    lv=np.rint(z*8/(QT[ZZ]*q)); lv[:,0]=np.rint(z[:,0]/QT[0]); return lv.clip(-511,511).astype(np.int32)
def decode_img(co,q,W=320,H=240):
    z=co*(QT[ZZ]*q/8.0); z[:,0]=co[:,0]*QT[0]; F=np.zeros_like(z); F[:,ZZ]=z
    px=(B.T@F.reshape(-1,8,8)@B).reshape(-1,6,8,8); n=len(px); mh,mw=H//16,W//16
    Y=np.zeros((n,16,16)); Y[:,:8,:8],Y[:,:8,8:],Y[:,8:,:8],Y[:,8:,8:]=px[:,2],px[:,3],px[:,4],px[:,5]
    j=lambda a,s:a.reshape(mw,mh,s,s).transpose(1,2,0,3).reshape(H,W) if s==16 else a
    up=lambda a:np.repeat(np.repeat(a,2,1),2,2)
    Y,Cr,Cb=[j(a,16) for a in(Y,up(px[:,0]),up(px[:,1]))]
    return (np.dstack([Y+1.402*Cr,Y-.3437*Cb-.7143*Cr,Y+1.772*Cb])+128).clip(0,255)
_F=np.array(C.ECC_F,np.int64);_Bk=np.array(C.ECC_B,np.int64);_E=np.array(C.EDC_LUT,np.int64)
@nb.njit(cache=True)
def _ecc(s,maj,mn,mm,inc,dst,F,Bk):
    size=maj*mn
    for m in range(maj):
        ix=(m>>1)*mm+(m&1); a=0; b=0
        for _ in range(mn):
            t=s[12+ix]; ix+=inc
            if ix>=size: ix-=size
            a^=t; b^=t; a=F[a]
        a=Bk[F[a]^b]; s[dst+m]=a; s[dst+m+maj]=a^b
@nb.njit(cache=True)
def _fix(s,E,F,Bk):
    e=0
    for i in range(16,16+0x808): e=(e>>8)^E[(e^s[i])&255]
    for k in range(4): s[0x818+k]=(e>>(8*k))&255
    h0,h1,h2,h3=s[12],s[13],s[14],s[15]; s[12:16]=0
    _ecc(s,86,24,2,86,0x81C,F,Bk); _ecc(s,52,43,86,88,0x8C8,F,Bk); s[12]=h0;s[13]=h1;s[14]=h2;s[15]=h3
def fix(sec):
    a=np.frombuffer(bytes(sec),np.uint8).astype(np.int64); _fix(a,_E,_F,_Bk); return a.astype(np.uint8).tobytes()
MOV=[(218611,11392),(230003,2912),(232915,2848),(235763,2912),(238675,16950)]
def frames(path,n):
    """[(섹터 LBA 목록, 헤더 dict, 비트스트림)]"""
    l,s=MOV[n]; f=open(path,'rb'); f.seek(l*2352); raw=f.read(s*2352); out=[];cur=None
    for i in range(s):
        x=raw[i*2352:(i+1)*2352]
        if x[24:28]!=b'\x60\x01\x01\x80': continue
        c,n_,fr,nbt,w,h=struct.unpack('<HHIIHH',x[28:44])
        if c==0: cur=([],dict(cnt=n_,nb=nbt,fr=fr),[]); out.append(cur)
        cur[0].append((l+i,x)); cur[2].append(x[56:56+2016])
    return [(a,b,b''.join(c)[:b['nb']]) for a,b,c in out]
def sectors(fr,bs):
    """새 비트스트림을 원본 섹터 틀에 담아 (lba, 섹터) 목록"""
    assert len(bs)<=len(fr[0])*2016; r=[]
    for k,(lba,x) in enumerate(fr[0]):
        s=bytearray(x); c=bs[k*2016:(k+1)*2016]; s[56:56+2016]=c+bytes(2016-len(c)); struct.pack_into('<I',s,36,len(bs)); s[44:52]=bs[:8]; r.append((lba,fix(s)))
    return r
if __name__=='__main__':
    import time
    for n in range(5):
        t=time.time(); F=frames('../Kamen Rider V3 (Japan).bin',n); same=sz=0; T=F[::37]; qs=set()
        for fr in T:
            (nw,q,v),co,p=decode(fr[2]); qs.add(q); e=encode(co,q); same+=e[:8+(p+9)//8]==fr[2][:8+(p+9)//8]; sz+=len(e)-len(fr[2])
            if fr is T[0]: assert fix(fr[0][0][1])==fr[0][0][1]
            if n==1 and fr is T[5]:
                im=decode_img(co,q); z=quantize(mbs(im),q); print('재양자화 차이',np.abs(z-co).mean(),'nw',nw,struct.unpack('<H',e[:2]))
        print(n,len(F),'시험',len(T),'일치',same,'크기차 평균',sz/len(T),'q',sorted(qs)[:6],max(qs),'%.1fs'%(time.time()-t))
