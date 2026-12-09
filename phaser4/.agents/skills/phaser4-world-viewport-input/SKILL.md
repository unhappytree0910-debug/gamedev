---
name: phaser4-world-viewport-input
description: Use for Phaser ScaleManager, tilemaps, cameras, pixel seams, input dispatch, focus, or multi-touch. Apply the shared viewport skill for general policy.
---

# Phaser 월드·뷰포트·입력

- 공통 배율·안전 영역·액션 규칙은 `gamedev-pixel-and-viewport`를 따른다. `mode: Phaser.Scale.FIT`와 `autoCenter: Phaser.Scale.CENTER_BOTH`를 쓸 때 parent에 명시적 크기를 준다. padding은 외부 wrapper에 두고 canvas CSS 크기를 별도로 강제하지 않는다. `Scale.NONE`에서 버퍼 크기를 바꿀 때 `resize()`, FIT 등 논리 크기 변경에는 `setGameSize()`를 사용한다. RESIZE와 DPR에 따른 fill-rate를 확인한다.
- 픽셀아트는 `render.pixelArt`와 `roundPixels`를 검토한다. v4 roundPixels와 카메라의 비정수 zoom을 타일 심의 보장으로 보지 않는다. 텍스처의 nearest, 정수 zoom·카메라 표시 격자, atlas 여백/edge extrusion을 대상 렌더러에서 검증한다. 화면 심을 가리려고 타일의 물리 위치·범위를 변경하지 않는다.
- 카메라 `setViewport/setPosition`은 표시 사각형, `scrollX/Y`는 월드 위치다. HUD 카메라·월드 카메라의 `ignore`와 `scrollFactor`를 구분한다. `ignore()`는 카메라 비트마스크 한계가 있다. follow 시작의 점프, pan 중 follow 중지, viewport와 회전/합성의 경계를 확인한다.
- Tiled tileset/layer 이름과 텍스처 키를 구분한다. 한 레이어를 두 번 생성하지 않는다. 빈 타일의 null/−1과 월드 변환을 확인한다. `TilemapGPULayer`는 orthographic·단일 tileset 제약이 있고 편집 후 `generateLayerDataTexture()`가 필요하다. 타일 충돌 마킹과 콜백 조건은 [물리](../phaser4-physics/SKILL.md)를 따른다.
- 오브젝트 이벤트에는 `setInteractive()`와 적절한 hit area가 필요하다. 자체 크기 없는 Container는 크기 또는 명시적 영역을 지정한다. 객체→씬 이벤트의 전파·`topOnly`를 확인한다. 이벤트 밖 월드 좌표는 대상 카메라로 `pointer.updateWorldPoint(camera)`를 호출하고, 다중 카메라에서는 `pointer.camera`를 확인한다.
- 키 캡처는 Game 전체에 영향을 준다. DOM HUD의 편집·모달·포커스가 같은 게임 입력을 중복 소비하지 않게 한다. 추가 터치 포인터를 설정하고 ID별 해제·취소·창 이탈과 패드 분리를 검증한다. 터치 fullscreen은 허용되는 `pointerup`과 iframe 권한을 확인한다.
- 화면 회전, 작은 parent와 레터박스, 카메라 이동 중 타일 가장자리, 키보드 포커스 복귀, 두 터치와 배포 하위 경로에서 동일한 타깃을 검증한다.

## 직접 확인할 참고 자료

[스케일](references/scale-and-responsive.md) · [카메라](references/cameras.md) · [타일맵](references/tilemaps.md) · [입력](references/input-keyboard-mouse-touch.md) · [경로·수학 API](../../../docs/api-ref/INDEX.md)
