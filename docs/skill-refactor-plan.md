# 스킬 구조 개편 기록

이 문서는 개편 범위와 결과를 기록한다. 현재 사용법은 [스킬 라우팅](workflow-skills.md), [작업공간](workspace.md), [품질 검증](quality-gates.md)에 있다.

| 변경 영역 | 적용 결과 |
| --- | --- |
| 공통 원칙 | 루트 `.agents/skills/`에 `gamedev-pixel-and-viewport`, `gamedev-audio`, `gamedev-juice-and-vfx`, `gamedev-data-and-save`를 추가했다. |
| Godot 구현 | 픽셀 하네스, 입력·뷰포트, 오디오, VFX, 데이터·저장 스킬에는 Godot용 구현과 검증을 남겼다. 상세 예제는 해당 스킬의 `references/`에 있다. |
| Phaser 구현 | 기존 활성 스킬 28개를 `phaser4-*` 가드레일 5개로 통합했다. 상세 구현 자료는 가드레일의 `references/`로, 일반 API 문서 12개는 [API 목차](../phaser4/docs/api-ref/INDEX.md) 아래로 옮겼다. |
| 검색 | 루트 `.rgignore`의 제외 규칙을 적용했다. 엔진 소스는 기본 검색에 포함된다. [검색 범위](workspace.md#검색-범위) |
| 스타터 | 공통 스킬과 선택한 엔진의 스킬을 복사하고 `.agents/skills-lock.json`에 원본 커밋과 버전을 기록한다. Phaser 스타터에는 API 문서와 라이선스도 복사한다. |
| 품질 게이트 | 루트 Godot·Phaser CI 및 Phaser 독립 CI에서 스킬 메타데이터, 본문 용량, 로컬 참조를 검사한다. [스킬 헬스체크](quality-gates.md#스킬-헬스체크) |

감사와 이관의 기준은 `codex/game-development-harness`의 `6ab121c0f8ffcd6b872bbed175b74aa196db22de`다. Phaser 참고 자료에는 Phaser 4.2.1 업스트림 커밋과 라이선스를 기록했다. Foundry 및 Pixelbolt의 스크립트·스키마와 Godot 안전·헤드리스 가드레일은 원형을 유지했다. 기존 생성 프로젝트의 스킬을 갱신할 때는 잠금 파일의 원본 버전을 확인한다.
