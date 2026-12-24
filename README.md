# 사일런트 힐 오리진 PS2 한글패치

PS2 북미판 **Silent Hill Origins (SLUS-21731)**용 비공식 한국어 패치입니다. 메뉴·대사 자막·아이템 설명·메모 본문을 한국어로 바꿨고, **문서 그림 52장**의 영어 손글씨·인쇄 글자와 로딩 화면·도움말 그림, 경고·오프닝 동영상의 글자까지 한글로 다시 그렸습니다. 현재 배포판은 **v1.2 (2026-12-12)**입니다.

[패치 다운로드](https://github.com/snake759494/silent-hill-origins-ps2-korean-patch/releases/latest) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈 첨부 파일은 한글패치 **Silent_Hill_Origins_KO_v1.2.xdelta**와 PCSX2용 와이드 패치 **SLUS-21731_9409B728.pnach**(선택)입니다. 원본 및 완성 ISO, 추출한 게임 파일, 글꼴 파일, 외부 실행 파일은 포함하지 않습니다.

![타이틀](docs/images/01_title.jpg)

## 게임 소개 및 대상 버전

「사일런트 힐 오리진」은 클라이맥스 스튜디오가 개발하고 코나미가 낸 서바이벌 호러 게임입니다. 2007년 PSP로 먼저 나왔고, PS2판은 2008년 3월 북미에서 발매됐습니다. 시리즈 첫 작품보다 앞선 이야기로, 트럭 운전사 트래비스 그레이디가 불타는 집에서 소녀를 구한 뒤 안개 낀 사일런트 힐에 갇혀 마을과 자기 과거의 비밀을 쫓습니다. 병원·요양원·극장·모텔을 오가며 거울을 통해 표세계와 이세계를 넘나드는 것이 특징입니다.

## 적용할 원본

| 확인 대상 | 값 |
| --- | --- |
| 원본 파일 | `Silent Hill Origins (USA) (En,Fr,De,Es,It).iso` |
| 원본 크기 | 3,074,785,280 바이트 |
| 원본 MD5 | `bf0d8835d0543308b0f7bcf9a355697d` |
| 원본 SHA-256 | `b5f738336fc637a6742419c7183951f6ebb5e852b6a47126002decb18fbecff6` |
| xdelta SHA-256 | `493497e6c222e1f79fd7ecd6a92b3f289e7566f8342e5b1a7ac0c98a05485c95` |
| 완성 ISO 크기 | 3,074,785,280 바이트 |
| 완성 ISO MD5 | `bef6987429f2de09bb26b7e6463aa04a` |
| 완성 ISO SHA-256 | `617bf103a45c7b9dc6b9af11e2015dffe8bb23cd94525fd6c76c47c3893bb574` |

원본 게임 파일은 사용자가 별도로 준비해야 합니다. 다른 패치가 적용된 ISO 에 덧씌우지 말고 항상 위 원본에 적용하세요. CHD·CSO 는 ISO 로 바꾼 뒤 적용해야 합니다.

## 패치 적용 방법

1. 릴리즈에서 `Silent_Hill_Origins_KO_v1.2.xdelta`를 받습니다.
2. xdeltaUI 의 **Apply Patch** 탭에서 **Patch** 에 xdelta 파일, **Source File** 에 원본 ISO, **Output File** 에 새 파일명(예: `Silent Hill Origins (Korean).iso`)을 지정하고 **Patch** 를 누릅니다.
3. 결과 ISO 의 해시를 위 표와 비교합니다.

명령줄에서는 다음과 같이 적용합니다.

```powershell
.\xdelta3.exe -d -s '.\Silent Hill Origins (USA) (En,Fr,De,Es,It).iso' '.\Silent_Hill_Origins_KO_v1.2.xdelta' '.\Silent Hill Origins (Korean).iso'
```

원본·패치·결과 해시를 자동 검사하는 도구도 있습니다(Python 3 필요).

```powershell
python tools/apply_release.py --xdelta '.\xdelta3.exe' --source '.\Silent Hill Origins (USA) (En,Fr,De,Es,It).iso' --patch '.\Silent_Hill_Origins_KO_v1.2.xdelta' --output '.\Silent Hill Origins (Korean).iso'
```

언어 선택 화면에서 어느 깃발을 골라도 한국어로 나옵니다. 원본판의 세이브 스테이트는 불러오지 마세요. 메모리 카드 세이브는 북미판과 같은 형식입니다.

## 와이드(16:9) 패치 (선택, PCSX2용)

게임 안에도 16:9 설정이 있지만, 화면이 확대되면서 4:3보다 보이는 범위가 좁아집니다. 이 패치를 함께 쓰면 16:9 화면이 양옆과 위아래로 더 넓게 보입니다.

1. 릴리즈에서 `SLUS-21731_9409B728.pnach`를 받아 PCSX2의 `patches` 폴더에 넣습니다. 파일 이름은 바꾸지 마세요.
2. PCSX2 게임 목록에서 게임을 오른쪽 클릭 → 속성 → 패치에서 **Widescreen 16:9**를 켭니다.
3. 게임을 시작해 언어를 고른 뒤 화면 비율에서 **16:9**를 고릅니다.

v1.2 완성 ISO 전용입니다. 패치 원작은 PCSX2 패치 모음에 실린 nemesis2000의 북미판용 패치이고, 한글판에서 인식되도록 파일 이름(CRC)을 맞췄습니다.

![와이드 비교](docs/images/15_widescreen.jpg)

## 작업 내용과 범위

| 구분 | 내용 |
| --- | --- |
| 문자열 | 메뉴·옵션·도움말·업적·아이템/무기 설명·조사 메시지·메모 본문·컷신과 게임 중 자막·메모리 카드 안내·제작진 직함 등 2,114개 중 1,823개(나머지는 제작진 이름과 쓰이지 않는 디버그 문자열) |
| 글꼴 | 게임 글꼴에 한글 1,019자(서울한강체 M) |
| 메뉴 그림 | 메인 메뉴 버튼, 도움말 그림 2장, 로딩 화면(불러오는 중·저작권 표기) |
| 문서 그림 | 메모·편지·폴라로이드·신문·영수증·주차 딱지·투약 목록·세탁기 설명서·숙박 명부·스케치 등 52장의 영어 글씨를 지우고 종이 기울기에 맞춰 한글로 다시 그림 |
| 동영상 | 경고 화면, 게임 오버, 오프닝 제작진 자막 |
| 타이틀 | 로고 아래 작은 한글 제목 「사일런트 힐 오리진」(원본 로고는 가리지 않음) |
| 번역하지 않은 것 | 병원·요양원 로고, 전보 머리글, 주차 딱지 양식 같은 장식용 인쇄 글자, 엔딩 제작진 이름 |

## 스크린샷

| | |
| --- | --- |
| ![오프닝 제작진 자막](docs/images/02_opening_credit.jpg) | ![동영상 자막](docs/images/03_movie_subtitle.jpg) |
| ![설정](docs/images/04_settings.jpg) | ![일시 정지](docs/images/05_pause.jpg) |
| ![인벤토리](docs/images/06_inventory.jpg) | ![옵션](docs/images/07_options.jpg) |
| ![조작 방법](docs/images/08_controls.jpg) | ![도움말](docs/images/09_help.jpg) |
| ![메모](docs/images/10_memo.jpg) | ![폴라로이드](docs/images/11_doc_polaroid.jpg) |
| ![스케치](docs/images/12_doc_butcher.jpg) | ![신문](docs/images/13_doc_newspaper.jpg) |
| ![투약 목록](docs/images/14_doc_medicine.jpg) | |

## 검증 범위와 제한

- 원본 ISO → xdelta → 결과 ISO 의 바이트 단위 일치.
- PCSX2 에서 언어 선택, 메인 메뉴, 도움말 12쪽, 설정, 오프닝 동영상과 자막, 일시 정지, 게임 초반, 인벤토리 전 탭, 지도, 옵션, 조작 방법 화면을 확인.
- 메모 52장 전체를 검증용 ISO(시작 아이템을 메모로 바꿈)로 게임 안 전체 화면에서 열어 글씨까지 확인.

**처음부터 끝까지 이어서 플레이하지는 않았고, 중후반 이벤트 자막과 엔딩은 직접 확인하지 못했으며, 실기 PS2 검증도 하지 않았습니다.** 일부 문서는 글씨를 지운 자리가 조금 흐릿합니다. 오류 제보에는 패치 버전, PCSX2 버전, 화면과 재현 순서를 적어 주세요. 게임 ISO 나 추출 파일은 첨부하지 마세요.

## 저장소 구성 및 권리

- `trans/`: 한국어 번역(문자열 번호 키)
- `tools/`: 제작·검사 도구와 패치 적용(`apply_release.py`)
- `docs/`, `validation/`, `LICENSES/`: 문서, 해시 기록, 글꼴 라이선스

이 프로젝트는 공식 한국어판이 아니며 권리자의 지원·승인을 뜻하지 않습니다. [글꼴 출처](docs/FONT_CREDITS.md)와 [권리 안내](RIGHTS.md)를 참고하세요.
