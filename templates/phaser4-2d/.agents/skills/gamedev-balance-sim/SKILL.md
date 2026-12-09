---
name: gamedev-balance-sim
description: Validate combat, wave and economy tuning with seeded headless simulations of pure game rules.
---

# 밸런스 시뮬레이션

- 전투 데미지, 웨이브 스폰, 경제 계산을 `step(state, action, rng) -> next_state`로 분리한다. 현재 상태와 RNG 입력이 같으면 결과도 같아야 한다. 상태나 RNG를 케이스 간에 공유하지 않는다.
- Godot의 `Node2D`와 `Phaser.Scene`은 입력을 액션으로 변환하고 결과를 그린다. 실제 게임과 테스트는 같은 전이 규칙을 호출한다.
- 봇별 고정 시드 1,000개를 사용한다. Random Bot은 가능한 액션을 균등 선택한다. Greedy Bot은 현재 상태에 보이는 규칙으로 즉시 기대 이득이 가장 큰 액션을 선택한다.
- Random 클리어율 ≤10%, Greedy 클리어율 55~75%, 두 봇 모두 소프트락 0%를 검증한다. 두 배치를 합쳐 2초 안에 실행한다. 실패를 재현할 수 있게 봇, 시드, 종료 상태를 기록한다.
- 순수 로직 테스트를 CI의 첫 단계에서 실행한다. 실행 가능한 예제와 이식 규칙은 [몬테카를로 패턴](references/monte-carlo-pattern.md)을 따른다.
