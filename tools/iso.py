import sys,struct
BIN=sys.argv[1]
f=open(BIN,'rb')
def sec(l):
    f.seek(l*2352+24); return f.read(2048)
def rd(l,n):
    out=b''
    for i in range((n+2047)//2048): out+=sec(l+i)
    return out[:n]
pvd=sec(16); rl,rs=struct.unpack('<I',pvd[158:162])[0],struct.unpack('<I',pvd[166:170])[0]
res=[]
def walk(l,s,p):
    d=rd(l,s);i=0
    while i<len(d):
        n=d[i]
        if n==0: i=(i//2048+1)*2048; continue
        el=struct.unpack('<I',d[i+2:i+6])[0]; sz=struct.unpack('<I',d[i+10:i+14])[0]
        fl=d[i+25]; nm=d[i+33:i+33+d[i+32]].decode('latin1')
        if nm not in('\x00','\x01'):
            if fl&2: walk(el,sz,p+nm+'/')
            else: res.append((p+nm.split(';')[0],el,sz))
        i+=n
walk(rl,rs,'/')
for r in res: print(r[1],r[2],r[0])
