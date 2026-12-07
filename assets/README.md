# 공용 폰트

게임의 배포물에 폰트를 포함할 때 해당 라이선스도 함께 배포합니다. Godot Web 빌드 도구는 아래 라이선스를 내보내기 폴더에 복사합니다.

| 폰트 | 라이선스 |
| --- | --- |
| Barlow Condensed | [OFL](fonts/licenses/barlowcondensed-OFL.txt) |
| IBM Plex Mono | [OFL](fonts/licenses/ibmplexmono-OFL.txt) |
| Manrope | [OFL](fonts/licenses/manrope-OFL.txt) |
| Noto Sans KR | [OFL](fonts/licenses/notosanskr-OFL.txt) |

## 에셋 유형별 생성

- 2D 픽셀 스프라이트·타일·VFX 요청에는 [`$pixel-asset-foundry`](../.agents/skills/pixel-asset-foundry/SKILL.md)를 우선 호출한다. Pixelbolt는 절차형 JSON 레시피 제작에 사용한다.
- 비픽셀 일러스트·배경·포트레이트·고해상도 UI 요청에는 `generate_gpt_image26.py --mode hq-direct`로 최고 품질 원화를 요청하고 응답 PNG를 후처리 없이 저장한다.

Godot 픽셀 아틀라스는 Import에서 무손실 압축과 밉맵 끔을 확인하고, 해당 CanvasItem은 `TEXTURE_FILTER_NEAREST`를 지정한다. 비픽셀 원화의 CanvasItem은 `TEXTURE_FILTER_LINEAR`를 사용한다.
