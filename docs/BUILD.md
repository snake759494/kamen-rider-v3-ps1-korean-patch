# 재빌드

준비물: Python 3(numpy, Pillow, opencv-python), 원본 BIN, 글꼴(`fonts/`), xdelta3.

```powershell
$env:PYTHONUTF8=1
python tools/movie.py 0      # 동영상(0~7) -> ext/movN.npz
python tools/build.py        # 조립
python tools/vchk.py 0       # 동영상 검사(0~4)
xdelta3 -e -0 -S none -f -s 'Kamen Rider V3 (Japan).bin' 'Kamen Rider V3 (Korean).bin' 'Kamen_Rider_V3_KO_v1.1.xdelta'
```

게임에서 꺼낸 작업 자료(`ext/`)와 일본어 원문이 들어 있는 기술 이름 대조표(`tools/mvtr.py`)는 저장소에 넣지 않았다. 기술 이름은 한국어만 남긴 `trans/moves_ko.tsv` 로 공개한다. 이 저장소만으로는 바로 빌드되지 않으며, 제작 방법을 살펴보기 위한 자료다.
