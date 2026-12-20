"""타이틀 로고: 원본 로고는 그대로 두고 빈 곳에 작은 한글을 덧붙임"""
import sys; sys.path.insert(0,'tools')
import numpy as np,cv2
from rgbt import *
OUT=[]
import story,album
BASE={(I.f,I.k):I.idx for I in story.OUT}
for f,T in zip((362,363,364,365,366),album.OUT): BASE[f,0]=T.idx
def add(f,k,items):
    r=R(f,k)
    if (f,k) in BASE: r.idx=np.array(BASE[f,k]).astype(int); r.rgb=r.pal[r.idx].astype(float); r.base=r.rgb.copy()
    for t,box,h,col,ol,al in items: r.line(t,box,HV,col,align=al,h=h,ital=.15,outline=ol,ow=1)
    OUT.append(r); return r
W=(248,248,248); B=(16,16,24); Y=(248,232,0); RD=(176,24,24)
# 타이틀 화면 배경 (16/0): 로고 글자 바로 아래, V 왼쪽
add(16,0,[('가면라이더 V3',(64,152,150,165),11,(232,232,216),B,'l')])
# 메인 메뉴 로고 (17/28): (원문) 아래 빈 줄
r=R(17,28); r.blank(15); r.al[:]=np.where(r.o==15,0,1); r.rgb[:]=r.base; r.rgb[r.o==15]=0
r.line('가면라이더 V3',(52,31,104,39),HV,W,align='l',h=8,minsq=.4,outline=(0,8,48)); r.idx=r.o.copy(); OUT.append(r)
add(30,0,[('가면라이더 V3',(160,56,262,68),11,W,(96,16,0),'c')])
add(31,0,[('라이더맨',(198,66,312,79),12,W,(48,8,72),'c')])
add(32,0,[('가면라이더',(14,14,120,27),12,RD,(232,240,200),'l')])
add(33,0,[('가면라이더',(24,190,164,203),12,W,(16,48,112),'l')])
# 스토리 표지 (25~28)
for f,t in((25,'가면라이더 V3'),(26,'라이더맨'),(27,'가면라이더'),(28,'가면라이더')): add(f,0,[(t,(7,34,62 if f!=26 else 72,43),9,Y,(152,16,8),'l')])
# 카드 뒷면 무늬 (352/19, 20)
for k,b,h in((20,(6,140,118,151),10),(19,(3,69,61,77),7)):
    r=R(352,k); L=r.lum(); dk=r.rgb.reshape(-1,3)[L.argmin()]; lt=r.rgb.reshape(-1,3)[L.argmax()]; r.line('가면라이더 V3',b,HV,dk,h=h,ital=.1,outline=lt if k==20 else None); OUT.append(r)
# 앨범 표지 (362~366)
MG=(176,40,130)
for f,b,c,o,al in((362,(372,91,436,101),MG,(250,226,120),'c'),(363,(34,88,130,99),MG,(252,214,160),'c'),(364,(42,77,134,88),(214,60,160),(20,50,120),'c'),(365,(284,80,374,90),(120,156,192),(8,8,12),'c'),(366,(282,78,374,89),W,(90,16,12),'c')):
    add(f,0,[('가면라이더 V3',b,10,c,o,al)])
