# 제작 도구와 플랫폼

## Cloud에서 사용

- **이미지와 영상**은 ImageMagick, GIMP, Inkscape, Blender를 사용할 수 있습니다.
- **오디오 변환**은 FFmpeg를 사용합니다. 이미지·오디오 원본을 작업용 에셋으로 변환하는 명령은 `npm run assets:build`입니다.
- **편집기**는 `npm run tools:install`이 공식 릴리스에서 Tiled 1.12.2, LibreSprite 1.3, Audacity 4.0.2, LDtk 1.5.3을 내려받아 SHA-256을 확인합니다. 개별 설치는 `npm run tools:install -- ldtk`처럼 실행합니다.
- **실행**은 그래픽 세션 터미널에서 `npm run tools:run -- tiled`, `npm run tools:run -- libresprite`, `npm run tools:run -- audacity`, `npm run tools:run -- ldtk`로 할 수 있습니다. AppImage 런타임이 압축을 풀어서 실행하므로 FUSE를 요구하지 않습니다.
- **Tiled**는 `assets/library/tiny-dungeon/Tiled/sampleMap.tmx`로 점검할 수 있습니다. 실제 게임에선 JSON으로 내보내 `this.load.tilemapTiledJSON()`으로 읽고 별도로 타일셋을 연결하세요. [Tiled JSON](https://docs.mapeditor.org/en/stable/reference/json-map-format/)

Cloud 편집기 바이너리와 WebKit 런타임 보조 라이브러리는 `.tooling/`에 설치합니다. 프로젝트의 JS 의존성은 `npm ci`로 복구합니다. Linux 이외 운영체제에서는 각 편집기의 공식 배포판을 설치합니다.

## 추가된 Phaser 도구와 라이브러리

| 도구 | 사용 |
| --- | --- |
| 공식 템플릿 CLI | `npm run phaser:create -- my-new-game`으로 별도 폴더에 만들 수 있습니다. [공식 CLI 안내](https://phaser.io/tutorials/create-game-app) |
| 공식 예제 | `npm run phaser:examples`가 고정된 공식 저장소의 `public/src`를 `.tooling/references/phaser-examples/` 아래에 받습니다. 로컬에는 3,093개 JavaScript 파일이 있으며 온라인 예제 페이지에서 미디어가 필요한 예제를 실행할 수 있습니다. 예제에서 사용하는 API는 설치된 Phaser 버전과 대조합니다. [예제 사이트](https://phaser.io/oss/examples) |
| RexUI | `phaser4-rex-plugins/templates/ui/ui-plugin.js`에서 클래스를 가져와 Phaser Scene Plugin으로 등록합니다. [RexUI 공식 문서](https://rexrainbow.github.io/phaser3-rex-notes/docs/site/ui-overview/) |
| 길찾기 | 타일 그리드는 `easystarjs`, 다각형 레벨은 `navmesh`를 사용합니다. Phaser 4에서는 경로의 좌표를 게임 오브젝트에 직접 연결합니다. [EasyStar](https://github.com/prettymuchbryce/easystarjs) · [NavMesh](https://github.com/mikewesthad/navmesh) |
| Colyseus | `@colyseus/core`, `@colyseus/ws-transport`, `@colyseus/schema`, `@colyseus/sdk`를 사용할 수 있습니다. `npm run test:extensions`에서 임시 로컬 서버를 띄워 접속과 메시지 송수신을 검증합니다. [Colyseus 서버 문서](https://docs.colyseus.io/server) |
| Jsfxr | `npm run tools:run -- jsfxr`로 오프라인 편집기를 엽니다. 터미널 WAV 변환은 `npm run audio:render -- --help`로 사용법을 확인합니다. [Jsfxr 공식 소스](https://github.com/chr15m/jsfxr) |
| ChipTone | Cloud 앱 메뉴의 ChipTone 또는 `npm run tools:run -- chiptone`으로 공식 온라인 편집기를 앱 창에서 엽니다. Linux에서는 인터넷에 연결해 실행합니다. [ChipTone 공식 배포](https://sfbgames.itch.io/chiptone) |
| itch.io | `npm run tools:run -- itch`로 Linux 클라이언트를 엽니다. 구매와 계정 연결은 해당 앱에서 진행할 수 있습니다. 기본 팩에 포함된 Basic Platformer는 무료 CC0입니다. [itch.io 앱](https://itch.io/app) |

## 프로젝트에서 기능이 필요해질 때

| 필요 | 선택지 및 시작 조건 |
| --- | --- |
| 비주얼 장면과 프리팹 편집 | Phaser Editor 5에서 Phaser 4 프로젝트를 선택하고 팀의 도구·라이선스를 확인합니다. [Phaser Editor](https://phaser.io/editor) |
| 픽셀 애니메이션과 아틀라스 | LibreSprite 기본 작업 흐름을 사용합니다. Aseprite나 TexturePacker 도입 시 아틀라스 JSON, 기준점, 패딩, 회전 플래그를 실제 로더로 검수합니다. [Aseprite](https://aseprite.org/docs/cli/) · [TexturePacker](https://www.codeandweb.com/texturepacker/documentation) |
| 타일맵과 레벨 | Tiled JSON 경로를 사용하거나 LDtk용 가져오기 코드를 추가합니다. [LDtk JSON](https://ldtk.io/json/) |
| 본 애니메이션 | Spine 편집기·런타임 라이선스와 내보내기 버전을 확인한 뒤 `spine-phaser-v4`를 고정합니다. [Spine Phaser](https://esotericsoftware.com/spine-phaser) |
| 기본 물리·트윈·카메라·파티클 | Phaser 내장 기능과 `.agents/skills/`를 먼저 검토합니다. 외부 플러그인은 엔진 버전과 WebGL·Canvas 지원을 확인합니다. [Phaser 4](https://www.phaser.io/phaser4) |
| 계정, 저장, 랭킹, 실시간 대전 | 필요한 서버 모듈만 구성합니다. 권위 서버가 필요한 경우 Colyseus를 검토하고 재접속과 지연을 테스트합니다. [Colyseus](https://docs.colyseus.io/) |
| 오프라인 웹 또는 앱스토어 | 설치형 웹은 서비스 워커·캐시 갱신, iOS·Android는 Capacitor·기기·서명 환경을 선택합니다. [Capacitor](https://capacitorjs.com/docs) |
| 데스크톱·광고·결제 | 스토어를 정한 뒤 데스크톱 패키징과 서명, 승인된 광고·결제 SDK, 스토어별 검수를 추가합니다. |
