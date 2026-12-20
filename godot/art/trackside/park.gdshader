shader_type sky;

// The brightest point in the park panorama is at UV (0.600, 0.404).
// Match it to the key light while preserving the horizon and zenith.
uniform sampler2D sky_map : source_color, filter_linear_mipmap, repeat_enable;
uniform vec3 sun_direction = vec3(-.73, .54, -.42);

uniform float overcast : hint_range(0., 1.) = 0.;
uniform sampler2D rain_sky : source_color, filter_linear_mipmap, repeat_enable;
uniform float cloud_cover = 0.;
uniform float storm = 0.;

void sky() {
	vec2 sun = normalize(sun_direction.xz);
	float tilt = asin(clamp(sun_direction.y, .01, .99));
	float angle = atan(sun.x * EYEDIR.z - sun.y * EYEDIR.x, dot(sun, EYEDIR.xz) + .000001);
	float altitude = asin(clamp(EYEDIR.y, -1., 1.));
	float row = altitude < tilt
		? .5 - .096 * altitude / tilt
		: .404 * (1. - (altitude - tilt) / (PI * .5 - tilt));
	// Keep the photographed treeline out of the visible sky. Away from
	// the sun, lift the cloud band so it sits above the modelled skyline.
	float towards = 1. - smoothstep(.42, 1.24, abs(angle));
	if (!AT_CUBEMAP_PASS) {
		row = mix(.439 - altitude * (.439 / (PI * .5)), row, towards);
	}
	vec3 lit = textureLod(sky_map, vec2(.6 + angle / TAU, row), .64).rgb;
	float h = max(0., EYEDIR.y);
	vec3 haze = mix(vec3(.72, .85, 1.), vec3(.09, .35, .79), pow(h, .43));
	if (AT_CUBEMAP_PASS) {
		COLOR = min(lit, vec3(14.)) * .5;
	} else {
		vec3 daylight = min(lit * 2.2, vec3(5.));
		float clear_sky = (1. - smoothstep(.400, .417, row)) * smoothstep(.01, .19, h);
		float glare = pow(max(0., dot(EYEDIR, normalize(sun_direction))), 14.);
		COLOR = mix(haze, daylight, clear_sky * .69) + vec3(.26, .20, .15) * glare;
		// Preserve the luminance pattern of the cloud banks on grey mornings.
		float tone = dot(COLOR, vec3(.21, .72, .07));
		vec3 cloud = vec3(.78, .81, .86) * (.75 + tone * .64);
		COLOR = mix(COLOR, cloud, overcast);
	}
	if (cloud_cover > 0.) {
		// Blend the overcast panorama into both the visible sky and the
		// radiance map, so a wet road does not reflect a blue sky.
		vec3 ray = normalize(EYEDIR + vec3(0., .20, 0.));
		vec2 uv = vec2(.5 + atan(ray.z, ray.x + .000001) / TAU,
			.5 - asin(clamp(ray.y, -1., 1.)) / PI);
		vec3 bank = textureLod(rain_sky, uv, AT_CUBEMAP_PASS ? 1.5 : 0.).rgb;
		bank = min(bank, vec3(4.)) * vec3(.83, .94, 1.08);
		vec3 low = mix(vec3(.64, .70, .77), bank * .63, smoothstep(-.04, .19, EYEDIR.y));
		vec3 grey = AT_CUBEMAP_PASS ? bank * .48 : low;
		COLOR = mix(COLOR, grey * (1. - .47 * storm), cloud_cover);
	}
}
