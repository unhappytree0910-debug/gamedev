# 에셋 제작과 라이선스

## 공용 라이브러리

| 팩 | 포함한 원본 | 용도 |
| --- | --- | --- |
| [UI Pack](https://kenney.nl/assets/ui-pack) | 파랑·회색 기본 PNG | 버튼, 토글, 패널, 아이콘 |
| [Tiny Dungeon](https://kenney.nl/assets/tiny-dungeon) | 타일 132개, 시트, Tiled 예제 | 캐릭터, 배경, 오브젝트 |
| [Interface Sounds](https://kenney.nl/assets/interface-sounds) | OGG 파일 | UI 반응 |
| [Impact Sounds](https://kenney.nl/assets/impact-sounds) | OGG 파일 | 타격, 발소리, 충돌 |
| [Music Jingles](https://kenney.nl/assets/music-jingles) | 장르별 짧은 음악 | 승리, 실패, 보상 |
| [Particle Pack](https://kenney.nl/assets/particle-pack) | 투명 PNG 12개 | 마법, 연기, 먼지, 흔적 |
| [Basic Platformer](https://ariel-pinana.itch.io/platformer-tileset-character-and-monsters) | Ariel Pinana의 CC0 PNG | 플랫포머 캐릭터·슬라임, 배경, 스위치, 지형 |

Kenney 원본과 Ariel Pinana의 Basic Platformer 팩은 CC0-1.0입니다. 각 폴더에 저작권 정보를 함께 보관하고 `assets/packs.json`에 원본 ZIP의 해시와 반입한 파일 수를 기록합니다. 한글 웹폰트는 npm에 정확한 버전으로 고정한 Noto Sans KR Variable입니다. 폰트 도구와 헤드리스 검수 모두 프로젝트 로컬에서 사용할 수 있습니다. [Kenney 라이선스](https://kenney.nl/support) · [Noto Sans KR](https://fonts.google.com/noto/specimen/Noto+Sans+KR)

## 런타임에 넣기

1. 새 원본은 편집본과 별도로 두고 출처·작성자·라이선스·변경 사항을 기록합니다. 이미 포함된 팩에 파일을 추가하면 인덱스의 파일 수도 갱신합니다.
2. `assets/runtime.json`에서 게임이 읽을 파일을 선택합니다. 기본 아틀라스는 16×16 픽셀 원본을 가로로 묶고 프레임 이름으로 직접 로드합니다. 다른 크기나 트리밍이 필요해지면 프로젝트의 아틀라스 내보내기 규격을 정하세요.
3. `npm run assets:build`를 실행합니다. 이미지는 PNG, 효과음은 OGG와 MP3로 생성합니다. 배포 폴더에는 선택한 런타임 파일과 크레딧이 들어갑니다.
4. `npm run assets:check`와 브라우저 테스트를 실행합니다. 누락된 파일, 해시 변경, 개별 128 KiB 초과와 매니페스트에 없는 런타임 파일을 검출합니다. 레시피에서 제거한 에셋은 `public/assets/sandbox/`에서도 제거합니다.
5. 제작용 아트에서는 팔레트, 논리 픽셀 크기, 기준점, 프레임 타이밍, 팀과 효과의 색을 통일합니다. 배경 음악을 도입하면 원본 편집본과 루프 포인트를 기록하고 오디오 설정을 음악·효과음으로 나눕니다.

배포용 표기는 `public/credits/`에서 갱신합니다. 폰트 라이선스와 런타임 에셋의 출처는 빌드에 포함됩니다.

## ImageGen으로 새 에셋 제작

1. 용도, 픽셀 크기와 비율, 투명 배경 여부와 기존 아트 규격을 정한 뒤 ImageGen으로 생성합니다. 채택한 원본과 편집본은 `assets/ui/`와 같은 제작용 위치에 보관하고 생성 도구, 원본·파생본 경로와 변환을 기록합니다. [프로젝트 작업 지침](../AGENTS.md)
2. 아틀라스나 샘플 런타임 팩에 넣을 에셋은 위 `assets/runtime.json` 경로에서 빌드하고 `npm run assets:check`로 확인합니다. DOM UI가 사용하는 배경 등의 파생본은 `src/ui/`에서 가져오고 `npm run build`로 배포 출력을 확인합니다.
3. 해당 에셋을 쓰는 상태와 화면 크기에서 로딩, 잘림과 가독성을 확인합니다. 아래 유물 수집 배경과 같은 용도라면 기존 원본·파생본 구조를 재사용합니다. [Phaser 검수 절차](quality.md)

## 유물 수집 UI 배경

이 작업에서 OpenAI ImageGen으로 만든 사원 환경 아트의 [편집 원본](../assets/ui/relic-hunt-ruins.png)을 1400px [WebP](../src/ui/ruins.webp)로 변환했다. Vite가 게임 배경 외곽용 WebP를 CSS 에셋으로 내보낸다. Figma에서는 원본 색을 따라 그린 벡터를 사용했다. 판과 캐릭터는 기존 Kenney Tiny Dungeon 아틀라스를 그린다. 상용 사례와 첨부 Afterlight의 이미지는 레퍼런스 분석에 사용했다.
