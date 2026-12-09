# 로컬 벤더 도구

Pixelbolt 체크아웃이 준비되어 있으면 `vendor/pixelbolt-pixel-art/`에 둔다. 독립 프로젝트에서는 `GAMEDEV_ROOT`를 하네스 루트로 설정하거나 `PIXELBOLT_ROOT`로 체크아웃 위치를 직접 지정한다. 동기화는 스킬과 래퍼를 배포하며 벤더 체크아웃은 이 위치에서 재사용한다.

래퍼는 벤더의 `scripts/pb_query.py` 또는 루트 `pb_query.py`를 찾아 인자를 전달한다. [Pixelbolt 스킬](../core/skills/pipeline/pixelbolt-pixel-art/SKILL.md)
