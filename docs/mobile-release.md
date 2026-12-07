# 모바일 출시 검증

프로젝트별 최소 지원 iPhone과 Android 기기, 대상 브라우저·OS, 빌드 커밋, 그래픽 모드, 네트워크와 전원 상태를 먼저 기록한다. 웹은 배포 예정 서버의 HTTPS URL에서 확인한다. 아래는 Gamedev 새 게임의 기본 목표다. 장르나 지원 기기에 따라 목표를 바꿀 때는 프로젝트에서 이유와 기준값을 기록한다.

| 항목 | 측정 방법 | 기본 목표 |
| --- | --- | --- |
| 첫 조작 가능 시간 | 캐시가 비어 있는 방문 5회에서 탐색 시작부터 시작 입력의 결과가 보일 때까지의 중앙값. 웹은 다운로드 20 Mbps, 왕복 지연 60 ms의 테스트 프로필로 측정한다. | 각 실기기에서 **5.0초 이하** |
| 첫 화면 전송량 | 같은 방문에서 첫 입력 결과까지 받은 HTTP 전송 바이트 | **8 MiB 이하** |
| 플레이 프레임 간격 | 로딩 이후 대표 플레이 10초의 프레임 간격 p95와 50 ms 초과 횟수 | 60 fps 목표는 **p95 25 ms 이하**, 30 fps를 선택한 게임은 **p95 40 ms 이하** |
| 앱 복귀와 오디오 | 실제 iPhone Safari와 Android Chrome에서 시작 후 홈으로 이동하고 복귀한다. 새 터치가 동작하고 음소거·일시정지 정책과 진행 상태가 유지되는지 각 3회 확인한다. | 각 기기에서 **3/3 통과** |

실기기에서 노치와 시스템 영역, 지원 방향의 회전, 텍스트와 터치 대상도 점검한다. 네이티브 모바일 게임은 출시 빌드의 앱 실행부터 첫 조작까지의 시간, 프레임 간격과 복귀를 같은 형식으로 기록한다.

## 하네스에서 측정 도구 확인

공통 하네스 저장소 루트에서 각 엔진의 Web 빌드를 만든 뒤 실행한다. [체크아웃과 첫 검증](workspace.md)

```sh
bash tools/build-web.sh
bash tools/setup-workspace.sh phaser4
node_bin=$(bash tools/install-phaser-node.sh)
(cd phaser4 && PATH="$node_bin:$PATH" npm run build)
web_python=$(bash tools/setup-web-tests.sh)
"$web_python" tools/measure-mobile-web.py godot --web-dir build/web --output build/mobile-godot.json
"$web_python" tools/measure-mobile-web.py phaser4 --web-dir phaser4/dist --output build/mobile-phaser4.json
```

390×844 터치 프로필의 헤드리스 Chromium에서 첫 입력 반응, 전송량, 브라우저 프레임 간격을 기록한다. 로컬 HTTP는 압축 없이 서빙한다. 이 수치는 하네스 스모크 장면 기준이다. 실제 출시 기록에는 게임의 대표 플레이와 기기·OS·브라우저·빌드·복귀 및 오디오 결과를 함께 남긴다.
