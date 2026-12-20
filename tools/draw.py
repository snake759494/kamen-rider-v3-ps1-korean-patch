"""텍스트 이미지 재작성 엔진 (인덱스 공간에서 작업)."""
import os, sys, hashlib
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import v3lib as V

FD = os.path.join(os.path.dirname(__file__), '..', 'fonts')
FONTS = {
    'H': 'NanumSquareNeo-eHv.ttf',   # 고딕 Heavy
    'EB': 'NanumSquareNeo-dEb.ttf',  # 고딕 ExtraBold
    'B': 'NanumSquareNeo-cBd.ttf',   # 고딕 Bold
    'R': 'NanumSquareNeo-bRg.ttf',
    'MEB': 'SeoulHangangEB.ttf',     # 명조 ExtraBold
    'MB': 'SeoulHangangB.ttf',
    'MM': 'SeoulHangangM.ttf',
    'G11': 'Galmuri11.ttf', 'G11B': 'Galmuri11-Bold.ttf', 'G11C': 'Galmuri11-Condensed.ttf',
    'G9': 'Galmuri9.ttf', 'G7': 'Galmuri7.ttf',
}
PIXEL = {'G11': 12, 'G11B': 12, 'G11C': 12, 'G9': 10, 'G7': 8}


def font(key, size):
    return ImageFont.truetype(os.path.join(FD, FONTS[key]), size)


