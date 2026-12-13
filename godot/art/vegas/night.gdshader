shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform sampler2D asphalt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D asphalt_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D asphalt_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float scene_seconds = 0.;
varying vec3 world;

void vertex() {
	if (abs(COLOR.a - .8) < .03) {
		float beat = .5 + .5*cos(VERTEX.z*.116+scene_seconds*2.4);
		float height = .28 + .72*beat*beat;
		VERTEX.y = 14.3 + (VERTEX.y-14.3)*height;
	}
	world = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}

float hash(vec2 p) {
	vec3 v = fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));
	v += dot(v,v.yzx+19.19);
	return fract((v.x+v.y)*v.z);
}

vec3 ribbons(vec2 p, float t) {
	float wave = sin(4.*p.x+5.*p.y+.85*t + 2.4*sin(3.*p.x+6.*p.y-t*.44));
	float curl = sin(10.*p.y - p.x*2. - t*.69);
	float f = .5+.33*wave+.17*curl;
	vec3 rgb = mix(vec3(.014,.002,.217), vec3(.005,.51,1.),smoothstep(.12,.4,f));
	rgb = mix(rgb,vec3(1.,.084,.007),smoothstep(.42,.56,f));
	rgb = mix(rgb,vec3(.67,.008,.43),smoothstep(.63,.87,f));
	return rgb + .86*exp(-abs(f-.46)*44.);
}

void fragment() {
	int finish = int(round(COLOR.a*10.));
	vec3 paint = pow(COLOR.rgb,vec3(2.2));
	float t = scene_seconds;
	float fine = 1.-smoothstep(.015,.145,length(fwidth(world)));
	ALBEDO = paint;
	ROUGHNESS = .74;
	SPECULAR = .24;
	if (finish == 1) {
		vec2 st = world.xz*.29;
		vec3 sample_color = texture(asphalt,st).rgb;
		vec2 bump = texture(asphalt_normal,st).xy*2.-1.;
		float rough = texture(asphalt_rough,st).r;
		float worn = smoothstep(.025,.19,abs(abs(UV.x-.5)-.126));
		ALBEDO = mix(paint,sample_color,.65)*(.86+.13*worn);
		NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX)*vec3(bump.x,0.,bump.y)*.36);
		ROUGHNESS = .33+.24*rough+.09*worn;
		SPECULAR = .32;
	} else if (finish == 2) {
		float ripple = sin(world.z*5.+t*1.7+cos(world.x*3.+t))*.5+.5;
		ALBEDO *= .16;
		ROUGHNESS = .17;
		METALLIC = .64;
		EMISSION = mix(vec3(.04,.14,.29),vec3(.76,.38,.11),sin(world.z*.18)*.5+.5)*pow(ripple,5.);
	} else if (finish == 3 || finish == 4) {
		vec2 pane = floor(vec2((world.x+world.z)*.31,world.y*.29));
		float select = hash(pane);
		METALLIC = .51;
		ROUGHNESS = .19;
		ALBEDO = paint*.31;
		EMISSION = paint*(finish == 4 ? .27+.58*select : .04);
		if (finish == 3 && select>.82 && world.y>14.) {
			EMISSION += vec3(.35,.215,.111)*select;
		}
	} else if (finish == 5 || finish == 6) {
		EMISSION = paint*(finish == 6 ? 7. : 1.97);
	} else if (finish == 7) {
		vec3 direction = normalize(world-vec3(-77.,26.,-1262.));
		vec2 angles = vec2(atan(direction.z,direction.x),asin(clamp(direction.y,-1.,1.)));
		vec3 color = ribbons(angles,t);
		float led = sin(angles.x*2048.)*sin(angles.y*2048.);
		ALBEDO = vec3(.003);
		EMISSION = color*(1.48+led*fine*.29);
	} else if (finish == 8) {
		EMISSION = paint*(.54+hash(floor(world.xy*3.+vec2(0.,t*15.)))*1.4);
	} else if (finish == 9) {
		vec2 uv = vec2(world.z*.067,world.y*.074);
		float line = fract(uv.x-uv.y*.65-t*.28);
		ALBEDO = vec3(.004);
		EMISSION = ribbons(uv, t*1.5)*(.54+.65*step(.2,line)) + .9*step(.973,line);
	} else if (finish == 10) {
		vec2 block = fract(world.xz/vec2(67.,78.));
		vec2 parcel = floor(world.xz/vec2(67.,78.));
		float lane = step(.94,block.x)+step(.95,block.y);
		float dash = step(.78,fract((world.x+world.z)*.084));
		float warm = hash(parcel);
		ALBEDO = paint*(.11+.23*warm);
		EMISSION = vec3(.21,.105,.046)*lane*dash*.39;
	} else {
		ALBEDO *= 1.+.12*hash(floor(world.xz*20.))*fine;
	}
}
