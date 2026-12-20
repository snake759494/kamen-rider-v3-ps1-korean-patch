# 가면라이더 V3 PS1 한글패치

PS1 일본판 **仮面ライダーV3 (SLPS-02964)**용 비공식 한국어 패치입니다. 메뉴·옵션·스토리 화 제목·기술표·카드 설명·메모리 카드 안내와 그림 글자, 동영상 자막까지 한국어로 바꿨습니다. 현재 배포판은 **v1.0 (2026-12-20)**입니다.

[패치 다운로드](https://github.com/snake759494/kamen-rider-v3-ps1-korean-patch/releases/latest) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈 첨부 파일은 한글패치 **Kamen_Rider_V3_KO_v1.0.xdelta** 하나입니다. 원본 및 완성 BIN, 추출한 게임 파일, 글꼴 파일, 외부 실행 파일은 포함하지 않습니다.

![타이틀](docs/images/01_title.jpg)

## 게임 소개 및 대상 버전

「가면라이더 V3」은 1973년 방영된 특촬 드라마를 바탕으로 KAZe 가 개발하고 반다이가 2000년 9월 14일 발매한 3D 대전 격투 게임입니다. TV 시리즈의 장면을 따라가는 **스토리 모드**, 1인·2인 대전과 특훈 모드가 있고, 조건을 채우면 팀 대전·서바이벌·전투원과 놀자·황혼의 특훈 모드가 열립니다. 라이더 메달로 카드를 뽑아 앨범을 채우는 **V3 디지털 카드 모드**도 있습니다.

## 적용할 원본

| 확인 대상 | 값 |
| --- | --- |
| 원본 파일 | `Kamen Rider V3 (Japan).bin` (단일 트랙) |
| 원본 크기 | 601,230,000 바이트 |
| 원본 MD5 | `b55a41672a870f5dccf83fd03f7f410b` |
| 원본 SHA-256 | `752b1c7fb8890c7666efe2f694d9d64f781f633eabe3ecc01305a1e21130d70f` |
| xdelta 크기 | 50,857,932 바이트 |
| xdelta SHA-256 | `a23101fa848d10ee85f131d71e0ea9a7e25536d3346bacbc51d651387771ae90` |
| 완성 BIN 크기 | 601,230,000 바이트 (원본과 같음) |
| 완성 BIN MD5 | `61e3f1b3039541ffc22445d89f5aecfb` |
| 완성 BIN SHA-256 | `ecb14cda24963337b586a9e440f69eca8045226d7a6b1bd16e39f21c14424c25` |

원본 게임 파일은 사용자가 별도로 준비해야 합니다. 다른 패치가 적용된 BIN 에 덧씌우지 말고 항상 위 원본에 적용하세요. CHD·PBP 등으로 변환한 이미지에는 적용할 수 없습니다. xdelta 가 큰 것은 자막을 넣어 다시 만든 동영상과 무압축 생성 때문입니다.

## 패치 적용 방법

1. 릴리즈에서 `Kamen_Rider_V3_KO_v1.0.xdelta`를 받습니다.
2. xdeltaUI 의 **Apply Patch** 탭에서 **Patch** 에 xdelta 파일, **Source File** 에 원본 BIN, **Output File** 에 `Kamen Rider V3 (Korean).bin`을 지정하고 **Patch** 를 누릅니다.
3. 원본 `.cue` 를 복사해 이름을 바꾸고 `FILE "..."` 줄을 새 `.bin` 파일명으로 고칩니다.
4. 결과 BIN 의 해시를 위 표와 비교한 뒤 DuckStation 등 PS1 에뮬레이터에서 `.cue` 를 엽니다.

명령줄에서는 다음과 같이 적용합니다.

```powershell
.\xdelta3.exe -d -s '.\Kamen Rider V3 (Japan).bin' '.\Kamen_Rider_V3_KO_v1.0.xdelta' '.\Kamen Rider V3 (Korean).bin'
```

원본·패치·결과 해시를 자동 검사하는 도구도 있습니다(Python 3 필요).

```powershell
python tools/apply_release.py --xdelta '.\xdelta3.exe' --source '.\Kamen Rider V3 (Japan).bin' --patch '.\Kamen_Rider_V3_KO_v1.0.xdelta' --output '.\Kamen Rider V3 (Korean).bin'
```

- 원본판에서 만든 세이브 스테이트는 쓰지 마세요. 이어 하기는 게임 안 메모리 카드 저장으로 하세요.

## 작업 내용과 범위

| 구분 | 내용 |
| --- | --- |
| 메뉴 | 메인 메뉴와 모드 설명, 캐릭터 선택, 시어터 모드, 일시정지 메뉴 |
| 스토리 | V3 편·라이더맨 편·1호 편·2호 편 화 제목과 부제 |
| 대전 | 캐릭터 이름, 특훈 모드 표시, 클리어 도장 |
| 기술표 | 모든 캐릭터의 기술 이름과 조작 표기. 변신 전 캐릭터와 전용 전투원 포함 |
| 카드 | 카드 앞뒷면 설명, 퀴즈 카드, 프라이즈 카드, 앨범, 옵션 카드 |
| 시스템 | 저장·불러오기·포맷·오류 안내 |
| 동영상 | 무비 카드 CM 3편 한글 자막, 엔딩 스태프롤 한글화 |
| 타이틀 | 로고는 가리지 않고 아래에 작은 한글 자막 |
| 번역하지 않은 것 | 스토리 장면의 음성 대사와 주제가(자막 없음), 타이틀 로고, 저작권 표기, NEXT STORY 등 원래 영어인 표시 |

본체의 메모리 카드 화면에 나오는 세이브 제목은 본체 글꼴에 한글이 없어 `RIDER V3 MEDALS`로 바꿨습니다.

## 스크린샷

| | |
| --- | --- |
| ![메인 메뉴](docs/images/02_menu.jpg) | ![스토리 모드](docs/images/03_story.jpg) |
| ![화 제목](docs/images/04_story_title.jpg) | ![캐릭터 선택](docs/images/05_select.jpg) |
| ![특훈 모드](docs/images/06_training.jpg) | ![일시정지 메뉴](docs/images/07_pause.jpg) |
| ![기술표](docs/images/08_moves.jpg) | ![디지털 카드 모드](docs/images/09_card_mode.jpg) |
| ![앨범](docs/images/10_album.jpg) | ![카드 설명](docs/images/11_card.jpg) |
| ![퀴즈 카드](docs/images/12_quiz.jpg) | ![프라이즈 카드](docs/images/13_prize.jpg) |
| ![시어터 모드](docs/images/14_theater.jpg) | ![메모리 카드](docs/images/15_memcard.jpg) |

## 검증 범위와 제한

- 원본 BIN → xdelta → 결과 BIN 의 바이트 단위 일치.
- 바꾼 동영상 전 프레임 재해독 검사(불량 0).
- Beetle PSX 에서 스토리 네 편, 특훈·황혼의 특훈, 서바이벌, 팀·2인 대전, 카드 모드, 옵션, 메모리 카드 오류 화면, 엔딩·스태프롤과 모든 캐릭터의 기술표를 확인. 많은 화면은 메모리 치트로 바로 불러 확인했습니다.

**치트 없이 처음부터 끝까지 이어서 플레이하지는 않았고, 실기 PS1 검증도 하지 않았습니다.** 오류 제보에는 패치 버전, 에뮬레이터 버전, 화면과 재현 순서를 적어 주세요. 게임 이미지나 추출 파일은 첨부하지 마세요.

## 저장소 구성 및 권리

- `assets/`: 화면별 그림 글자와 한국어 문구, `trans/`: 기술 이름(한국어)
- `tools/`: 제작·검사 도구와 패치 적용(`apply_release.py`)
- `docs/`: 문서와 스크린샷

이 프로젝트는 공식 한국어판이 아니며 권리자의 지원·승인을 뜻하지 않습니다. [글꼴 출처](docs/FONT_CREDITS.md)와 [권리 안내](RIGHTS.md)를 참고하세요.
