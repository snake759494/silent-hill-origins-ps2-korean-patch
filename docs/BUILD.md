# 재빌드

준비물: Python 3(numpy, Pillow, opencv-python), ffmpeg, 원본 ISO, 서울한강체·나눔스퀘어네오 글꼴, xdelta3. 저장소 최상위에 원본 ISO `Silent Hill Origins (USA) (En,Fr,De,Es,It).iso`와 글꼴을 둡니다.

```powershell
$env:PYTHONUTF8=1
python tools/movko.py         # 바뀌는 동영상 GOP만 재인코딩해 work/movie/enc 에 저장
python tools/build.py         # 글꼴·문자열·그림·문서·동영상을 넣어 (Korean).iso 생성
xdelta3 -e -0 -S none -f -s 'Silent Hill Origins (USA) (En,Fr,De,Es,It).iso' 'Silent Hill Origins (Korean).iso' Silent_Hill_Origins_KO_v1.1.xdelta
```

- `trans/ko_*.txt`: 문자열 번호<TAB>번역문. 영어 원문은 넣지 않았습니다(`work/eng.txt`는 빌드 때 ISO에서 추출).
- `tools/docspec.py`: 문서 그림마다 지울 영역(회전 사각형)과 한글 문장·글꼴 스타일.
- `tools/notetest.py`, `tools/doctest.py`: 검증용 ISO(시작 아이템을 메모로 바꾸거나 도움말 그림 자리에 문서 그림을 넣음)를 만듭니다. 배포판에는 쓰지 않습니다.
