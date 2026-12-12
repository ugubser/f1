shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform sampler2D asphalt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D asphalt_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D asphalt_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D plaster : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D plaster_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D plaster_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D blocks : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D paving : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D brick : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D gravel : source_color, filter_linear_mipmap_anisotropic;
varying vec3 world;
varying vec3 axis;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	axis = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 tint = OUTPUT_IS_SRGB ? COLOR.rgb : pow(COLOR.rgb, vec3(2.2));
	vec3 n = normalize(axis) * (FRONT_FACING ? 1.0 : -1.0);
	vec3 tangent = normalize(cross(abs(n.y) > 0.88 ? vec3(0.,0.,1.) : vec3(0.,1.,0.), n));
	vec3 up = cross(n, tangent);
	// Anchor mapping to world coordinates so adjacent slabs share the same pattern.
	vec2 wall = vec2(abs(n.x) > abs(n.z) ? -world.z : world.x, world.y);
	vec2 uv = (abs(n.y) > 0.88 ? world.xz : wall) * 0.33;
	vec2 bump = vec2(0.);
	if (COLOR.a < 0.15) {
		uv = world.xz * 0.31;
		vec2 turned = mat2(vec2(0.8, -0.6), vec2(0.6, 0.8)) * uv * 0.72;
		vec3 stone = mix(texture(asphalt, uv).rgb, texture(asphalt, turned).rgb, 0.49);
		vec3 mottling = texture(asphalt, uv.yx * 0.234).rgb;
		// Two broad contact bands through the apex, fading along both approaches.
		vec2 delta = world.xz - vec2(191.3, -107.5);
		float r = length(delta);
		float line = 1.0 - smoothstep(0.1, 1.02, abs(abs(r - 9.65) - 0.89));
		line *= smoothstep(-4.0, 5.0, delta.y + delta.x * 0.44);
		float wear = line * clamp(0.48 + mottling.r * 3.0, 0.0, 1.0);
		ALBEDO = (stone * 0.45 + mottling * 0.16 + tint * 0.35) * (1.0 - 0.23 * wear);
		ROUGHNESS = clamp(texture(asphalt_rough, uv).r * 0.65 + 0.3 - wear * 0.17, 0.46, 0.98);
		bump = (texture(asphalt_normal, uv).rg * 2.0 - 1.0) * vec2(-0.46, 0.46);
	} else if (COLOR.a < 0.3) {
		ALBEDO = tint * (0.31 + texture(plaster, uv).rgb * 0.92);
		ROUGHNESS = 0.42 + texture(plaster_rough, uv).r * 0.55;
		bump = (texture(plaster_normal, uv).rg * 2.0 - 1.0) * 0.41;
	} else if (COLOR.a < 0.60) {
		if (COLOR.a < 0.375) {
			ALBEDO = texture(blocks, uv * 0.85).rgb * 1.1;
		} else if (COLOR.a < 0.425) {
			ALBEDO = texture(paving, uv).rgb * 0.86;
		} else if (COLOR.a < 0.475) {
			ALBEDO = texture(brick, uv * 2.0).rgb;
		} else if (COLOR.a < 0.525) {
			ALBEDO = texture(gravel, world.xz * 0.94).rgb * 1.2;
		} else {
			float wear = texture(asphalt_rough, world.xz * 0.72).r;
			ALBEDO = tint * (0.45 + 0.68 * wear);
		}
		ROUGHNESS = 0.84;
	} else {
		ALBEDO = tint;
		METALLIC = 0.68;
		ROUGHNESS = 0.32;
	}
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * (tangent * bump.x + up * bump.y));
}