def line_mask(text, key, h, ital=0.0):
    """한 줄 텍스트를 높이 h(px)의 '글자 몸통' 기준으로 렌더한 float 마스크 (잉크 bbox 로 크롭)"""
    if key in PIXEL:
        sz = PIXEL[key]
        f = font(key, sz)
        bb = f.getbbox(text)
        im = Image.new('L', (bb[2] + 4, sz * 2), 0)
        ImageDraw.Draw(im).text((2, 0), text, font=f, fill=255)
        a = np.asarray(im).astype(float) / 255
        a = (a > 0.5).astype(float)
    else:
        S = max(64, h * 6)
        f = font(key, S)
        bb = f.getbbox(text)
        im = Image.new('L', (bb[2] + S, int(S * 1.6)), 0)
        ImageDraw.Draw(im).text((S // 2, int(S * 0.2)), text, font=f, fill=255)
        a = np.asarray(im).astype(float) / 255
    if ital:
        H, W = a.shape
        M = np.float32([[1, -ital, ital * H], [0, 1, 0]])
        a = cv2.warpAffine(a, M, (W + int(ital * H) + 2, H))
    ys, xs = np.where(a > 0.05)
    if len(ys) == 0:
        return np.zeros((1, 1))
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def ref_height(key, h, ital=0.0):
    """'가' 잉크 높이 기준 스케일 계산용"""
    m = line_mask('한', key, h, ital)
    return m.shape[0]


def render_lines(lines, key, box_w, box_h, size=None, spacing=0.15, squeeze_min=0.55,
                 align='c', ital=0.0, vert=False, valign='c'):
    """박스 안에 맞춘 float 마스크 (box_h, box_w)"""
    out = np.zeros((box_h, box_w))
    if vert:
        # 세로쓰기: 각 열 = 한 줄, 글자를 위->아래로
        cols = lines
        n = len(cols)
        import re as _re
        cols = [_re.findall(r'!!|!\?|\?!|.', c) for c in cols]
        units = lambda c: sum(0.5 if ch_ == ' ' else 1 for ch_ in c)
        maxlen = max(units(c) for c in cols)
        cw = box_w / n
        ch = box_h / max(maxlen, 1)
        cell = min(cw, ch * 1.0)
        if size:
            cell = min(cell, size)
            ch = min(ch, size)
        for ci, col in enumerate(cols):
            y0 = (box_h - units(col) * ch) / 2 if valign == 'c' else 0
            yy = y0
            for j, chr_ in enumerate(col):
                if chr_ == ' ':
                    yy += ch * 0.5
                    continue
                gw = int(round(min(cw, cell)))
                gh = int(round(min(ch, cell * 1.15)))
                if len(chr_) == 2:
                    m = line_mask(chr_, key, gh)
                    if key not in PIXEL or m.shape[1] > gw:
                        sc = min(gw / m.shape[1], gh * 0.9 / m.shape[0])
                        m = cv2.resize(m, (max(1, int(m.shape[1] * sc)), max(1, int(m.shape[0] * sc))), interpolation=cv2.INTER_AREA)
                        if key in PIXEL: m = (m > 0.4).astype(float)
                elif key in PIXEL:
                    if chr_ in 'ー－-~～':
                        m = line_mask('|', key, gh)
                    else:
                        m = line_mask(chr_, key, gh)
                elif chr_ in 'ー－-~～':
                    m = line_mask('|', key, gh)
                    m = cv2.resize(m, (max(1, int(gw * 0.25)), max(1, int(gh * 0.85))), interpolation=cv2.INTER_AREA)
                elif chr_ in '!！?？':
                    m = line_mask(chr_, key, gh)
                    sc = min(gw / m.shape[1], gh * 0.9 / m.shape[0])
                    m = cv2.resize(m, (max(1, int(m.shape[1] * sc)), max(1, int(m.shape[0] * sc))), interpolation=cv2.INTER_AREA)
                else:
                    m = line_mask(chr_, key, gh)
                    sc = min(gw * 0.98 / m.shape[1], gh * 0.92 / m.shape[0])
                    m = cv2.resize(m, (max(1, int(round(m.shape[1] * sc))), max(1, int(round(m.shape[0] * sc)))), interpolation=cv2.INTER_AREA)
                cx = (n - 1 - ci) * cw + cw / 2 if n > 1 else box_w / 2
                cy = yy + ch / 2
                _blit(out, m, int(round(cx - m.shape[1] / 2)), int(round(cy - m.shape[0] / 2)))
                yy += ch
        return out
    n = len(lines)
    lh = box_h / (n + spacing * (n - 1))
    if size:
        lh = min(lh, size)
    gap = lh * spacing
    total = n * lh + (n - 1) * gap
    y = (box_h - total) / 2 if valign == 'c' else 0
    rh = None
    for ln in lines:
        if ln.strip() == '':
            y += lh + gap
            continue
        m = line_mask(ln, key, int(lh), ital)
        if rh is None:
            rh = ref_height(key, int(lh), ital)
        if key in PIXEL:
            sc = 1.0
            sx = 1.0
            if m.shape[1] > box_w:
                sx = box_w / m.shape[1]
            if sx < 1:
                m = cv2.resize(m, (box_w, m.shape[0]), interpolation=cv2.INTER_AREA)
                m = (m > 0.45).astype(float)
            mh = m.shape[0]
        else:
            sc = lh / rh
            nh = max(1, int(round(m.shape[0] * sc)))
            nw = max(1, int(round(m.shape[1] * sc)))
            if nw > box_w:
                sx = box_w / nw
                if sx < squeeze_min:   # 너무 좁으면 전체 축소
                    k = sx / squeeze_min
                    nh = max(1, int(nh * k)); nw = box_w
                else:
                    nw = box_w
            m = cv2.resize(m, (nw, nh), interpolation=cv2.INTER_AREA)
        # 베이스라인 정렬: '한' 기준 높이를 줄 높이에 맞춤
        yy = int(round(y + (lh - (rh * (lh / rh) if key not in PIXEL else m.shape[0])) / 2))
        if key not in PIXEL:
            yy = int(round(y + (lh - m.shape[0]) / 2)) if m.shape[0] <= lh * 1.25 else int(round(y))
        if align == 'c':
            x = (box_w - m.shape[1]) // 2
        elif align == 'l':
            x = 0
        else:
            x = box_w - m.shape[1]
        _blit(out, m, x, yy)
        y += lh + gap
    return out


def _blit(dst, m, x, y):
    H, W = dst.shape
    h, w = m.shape
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    dst[y0:y1, x0:x1] = np.maximum(dst[y0:y1, x0:x1], m[y0 - y:y1 - y, x0 - x:x1 - x])


def dilate(mask, r, shape='round'):
    if r <= 0:
        return mask
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE if shape == 'round' else cv2.MORPH_RECT, (2 * r + 1, 2 * r + 1))
    return cv2.dilate(mask.astype(np.uint8), k) > 0


class Img:
    """TIM 하나를 인덱스 배열로 들고 편집"""

    def __init__(self, f, k):
        self.f, self.k = f, k
        self.data = V.file_data(f)
        self.ts = V.tims(self.data)
        self.t = self.ts[k]
        self.idx = V.indices(self.data, self.t)
        self.orig = self.idx.copy()
        e = self.t if self.t['cluts'] else next((self.ts[j] for j in range(k, -1, -1) if self.ts[j]['cluts']), self.t)
        self.rgb, self.trans = V.palette_array(self.data, e)

    @property
    def h(self):
        return self.idx.shape[0]

    @property
    def w(self):
        return self.idx.shape[1]

    def key(self):
        t = self.t
        return hashlib.md5(self.data[t['pix']:t['end']]).hexdigest()

    # --- 지우기
    def replace(self, src, dst, box=None):
        x0, y0, x1, y1 = box or (0, 0, self.w, self.h)
        sub = self.idx[y0:y1, x0:x1]
        m = np.isin(sub, src)
        sub[m] = dst

    def fill(self, box, v):
        x0, y0, x1, y1 = box
        self.idx[y0:y1, x0:x1] = v

    def inpaint(self, src, box=None, grow=1):
        """src 인덱스 픽셀을 주변 배경으로 메움 (RGB inpaint 후 팔레트 재양자화)"""
        x0, y0, x1, y1 = box or (0, 0, self.w, self.h)
        m = np.zeros(self.idx.shape, np.uint8)
        m[y0:y1, x0:x1] = np.isin(self.idx[y0:y1, x0:x1], src)
        if grow:
            m = cv2.dilate(m, np.ones((2 * grow + 1, 2 * grow + 1), np.uint8)) & 0
            m[y0:y1, x0:x1] |= np.isin(self.idx[y0:y1, x0:x1], src).astype(np.uint8)
        rgb = self.rgb[self.idx].astype(np.uint8)
        res = cv2.inpaint(rgb, m, 3, cv2.INPAINT_TELEA)
        allowed = np.array(sorted(set(np.unique(self.orig)) - set(src)))
        allowed = allowed[~self.trans[allowed]] if self.trans.any() else allowed
        pal = self.rgb[allowed]
        ys, xs = np.where(m > 0)
        px = res[ys, xs].astype(float)
        d = ((px[:, None, :] - pal[None]) ** 2).sum(2)
        self.idx[ys, xs] = allowed[d.argmin(1)]

    # --- 쓰기
    def text(self, lines, fkey, fill, box=None, outline=None, ow=1, shadow=None, thr=0.45,
             aa=None, **kw):
        """lines: str 리스트. fill/outline/shadow: 인덱스. aa: [(threshold, idx)...] 다단계"""
        x0, y0, x1, y1 = box or (0, 0, self.w, self.h)
        pad = (ow if outline is not None else 0) + (max(abs(shadow[1]), abs(shadow[2])) if shadow else 0)
        bw, bh = x1 - x0 - 2 * pad, y1 - y0 - 2 * pad
        m = render_lines(lines, fkey, bw, bh, **kw)
        full = np.zeros(self.idx.shape)
        _blit(full, m, x0 + pad, y0 + pad)
        core = full > thr
        if shadow is not None:
            si, dx, dy = shadow
            base = dilate(core, ow) if outline is not None else core
            sh = np.zeros_like(base)
            sh[max(0, dy):self.h + min(0, dy), max(0, dx):self.w + min(0, dx)] = \
                base[max(0, -dy):self.h - max(0, dy), max(0, -dx):self.w - max(0, dx)]
            self.idx[sh] = si
        if outline is not None:
            self.idx[dilate(core, ow)] = outline
        if aa:
            for th, v in aa:
                self.idx[(full > th) & ~core] = v
        self.idx[core] = fill
        return core

    def preview(self, scale=3):
        a = np.zeros(self.idx.shape + (3,), np.uint8)
        a[...] = self.rgb[self.idx]
        a[self.trans[self.idx]] = (255, 0, 255)
        b = np.zeros(self.orig.shape + (3,), np.uint8)
        b[...] = self.rgb[self.orig]
        b[self.trans[self.orig]] = (255, 0, 255)
        im = np.concatenate([b, np.full((b.shape[0], 2, 3), 255, np.uint8), a], 1)
        return Image.fromarray(im).resize((im.shape[1] * scale, im.shape[0] * scale), Image.NEAREST)

    def result(self):
        """(key, new pixel bytes)"""
        nd = V.put_indices(self.data, self.t, self.idx)
        t = self.t
        return self.key(), nd[t['pix']:t['end']]


def roles(I, box=None):
    """픽셀 구조로 (bg, fill, edge) 인덱스 추정"""
    x0, y0, x1, y1 = box or (0, 0, I.w, I.h)
    a = I.orig[y0:y1, x0:x1]
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = int(np.bincount(border).argmax())
    nb = a[a != bg]
    if len(nb) == 0:
        return bg, bg, None
    fill = int(np.bincount(nb).argmax())
    m = (a != bg).astype(np.uint8)
    inner = cv2.erode(m, np.ones((3, 3), np.uint8))
    edge_px = a[(m > 0) & (inner == 0)]
    edge_px = edge_px[edge_px != fill]
    edge = int(np.bincount(edge_px).argmax()) if len(edge_px) > len(nb) * 0.15 else None
    return bg, fill, edge


def auto(I, lines, fkey='H', box=None, erase_box=None, ow=1, fill=None, edge='auto', outline=False, **kw):
    bg, f, e = roles(I, erase_box)
    eb = erase_box or (0, 0, I.w, I.h)
    I.idx[eb[1]:eb[3], eb[0]:eb[2]] = bg
    if fill is not None:
        f = fill
    if edge != 'auto':
        e = edge
    if outline:
        I.text(lines if isinstance(lines, list) else [lines], fkey, f, box=box or eb, outline=e, ow=ow, **kw)
    else:
        if e is not None and 'aa' not in kw:
            kw['aa'] = [(0.2, e)]
        I.text(lines if isinstance(lines, list) else [lines], fkey, f, box=box or eb, **kw)
    return I


def recenter(I):
    """글자 테두리의 가로 중심을 원본과 일치시킴"""
    a=I.orig; bg=int(np.bincount(np.concatenate([a[0],a[-1],a[:,0],a[:,-1]])).argmax())
    A=np.nonzero((a!=bg).any(0))[0]; B=np.nonzero((I.idx!=bg).any(0))[0]
    if not len(A) or not len(B): return
    d=int(round((A[0]+A[-1]-B[0]-B[-1])/2)); d=max(-B[0],min(I.w-1-B[-1],d))
    if d: I.idx[:]=np.roll(I.idx,d,1)


def _nearest(self, rgb):
    used = np.unique(self.orig)
    used = used[~self.trans[used]] if self.trans.any() else used
    d = ((self.rgb[used] - np.array(rgb, float)) ** 2).sum(1)
    return int(used[d.argmin()])


def _rgbmask(self, box, fn):
    x0, y0, x1, y1 = box
    rgb = self.rgb[self.idx].astype(float)
    m = np.zeros(self.idx.shape, bool)
    sub = rgb[y0:y1, x0:x1]
    m[y0:y1, x0:x1] = fn(sub[..., 0], sub[..., 1], sub[..., 2])
    return m


def _inpaint_mask(self, m, grow=1, radius=3):
    m = m.astype(np.uint8)
    if grow:
        m = cv2.dilate(m, np.ones((2 * grow + 1, 2 * grow + 1), np.uint8))
    rgb = self.rgb[self.idx].astype(np.uint8)
    res = cv2.inpaint(rgb, m, radius, cv2.INPAINT_TELEA)
    used = np.unique(self.orig)
    used = used[~self.trans[used]] if self.trans.any() else used
    pal = self.rgb[used]
    ys, xs = np.where(m > 0)
    px = res[ys, xs].astype(float)
    d = ((px[:, None, :] - pal[None]) ** 2).sum(2)
    self.idx[ys, xs] = used[d.argmin(1)]


Img.nearest = _nearest
Img.rgbmask = _rgbmask
Img.inpaint_mask = _inpaint_mask


def _view(self):
    a=self.rgb[self.idx].astype(np.uint8); a[self.trans[self.idx]]=(90,0,90); return Image.fromarray(a)
Img.view=_view
