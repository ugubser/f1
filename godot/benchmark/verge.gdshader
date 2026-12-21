shader_type spatial;
render_mode cull_disabled, diffuse_burley;

uniform sampler2D grass : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grass_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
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
	ALBEDO = field*(.64+.89*value)*cut;
	vec2 leaf = 2.*texture(grass_normal,uv).rg-1.;
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX)*vec3(-leaf.x,0.,leaf.y)*.54);
	ROUGHNESS = .94;
	SPECULAR = .15;
}
