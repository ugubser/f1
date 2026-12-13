shader_type spatial;
render_mode cull_disabled, diffuse_burley;

uniform sampler2D grass : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grass_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
}

void fragment() {
	vec2 uv = world.xz * .29;
	vec2 spun = mat2(vec2(.8, -.6), vec2(.6, .8)) * uv;
	vec3 cover = texture(grass, uv).rgb;
	vec3 clump = texture(grass, spun*.38).rgb;
	vec3 mottled = texture(grass, uv.yx*.065).rgb;
	vec3 tint = OUTPUT_IS_SRGB ? COLOR.rgb : pow(COLOR.rgb, vec3(2.2));
	float lawn = .96 + .037*sin(uv.y * 2. + uv.x * .62);
	float wear = smoothstep(.045,.18,mottled.r);
	vec3 hue = mix(tint*.67, tint*vec3(1.42,1.19,.98),wear);
	// Wide cameras need broad variation after the blade texture mips away.
	float broad = texture(grass, uv.yx * .013).r;
	float patches = smoothstep(.011, .23, broad);
	vec3 overhead = tint * mix(vec3(.42,.56,.61),vec3(1.08,.94,.81),patches);
	float distance_mix = smoothstep(38., 340., length(CAMERA_POSITION_WORLD - world));
	ALBEDO = mix((hue*.47 + cover*.34 + clump*.22)*lawn, overhead, distance_mix);
	vec2 bump = texture(grass_normal,uv).rg * 2. - 1.;
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * vec3(-bump.x,0.,bump.y)*.56);
	ROUGHNESS = .96;
	SPECULAR = .12;
}
