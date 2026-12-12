shader_type spatial;
render_mode cull_disabled;

uniform sampler2D clothing : source_color, filter_linear_mipmap_anisotropic;
uniform bool marshal = false;
uniform bool moving = true;
uniform float scene_seconds = 0.0;
varying vec3 tint;

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz;
	float seed = fract(sin(dot(root.xz, vec2(3.31, 7.17))) * 853.1);
	float phase = seed * 6.283185;
	float torso = smoothstep(0.68, 0.96, VERTEX.y) * (1.0 - smoothstep(1.31, 1.46, VERTEX.y));
	tint = vec3(1.);
	if (!marshal) {
		tint += torso * vec3(0.37 * cos(phase), -0.19, 0.4 * sin(phase));
	}
	if (moving) {
		float t = scene_seconds * (0.83 + seed * 0.48);
		float turn = smoothstep(1.34, 1.57, VERTEX.y) * 0.21 * sin(t * 1.19 + phase);
		mat2 rotation = mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn)));
		VERTEX.xz = rotation * VERTEX.xz;
		NORMAL.xz = rotation * NORMAL.xz;
		VERTEX.xz += smoothstep(0.24, 1.52, VERTEX.y) * vec2(0.036 * sin(t * 1.49 + phase), 0.021 * cos(t + phase));
	}
}

void fragment() {
	ALBEDO = texture(clothing, UV).rgb * tint;
	ROUGHNESS = 0.82;
}
