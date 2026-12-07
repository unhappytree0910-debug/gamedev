# Godot 2D 픽셀아트 개발 하네스

Steam을 목표로 하는 새 게임의 개발용 스타터입니다. 검증용 캐릭터로 입력, 편집 가능한 스프라이트, 저장, 카메라가 움직이는 장면, 실행 파일 빌드를 시험합니다. 공통 저장소의 `new-game.sh`에서 생성하면 이 폴더만으로 개발을 시작할 수 있습니다.

## 시작

Linux x86-64에서 `make`, `curl`, uv 0.13.9와 Xvfb·xauth·ImageMagick·Mesa OpenGL을 사용합니다. Godot 4.7.2, Python 3.12.14, Pillow 13.0.0, LibreSprite 1.3이 고정되어 있습니다. Windows·Linux x86-64 내보내기 템플릿과 LibreSprite는 사용자 캐시에 설치합니다. 기존 LibreSprite 1.3을 사용할 경우 `LIBRESPRITE`에 실행 파일 경로를 지정할 수 있습니다.

```sh
make setup
make verify
godot --editor --path .
```

F5로 장면을 실행합니다. 키보드는 A·D 이동, Space 공격, R 재시작, M 모션 감소 전환입니다. 패드는 방향키나 왼쪽 스틱으로 이동하고, Xbox 배열 기준 A로 공격, Y로 재시작, X로 모션 감소 모드를 전환합니다. 오른쪽 표적 앞에서 바닥 표시가 밝아지면 공격 범위에 들어온 상태입니다.

| 작업 | 명령 및 결과 |
| --- | --- |
| 아트 재생성 | `make art`로 편집 원본에서 시트와 JSON 생성 |
| 애셋 검증 | `make art-check`로 태그, 캔버스, 알파, 피벗, 소켓, 고정 발과 생성물 비교 |
| 플레이 흐름 검사 | `make test`로 이동, 적중과 빗나감, 히트스톱, 모션 감소, 패드 재시작, 저장 교체 및 손상 복구 확인 |
| 화면 비교 | `make visual`로 대기·준비·적중·회수 장면을 960×540·1280×800 실제 프레임버퍼에서 비교. 캡처·시드·틱·차이는 `build/evidence/` |
| 모션과 오디오 검토 | FFmpeg를 설치한 뒤 `make preview-motion`으로 두 모션 설정을 담은 영상 `build/evidence/strike-review.mp4` 생성 |
| Windows·Linux 내보내기 | `make build`로 `build/windows/game.exe`와 `build/linux/game.x86_64` 생성 |
| 배포 파일 검사 | `make smoke`로 내보낸 Linux 실행 파일 사용. GitHub Actions는 Windows 파일도 Windows 러너에서 실행 |
| 웹 프리뷰 빌드 | `make web`로 `build/web/` 생성 |

## 대표 장면의 모션과 효과

공격 연습 장면은 스프라이트, HUD, 카메라, VFX와 소리를 하나의 입력으로 검토하는 예제입니다. 공격을 누른 시점을 0틱으로 잡고 초당 60틱으로 진행합니다. [2D 공격 연출 예제](design/strike-motion.md)

## 새 게임의 그림과 규칙 넣기

- `art/probe.aseprite`를 LibreSprite에서 열어 예제의 16×16 셀과 `idle`, `strike` 태그를 확인합니다. 새 스프라이트를 `art/sprites.json`에 등록하고 캔버스·피벗·소켓을 맞춘 뒤 `make art`를 실행합니다. 에디터의 시간은 JSON에도 기록됩니다. 검증 씬의 공격 판정 타이밍은 `src/probe.gd`의 고정 틱으로 정의합니다.
- `main.tscn`을 실제 게임 진입 씬으로 바꿀 때, 패드·재시작·저장 테스트도 실제 게임 흐름과 함께 갱신합니다. `tests/capture.gd`에는 실제 화면에서 가장 중요한 상태를 넣습니다. 예제는 320×180의 논리 해상도와 화면에서 3배·4배 정수 확대를 사용합니다.
- 화면 변경은 캡처와 차이 이미지를 보고 `make visual-update`로 승인합니다. `tests/visual/`의 기준과 게임 자산을 함께 버전 관리합니다. 새 Git 저장소의 첫 커밋에 `AGENTS.md`, 스킬과 잠금 파일, 편집 원본과 생성 결과를 담습니다.
- Steam 배포를 준비하면 Windows·Steam Deck에서 패드, 1280×800 가독성, 절전 복귀, 저장 상태를 확인합니다. Steamworks 비공개 브랜치에서 실제 설치와 업데이트를 검증합니다.

새 Codex 작업에는 이 게임 폴더와 `$godot-pixel-harness`를 지정합니다. 공통 스타터의 버전은 `.agents/skills-lock.json`에 기록됩니다.
