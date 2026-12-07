---
name: godot-headless-playtest
description: Use to run Godot 4 headless parser checks, scene boot tests, deterministic gameplay simulations or CI log and artifact diagnosis. Skip for authoring GDScript, visual framebuffer review and physical controller testing.
---

# Godot 헤드리스 플레이테스트

루트 Godot CI는 `bash tools/verify-workspace.sh godot`, `bash tools/verify-web-quality.sh godot`, `bash tools/verify-starters.sh godot`를 실행한다. 픽셀 스타터 작업은 `bash tools/verify-starters.sh godot-pixel`로 새 프로젝트의 `make verify`를 실행한다. 생성된 프로젝트에서는 해당 프로젝트의 README 명령을 사용한다.

루트의 빠른 진단 예시다. 명령은 Bash에서 실행한다. `build/`는 에디터 임포트에서 제외한다.

```bash
set -euo pipefail
engine=$(python3 tools/install-godot.py --target editor)
mkdir -p build
touch build/.gdignore
"$engine" --version
timeout 60 "$engine" --headless --editor --import --path . 2>&1 | tee build/import.log
timeout 20 "$engine" --headless --path . --check-only --script res://src/smoke.gd \
  2>&1 | tee build/check.log
timeout 20 "$engine" --headless --path . -- --smoke 2>&1 | tee build/smoke.log
if rg -n 'SCRIPT ERROR|Parse Error|^ERROR:' build/{import,check,smoke}.log; then
  exit 1
fi
rg -F 'Godot native smoke: PASS' build/smoke.log
```

- `--check-only`는 지정한 스크립트의 파싱을 확인한다. 씬 경로가 바뀌면 실제 진입 씬도 실행한다. 기존 게임에 자체 스모크 플래그가 없다면 `--quit-after 2`로 구동만 확인하고 기대 상태를 검사하는 별도 테스트를 둔다.
- 시뮬레이션의 시드, 시작 데이터와 입력 틱을 고정한다. 입력에서 적중·실패·재시작까지 실행하고, 기대 상태를 확인한 뒤 `quit(0)` 또는 실패 시 `quit(1)`을 반환한다. 로그, 시드, 판정과 실패 틱을 남긴다.
- 루트 Web과 픽셀 상태 캡처의 GitHub Actions 산출물 경로는 [품질 검증](https://github.com/unhappytree0910-debug/gamedev/blob/codex/game-development-harness/docs/quality-gates.md)에 있다. 픽셀 스타터 자체 산출물은 `build/evidence/`에 있다.

## Fail / Reject Conditions

- 종료 코드 오류·타임아웃·PASS 표식 누락, 파서나 런타임 엔진 오류, 고정 입력의 기대 상태 불일치 중 하나라도 발생한다.
- 헤드리스 실행 결과에 브라우저, 실제 장치나 화면 캡처 검증을 포함한 것으로 기록한다.
