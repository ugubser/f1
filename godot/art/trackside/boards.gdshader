shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform sampler2D panels : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
}

void fragment() {
	vec3 ink = texture(panels, UV).rgb;
	// Fine streaks and dirt concentrate at the base of each panel.
	vec2 cell = fract(UV * vec2(2.,16.));
	float scuff = fract(sin(dot(floor(world*vec3(8.,110.,8.)), vec3(123.,157.,115.))) * 413.67);
	float near = 1.0 - smoothstep(.01,.10,length(fwidth(world)));
	float base = smoothstep(.64,.98,cell.y);
	ALBEDO = ink * (.95 - .065*base - near*base*.18*scuff);
	ROUGHNESS = .53 + .3*base;
	SPECULAR = .21;
}
