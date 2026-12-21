// Use the same screen-door mask across every shell, wheel and cockpit mesh.
// Sorting overlapping transparent parts separately exposes the undertray.
instance uniform float ghost_fade = 0.0;
instance uniform bool reference_car = false;

bool hidden_sample(vec2 pixel) {
	return ghost_fade > 0.0 && fract(52.982 * fract(dot(floor(pixel), vec2(0.06711, 0.005837)))) < ghost_fade;
}

void reference_tint(inout vec3 paint, inout vec3 light) {
	if (reference_car) {
		paint = mix(paint, vec3(0.15, 0.62, 1.0), 0.55);
		light += vec3(0.03, 0.14, 0.24);
	}
}
