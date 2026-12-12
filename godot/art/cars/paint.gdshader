shader_type spatial;
render_mode cull_disabled;

uniform sampler2D decals : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 compound : source_color = vec3(0.08);
uniform bool stale = false;

uniform bool sf24 = false;
uniform vec3 hub = vec3(0.0);
uniform bool rolling = false;
uniform float spin = 0.0;
varying vec3 local;

void vertex() {
	if (rolling) {
		float c = cos(spin);
		float s = sin(spin);
		mat2 turn = mat2(vec2(c, s), vec2(-s, c));
		VERTEX.xy = turn * VERTEX.xy;
		NORMAL.xy = turn * NORMAL.xy;
		// Keep the load patch under the hub as the sidewall rotates.
		VERTEX.y = max(VERTEX.y, -0.348);
	}
	local = VERTEX + hub;
}

void fragment() {
	vec3 paint = texture(decals, UV).rgb;
	// Same sidewall annulus as public/livery.js, in atlas pixel coordinates.
	float radius = length(UV * vec2(2048.0, 1024.0) - vec2(1576.0, 256.0));
	float aa = clamp(fwidth(radius), 0.6, 10.0);
	float ring = 1.0 - smoothstep(4.0 - aa, 4.0 + aa, abs(radius - 228.0));
	paint = mix(paint, compound, ring) * COLOR.rgb;
	if (sf24 && COLOR.a < 0.75) {
		paint = COLOR.a < 0.25 ? COLOR.rgb : compound;
	}
	ALBEDO = stale ? mix(paint, vec3(0.28), 0.68) : paint;
	ROUGHNESS = 0.46;
	SPECULAR = 0.28;
	if (sf24 && !stale) {
		float axle = local.x > 0.0 ? 1.74 : -1.83;
		float wheel = length(local.xy - vec2(axle, 0.36));
		float width = abs(local.z);
		bool tyre = width > (axle > 0.0 ? 0.67 : 0.59) && wheel < 0.364 && wheel > 0.241;
		bool visor = local.x > -0.175 && local.x < 0.094 && local.y > 0.71 && local.y < 0.84 && width < 0.17;
		float near_detail = 1.0 - smoothstep(0.002, 0.014, length(fwidth(local)));
		if (tyre) {
			float fibres = sin(width * 1182.0 + sin(local.x * 48.0) * 1.8);
			float wear = smoothstep(0.315, 0.357, wheel);
			ALBEDO *= 0.8 + wear * (0.54 + 0.26 * fibres * near_detail);
			ROUGHNESS = 0.73 - wear * 0.19;
			SPECULAR = 0.23;
		} else if (visor) {
			ALBEDO = vec3(0.024, 0.051, 0.096);
			METALLIC = 0.74;
			ROUGHNESS = 0.11;
		} else if (width > 0.997 || (local.x < -2.15 && abs(local.y - 0.5) < 0.095 && width < 0.1)) {
			METALLIC = 0.79;
			ROUGHNESS = 0.26;
		} else if (max(max(paint.r, paint.g), paint.b) < 0.046) {
			vec2 weave = (local.xy + local.z * vec2(0.64, -0.64)) * 940.;
			float thread = sin(weave.x + weave.y) * sin(weave.x - weave.y) * near_detail;
			ALBEDO *= 1.0 + 0.31 * thread;
			ROUGHNESS = 0.37 + 0.085 * thread;
			SPECULAR = 0.40;
		} else {
			ROUGHNESS = 0.27;
			SPECULAR = 0.42;
			CLEARCOAT = 0.54;
			CLEARCOAT_ROUGHNESS = 0.19;
		}
		AO = mix(0.54, 1.0, smoothstep(0.03, 0.33, local.y));
	}
}
