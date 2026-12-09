# Phaser 4 게임 시작점

Phaser 게임 장면, 모바일 대응 캔버스와 Vite 정적 빌드가 준비돼 있습니다. `src/main.ts`에서 첫 씬을 제작합니다.

```sh
npm ci
npm run dev
```

Chromium을 설치한 후 정적 빌드의 시작 화면을 검증합니다.

```sh
npx --no-install playwright install chromium
npm run verify
```

`npm run build`의 결과는 `dist/`에 생성됩니다. Codex는 이 폴더에서 [프로젝트 지침](AGENTS.md)과 엔진 스킬을 읽습니다.
