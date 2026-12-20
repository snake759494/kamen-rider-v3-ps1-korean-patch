# 기술표: 한글 글리프 시트 + 기술명 인코딩
import sys, json, hashlib
sys.path.insert(0, 'tools')
import numpy as np, ftab, mvtr, mvfont
from v3lib import *

M = mvfont.build_map()

class _Sheet:
    def __init__(s, f, i):
        s.f, s.i = f, i
    def result(s):
        d = bytearray(file_data(s.f)); t = tims(d)[s.i]
        k = hashlib.md5(bytes(d[t['pix']:t['end']])).hexdigest()
        idx = mvfont.sheet(np.array(indices(d, t)), M)
        d = put_indices(d, t, idx)
        return k, bytes(d[t['pix']:t['end']])

OUT = [_Sheet(344, 34)]

POS = json.load(open('ext/moves_pos.json'))
def _mk(f):
    offs = POS[str(f)]
    def fn(data):
        d = bytearray(data)
        for o in offs:
            for k in (0, 16):
                s = ftab.dec(bytes(d[o+k:o+k+16]).split(b'\0')[0])
                if not s: continue
                b = mvfont.enc(mvtr.tr(s), M)
                d[o+k:o+k+16] = b + bytes(16 - len(b))
            d[o+32:o+40] = mvfont.enc_cmd(bytes(d[o+32:o+40]), M)
        return bytes(d)
    return fn

PATCH = [(int(f), _mk(int(f))) for f in POS]

# 둘째 글꼴면용 CLUT 추가: 글꼴 TIM 의 CLUT 을 16x1 -> 32x1 로 (VRAM 112,480 은 빈 자리)
import struct
def _clut(data):
    d = bytearray(data)
    t = [t for t in tims(bytes(d)) if t['cluts'] and tuple(t['clutpos'][:2]) == (96, 480) and t['w'] == 64][0]
    o = t['o']; assert struct.unpack_from('<I4H', d, o+8) == (44, 96, 480, 16, 1)
    gray = struct.unpack_from('<H', d, o+20+8)[0]
    struct.pack_into('<I4H', d, o+8, 76, 96, 480, 32, 1)
    struct.pack_into('<2H', d, o+20+12, 0, gray)
    d[o+52:o+52] = struct.pack('<16H', *[gray if k in (6, 7) else 0 for k in range(16)])
    # 343(비압축)은 마지막 TIM 뒤의 찌꺼기 영역에서 32바이트를 흡수해 크기를 유지
    if len(data) == 65536:
        assert tims(bytes(data))[-1]['end'] + 32 <= 65536; del d[65536:]
    return bytes(d)
PATCH += [(343, _clut), (344, _clut)]

# 글자 출력 루프 교체 (0x80025b60~0x80025be7)
def _exe(e):
    Z,V0,V1,A0,A1,A2,A3,T1,S0,S2,S3,S4,S5,S6,S7,SP,FP = 0,2,3,4,5,6,7,9,16,18,19,20,21,22,23,29,30
    I = lambda op,rs,rt,im: op<<26|rs<<21|rt<<16|(im&0xffff)
    R = lambda rs,rt,rd,sa,fn: rs<<21|rt<<16|rd<<11|sa<<6|fn
    ai = lambda rt,rs,im: I(9,rs,rt,im)
    C = [R(S3,Z,S5,0,0x21), ('bne',S2,Z,'L0'), ai(S4,Z,8), ai(S4,Z,16), R(S3,A3,S5,0,0x21),
     'L0', R(S3,S4,S3,0,0x21), ai(S7,S6,0x38),
     'L', I(36,S5,V1,0), ai(T1,Z,0x7806), ('beq',V1,Z,'N'), ai(V0,Z,mvfont.ESC), ('bne',V1,V0,'P'), ai(S5,S5,1),
     I(36,S5,V1,0), ai(S5,S5,1), ai(T1,Z,0x7807),
     'P', R(0,V1,V0,3,0), I(40,FP,V0,0xc), I(12,V1,V0,0xe0), R(0,V0,V0,1,2), I(40,FP,V0,0xd), I(41,FP,S7,0xa), I(41,FP,T1,0xe),
     R(FP,Z,A1,0,0x21), I(35,SP,A0,0x1c), I(43,SP,A2,0x28), 3<<26|(0x8005b0f8>>2&0x3ffffff), I(43,SP,A3,0x2c), I(35,SP,A2,0x28), I(35,SP,A3,0x2c),
     'N', ai(S4,S4,-1), ('bgtz',S4,0,'L'), ai(FP,FP,0x14)]
    lab, n = {}, 0
    for c in C:
        if isinstance(c, str): lab[c] = n
        else: n += 1
    W, n = [], 0
    for c in C:
        if isinstance(c, str): continue
        if isinstance(c, tuple):
            op = {'beq':4,'bne':5,'bgtz':7}[c[0]]; c = I(op, c[1], c[2], lab[c[3]]-n-1)
        W.append(c); n += 1
    assert n <= 34, n
    W += [0]*(34-n)
    o = 0x80025b60-0x80010000+0x800
    assert struct.unpack_from('<I', e, o+0x3c)[0] == 0x3062001f
    e = bytearray(e); struct.pack_into('<34I', e, o, *W); return bytes(e)
EXE = [_exe]
# 세이브 파일 제목 (본체 메모리 카드 관리 화면용): 본체 글꼴에 한글이 없어 같은 길이의 전각 영문으로
def _title(e):
    a=bytes.fromhex('89bc96ca83898343835f815b8275825281408367815b835e838b8381835f838b'); b='ＲＩＤＥＲ　Ｖ３　ＭＥＤＡＬＳ　'.encode('shift_jis')   # a: 원본 제목
    assert e.count(a)==1 and len(a)==len(b); return e.replace(a,b)
EXE.append(_title)
