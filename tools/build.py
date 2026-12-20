"""한글패치 빌드: assets/*.py 의 OUT(Img 리스트) + 기타 패치 -> 패치된 BIN"""
import multiprocessing
import sys, os, glob, importlib, hashlib, struct, shutil, time
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'assets'))
import v3lib as V, lzss

OUTBIN = os.path.join(V.ROOT, 'Kamen Rider V3 (Japan) [KR].bin')
OUTCUE = os.path.join(V.ROOT, 'Kamen Rider V3 (Japan) [KR].cue')


def _one(m):
    """모듈 하나의 이미지 결과 (작업 프로세스)"""
    return [I.result() for I in getattr(importlib.import_module(m), 'OUT', [])]


def collect(mods, pool):
    rep, extra = {}, []
    res = pool.map_async(_one, mods, chunksize=1)
    if 'moves' in mods: extra = list(importlib.import_module('moves').PATCH)
    for r in res.get(): rep.update(r)
    return rep, extra


def main(mods):
    t0 = time.time()
    pool = multiprocessing.Pool(4)
    rep, extra = collect(mods, pool)
    print('images', len(rep))
    e = bytearray(V.exe())
    tab = V.table(bytes(e))
    shutil.copyfile(V.ORIG_BIN, OUTBIN)
    total_sectors = os.path.getsize(V.ORIG_BIN) // 2352
    append_lba = total_sectors
    hits = 0
    jobs = []
    with open(OUTBIN, 'r+b') as fo:
        for i in range(V.NFILES):
            a, b = tab[i]
            if b == 0 or a >= V.V3_SECTORS:
                continue
            raw = V.file_raw(i)
            data = lzss.decomp(raw)[0] if i in V.COMPRESSED else raw
            nd = bytearray(data)
            ch = False
            for t in V.tims(data):
                h = hashlib.md5(data[t['pix']:t['end']]).hexdigest()
                if h in rep:
                    nd[t['pix']:t['end']] = rep[h]
                    ch = True; hits += 1
            for (fi, fn) in extra:
                if fi == i:
                    nd = bytearray(fn(bytes(nd))); ch = True
            if not ch:
                continue
            jobs.append((i, a, b, pool.apply_async(lzss.comp, (bytes(nd),)) if i in V.COMPRESSED else bytes(nd)))
        for i, a, b, out in jobs:
            if not isinstance(out, bytes): out = bytes(out.get())
            nsec = (len(out) + 2047) // 2048
            if nsec <= b:
                V.write_user_sectors(fo, V.V3_LBA + a, out + bytes(b * 2048 - len(out)))
            else:
                # 디스크 끝에 재배치
                rel = append_lba - V.V3_LBA
                print(f'  file {i}: {nsec}>{b} sectors -> relocate to LBA {append_lba}')
                V.write_user_sectors(fo, append_lba, out, template_lba=-1)
                struct.pack_into('<II', e, V.TABLE_OFF + 8 * i, rel, nsec)
                append_lba += nsec
        for fn in importlib.import_module('moves').EXE if 'moves' in mods else []:
            e = bytearray(fn(bytes(e)))
        V.write_user_sectors(fo, V.EXE_LBA, bytes(e))
        # 동영상 자막 섹터 (tools/movie.py 0~7 결과)
        import numpy as np
        mv = sorted(glob.glob(os.path.join(os.path.dirname(__file__), '..', 'ext', 'mov*.npz')))
        assert len(mv) == 8, mv
        for p in mv:
            z = np.load(p)
            for lba, sec in zip(z['lba'].tolist(), z['sec']):
                fo.seek(lba * 2352); fo.write(sec.tobytes())
    print('replaced tims', hits, 'time %.1fs' % (time.time() - t0))
    with open(OUTCUE, 'w') as f:
        f.write('FILE "%s" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n' % os.path.basename(OUTBIN))


if __name__ == '__main__':
    mods = sys.argv[1:] or [os.path.basename(p)[:-3] for p in sorted(glob.glob(os.path.join(os.path.dirname(__file__), '..', 'assets', '*.py')))]
    mods.sort(key=lambda m: m == 'logos')   # logos 는 story/album 결과 위에 덧그리므로 마지막
    main(mods)
