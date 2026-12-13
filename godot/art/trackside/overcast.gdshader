shader_type sky;

// Match the packed Cycles environment. Sample only the sky above the
// photograph's own treeline, leaving the skyline to the terrain survey.
uniform sampler2D sky_map : source_color, filter_linear_mipmap, repeat_enable;

void sky() {
	vec3 ray = normalize(EYEDIR + vec3(0., .20, 0.));
	float u = .5 + atan(ray.z, ray.x + .000001) / TAU;
	float v = .5 - asin(clamp(ray.y, -1., 1.)) / PI;
	vec3 cloud = textureLod(sky_map, vec2(u, v), AT_CUBEMAP_PASS ? 1.5 : 0.).rgb;
	vec3 cool = cloud * vec3(.91, .99, 1.12);
	if (AT_CUBEMAP_PASS) {
		COLOR = cool * .46;
	} else {
		vec3 haze = vec3(.56, .62, .74);
		COLOR = mix(haze, cool * .69, smoothstep(-.04, .12, EYEDIR.y));
	}
}
