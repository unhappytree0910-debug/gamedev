# Afterlight 에셋 매니페스트

| 파일 | 원본과 처리 | 배포 조건 |
|---|---|---|
| `locations/cinder-basin.webp`, `glasswater-shelf.webp`, `obsidian-ridge.webp` | 이 프로젝트에서 생성한 각 지역의 원본 환경 아트. 1536 × 1024, 메타데이터 제거, WebP 품질 86. Figma에서 동일한 아트의 JPEG 파생본 사용. | 이 검증 프로젝트의 생성물이다. 상용 게임 레퍼런스 이미지는 포함하지 않았다. |
| `fonts/BarlowCondensed-Bold.ttf` | 표시 제목, Barlow Condensed Bold | SIL OFL 1.1, [라이선스](fonts/licenses/barlowcondensed-OFL.txt) |
| `fonts/Manrope-Medium.ttf`, `fonts/Manrope-Bold.ttf` | 본문과 버튼, Manrope 가변 원본에서 500·700 굵기를 고정한 폰트 | SIL OFL 1.1, [라이선스](fonts/licenses/manrope-OFL.txt) |
| `fonts/IBMPlexMono-Medium.ttf` | 메타데이터, IBM Plex Mono Medium | SIL OFL 1.1, [라이선스](fonts/licenses/ibmplexmono-OFL.txt) |
| `fonts/NotoSansKR.ttf` | 한국어 폴백, Noto Sans KR Medium. 현대 한글과 필요한 기호를 포함한 부분집합 | SIL OFL 1.1, [라이선스](fonts/licenses/notosanskr-OFL.txt) |

폰트 원본은 Google Fonts 저장소의 `3e6a55cf5c3a745ae5a90fef4229e9bcb8f1352a` 리비전에서 가져왔다. 런타임이 쓰는 폰트와 아트는 모두 프로젝트에서 로드한다. [폰트 원본](https://github.com/google/fonts/tree/3e6a55cf5c3a745ae5a90fef4229e9bcb8f1352a/ofl)

풍경 생성 원본은 이 Cloud 세션의 `/workspace/generated_images`에 보존되어 있다. 프로젝트 안의 WebP 파일만으로 Godot에서 같은 장면을 재현할 수 있다.
