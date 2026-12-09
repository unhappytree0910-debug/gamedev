---
name: phaser4-physics
description: Use to choose Phaser Arcade or Matter and debug timestep, tunneling, body synchronization, collision filtering, callbacks, or cleanup.
---

# Phaser 물리 가드레일

- 단순한 AABB·원형 충돌과 가벼운 이동은 Arcade를 우선 검토한다. 회전하는 강체, 복합 형태, 센서와 제약은 Matter를 검토한다. 같은 오브젝트에 두 엔진의 Body·충돌 마스크·이벤트를 섞지 않는다.
- Arcade는 `fixedStep` 기본을 전제로 렌더 FPS와 분리한다. Matter에서 수동 고정 스텝을 쓸 때는 자동 업데이트를 꺼서 이중 스텝을 방지한다. 빠른 물체는 낮은 FPS·얇은 장애물에서 재현한다. 속도와 스텝을 조정하거나 이전→현재 구간을 별도 검사한다. 스텝을 고정하는 것만으로 연속 충돌이 보장되지는 않는다.
- Arcade 정적 바디는 오브젝트 위치·스케일·원점 변경 뒤 `refreshBody()` 또는 바디 갱신이 필요하다. `flip`·`scrollFactor`는 물리 위치를 바꾸지 않는다. 변환된 Container 자식에 물리 바디를 붙이지 않는다. 풀 재사용 때 활성·위치·속도·마스크를 초기화한다. `killAndHide()`만으로 바디가 중지된다고 가정하지 않는다.
- Arcade `collide`는 분리하고 `overlap`은 감지한다. `add.collider/overlap`은 계속 검사하고 단발 함수는 한 번 검사한다. World 이벤트는 바디의 `onCollide/onOverlap/onWorldBounds` opt-in이 필요하다. `immovable`과 `pushable`은 동의어가 아니다. `nextCategory()`의 비트 한계를 고려하고 `processCallback`과 결과 콜백을 구분한다.
- Matter 센서는 충돌 이벤트를 유지하면서 물리 응답을 생략한다. 동일한 비영 group은 category/mask보다 우선한다. 회전·각도·속도·힘의 단위와 setter를 설치 타입에서 확인한다. composite/constraint 제거와 월드 리스너 해제를 같은 소유자가 맡는다. compound 충돌 처리에서는 child part와 소유 body를 구분한다.
- 타일 충돌은 layer에 collision을 지정한 뒤 collider를 연결한다. 반복 접촉으로 피해가 두 번 적용되지 않는지, 정적 바디 이동 후 경계가 일치하는지, 빠른 투사체와 센서, 씬 재시작 후 콜백을 확인한다. release에서 물리 debug draw를 끈다.

## 직접 확인할 참고 자료

- [Arcade 상세](references/arcade.md)
- [Matter 상세](references/matter.md)
- [Group과 Container](../../../docs/api-ref/groups-and-containers.md)
