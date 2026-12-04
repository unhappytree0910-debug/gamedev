# Figma와 Godot 구현 대응

| Figma Design | Godot |
|---|---|
| Expedition Directory · Desktop와 Compact | `ui/expedition_directory.tscn`, `ui/expedition_directory.gd`, `ui/route_preview.gd` |
| Expedition briefing · Ready | `ui/briefing_dialog.gd`의 패널, 진행률과 입력 제어 |
| Flight log · Queued | `ui/expedition_directory.gd`의 `FlightLog`, `ExpeditionCatalog` 데이터 |
| Route row, Compact route | `ui/route_button.gd`에서 선택 상태, 가변 레이아웃, 키보드 포커스 |
| Game button | `ui/game_button.gd`에서 기본, 호버, 누름, 포커스, 비활성 표현 |
| Readiness meter | 네이티브 `ProgressBar`. 실시간 값은 `ExpeditionCatalog`에서 공급 |
| Afterlight / Survey 변수 | `ui/design_tokens.json`과 `UiTheme`. 컬러, 글자 크기, 여백, 지속 시간 |
| 지역별 원본 풍경 | 로컬 `assets/locations/`. Figma에 동일한 원본의 경량 JPEG 파생본 포함 |

편집 가능한 대표 프레임은 [데스크톱](https://www.figma.com/design/yj5yq098rjbwOH1h0WjGzr?node-id=7-76), [컴팩트](https://www.figma.com/design/yj5yq098rjbwOH1h0WjGzr?node-id=7-122), [브리핑](https://www.figma.com/design/yj5yq098rjbwOH1h0WjGzr?node-id=7-153), [비행 기록](https://www.figma.com/design/yj5yq098rjbwOH1h0WjGzr?node-id=7-213)에서 확인할 수 있다.

## 모션

| 상태 | 토큰 | 구현 |
|---|---|---|
| 경로 변경 | `selection_ms` 180 | 기존 아트와 새 아트의 불투명도를 전환. 새 선택은 이전 Tween을 취소 |
| 브리핑 열기 | `dialog_ms` 200 | 패널 불투명도, cubic ease-out. 닫을 때 Tween을 취소하고 열기 버튼으로 포커스 복귀 |
| 장비 준비도 | `readiness_ms` 360 | `ProgressBar.value`를 경로 데이터까지 보간 |
| 등록 성공 안내 | `feedback_ms` 120 | 확인 문구를 표시한 뒤 불투명도 전환. 반복 등록은 데이터에서 방지 |

모션 감소에서는 이미지, 패널과 준비 값을 즉시 적용한다. 웹은 브라우저의 초기 `prefers-reduced-motion` 설정을 읽고 실행 중에는 헤더 버튼으로 변경할 수 있다. Figma MCP에서 브리핑의 정적 컨텍스트와 모션 컨텍스트 읽기를 확인했다. 모션 컨텍스트의 결과는 `nodes: []`였다. 이 범위의 모션은 Godot Tween과 상태 스타일을 사용한다.
