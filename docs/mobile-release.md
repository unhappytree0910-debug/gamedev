# 모바일 출시 검증

프로젝트별 최소 지원 iPhone과 Android 기기, 대상 브라우저·OS, 빌드 커밋, 그래픽 모드, 네트워크와 전원 상태를 먼저 기록한다. 웹은 배포 예정 서버의 HTTPS URL에서 확인한다. 아래는 Gamedev 새 게임의 기본 목표다. 장르나 지원 기기에 따라 목표를 바꿀 때는 프로젝트에서 이유와 기준값을 기록한다.

| 항목 | 측정 방법 | 기본 목표 |
| --- | --- | --- |
| 첫 조작 가능 시간 | 캐시가 비어 있는 방문 5회에서 탐색 시작부터 시작 입력의 결과가 보일 때까지의 중앙값. 웹은 다운로드 20 Mbps, 왕복 지연 60 ms의 테스트 프로필로 측정한다. | 각 실기기에서 **5.0초 이하** |
| 첫 화면 전송량 | 같은 방문에서 첫 입력 결과까지 받은 HTTP 전송 바이트 | **8 MiB 이하** |
| 플레이 프레임 간격 | 로딩 이후 대표 플레이 10초의 프레임 간격 p95와 50 ms 초과 횟수 | 60 fps 목표는 **p95 25 ms 이하**, 30 fps를 선택한 게임은 **p95 40 ms 이하** |
| 앱 복귀와 오디오 | 실제 iPhone Safari와 Android Chrome에서 시작 후 홈으로 이동하고 복귀한다. 새 터치가 동작하고 음소거·일시정지 정책과 진행 상태가 유지되는지 각 3회 확인한다. | 각 기기에서 **3/3 통과** |

실기기에서 노치와 시스템 영역, 지원 방향의 회전, 텍스트와 터치 대상도 점검한다. 네이티브 모바일 게임은 출시 빌드의 앱 실행부터 첫 조작까지의 시간, 프레임 간격과 복귀를 같은 형식으로 기록한다.

## Cloud에서 예제 기준값 재현

```sh
cd /workspace/gamedev
web_python=$(bash tools/setup-web-tests.sh)
relay=$(bash tools/new-game.sh godot signal-relay-measure --example)
(cd "$relay" && bash tools/build-web.sh)
bash tools/setup-workspace.sh phaser4
node_bin=$(bash tools/install-phaser-node.sh)
(cd phaser4 && PATH="$node_bin:$PATH" npm run build)
"$web_python" tools/measure-mobile-web.py godot --web-dir "$relay/build/web" --output build/mobile-godot.json
"$web_python" tools/measure-mobile-web.py phaser4 --web-dir phaser4/dist --output build/mobile-phaser4.json
```

`new-game.sh`에는 실행마다 사용 가능한 프로젝트 이름을 지정한다.

벤치마크에 `--output <경로>`를 지정하면 실행별 상세 JSON을 파일에 저장하고 터미널에 저장 위치와 핵심 측정값을 표시한다. `--output`을 생략하면 표준 출력으로 상세 JSON을 받는다.

기준값은 390×844, DPR 1, 터치, 모션 감소가 설정된 헤드리스 Chromium에서 각각 새 브라우저 컨텍스트 5회로 수집한다. 로컬 HTTP는 응답을 압축하지 않는다. 첫 행동의 결과는 Godot에서 캔버스 픽셀 변화, Phaser에서 DOM 상태로 관측한다. 시간에는 자동화가 클릭을 보내고 결과를 확인하는 왕복이 포함된다. 프레임 간격은 첫 조작 후 두 번의 입력을 포함한 3초 구간에서 `requestAnimationFrame`으로 수집한다. 각 실행에서 완료와 재시작을 확인한다.

Cloud 결과는 같은 예제에서 변경 전후를 비교할 때 사용한다. 실제 출시 기록에는 기기, OS/브라우저, 빌드, 성능 수치, 복귀·오디오 결과와 증거를 함께 남긴다. GitHub의 Godot CI는 웹 기능과 화면 캡처를 검증한다. 성능 및 실기기 결과는 출시 기록에 첨부한다.

## 첫 Cloud 측정 기록

2026년 12월 5일 KST에 [Gamedev 소스](https://github.com/unhappytree0910-debug/gamedev/commit/164de1a89352cbb98e1eacb17de47dc6cd79063b)를 사용해 각 예제를 5회 실행했다. 표는 실행별 수치의 중앙값이다. WebGL2 소프트웨어 렌더링과 Canvas 2D, 게임 진행 경로가 각각 달라 같은 예제의 재측정에 사용한다.

| 빌드 | 첫 조작 관측 | 첫 조작까지 전송 | 프레임 간격 p95 | 완료·재시작 |
| --- | ---: | ---: | ---: | ---: |
| [Godot Signal Relay](benchmarks/mobile-godot-cloud.json) | 2.26초 | 37.99 MiB | 50.0 ms | 5/5 |
| [Phaser 유물 수집](benchmarks/mobile-phaser4-cloud.json) | 0.81초 | 1.72 MiB | 16.8 ms | 5/5 |

실기기 성능과 복귀·오디오 시험 결과는 미측정이다.
