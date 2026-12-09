# Phaser 4 개발 작업공간

Phaser 4.2.1 기반 웹 2D 게임 제작 환경입니다. 스모크 장면에서 엔진 부팅, 키보드·터치 입력, 화면 크기와 렌더러를 확인할 수 있습니다.

## 실행

현재 Codex Cloud에서 실행합니다.

```sh
npm run dev
```

새 Cloud 세션에서 의존성과 브라우저를 준비합니다.

```sh
npm run setup:cloud
npm run setup:cloud -- --editors
```

두 번째 명령의 `--editors`는 Linux x86-64용 편집기, 사운드 도구, itch 클라이언트와 Phaser 예제 소스를 함께 복구합니다. Cloud 밖에서는 Node 버전을 `.nvmrc`에 맞추고 `npm ci`, `npx playwright install chromium firefox webkit`을 사용합니다. Linux의 일반 Playwright 시스템 의존성은 `npx playwright install-deps`로 준비할 수 있습니다.

## 명령

| 명령 | 용도 |
| --- | --- |
| `npm run dev` | 개발 서버 실행 |
| `npm run doctor` | 현재 도구와 브라우저 바이너리 확인 |
| `npm run assets:build` | ImageMagick과 FFmpeg로 아틀라스·이미지·오디오 생성 |
| `npm run assets:check` | 원본, 라이선스, 런타임 파일 해시·용량 확인 |
| `npm run lint` | Biome 검사 |
| `npm run verify` | 린트, 빌드, 용량, 브라우저 전체 매트릭스, 확장 검증 |
| `npm test` | 검증·빌드 후 개발·배포 Chromium 검사 |
| `npm run test:browsers` | 배포 빌드의 Chromium·Firefox·WebKit, Android·iPhone 프로필 검사 |
| `npm run build` | 타입 검사와 정적 배포용 `dist/` 생성 |
| `npm run check:budget` | JS·CSS 전송 용량 기준 확인 |
| `npm run phaser:create -- <새-폴더>` | 공식 Phaser 프로젝트 템플릿 선택 |
| `npm run phaser:examples` | 공식 Phaser 예제 소스 복구 |
| `npm run tools:run -- <도구>` | Cloud 데스크톱에서 편집기나 사운드 도구 실행 |
| `npm run test:extensions` | RexUI·길찾기·Colyseus·Jsfxr 스모크 테스트 |

## 제작 시작점

- `src/main.ts`가 Phaser 엔진과 화면을 부팅합니다. 캔버스를 누르거나 Space를 입력하면 표시 상태가 바뀝니다.
- `assets/library/`에 UI, 던전, 플랫포머, 효과음, 징글, 파티클 샘플 팩이 있습니다. 선택 목록은 `assets/runtime.json`에 있고 런타임 파일은 `public/assets/sandbox/`에 생성됩니다.
- `.agents/skills/`에는 Phaser 전용 가드레일 5개가 있습니다. 일반 API와 옵션표는 [API 목차](docs/api-ref/INDEX.md)에서 찾아 엽니다. 공통 스킬은 Gamedev 저장소 루트 또는 생성한 게임의 `.agents/skills/`에 있습니다.
- 하네스에서 작업할 때는 Phaser 전용 스킬과 루트 `gamedev-*`를 조합합니다. 루트 `.rgignore`가 API 아카이브와 에셋 라이브러리를 기본 검색에서 제외하므로 필요한 문서는 정확한 경로로 엽니다. [스킬 경로 표](AGENTS.md#공통-워크플로-스킬) · [검색 범위](../docs/workspace.md#검색-범위)
- [에셋 제작·라이선스](docs/assets.md), [편집 도구·플랫폼](docs/toolchain.md), [QA·배포](docs/quality.md)에서 작업 흐름을 확인할 수 있습니다.
