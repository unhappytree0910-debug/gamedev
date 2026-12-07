---
name: gamedev-release
description: Use to package, approve or publish a versioned Godot 4 or Phaser 4 release, including artifact checks and rollback. Skip for routine gameplay development, local asset creation and isolated playtests.
---

# 공통 릴리스

- 버전, Git 커밋, 대상 플랫폼, 배포 URL 또는 채널, 받아야 할 사람을 확인한다. 서명·권한·라이선스와 크레딧, 클린 설치와 기존 버전에서의 업데이트를 점검한다.
- 빌드에 사용한 소스와 검증 산출물, 이전 정상 빌드를 보관한다. 사용자가 게시를 요청하면 확인된 대상에 게시한 후 실제 설치 또는 URL을 다시 검증한다.
- 조작과 성능의 출고 판단에는 프로젝트 기준과 [모바일 출시 검증](https://github.com/unhappytree0910-debug/gamedev/blob/codex/game-development-harness/docs/mobile-release.md)을 사용한다.

## Godot 4

- 일반 스타터의 Web 빌드는 `bash tools/build-web.sh`로 내보낸다. 픽셀 스타터에서는 `make verify`와 `make build`로 검증하고 Windows·Linux 실행 파일을 만든다.
- Web은 브라우저에서 배포 경로와 저장을 확인한다. Steam 배포를 요청한 경우 비공개 채널에서 설치·업데이트·패드·대상 기기 검증 결과를 기록한다.

## Phaser 4

- `npm run verify`를 통과한 `dist/`에서 경로·브라우저 검증, 크레딧, 용량과 해시된 파일을 확인한다. 하위 경로 배포는 해당 경로의 직접 진입과 새로고침을 함께 테스트한다.
- 배포 대상에서 이전 산출물로 돌아가는 방법과 캐시 정책을 확인한다.
