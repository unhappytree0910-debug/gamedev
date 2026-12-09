# 게임 품질 게이트

## 아트 계약과 변경 에셋

`design/art.contract.json`에 프로젝트의 팔레트, 뷰포트와 픽셀 단위, 알파 및 프레임 기준, 에셋 분류별 생성 경로를 등록한다. `sync_harness.py`는 계약이 없을 때 기본 계약을 복사한다. 이후에는 프로젝트가 계약을 관리한다. 하드 게이트는 계약 파일이 없으면 기본 픽셀 계약을 사용한다. [기본 계약](../core/contracts/default-pixel-2d.contract.json) · [계약 스키마](../core/contracts/art.contract.schema.json)

- 로컬 실행은 기본적으로 `HEAD`와 비교한다. 커밋한 변경은 `--base <이전 커밋>`을 넘긴다. 검사는 Git의 신규·수정 파일과 무시되지 않은 미추적 파일 중 프로젝트의 지원 래스터·오디오 파일에 적용한다. 내용이 동일한 Git 파일 이동은 기존 에셋으로 처리한다. `docs/`, `evidence/`, `tests/`, `.agents/` 및 지정한 실행 결과 폴더는 제외한다.
- 래스터는 `validate_art.py`의 색상·알파·픽셀 검사에 통과해야 한다. 수평 스프라이트 시트의 기준선까지 확인할 때는 `validate_art.py --frames <프레임 수>`를 사용한다.
- `music/` 또는 `bgm/`에 있는 오디오는 BGM으로 검사한다. 다른 경로에는 SFX 기준을 적용한다. `loops/` 또는 확장자 앞에 `.loop`가 있는 파일의 재생 경계도 검사한다. [아트 검사기](../core/validators/validate_art.py) · [오디오 검사기](../core/validators/validate_audio.py)

## 로컬 실행

하네스 루트에서 실행한다. Python 환경에 Pillow, NumPy, SoundFile, pytest, PyYAML을 설치한다. Godot은 `godot`, `xvfb-run`, `xauth`를 사용한다. Phaser는 템플릿의 `npm ci`와 `npx playwright install chromium`을 먼저 실행한다.

```sh
python3 -m pip install Pillow numpy soundfile pytest PyYAML
python3 -m pytest -q
godot_out=$(mktemp -d)
phaser_out=$(mktemp -d)

bash templates/godot4-2d/scripts/run_sensory_playtest.sh \
  templates/godot4-2d/tests/scenarios/smoke_sensory.json "$godot_out" \
  res://tests/scenarios/sensory_smoke.tscn
python3 core/validators/hard_gate.py --project templates/godot4-2d --output-dir "$godot_out"

(cd templates/phaser4-2d && npm run test:sensory -- tests/scenarios/smoke_sensory.json "$phaser_out")
python3 core/validators/hard_gate.py --project templates/phaser4-2d --output-dir "$phaser_out"
```

두 브리지는 `telemetry.json`, `frames_meta.json`, 캡처 PNG를 기록한다. 공유 스티처는 3×3 그리드에 프레임, 라벨, 활성 입력을 찍는다. 기본 시나리오의 시트는 1920×1080이다. 지원하는 사용자 시나리오와 뷰포트는 각 엔진 스킬에 설명되어 있다. [Godot](../core/skills/godot4/godot-headless-playtest/SKILL.md) · [Phaser](../core/skills/phaser4/phaser4-guardrails/SKILL.md)

하드 게이트는 오류 0건, 고아 노드 0개, 모든 단언 통과, 정상 PNG 해상도와 단색 여부, 변경 에셋을 검사한다. 검사별 결과는 `hard_gate_report.json`에 담기며 하나라도 실패하면 종료 코드 1을 반환한다. 작업 완료 전에 같은 실행의 결과로 통과시킨다. `--assets-only`는 감각 실행 없이 에셋을 검사한다.

## CI와 리뷰

- `tier1-fast-gate`는 하네스 락, 정적·빌드 검사, 아트·오디오 및 시드 기반 밸런스 테스트를 실행한다.
- `tier2-sensory-gate`는 첫 단계 통과 뒤 Godot은 Xvfb, Phaser는 Chromium의 SwiftShader WebGL2로 실행한다. 하드 게이트를 평가하고 시트, 텔레메트리, 리포트와 계약을 GitHub Actions 아티팩트로 저장한다.
- 시각·게임필 작업은 네 입력을 읽기 전용 [gamedev-critic](../core/skills/pipeline/gamedev-critic/SKILL.md) 세션에 전달한다. 재검토는 최대 두 번이다.
