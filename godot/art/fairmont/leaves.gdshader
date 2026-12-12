shader_type spatial;
render_mode cull_disabled;

uniform sampler2D foliage : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform bool canopy = false;
uniform float scene_seconds = 0.0;
uniform bool moving = true;

void vertex() {
	if (moving) {
		vec3 anchor = MODEL_MATRIX[3].xyz;
		float t = scene_seconds + dot(anchor.xz, vec2(-0.097, 0.041));
		float bend = smoothstep(0.0, canopy ? 4.8 : 0.5, VERTEX.y);
		VERTEX.xz += vec2(0.026, -0.011) * bend * sin(1.6 * t + VERTEX.y * 0.48);
	}
}

void fragment() {
	vec4 sample_color = texture(foliage, UV);
	ALPHA = sample_color.a;
	ALPHA_SCISSOR_THRESHOLD = canopy ? 0.29 : 0.42;
	ALBEDO = sample_color.rgb * (canopy ? 1.22 : 0.92);
	ROUGHNESS = 0.83;
	SPECULAR = 0.18;
	BACKLIGHT = ALBEDO * 0.32;
}
