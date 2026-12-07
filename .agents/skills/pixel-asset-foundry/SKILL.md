---
name: pixel-asset-foundry
description: Build pixel-art sprites, tiles, icons and animation sheets from generated intermediates, or save high-resolution non-pixel Images API output verbatim. Use for asset routing, palette-locked pixel processing, QA and Godot or Phaser packaging.
---

# 에셋 생성과 검증

명령은 프로젝트 루트에서 실행한다. 독립 서브 프로젝트에서는 해당 루트에서 실행하거나 `--root`로 지정한다.

| 에셋 | 도구와 경로 |
| --- | --- |
| 픽셀 캐릭터, 애니메이션, 타일, 아이템, 아이콘, VFX | 중간 원화는 `generate_gpt_image26.py --mode pixel-intermediate`로 `assets/raw/<entity>/`에 생성한다. `process_and_validate.py`가 크로마키, 프레임 분리, 픽셀화, 팔레트 제한, QA와 엔진 패키징을 수행한다. |
| 타이틀·배경 일러스트, 컷신, 포트레이트, 콘셉트, 비픽셀 UI | `generate_gpt_image26.py --mode hq-direct`를 사용한다. 기본 `gpt-image-2.6-sunburst`와 `high` 또는 계정에서 지원하는 경우 `--quality max`를 요청한다. 응답 PNG 바이트와 해상도를 유지하고, 다운샘플링·양자화·크로마키·알파 변환을 적용하지 않는다. |

픽셀 원화의 탐색은 `--tier draft`, 기준 원화와 후속 시트는 `--tier prod`를 사용한다. 적합한 원화를 골라 색이 제한된 `canonical-base.png`를 확정한다. 후속 제작 시 생성기가 이 파일을 편집 요청에 포함한다. 대칭 사이드뷰는 오른쪽만 만든 뒤 `--mirror`를 사용한다. [프롬프트 가이드](references/gpt-image-2.6-prompts.md)

## 실행

```sh
foundry=.agents/skills/pixel-asset-foundry/scripts
python3 "$foundry/generate_gpt_image26.py" --mode pixel-intermediate \
    --tier draft --entity-id fox --name base --prompt-file fox-prompt.txt --dry-run
python3 "$foundry/generate_gpt_image26.py" --mode hq-direct \
    --name title-art --quality high --out assets/illustrations --targets godot phaser4 \
    --prompt-file title-prompt.txt --dry-run
```

`--dry-run`은 엔드포인트, 필드, 참조 파일과 출력 위치를 보여준다. 실제 요청에는 `OPENAI_API_KEY`가 필요하다. 모델명, `complexity`와 `max`는 계정/API의 지원을 전제로 한다. API가 거절하면 오류를 확인한다. 키가 없거나 해당 모델을 사용할 수 없는 경우 Codex 내장 `$imagegen`으로 같은 프롬프트와 참조를 사용하고, 그 출력의 실제 모델 제공 범위를 기록한다. 픽셀 원화는 `assets/raw/`에, 비픽셀 원화는 지정한 프로젝트 폴더에 원본 PNG를 저장한다.

픽셀 처리에는 Python 환경의 Pillow와 NumPy를 사용한다. 재현이 필요하면 동작을 확인한 버전 `pillow==13.0.0`과 `numpy==2.3.5`를 고정한다. PixelOE의 레거시 CPU API와 proper-pixel-art의 mesh API가 로드되는 경우 각 트랙에서 자동 선택한다. 패키지가 없으면 내장 처리로 실행된다. 같은 원화의 결과를 비교할 때는 QA 보고서의 백엔드와 패키지 버전을 함께 고정한다.

```sh
python3 "$foundry/process_and_validate.py" --entity-id fox --track A --size 64x64 \
    --manifest assets/raw/fox/animations.json --mirror --targets godot phaser4
python3 "$foundry/build_cockpit.py" --entity-id fox
python3 "$foundry/process_and_validate.py" --entity-id coin --track B --size 24x24 \
    --single-image assets/raw/coin/base-v1.png
```

기본 마스터 팔레트는 `assets/raw/<entity>/canonical-base.png`의 불투명 RGB 색이다. `--canonical`로 별도 PNG를 지정할 수 있다. 기본 최대 색수는 16색이다. 크기가 48–128픽셀이면 Track A, 16–32픽셀이면 Track B를 사용한다. 한 엔티티의 프레임 전체에 공통 배율과 접지 기준선을 적용한다.

매니페스트의 예시다. 이미지 경로는 프로젝트 루트 기준이다. 연결된 실루엣 사이에 투명 거터를 둔다. 투사체·분리된 부품 때문에 투영이 모호하면 `boxes`에 `[left, top, right, bottom]` 순서의 사각형을 지정한다. 오른쪽·아래 경계는 포함하지 않는다.

```json
{
  "animations": [
    {"name": "walk_right", "image": "assets/raw/fox/walk-v1.png", "frames": 4, "fps": 12, "loop": true}
  ]
}
```

## 엔진 적용

- 픽셀 결과는 `assets/generated/<entity>/`의 아틀라스 PNG, Phaser JSON, Godot `SpriteFrames`와 QA 보고서다. QA 오류는 종료 코드 1을 반환한다. 실패한 QA 보고서가 있으면 이전 산출물도 새 검토에 쓰지 않는다.
- `--targets godot phaser4`는 Phaser가 읽을 파일을 `phaser4/public/assets/generated/<entity>/`에도 배치한다. 비픽셀 파일은 동일한 원본 바이트를 `phaser4/public/assets/<유형>/`에 복사한다. 독립 Phaser 프로젝트에서는 `public/assets/`를 사용한다. Vite 아래 경로에서도 동작하도록 `import.meta.env.BASE_URL`을 사용한다.
- Godot 픽셀 아틀라스의 Import 탭에서 **Compress Mode = Lossless, Mipmaps Generate = Off**를 확인한다. 픽셀 노드에서 `texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST`를 지정한다. 비픽셀 이미지 노드는 `CanvasItem.TEXTURE_FILTER_LINEAR`를 유지한다. 샘플링 설정은 노드에 적용하며 비픽셀 PNG를 다시 인코딩하지 않는다.
- 콕핏은 아틀라스를 내장한 단일 HTML 파일이다. 프레임 단위로 팔레트·접지·실루엣을 검토한 뒤 게임 화면에서 최종 크기로 확인한다. 프로젝트의 UI/Figma·모바일·출시 검사도 적용한다.
- Pixelbolt는 JSON 레시피로 만드는 절차형 픽셀 제작에 사용한다. 중간 원화 기반 제작·후처리·엔진 패키징은 이 스킬이 담당한다.
