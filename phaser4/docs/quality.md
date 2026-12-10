# 검수와 배포

## 개발 중

1. `phaser4/`에서 변경에 맞는 검사부터 실행합니다. 코드 정적 검사는 `npm run lint` 또는 `npm run typecheck`, 에셋만 확인할 때는 `npm run assets:check`, 개발·배포 Chromium 검사는 `npm test`를 사용합니다. 개발 서버에서 특정 동작을 확인할 때는 `npm run test:e2e -- --project=development -g '<테스트 이름>'`을 실행합니다. `production`과 배포 브라우저 프로젝트를 직접 실행할 때는 먼저 `npm run build`를 실행합니다.
2. 릴리스 또는 브라우저·렌더러·모바일 입력 변경은 `npm run verify`로 전체 매트릭스를 실행합니다. 배포 빌드의 브라우저 매트릭스만 확인할 때는 `npm run test:browsers`를 사용합니다.
3. 샘플의 자동 검수에는 에셋과 폰트 로딩, 시작·일시정지·완료·재시작, 키보드·터치, 음소거 저장, 뷰포트 전환이 있습니다. Chromium은 WebGL과 Canvas 2D를 각각 확인하고 Firefox와 WebKit은 Canvas 2D 경로를 확인합니다. iPhone과 Pixel 프로필은 브라우저 에뮬레이션입니다.
4. 완료·재시작·음소거 유지에 대한 자동 단언이 통과하면 해당 구성의 검증으로 기록합니다. 수동 플레이는 변경된 상호작용과 가독성·정렬·애니메이션처럼 화면 판단이 필요한 부분을 확인합니다. 출시 때는 실기기 결과와 측정값을 별도로 기록합니다. 게임패드를 제공할 때는 연결과 분리, 입력 전환을 확인합니다. [Gamedev 모바일 출시 검증](https://github.com/unhappytree0910-debug/gamedev/blob/main/docs/mobile-release.md)
5. 유물 수집 예제의 gzip JS·CSS 제한은 425 KiB입니다. 폰트·게임 에셋과 긴 플레이의 메모리 사용은 별도로 측정합니다. [웹 성능 가이드](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides)

## 배포

- `npm run verify`를 통과한 `dist/`를 정적 호스팅에 배포합니다. Playwright의 배포 테스트는 `/preview/` 하위 경로에서도 에셋 로딩을 확인합니다.
- CI 정의는 `.github/workflows/verify.yml`에 있습니다. 설치·린트·빌드·용량·브라우저 검수를 통과한 산출물을 보관합니다. `main` 푸시, PR, 수동 실행을 지원합니다.
- 배포 URL에서 마지막 검수를 하고 HTML과 해시된 정적 파일의 캐시 정책을 정합니다. 이전에 검수한 빌드로 롤백할 수 있게 버전과 배포 산출물을 함께 보관합니다.
- 채널별 크레딧, 키 아트, 스크린샷, 필요한 경우 개인정보 안내와 오류 수집을 준비합니다. [Vite 배포](https://vite.dev/guide/static-deploy) · [itch.io HTML5](https://itch.io/docs/creators/html5)
