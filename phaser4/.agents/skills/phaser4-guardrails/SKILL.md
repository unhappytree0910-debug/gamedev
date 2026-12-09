---
name: phaser4-guardrails
description: Use before adopting Phaser APIs or porting Phaser 3 code. Check the locked version, removed APIs, renderer compatibility, and v4 audio and data traps.
---

# Phaser 4 호환성 가드레일

- `package.json`과 잠금 파일의 Phaser 버전을 확인한다. 하네스 기준은 4.2.1이다. 예제와 LLM 답변의 API를 설치된 타입·소스와 대조한다. 기존 `src/main.ts` 부팅·렌더러·DOM 상태 연결을 우선 재사용하고 새 플러그인은 대상 렌더러와 번들 비용을 검증한다.
- v3 `WebGLPipeline`·`pipelines`·PreFX/PostFX·WebGL `setMask()` 코드를 가져오지 않는다. v4 RenderNodes·RenderSteps 및 Filters를 사용한다. `setTintFill()`은 `setTint(color).setTintMode(Phaser.TintModes.FILL)`로 옮긴다. Canvas Mask와 WebGL filter mask의 경계를 확인한다.
- `Phaser.Geom.Point` 대신 `Phaser.Math.Vector2` 또는 좌표 객체를 사용한다. `this.add.particles()`는 emitter를 반환한다. 구형 ParticleEmitterManager, GeometryMask의 WebGL 경로, v3 전용 플러그인·진입점·제거 객체를 가정하지 않는다. 커스텀 셰이더는 GL UV 방향과 v4 렌더 노드를 재검증한다.
- DynamicTexture·RenderTexture의 그리기는 지연된다. 수동 모드에서는 `render()`를 호출한다. `CaptureFrame`은 카메라 framebuffer 합성이 필요하다. GPU 레이어, Lighting·RenderSteps·tint는 선택한 렌더러와 설치 버전에서 지원되는 경로를 확인한다. Canvas를 계속 지원하는 프로젝트에서는 WebGL 전용 연출의 대체 표시를 검사한다.
- `AUTO`와 명시적 `WEBGL`의 fallback은 다르다. Canvas는 v4에서 deprecated 상태지만 하네스의 기존 Canvas 스모크를 유지한다. 부팅·종료, 모바일 포커스와 실제 렌더러 확인은 [씬 수명](../phaser4-lifecycle-scenes/SKILL.md)을 따른다.
- `this.sound`는 Game 전역이다. 언락과 씬 종료 후 루프의 정리를 확인한다. `registry` 및 Scene DataManager는 저장소가 아니며 restart 시 초기화나 구독 제거를 가정하지 않는다. 값 내부를 직접 변경하면 변경 이벤트가 누락될 수 있다. 실제 API와 복구 절차는 [오디오](../phaser4-lifecycle-scenes/references/audio-and-sound.md)와 [데이터](../phaser4-lifecycle-scenes/references/data-manager.md)를 따른다.
- Actions에 Group 대신 `getChildren()` 배열을 넘긴다. 배치 함수의 Geom 인자에는 Game Object의 표시 래퍼를 넘기지 않는다. `Shuffle()`과 `Vector2` 연산은 원본을 바꿀 수 있고, v4 효과 Actions는 생성한 효과를 반환한다. PathFollower의 지속 Tween과 제어점 수정 후 캐시를 확인한다. 이동 간격은 곡선 파라미터와 호 길이를 구분한다.

## 직접 확인할 참고 자료

- [v3 → v4 교체표와 마이그레이션 검사](references/v3-to-v4-migration.md)
- [v4 신기능과 렌더 노드](../phaser4-rendering-vfx/references/v4-new-features.md)
- [API 목차](../../../docs/api-ref/INDEX.md)
