"""가면라이더 V3 (SLPS-02964) 한글패치 공용 라이브러리.

V3FILE.BIN : LBA 261 부터. 파일 테이블은 SLPS_029.64 의 0x62AA8 (u32 sector offset, u32 sector count) x 374
EXE        : LBA 24, 485376 bytes
"""
import os, struct, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lzss, tim, cdsector  # noqa

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ORIG_BIN = os.path.join(ROOT, 'Kamen Rider V3 (Japan).bin')
EXE_LBA, EXE_SIZE = 24, 485376
V3_LBA = 261
V3_SECTORS = 24214
TABLE_OFF = 0x62AA8
NFILES = 374

COMPRESSED = {4, 8, 17, 18, 19, 20, 21, 25, 26, 27, 28, 34, 344, 345, 346, 357}


class Disc:
    def __init__(self, path=ORIG_BIN):
        self.f = open(path, 'rb')

    def read(self, lba, n):
        out = bytearray()
        for i in range((n + 2047) // 2048):
            self.f.seek((lba + i) * 2352 + 24)
            out += self.f.read(2048)
        return bytes(out[:n])

    def raw_sector(self, lba):
        self.f.seek(lba * 2352)
        return bytearray(self.f.read(2352))


_disc = None


def disc():
    global _disc
    if _disc is None:
        _disc = Disc()
    return _disc


def exe():
    return disc().read(EXE_LBA, EXE_SIZE)


def table(exe_bytes=None):
    e = exe_bytes or exe()
    return [struct.unpack_from('<II', e, TABLE_OFF + 8 * i) for i in range(NFILES)]


def file_raw(i):
    a, b = table()[i]
    return disc().read(V3_LBA + a, b * 2048)


def file_data(i):
    """논리 데이터 (압축 파일은 해제)"""
    raw = file_raw(i)
    if i in COMPRESSED:
        return lzss.decomp(raw)[0]
    return raw


# ---------------------------------------------------------------- TIM 편집
def tims(data):
    return tim.scan(data)


def tim_image(data, t, ci=0):
    return tim.render(data, t, ci)


def clut_colors(data, t, ci=0):
    """CLUT -> list of (r,g,b,a, raw15)"""
    cols = []
    for v in t['cluts'][ci]:
        r, g, b, a = tim.c15(v)
        cols.append((r, g, b, a, v))
    return cols


def indices(data, t):
    """픽셀 인덱스 배열 (h, w*ppw)"""
    w2 = t['w'] * 2
    raw = np.frombuffer(data[t['pix']:t['pix'] + w2 * t['h']], np.uint8).reshape(t['h'], w2)
    if t['bpp'] == 0:
        out = np.zeros((t['h'], w2 * 2), np.uint8)
        out[:, 0::2] = raw & 15
        out[:, 1::2] = raw >> 4
        return out
    if t['bpp'] == 1:
        return raw.copy()
    return raw.view('<u2').copy()


def put_indices(data, t, idx):
    data = bytearray(data)
    if t['bpp'] == 0:
        idx = idx.astype(np.uint8)
        raw = (idx[:, 0::2] & 15) | ((idx[:, 1::2] & 15) << 4)
    elif t['bpp'] == 1:
        raw = idx.astype(np.uint8)
    else:
        raw = idx.astype('<u2').view(np.uint8)
    b = raw.tobytes()
    assert len(b) == t['w'] * 2 * t['h']
    data[t['pix']:t['pix'] + len(b)] = b
    return bytes(data)


def palette_array(data, t, ci=0):
    """(n,3) rgb, (n,) transparent flag"""
    if t['cluts'] is None:
        n = 16 if t['bpp'] == 0 else 256
        step = 255 / (n - 1)
        rgb = np.array([[i * step] * 3 for i in range(n)])
        return rgb, np.zeros(n, bool)
    cl = t['cluts'][ci]
    rgb = np.array([[(v & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3] for v in cl], float)
    trans = np.array([v == 0 for v in cl])
    return rgb, trans


def quantize(img, data, t, ci=0, allowed=None):
    """RGBA 이미지를 TIM 의 CLUT 인덱스로 (최근접색). alpha<128 -> 투명 인덱스."""
    a = np.asarray(img.convert('RGBA')).astype(float)
    rgb, trans = palette_array(data, t, ci)
    cand = np.arange(len(rgb))
    if allowed is not None:
        cand = np.array(sorted(allowed))
    opaque = cand[~trans[cand]] if trans.any() else cand
    pal = rgb[opaque]
    px = a[..., :3].reshape(-1, 3)
    # 지각 가중치
    wts = np.array([0.30, 0.59, 0.11]) * 3
    best = np.zeros(len(px), int)
    bd = np.full(len(px), 1e18)
    for k, c in enumerate(pal):
        dd = (((px - c) ** 2) * wts).sum(1)
        m = dd < bd
        bd[m] = dd[m]
        best[m] = k
    idx = opaque[best].reshape(a.shape[:2])
    if trans.any():
        tz = int(np.where(trans)[0][0])
        idx[a[..., 3] < 128] = tz
    return idx


def set_clut(data, t, ci, colors15):
    data = bytearray(data)
    cx, cy, cw, ch, p = t['clutpos']
    for i, v in enumerate(colors15):
        struct.pack_into('<H', data, p + 12 + 2 * (ci * cw + i), v)
    return bytes(data)


def rgb15(r, g, b, stp=0):
    return (r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10) | (stp << 15)


# ---------------------------------------------------------------- 디스크 빌드
def bcd(n):
    return ((n // 10) << 4) | (n % 10)


def write_user_sectors(fout, lba, payload, template_lba=None):
    """payload 를 lba 부터 Mode2 Form1 섹터로 기록 (헤더/서브헤더는 원본 섹터 유지)"""
    d = disc()
    nsec = (len(payload) + 2047) // 2048
    payload = payload + bytes(nsec * 2048 - len(payload))
    for i in range(nsec):
        L = lba + i
        sec = d.raw_sector(L) if template_lba is None else bytearray(2352)
        if len(sec) < 2352 or template_lba is not None:
            sec = bytearray(2352)
            sec[0] = 0; sec[1:11] = b'\xff' * 10; sec[11] = 0
            m, s, f = (L + 150) // 4500, ((L + 150) // 75) % 60, (L + 150) % 75
            sec[12:15] = bytes([bcd(m), bcd(s), bcd(f)])
            sec[15] = 2
            sec[16:24] = bytes([0, 0, 8, 0, 0, 0, 8, 0])
        new = payload[i * 2048:(i + 1) * 2048]
        if bytes(sec[24:24 + 2048]) == new and template_lba is None:
            continue
        sec[24:24 + 2048] = new
        cdsector.fix_mode2_form1(sec)
        fout.seek(L * 2352)
        fout.write(sec)
