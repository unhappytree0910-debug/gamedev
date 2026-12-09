# Phaser 4 2D 스타터

Phaser 4.2.1과 Vite를 사용합니다. 일반 실행은 `src/main.ts`에서 시작합니다.

```sh
npm run dev
npm run verify
```

설치된 프로젝트 의존성으로 오프라인 감각 플레이테스트를 실행합니다.

```sh
npm run test:sensory
```

러너는 `artifacts/sensory/`에 캔버스 PNG 9장과 `frames_meta.json`, `telemetry.json`을 기록합니다. 다른 시나리오를 실행할 때는 해당 실행의 출력 디렉터리를 지정할 수 있습니다.

```sh
npm run test:sensory -- tests/scenarios/smoke_sensory.json artifacts/sensory-repeat
```

래퍼는 `NODE_PATH`에 `/opt/harness-node/node_modules`를 추가하고 `PLAYWRIGHT_BROWSERS_PATH`의 기본값을 `/opt/pw-browsers`로 설정합니다. 사전 설치 위치가 다른 환경에서는 두 환경 변수를 지정할 수 있습니다. 시스템 Chromium을 쓰려면 `PLAYWRIGHT_CHROMIUM_EXECUTABLE`에 실행 파일 경로를 지정합니다.

[결정론적 플레이테스트 규약](../../core/skills/phaser4/phaser4-guardrails/SKILL.md)
