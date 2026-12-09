---
name: phaser4-rendering-vfx
description: Use for Phaser 4 filters, RenderNodes, particles, render textures, animation and tween rendering traps. Check backend, bounds and resource ownership.
---

# Phaser 렌더링과 VFX

- v4는 v3 Pipeline·PostFX 대신 RenderNodes·RenderSteps와 Filters를 사용한다. Filters는 WebGL 경로다. 카메라에는 기본 지원이 있고 Game Object는 지원 컴포넌트와 `enableFilters()`를 확인한다. 내부·외부 필터는 영역과 좌표계가 다르다. 순서·padding·전체 화면 합성 비용을 검증하고 `CaptureFrame`에 필요한 카메라 합성을 활성화한다.
- WebGL 마스크는 Filters를 사용한다. controller 공유 시 소유자가 하나여야 한다. 목록 파기와 `ignoreDestroy`를 확인한다. 동적 마스크의 매 프레임 리렌더는 필요한 경우만 켠다. Glow 생성 전 품질·거리 옵션을 결정한다. Bloom 예제는 v4 조합 또는 Actions 흐름을 확인한다.
- `add.particles()`의 emitter를 소유한다. `frequency: 0`은 매 프레임, `-1`은 수동 폭발이다. `emitting`과 `active`, `stop`과 마지막 입자의 `complete`를 혼동하지 않는다. `reserve`와 `maxParticles/maxAliveParticles`를 구분한다. 취소 시 남은 입자와 follow 참조를 정리한다. `color`와 tint, 방사 속도와 축별 속도, 축별 스케일의 우선순위를 확인한다.
- RenderTexture/DynamicTexture는 기본적으로 명령 버퍼를 `render()`에 실행하고 지운다. `preserve`는 필요한 경우만 쓴다. stamp는 내부 카메라를 따르지 않는다. 자기 자신을 그리거나 resize 후 픽셀이 남는다고 가정하지 않는다. `saveTexture()`는 복사 대신 키/소유권 전환이다. 매 프레임 GPU readback을 피하고 동적 텍스처를 소비하는 객체와 캐시 키를 함께 정리한다.
- `displayWidth/Height`는 스케일이고 `setSize()`와 다르다. depth sort와 수동 순서를 섞지 않는다. Group은 표시 트랜스폼을 갖지 않고 Container 자식의 depth는 내부 순서다. Graphics/Shape의 arc 단위가 다르며 Canvas 기반 `generateTexture()`는 WebGL gradient를 보존하지 않는다. 폰트 준비 전에 Text 치수를 확정하지 않는다. BitmapText 글리프·줄바꿈과 텍스트 재생성 비용을 검사한다.
- 전역 애니메이션 중복 등록과 무한 반복의 완료 대기를 피한다. local key 우선, frameRate·frame duration, stop 후 chain을 확인한다. 일회성 Tween은 자동 파기를 고려하고 persist·재타격·씬 전환에서는 명시적으로 제거한다.
- Canvas와 WebGL에서 위험 신호가 보이는지, 효과 취소 후 알파·필터·텍스처가 복구되는지, 최대 입자·필터·텍스처의 프레임 비용을 확인한다.

## 직접 확인할 참고 자료

[필터와 파라미터](references/filters-and-postfx.md) · [파티클](references/particles.md) · [RenderTexture](references/render-textures.md) · [v4 렌더 구조](references/v4-new-features.md) · [컴포넌트](../../../docs/api-ref/game-object-components.md) · [시각 API 목차](../../../docs/api-ref/INDEX.md)
