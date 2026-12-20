import struct
def decomp(d):
    size=struct.unpack_from('<I',d,0)[0]; p=4
    ring=bytearray(4096); r=0xFEE; out=bytearray()
    while len(out)<size:
        flags=d[p];p+=1
        for b in range(8):
            if len(out)>=size: break
            if flags>>b&1:
                c=d[p];p+=1;out.append(c);ring[r]=c;r=(r+1)&4095
            else:
                lo,hi=d[p],d[p+1];p+=2
                pos=lo|((hi&0xF0)<<4);ln=(hi&15)+3
                for k in range(ln):
                    c=ring[(pos+k)&4095];out.append(c);ring[r]=c;r=(r+1)&4095
    return bytes(out),p
def comp(data, chain=4096):
    """LZSS 압축 (해시체인 + lazy matching). decomp 와 동일한 링 규칙."""
    n=len(data); out=bytearray(struct.pack('<I',n))
    buf=bytes(4096)+data; base=4096
    heads={}
    def add(p):
        k=buf[p:p+3]
        l=heads.get(k)
        if l is None: heads[k]=[p]
        else: l.append(p)
    for p in range(base-18,base): add(p)
    def find(cur):
        best=0;bp=0
        if cur+3>len(buf): return 0,0
        lst=heads.get(buf[cur:cur+3])
        if not lst: return 0,0
        lim=min(18,len(buf)-cur)
        for j in reversed(lst[-chain:]):
            if cur-j>4078: break
            l=3
            while l<lim and buf[j+l]==buf[cur+l]: l+=1
            if l>best:
                best=l;bp=j
                if l==lim: break
        return best,bp
    toks=[]
    i=0
    while i<n:
        cur=base+i
        l,p=find(cur)
        if l>=3 and i+1<n:
            l2,p2=find(cur+1)
            if l2>l+1:
                toks.append(('L',buf[cur])); add(cur); i+=1; continue
        if l>=3:
            toks.append(('M',l,p))
            for k in range(l): add(cur+k)
            i+=l
        else:
            toks.append(('L',buf[cur])); add(cur); i+=1
    for g in range(0,len(toks),8):
        fl=0;body=bytearray()
        for b,t in enumerate(toks[g:g+8]):
            if t[0]=='L': fl|=1<<b; body.append(t[1])
            else:
                pos=(0xFEE+(t[2]-base))&4095
                body+=bytes([pos&0xFF,((pos>>4)&0xF0)|(t[1]-3)])
        out.append(fl); out+=body
    return bytes(out)
