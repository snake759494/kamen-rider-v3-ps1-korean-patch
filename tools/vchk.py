"""패치본 동영상: 섹터 EDC/ECC, 바뀌면 안 되는 섹터(오디오·원본) 동일, 프레임 해독"""
import sys; sys.path.insert(0,'tools')
import numpy as np,mvenc as E
n=int(sys.argv[1]); A='../Kamen Rider V3 (Japan).bin'; B='../Kamen Rider V3 (Japan) [KR].bin'; l,s=E.MOV[n]
fa=open(A,'rb');fb=open(B,'rb');fa.seek(l*2352);fb.seek(l*2352);a=fa.read(s*2352);b=fb.read(s*2352); ch=au=bad=0
for i in range(s):
    x,y=a[i*2352:(i+1)*2352],b[i*2352:(i+1)*2352]; v=x[24:28]==b'\x60\x01\x01\x80'
    if x!=y: ch+=1; bad+=(not v)or E.fix(y)!=y or x[:24]!=y[:24] or x[24:36]!=y[24:36]
F=E.frames(B,n); m=0
for f in F:
    (nw,q,ver),co,p=E.decode(f[2]); m+=1; assert ver==2 and len(f[2])<=len(f[0])*2016 and f[0][0][1][44:52]==f[2][:8]
print(n,'바뀐 섹터',ch,'불량',bad,'해독 프레임',m)
