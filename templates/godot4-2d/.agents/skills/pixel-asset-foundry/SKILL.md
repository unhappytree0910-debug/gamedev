---
name: pixel-asset-foundry
description: Plan and verify a repeatable pixel-art asset pipeline for a game.
---

1. Record the sprite dimensions, palette, frame order, pivot and intended display scale with the asset request. Identify the target renderer and its atlas conventions.
2. Keep the editable source and conversion settings beside the asset recipe. When local Pixelbolt guidance is available, query it from the sibling [pixelbolt-pixel-art](../pixelbolt-pixel-art/SKILL.md) skill.
3. Export runtime sprites or atlases and update the project's asset manifest and credits. Check edges, pivots, animation timing and integer scaling in the running scene.

## 계약 기반 라우팅

프로젝트의 `art.contract.json`에 네이티브 뷰포트, 월드 유닛당 픽셀 수(PPU), 팔레트, 알파 모드, 검증 허용치, 에셋 카테고리별 `routing`을 기록한다. [기본 계약](../../../contracts/default-pixel-2d.contract.json)과 [스키마](../../../contracts/art.contract.schema.json)를 사용한다. 기본 프리셋은 타일·아이템·아이콘·VFX를 Pixelbolt 레시피로, 캐릭터·애니메이션·일러스트를 Foundry로 보낸다. 픽셀 계약은 픽셀 에셋에 적용한다. 비픽셀 일러스트의 OpenAI 원본 보존에는 기존 `--mode hq-direct`를 사용할 수 있다.

```sh
foundry=core/skills/pipeline/pixel-asset-foundry/scripts
contract=core/contracts/default-pixel-2d.contract.json
python "$foundry/generate_asset.py" --spec sprite.json --provider fixture --out sprite.png
python core/validators/validate_art.py sprite.png --contract "$contract" --frames 4 --json-out sprite.qa.json
python "$foundry/process_and_validate.py" --entity-id fox --track B --size 24x24 \
  --single-image assets/raw/fox/base-v1.png --contract "$contract"
```

- 생성 명세는 JSON 또는 YAML이다. YAML에는 PyYAML이 필요하다. API 키가 필요 없는 `fixture`의 예시는 `{"frame_size":[16,16],"frames":4,"pixel_scale":1}`이다. `frame_size`는 확대 전 셀 크기, `pixel_scale`은 정수 확대율이다. 픽스처는 같은 접지선을 공유하는 단일 가로 스트립을 만든다. `contract`를 생략하면 기본 프리셋을 사용한다.
- `openai`에는 `OPENAI_API_KEY`, `gemini`에는 `GEMINI_API_KEY` 또는 `GOOGLE_API_KEY`가 필요하다. 명세에 `prompt` 또는 `prompt_file`, 선택적으로 `references`(이미지 경로 배열), `model`, `contract`를 지정한다. 파일 경로는 명세 파일의 디렉터리 기준이다. 모델은 `OPENAI_IMAGE_MODEL` 또는 `GEMINI_IMAGE_MODEL`로도 설정할 수 있다. OpenAI 명세는 `size`, `quality`, `background`도 지원한다. 온라인 생성 PNG는 계약 검증을 거친 뒤 사용한다.
- `generate_gpt_image26.py`는 OpenAI 호환 진입점이다. 기존 `--mode`, `--tier`, `--reference`, `--dry-run`과 출력 경로 규칙을 유지한다.
- Pillow와 NumPy를 사용하는 아트 검증기는 반복되는 색상 에지 간격, 전체 픽셀 대비 중간 알파 비율, 불투명 색의 CIELAB ΔE76, 프레임별 최하단 불투명 픽셀의 Y 범위를 보고한다. `--frames N`은 가로 폭을 동일한 N개 셀로 분할한다. 혼합 격자 검사는 반복 에지가 충분한 영역에서 배율의 단서를 찾는다.
- `--fix-alpha`는 binary 계약에서 알파 128을 기준으로 이진화하고, `--fix-quantize`는 불투명 픽셀을 ΔE76이 가장 작은 계약 색으로 맞춘다. 독립 검증기에서는 지정한 PNG에 직접 적용한다. Foundry는 보정과 계약 검사를 애니메이션별로 적용한 뒤 통과한 경우에만 새 아틀라스를 패키징한다. 단독 아트 검사 결과는 표준 출력 또는 `--json-out`에, Foundry 계약 결과는 기존 `*_qa_report.json`에 기록되며 `--json-out`으로 사본을 지정할 수 있다. 성공은 종료 코드 0, 검사 실패는 1이다.
