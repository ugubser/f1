shader_type spatial;
render_mode cull_disabled;

uniform sampler2D foliage : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform bool canopy = false;
uniform float scene_seconds = 0.0;
uniform bool moving = true;

#include "res://art/monaco/wind.gdshaderinc"
#include "res://visuals/foliage.gdshaderinc"

void vertex() {
	vec3 outwards = VERTEX - vec3(0.,canopy ? 4.2 : .36,0.);
	branch = branch_light(MODEL_MATRIX[3].xyz, VERTEX, outwards / max(.02, length(outwards)));
	if (moving) {
		vec3 anchor = MODEL_MATRIX[3].xyz;
		float gust = gust_at(anchor.xz, scene_seconds);
		float bend = smoothstep(0.0, canopy ? 4.8 : 0.5, VERTEX.y);
		VERTEX.xz += vec2(0.026, -0.011) * bend * (gust + 0.25 * sin(3.24 * scene_seconds + VERTEX.y * 0.48));
	}
}

void fragment() {
	vec4 sample_color = texture(foliage, UV);
	// The orthographic canopy slices include black cross-sections where the
	// clip plane cut a branch. Let the adjacent slice show through there.
	float visible = canopy ? smoothstep(0.001, 0.009, max(max(sample_color.r, sample_color.g), sample_color.b)) : 1.0;
	ALPHA = sample_color.a * visible;
	ALPHA_SCISSOR_THRESHOLD = canopy ? 0.29 : 0.42;
	ALBEDO = sample_color.rgb * (canopy ? 1.22 : 0.92);
	ROUGHNESS = 0.83;
	SPECULAR = 0.18;
	BACKLIGHT = ALBEDO * 0.32;
	if (detailed) {
		ALBEDO = leaf_tint(ALBEDO,branch,dot(VIEW,NORMAL));
		BACKLIGHT = ALBEDO * vec3(.41,.51,.31) * (.41+.79*branch.y);
		AO = .7+.3*branch.y;
	}
}
