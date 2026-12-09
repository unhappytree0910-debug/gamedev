# 게임 개발 스킬 적용 순서

공통 스킬과 파이프라인 스킬은 두 엔진에 함께 배포한다. 엔진별 감각 플레이테스트 스킬은 해당 템플릿에만 배포한다. 스킬이나 공통 지시를 수정한 뒤 두 템플릿을 동기화하고 `--check`로 잠금 상태를 확인한다. [동기화 명령](workspace.md#하네스-동기화)

| 작업 | 스킬과 검증 |
| --- | --- |
| 에셋 제작과 교체 | `design/art.contract.json`에서 팔레트, 알파, 제작 경로를 결정한다. [gamedev-assets](../core/skills/common/gamedev-assets/SKILL.md) |
| 효과음·배경음 변경 | 공격 지연, 클리핑, RMS와 반복 경계를 검사한다. [gamedev-audio](../core/skills/common/gamedev-audio/SKILL.md) |
| 전투·웨이브·경제 변경 | 순수 상태 전이로 분리해 두 봇을 각각 1,000회 실행한다. [gamedev-balance-sim](../core/skills/common/gamedev-balance-sim/SKILL.md) |
| 작업 완료 | 감각 플레이테스트 결과로 `hard_gate.py`를 실행해 통과시킨다. [품질 게이트](quality-gates.md) |
| 시각·게임필 리뷰 | 별도 읽기 전용 세션에서 정해진 네 파일로 채점한다. [gamedev-critic](../core/skills/pipeline/gamedev-critic/SKILL.md) |
