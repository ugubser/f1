shader_type sky;
uniform bool bay = false;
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
	// Distant windows reflected by glass and bodywork.
	if (AT_CUBEMAP_PASS && !floodlit) {
		float band = max(0.,cos(EYEDIR.x*78.+EYEDIR.z*19.));
		COLOR += pow(band,7.)*horizon*mix(vec3(1.,.38,.19),vec3(.18,.35,.92),amber);
	}
}
