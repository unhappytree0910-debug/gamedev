# Gamedev

Godot 4와 Phaser 4 프로젝트를 위한 재사용 하네스다. Codex Cloud 작업은 `/workspace/gamedev`에서 시작한다.

| 위치 | 내용 |
| --- | --- |
| `core/skills/` | 공통, Godot 4, Phaser 4, 에셋 파이프라인 스킬 원본 |
| `core/AGENTS.template.md` | 공통 규칙과 엔진별 프로젝트 지침 |
| `templates/godot4-2d/` | [Afterlight Godot 프로젝트](templates/godot4-2d/README.md) |
| `templates/phaser4-2d/` | [Phaser 4 유물 수집 프로젝트](templates/phaser4-2d/README.md) |
| `scripts/`, `tests/` | 동기화, 프로젝트 생성, 검증 |
| `vendor/` | [로컬 에셋 도구](vendor/README.md) |

## 하네스 동기화

저장소 루트에서 프로젝트 엔진을 지정한다. 템플릿에 이미 배포된 파일을 검증하려면 `--check`를 붙인다.

```sh
python3 scripts/sync_harness.py --engine godot4 --target templates/godot4-2d
python3 scripts/sync_harness.py --engine phaser4 --target templates/phaser4-2d
python3 scripts/sync_harness.py --engine godot4 --target templates/godot4-2d --check
python3 scripts/sync_harness.py --engine phaser4 --target templates/phaser4-2d --check
```

`--target`에는 기존 게임 폴더도 지정할 수 있다. 동기화는 `.agents/skills/`를 공통·선택 엔진·파이프라인 스킬로 맞추고 프로젝트의 `AGENTS.md`를 생성한다. `.harness-lock.json`에 배포 파일의 상대 경로와 SHA-256을 기록한다.

[설치·검증·새 게임 생성](docs/workspace.md) · [모바일 출시 검증](docs/mobile-release.md)
