---
name: gamedev-assets
description: Use when importing, licensing, converting or packaging existing art, fonts or audio for a Godot 4 or Phaser 4 project. Skip for original asset generation, screen composition and release approval.
---

# 공통 에셋 반입과 패키징

- 편집 원본, 생성 레시피, 런타임 출력을 구분한다. 소스·권리자·라이선스·표기 위치와 변환 규칙을 기록한다.
- 픽셀 원화 생성과 팔레트·알파 검사는 [pixel-asset-foundry](../pixel-asset-foundry/SKILL.md)를 사용한다. 비픽셀 원화는 같은 스킬의 `hq-direct`로 생성한 PNG를 그대로 보관한다.
- 실제 대상 렌더러에서 크기·투명도·필터·수명 주기와 누락된 로더 경로를 검증한다. 배포물에 필요한 파일과 라이선스를 함께 담는다.

## Godot 4

- `res://` 기준 참조와 임포트 설정을 사용한다. 픽셀 규격과 원화 보존 기준은 [pixel-asset-foundry](../pixel-asset-foundry/SKILL.md), 씬과 리소스 연결의 무결성은 `$godot-scene-resource-safety`를 따른다. 경량 Godot 스타터는 픽셀 전용 예제가 포함된 경우에만 `make art-check`를 지원한다.

## Phaser 4

- 하네스의 `phaser4/assets/packs.json`과 `assets/runtime.json`에서 선택 에셋과 출처를 확인한다. 변환은 `phaser4/`에서 `npm run assets:build`, 확인은 `npm run assets:check`다. 독립 스타터에서는 프로젝트가 제공하는 명령을 사용한다.
- Foundry의 `--targets phaser4`로 배치한 에셋을 `public/assets/`의 파일과 Vite의 `import.meta.env.BASE_URL`로 불러온다. 배포 하위 경로에서도 로딩을 확인한다.
