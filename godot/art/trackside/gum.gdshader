shader_type spatial;
render_mode cull_disabled, diffuse_burley;

uniform sampler2D leaves : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform bool moving = true;
uniform float scene_seconds = 0.;
varying float tint;
varying vec3 local_normal;

#include "res://art/monaco/wind.gdshaderinc"

void vertex() {
	vec3 trunk = MODEL_MATRIX[3].xyz;
	tint = fract(sin(dot(trunk.xz, vec2(.75,2.4))) * 481.69);
	if (moving) {
		float sway = smoothstep(2.6,14.,VERTEX.y) * (.17 * gust_at(trunk.xz,scene_seconds)
			+ .027*sin(2.14*scene_seconds + dot(VERTEX,vec3(1.23,.48,1.12))));
		VERTEX.xz += sway * vec2(1.,-.53);
	}
	local_normal = normalize(MODEL_NORMAL_MATRIX * vec3(VERTEX.x, VERTEX.y-7.3, VERTEX.z));
}

void fragment() {
	bool crown = UV.x+UV.y>.0002;
	vec4 leaf = texture(leaves, UV);
	float cut = smoothstep(.001,.011,max(leaf.r,max(leaf.g,leaf.b)));
	ALPHA = crown ? leaf.a*cut : 1.;
	ALPHA_SCISSOR_THRESHOLD = .32;
	if (crown) {
		NORMAL = normalize(mat3(VIEW_MATRIX)*local_normal);
		vec3 hue = mix(vec3(.84,1.06,.93),vec3(1.,1.12,1.35),tint);
		ALBEDO = leaf.rgb * hue * 1.04;
		BACKLIGHT = ALBEDO * .47;
	} else {
		ALBEDO = (OUTPUT_IS_SRGB ? COLOR.rgb : pow(COLOR.rgb,vec3(2.2))) * .91;
	}
	ROUGHNESS = .93;
	SPECULAR = .14;
}
