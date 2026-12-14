shader_type sky;

// Low, dusty December horizon over the west side of Yas Island.
uniform vec3 sun_direction;
uniform float day;
uniform float twilight;

void sky() {
	vec3 ray = normalize(EYEDIR);
	float h = abs(ray.y);
	float dot_sun = clamp(dot(ray, sun_direction), 0., 1.);
	float horizon = exp(-h * 17.);
	vec3 city = mix(vec3(.019,.026,.048), vec3(.11,.062,.037), smoothstep(-.3,1.,ray.z));
	vec3 zenith = mix(vec3(.002,.0045,.014), vec3(.106,.27,.54), day);
	vec3 haze = mix(city,vec3(.77,.73,.71),day);
	float west = pow(dot_sun, 2.);
	vec3 afterglow = mix(vec3(.43,.156,.17),vec3(1.12,.434,.148),west);
	vec3 column = mix(zenith, haze, exp(-h * mix(9.,2.54,day)));
	column += twilight * (afterglow * exp(-h*5.) + vec3(.144,.12,.24)*exp(-h*2.7));
	column += pow(dot_sun, 49.) * vec3(.73,.355,.167) * (.66*day+twilight);
	float disk = smoothstep(.999968,.999993,dot_sun) * smoothstep(-.012,.002,sun_direction.y);
	COLOR = column + vec3(1.,.73,.424) * (AT_CUBEMAP_PASS ? 1.9 : 7.3) * disk;
	COLOR += horizon * (1. - day) * (.004 + .002 * cos(6.*ray.x+7.*ray.z));
}
