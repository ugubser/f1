shader_type spatial;
render_mode cull_disabled;

// Repeated diamonds follow each bent panel. Fade wires below a pixel.
void fragment() {
	vec2 st = vec2(UV.y, UV.x * 2.32) * 8.0;
	vec2 strand = vec2(st.x + st.y, st.x - st.y);
	vec2 d = abs(fract(strand + 0.5) - 0.5);
	float footprint = max(fwidth(strand.x), fwidth(strand.y));
	float width = min(d.x, d.y);
	if (footprint > 1.18 || width > 0.038 + 0.025 * min(1.0, footprint)) {
		discard;
	}
	ALBEDO = mix(vec3(0.075, 0.085, 0.09), vec3(0.27), step(d.x, d.y));
	METALLIC = 0.68;
	ROUGHNESS = 0.48;
}
