# 그래픽 작업 안내

`index.html` 한 파일짜리 게임입니다. Three.js r128(전역 `THREE`)을 쓰고, 이미지 파일 없이 코드로 모형을 만듭니다.

## 바꿔도 되는 곳

| 대상 | 위치 |
|---|---|
| 병사 모양 | `soldier()`, `leg()` |
| 아군, 적군 색 | `const blue=Team(...)`, `red=Team(...)` |
| 재질 색 | `M` |
| 도로, 섬, 구름 | `scenery(end)` |
| 숫자 게이트 | `sign(g)`, `gateG`, `postG` |
| 톱날, 회전봉, 가시 | `setup()`의 `i.kind=='saw'`, `'spin'`, `'spike'` |
| 보스 | `makeBoss(z)` |
| 하늘, 안개, 조명 | `start()` 앞부분 |
| 카메라, 동작 | `draw(dt)` |
| 메뉴, 버튼 | `<style>` |

## 지켜야 하는 것

- `makeLevel`, `apply`, `step`, `finish`, 저장 키 `gate-run-1`은 게임 규칙이므로 바꾸지 않습니다.
- 진행 방향은 -z, 도로 폭은 x -5~5, 바닥은 y=0입니다. 병사 키는 약 1입니다.
- 판정 크기는 `step()`에 고정되어 있습니다. 톱날 반폭 1.25, 회전봉 반길이 3.5, 가시 폭 4 x 길이 1.6. 모형도 이 크기에 맞춥니다.
- `makeBoss`는 `{g, body, arms:[왼팔, 오른팔], sh}`를 돌려줘야 합니다.
- `Team`은 `begin()`, `put(x,y,z,ry,s,ph,run)`, `end()`를 유지합니다. 병사가 최대 320명이라 InstancedMesh가 필요합니다.
- 톱날과 회전봉은 움직이는 부분을 `i.w`에 넣어야 합니다.
- HTML 요소의 `id`는 유지합니다.
- claude.ai에 게시하려면 외부 이미지나 모델 주소를 쓰지 말고 같은 폴더의 파일이나 data URI로 넣습니다.
