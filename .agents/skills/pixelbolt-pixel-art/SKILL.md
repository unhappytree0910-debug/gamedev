---
name: pixelbolt-pixel-art
description: Pixelbolt JSON 레시피로 절차형 픽셀 스프라이트, 타일, 아이콘, 캐릭터 애니메이션과 불·연기·물·마법 VFX를 제작·검증·내보낼 때 사용한다.
---

# Pixelbolt 픽셀 아트

절대 `vendor/pixelbolt-pixel-art/` 원본 파일을 직접 통째로 읽지 말고 반드시 `pb_query.py`로 필요한 키와 예제만 조회할 것.

저장소 루트에서 필요한 항목을 좁혀 조회한다. 조회에는 Python 3.9 이상과 로컬 번들만 필요하다.

```bash
pb=.agents/skills/pixelbolt-pixel-art/scripts/pb_query.py
python3 "$pb" --domains
python3 "$pb" --domain fluid --key symbols.additionalProperties
python3 "$pb" --domain base --key frames.duration --max-depth 2
python3 "$pb" --examples --domain fluid
python3 "$pb" --example drip.fluid.json > drip.fluid.json
python3 "$pb" --doc-headings
python3 "$pb" --doc-section 'agent-craft.md#Colour variants'
```

스키마의 `_query` 안내가 나오면 더 구체적인 `--key` 경로로 좁힌다. `--doc-headings agent-guide.md`로 문서 하나의 목차를 볼 수 있다. `--example`은 선택한 예제의 전체 JSON을 반환하므로 파일로 저장한다. 예제가 다른 레시피를 참조하면 그 파일도 조회해 상대 경로를 유지한다.

## 제작과 검증

- 준비된 효과는 `pixelbolt presets --find <검색어>`로 찾는다. 캐릭터에는 `poses`, 타일에는 `autotile`, 장면에는 `scene`, 기본 스프라이트에는 `base` 도메인부터 본다.
- 렌더링은 Pixelbolt 0.23.0 CLI를 사용한다. 아래 `pixelbolt`는 해당 버전의 설치 명령이며, Node.js 20 이상에서 `npx -y pixelbolt@0.23.0`로도 실행할 수 있다.
- 도메인 소스는 `pixelbolt compile <source.json> --out <recipe.json>`으로 컴파일한다. 프리셋은 `compile --preset <name> --out <recipe.json>`을 사용한다.
- `pixelbolt validate <recipe.json>`으로 검증하고 `pixelbolt inspect <recipe.json> --out <frames.png> --native --diagnostics`로 프레임을 확인한다. 수정은 JSON 레시피에서 한다.
- `pixelbolt render <recipe.json> --out <directory> --look`으로 시트와 아틀라스를 내보내고 `look.png`에서 크기, 팔레트, 동작을 확인한다. GIF 요청에는 `--gif`를 추가한다. 게임 에셋은 기본 배율로 내보내고 소스 JSON도 전달한다.
