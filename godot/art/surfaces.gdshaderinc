float grain(vec3 point) {
	vec3 p = fract(floor(point) * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.x + p.y) * p.z) - 0.5;
}

void fragment() {
	// The vertex alpha channel carries finish IDs. All surfaces remain opaque.
	vec3 paint = COLOR.rgb;
	float glass = step(0.3, COLOR.a) * (1.0 - step(0.7, COLOR.a));
	float bulb = step(0.8, COLOR.a);
	float sky = pow(clamp(1.0 - abs(dot(NORMAL, VIEW)), 0.0, 1.0), 3.0);
	paint = mix(paint, paint * 0.68 + vec3(0.08, 0.13, 0.17) * sky, glass);
	float detail = 1.0 - smoothstep(0.015, 0.095, length(fwidth(world)));
	paint *= 1.0 + (1.0 - glass) * grain(world * 24.0) * 0.12 * detail;
	ALBEDO = OUTPUT_IS_SRGB ? paint : pow(paint, vec3(2.2));
	ROUGHNESS = mix(0.88, 0.24, glass);
	SPECULAR = mix(0.15, 0.2, glass);
	EMISSION = vec3(1.0, 0.76, 0.41) * bulb * 3.0;
	// Scuffs and dark seams along the removable concrete barriers.
	if (bulb < 0.5 && glass < 0.5 && abs((INV_VIEW_MATRIX * vec4(NORMAL, 0.)).y) < 0.24) {
		float grit = grain(world * vec3(4.0, 38.0, 4.0));
		ALBEDO *= 1.0 - detail * max(0.0, grit - 0.1) * 0.49;
	}
}
