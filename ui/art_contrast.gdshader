shader_type canvas_item;
render_mode unshaded;

uniform bool compact_view = false;

void fragment() {
	float y = UV.y;
	float opacity = mix(0.37, 0.11, min(y / 0.36, 1.0));
	opacity = mix(opacity, 0.50, clamp((y - 0.36) / 0.25, 0.0, 1.0));
	opacity = mix(opacity, 0.99, clamp((y - 0.61) / 0.39, 0.0, 1.0));
	if (compact_view) {
		opacity = mix(opacity, max(opacity, 0.92), smoothstep(0.28, 0.62, y));
	}
	COLOR = vec4(vec3(0.051, 0.071, 0.059), opacity);
}
