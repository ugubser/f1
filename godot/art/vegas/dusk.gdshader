shader_type sky;
uniform bool bay = false;
uniform float cloud_cover = 0.;
uniform float storm = 0.;
uniform bool floodlit = false;
void sky() {
	float h = abs(EYEDIR.y);
	float horizon = exp(-h*12.);
	float amber = .55+.45*sin(EYEDIR.z*7.+EYEDIR.x*4.);
	vec3 haze = mix(vec3(.039,.026,.062),vec3(.084,.042,.034),amber);
	if (bay) haze = mix(vec3(.013,.038,.091),vec3(.063,.051,.071),amber);
	if (floodlit) {
		// The city is a low warm glow to the south of the circuit.
		float city = smoothstep(.7, 1., EYEDIR.z);
		haze = mix(vec3(.018,.021,.034),vec3(.066,.038,.026),city);
	}
	COLOR = vec3(.0016,.0024,.009) + haze*horizon;
	if (!floodlit && cloud_cover > 0.) {
		// Low cloud catches the city glow above the bay and the Strip.
		float patch = .5 + .5 * sin(EYEDIR.x*13. + 3.*sin(8.*EYEDIR.z) + 22.*h);
		vec3 cloud = mix(vec3(.022,.029,.052), vec3(.077,.071,.078), amber * exp(-h*3.));
		if (!bay) {
			float sector = smoothstep(-.7, .85, EYEDIR.z + .28 * EYEDIR.x);
			cloud = mix(vec3(.026,.021,.057),mix(vec3(.051,.059,.11),vec3(.132,.045,.075),sector), exp(-h * 3.6));
		}
		COLOR = mix(COLOR,cloud * (.84 + .16*patch - .36*storm),cloud_cover);
	}
	// Distant windows reflected by glass and bodywork.
	if (AT_CUBEMAP_PASS && !floodlit) {
		float band = max(0.,cos(EYEDIR.x*78.+EYEDIR.z*19.));
		COLOR += (1.-storm*.7)*pow(band,7.)*horizon*mix(vec3(1.,.38,.19),vec3(.18,.35,.92),amber);
	}
}
