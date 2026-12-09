# 품질 검증

공통 하네스에서 동일한 입력과 승인된 기준을 사용해 회귀를 찾는다. 고정 장면, 실행 로그와 화면은 `evidence/generated/` 및 GitHub Actions 산출물에 남긴다.

| 검증 | 실패 조건 | 확인할 자료 |
| --- | --- | --- |
| 스킬 헬스체크 | YAML의 이름·설명이 유효하지 않음, 가드레일 본문이 4,500바이트를 초과함, 로컬 참조가 끊김 | 스크립트가 출력하는 파일별 오류와 검사 수 |
| Godot 픽셀 화면 | 960×540 또는 1280×800에서 대기·준비·적중·회수의 픽셀이나 고정 틱 상태가 달라짐 | `pixel-starter/visual-quality.json`의 변경 픽셀 수·범위, `*-diff.png`, `frames.json` |
| Godot 입력과 저장 | 크기에 따른 입력, 패드 적중·빗나감·회수 후 재공격, 재시작, 저장 복구 중 실패 | Godot Web의 `layout.json`과 활성 상태 캡처, 픽셀 스타터의 네이티브 검사 로그 |
| Phaser 실행 | 개발·배포 하위 경로, Chromium·Firefox·WebKit과 모바일 프로필에서 화면 부팅·입력 반응·가시 영역 중 실패 | Playwright 결과와 실패 시 스크린샷·트레이스 |
| Foundry 에셋 | Track A/B 패키징·팔레트·알파·접지·반전·재생성 결과가 달라지거나 불량 입력이 승인됨 | `quality/foundry/quality.json`, 생성 아틀라스와 실패 QA 보고서 |
| Web 성능 | 첫 입력 반응, 브라우저 프레임 간격 p95, 전송량 중 3회 중앙값이 엔진별 상한 초과 | `quality/<engine>/browser.json`의 측정값·상한, 모바일 활성 화면 |

## 스킬 헬스체크

PyYAML 6.0.3이 설치된 Python으로 저장소 루트에서 실행한다.

```sh
python3 phaser4/scripts/verify-skills.py .agents/skills phaser4/.agents/skills
```

루트 공통·Godot 전용 스킬과 Phaser 하위 가드레일의 `SKILL.md`를 검사한다. YAML `name`은 폴더 이름과 일치하고 `description`은 비어 있지 않아야 한다. UTF-8 기준 4,500바이트 상한은 frontmatter를 제외한 본문에 적용하며, 외부 툴킷 `pixelbolt-pixel-art`와 `pixel-asset-foundry`는 용량만 예외다. 로컬 Markdown 링크와 인라인 코드의 `references/`·`scripts/` 파일을 확인하며 오류가 있으면 0이 아닌 코드로 종료한다. `.rgignore`와 관계없이 명시된 파일을 읽는다.

Godot·Phaser 루트 CI는 두 스킬 폴더를 검사한다. Phaser 독립 체크아웃의 CI는 `python scripts/verify-skills.py .agents/skills`로 자체 스킬을 검사한다. [라우팅](workflow-skills.md#프로젝트-스킬-라우팅) · [검색 범위](workspace.md#검색-범위)

## 게임 검증을 로컬에서 실행

게임 빌드와 기존 테스트에는 워크스페이스 검증 명령을 사용한다. 아래는 검증을 분리해서 실행하는 명령이다.

```sh
bash tools/verify-starters.sh godot-pixel
uv run --no-project --python 3.12.14 --with pillow==13.0.0 --with numpy==2.3.5 tools/verify-foundry.py
bash tools/verify-web-quality.sh godot
bash tools/verify-web-quality.sh phaser4
```

Web 품질 명령은 해당 엔진의 빌드가 준비된 상태에서 실행한다. Godot은 `bash tools/build-web.sh`로 `build/web/`을 만들고 Phaser는 `phaser4/`에서 `npm run build`로 `dist/`를 만든다. [설치와 기존 테스트](workspace.md)

Web 상한은 현재 두 스모크 빌드를 대상으로 정했다. 390×844 터치 프로필의 헤드리스 Chromium과 비압축 루프백 HTTP를 사용한다. 최초 조작 시간에는 자동화가 입력 결과를 관측하는 시간이 포함된다. 프레임 간격은 브라우저의 `requestAnimationFrame`에서 수집한다. 출시 기준은 실제 게임과 대상 기기로 측정한다. [Web 상한](../tools/web-quality-budgets.json) · [모바일 출시 검증](mobile-release.md)

## 새 게임에 적용

생성된 프로젝트의 `design/quality-review.md`에 대표 플레이, 대상 해상도·입력·기기, 의도한 화면과 테스트 명령을 기록한다. 장면과 입력을 고정한 뒤 변경 전후를 비교한다. 디자인 변경을 승인한 경우 렌더 차이를 검토하고 기준 이미지를 갱신한다. Godot 픽셀 스타터에서는 `make visual-update`로 갱신한다. [대표 플레이 품질 검토 양식](../templates/design/design/quality-review.md)
