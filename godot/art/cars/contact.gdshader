shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;

void fragment() {
	// Soft occlusion under the floor and the four tyre contact patches.
	vec2 p = (UV - 0.5) * vec2(6.4, 2.8);
	vec2 wheel = (abs(p + vec2(0.045, 0.0)) - vec2(1.785, 0.81)) / vec2(0.42, 0.32);
	float patch = 1.0 - smoothstep(0.25, 1.0, length(wheel));
	float floor_shadow = 1.0 - smoothstep(0.54, 1.0, length((p + vec2(0.32, 0.0)) / vec2(2.79, 1.19)));
	ALBEDO = vec3(0.003, 0.004, 0.008);
	ALPHA = max(patch * 0.83, floor_shadow * 0.69);
}
