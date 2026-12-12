shader_type spatial;
render_mode cull_disabled;

uniform sampler2D decals : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 compound : source_color = vec3(0.08);
uniform bool stale = false;

void fragment() {
	vec3 paint = texture(decals, UV).rgb;
	// Same sidewall annulus as public/livery.js, in atlas pixel coordinates.
	float radius = length(UV * vec2(2048.0, 1024.0) - vec2(1576.0, 256.0));
	float aa = clamp(fwidth(radius), 0.6, 10.0);
	float ring = 1.0 - smoothstep(4.0 - aa, 4.0 + aa, abs(radius - 228.0));
	paint = mix(paint, compound, ring) * COLOR.rgb;
	ALBEDO = stale ? mix(paint, vec3(0.28), 0.68) : paint;
	ROUGHNESS = 0.46;
	SPECULAR = 0.28;
}
