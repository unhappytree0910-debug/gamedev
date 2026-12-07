# 이미지 생성 프롬프트

## Track A · 48–128픽셀

> Draw one [subject], [view and direction], with [silhouette and identifying features]. Use a bold, even black outline and two to three flat cel-shading steps per material. Follow this palette: [colors]. Keep the feet visible with generous gutters on all sides. Use a featureless pure #FF00FF backdrop. No text, marks, floor shadow, gradients or glow.

기준 캐릭터에서 실루엣, 비율과 팔레트를 승인한다. 애니메이션에는 `canonical-base.png`를 참조하고, 오른쪽 방향을 유지한다.

> Use the reference character's exact proportions, features, materials, outline and colors. Draw [count] distinct poses in a [row and column layout]. Change only the pose for [action]. Show [anticipation / action / follow-through]. Keep scale, camera and ground line consistent. Separate each pose with a clear #FF00FF gutter; no overlapping silhouettes or separate labels.

## Track B · 16–32픽셀

> Draw one [subject] as upscaled, chunky pseudo pixel art. Use large square blocks on one regular orthogonal grid with [colors], flat regions, a recognizable silhouette and minimal interior detail. Keep block edges hard. Use a uniform #FF00FF backdrop and wide gutters. No antialiasing, texture, dithering or shadows.

타일은 반복 방향과 맞닿는 모서리를 명시한다. 아이콘은 작은 크기에서 기능을 설명하는 특징 하나를 먼저 정한다.

## 비픽셀 고해상도 원화

> Create a high-resolution [title key art / background / portrait / UI frame] for [genre and purpose], in [aspect ratio]. Place [focal subject] in [region], with negative space at [UI region]. Use [lighting], [material detail] and [palette] to establish [mood]. Keep the [focal silhouette / typography-safe area / frame interior] clearly readable. [Describe transparent surroundings or an opaque continuous background.]

배경이 투명해야 하면 `hq-direct --transparent`를 사용한다. 배경 일러스트와 키아트는 기본 불투명 모드를 사용한다. 저장된 응답 이미지는 그 해상도와 알파를 유지한다.
