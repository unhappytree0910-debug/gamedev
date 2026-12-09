---
name: phaser4-lifecycle-scenes
description: Use for Phaser game boot and disposal, preload and cache ownership, scene transitions, event or timer cleanup, and audio or data lifetime.
---

# Phaser 부팅과 씬 수명

- `src/main.ts` 진입점과 Game 생성 소유자를 유지한다. 중복 mount가 기존 Game과 브라우저 리스너를 남기지 않게 한다. `scale`의 설정이 같은 최상위 값보다 우선하며, `parent: null`이면 canvas를 직접 부착한다. DOM 컨테이너에는 parent가 필요하다. `fps.target`은 제한이 아니다. `Game.destroy()`는 다음 프레임까지 비동기이고, `noReturn`은 재생성하지 않을 때만 쓴다.
- `init → preload → create` 순서를 지킨다. 씬 전환은 큐를 통하므로 다음 씬이 즉시 준비됐다고 가정하지 않는다. pause/resume, sleep/wake, stop/restart를 구별한다. paused 대상의 `switch()`를 resume 용도로 쓰지 않는다. `SHUTDOWN`은 재시작에도 발생하고 `DESTROY`는 영구 제거에서 발생한다.
- `create`에서 추가하는 Game/Registry/외부 씬/DOM 구독은 `SHUTDOWN`에 `once`로 짝지어 같은 handler/context만 제거한다. 공유 emitter에 `removeAllListeners()`를 걸지 않는다. 씬 소유 Clock·TweenManager가 정리하는 항목과 외부 시계·브라우저 타이머·persist tween을 구분해 취소한다. `TimerEvent.reset()`만으로 Clock에 다시 등록되지 않으며 지속 Tween은 소유자가 파기한다. 유한 루프가 아닌 경우 완료 콜백에 정리를 맡기지 않는다.
- Loader queue와 Game 전역 cache·TextureManager의 수명은 다르다. 씬 이름과 종류를 반영한 키로 충돌을 막고, 다른 씬이 사용 중인 에셋을 제거하지 않는다. `preload` 밖의 큐는 완료·오류 구독을 먼저 연결하고 시작한다. `baseURL/path/prefix`를 혼동하지 말고 Vite `BASE_URL`과 배포 하위 경로에서 폰트·텍스처·오디오를 검증한다.
- Registry·Scene data의 emitter가 다르다. restart 후 초기화가 필요하면 명시하고, `reset()`은 개별 제거 이벤트를 내보내지 않는다. freeze 이후 쓰기는 무시된다. 설정은 프로젝트 저장 경로에서 스키마 검증 후 적용한다. SoundManager는 씬에 귀속되지 않는다. Web 언락 결과, `play()`의 일회성 사운드와 `add()`로 소유한 핸들, HTML5 fallback 공간 음향 차이를 점검한다.
- 씬을 여러 번 재시작하고 입력 한 번당 동작 한 번, 중복 BGM·타이머·전환 없음, 전역 에셋 재사용과 clean destroy를 검증한다.

## 직접 확인할 참고 자료

[부팅](references/game-setup-and-config.md) · [씬](references/scenes.md) · [로더](references/loading-assets.md) · [오디오](references/audio-and-sound.md) · [데이터](references/data-manager.md) · [이벤트](../../../docs/api-ref/events-system.md) · [타이머](../../../docs/api-ref/time-and-timers.md) · [트윈](../../../docs/api-ref/tweens.md)
