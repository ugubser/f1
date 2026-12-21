shader_type spatial;
render_mode cull_disabled, diffuse_burley;

uniform sampler2D grass : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grass_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool local_tint;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
}

void fragment() {
	vec2 uv = world.xz*.34;
	vec2 spin = mat2(vec2(.8,-.6),vec2(.6,.8))*uv;
	vec3 blade = texture(grass,uv).rgb;
	vec3 tuft = texture(grass,spin*.38).rgb;
	vec3 cloud = texture(grass,uv.yx*.055).rgb;
	float cut = .95+.05*sin(world.x*1.54+world.z*.129);
	float value = dot(blade+tuft,vec3(.5,1.,.12));
	float patch = smoothstep(.056,.29,cloud.r);
	vec3 field = mix(vec3(.028,.081,.007),vec3(.085,.16,.029),patch);
	// Baked colours distinguish the dry hills, irrigated strips and
	// darker forest verges. Retain those broad patches in overhead views.
	vec3 tint = OUTPUT_IS_SRGB ? COLOR.rgb : pow(COLOR.rgb, vec3(2.2));
	if (local_tint) {
		vec3 soil = tint * mix(vec3(.45,.57,.43),vec3(.91,.91,.72),patch);
		field = mix(field, soil, .73);
	}
	float broad = smoothstep(.011,.23,texture(grass,uv.yx*.013).r);
	vec3 distant = tint * mix(vec3(.42,.56,.61),vec3(1.08,.94,.81),broad);
	float altitude = smoothstep(48.,310.,length(CAMERA_POSITION_WORLD-world));
	ALBEDO = mix(field*(.64+.89*value)*cut,distant,altitude);
	vec2 leaf = 2.*texture(grass_normal,uv).rg-1.;
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX)*vec3(-leaf.x,0.,leaf.y)*.54);
	ROUGHNESS = .94;
	SPECULAR = .15;
}
