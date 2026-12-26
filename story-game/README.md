# 물결섬
스포일러 주의: `sealed/`의 파일은 대본과 설계안입니다. 풀지 마세요.

- `game/`: 게임 본체 (`index.html`, `engine.js`, `assets/`)
- `tools/build_art.py`: 원본 그림을 게임 규격으로 변환
- `tools/build_places.py`: 임시 배경과 주민 생성
- `tools/build_story.py SCRIPT WORLD.json`: 대본 검사, 400회 모의 플레이, `story.js` 생성
  (`tools/seal.py open`으로 `script-ch1.txt`와 `world.txt`를 푼 뒤, `python3 world.py world.json` 실행)
