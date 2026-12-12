shader_type sky;

uniform sampler2D courtyard : source_color, filter_linear_mipmap, repeat_enable;
void sky() {
	// Only the light probe sees the HDR courtyard. Keep the Riviera skyline unobstructed.
	if (AT_CUBEMAP_PASS) {
		COLOR = min(texture(courtyard, SKY_COORDS).rgb, vec3(12.)) * 0.55;
	} else {
		float h = pow(max(EYEDIR.y, 0.0), 0.48);
		COLOR = mix(vec3(0.76, 0.88, 1.0), vec3(0.068, 0.27, 0.63), h);
	}
}
