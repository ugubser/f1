shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

// Use the baked road coordinates for paint and rubber. Use *world metres*
// for stone so a turn never stretches the aggregate on the outside edge.
uniform sampler2D asphalt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D asphalt_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D asphalt_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool street = false;
uniform bool night = false;
uniform sampler2D track_water : filter_linear, repeat_enable;
uniform vec4 water_uv = vec4(0.);
uniform float water_time = 0.;
uniform sampler2D overcast : filter_linear_mipmap, repeat_enable;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
}

float band(float d, float radius, float pixel) {
	float w = max(.002, pixel*.61);
	return (1.-smoothstep(max(0.,radius-w),radius+w,abs(d))) * min(1.,radius/w);
}

float between(float s, float a, float b, float feather) {
	return smoothstep(a-feather, a, s)*(1.-smoothstep(b,b+feather,s));
}

// The 20 standing-start boxes straddle the line. Use the same stagger
// and pole side as the painted grid in blender/studies/singapore.py.
float launches(vec2 uv, float grit) {
	float s = mod(60. - uv.y + 2432.,4864.) - 2432.;
	float row = floor(s/8.);
	float dist = s - row*8.;
	float lane = (uv.x-.5)*13.2 - 2.75*(1.-2.*mod(row,2.));
	float x = abs(lane+.029*sin(row*4.34)+.024*dist)-.81;
	float patch = band(x,.168,fwidth(lane));
	float end = 3.32+.34*sin(row*2.);
	return patch * step(0.,row) * step(row,19.) * between(dist,.37,end,.14)
		* smoothstep(.27,2.6,dist) * (.33+.10*grit);
}

float deposit(float x, float s, float pixel, float grit) {
	// Some drivers stay wide longer, others cut across the fan earlier.
	// Each pair of contact patches stays 1.65 m apart through the turn.
	float strength = 0.;
	for (int j=0; j<6; j++) {
		float n = float(j);
		float offset = (n-2.5)*.36 + .22*sin(.059*s+n*2.3);
		float weight = .62+.29*sin(s*.11 + n*6.81)+.09*cos(s*.53+n*2.);
		if (night) {
			offset += 1.24 - 3.85*smoothstep(2873.+n*9.1,2942.+n*2.,s);
			offset += .51*sin(.072*s+2.19*n)+.05*sin(.31*s+6.*n);
			offset *= 1.-smoothstep(2941.,2966.,s);
		} else if (!street) {
			offset += -3.5+6.3*smoothstep(804.+n*5.,886.,s);
		} else {
			offset += 1.64-3.16*smoothstep(1173.+n*3.,1211.,s);
		}
		float d = abs(x-offset)-.825;
		float sweep = band(d, .127+.041*sin(n*3.), pixel+.06);
		float feather = band(d, .254, pixel+.17);
		strength += (.68*sweep+.32*feather)*weight*(.75+.25*sin(s*.25+n*2.));
	}
	return min(1.32,strength)*(.74+.26*grit);
}

void fragment() {
	float s = UV.y;
	float x = (UV.x-.5) * (night ? 10.6 : street ? 10.1 : 12.8);
	vec2 st = world.xz * .274;
	vec2 across = mat2(vec2(.74,-.67),vec2(.67,.74))*st;
	float pixel = fwidth(x);
	float footprint = length(fwidth(world));
	float rough = texture(asphalt_rough,st).r;
	vec3 chip = mix(texture(asphalt, st).rgb,texture(asphalt,across*.57).rgb,.47);
	float grit = clamp(dot(chip,vec3(2.3,5.5,1.2)),.22,1.52);
	float stain = texture(asphalt_rough, st*.096).r;
	float fine = 1.-smoothstep(.019,.172,footprint);
	float stone = clamp(.37+.52*grit+.32*rough+.08*stain, .56,1.38);
	vec2 bump = texture(asphalt_normal, st).xy*2.-1.;
	float joint = band(abs(x-.24)-2.17,.026,pixel);
	float drift = .026*sin(s*.092)+.035*cos(s*.029);
	float mist = max(0.,1.-.46*abs(x-1.4*drift));
	float track = deposit(x+drift,s,pixel,grit);
	float wear = 0.;
	SPECULAR = .28;
	if (night) {
		float bridge = between(s,2780.,2871.,11.);
		float stop = between(s,2876.,2944.,36.);
		float landing = between(s,4528.,4676.,33.);
		float apron = 1.-smoothstep(.14,.44,abs(UV.x-.49));
		// The reflective patches and seams finish at the bridge abutments.
		float split = band(mod(s+2.,17.3)-8.65,.038,fwidth(s));
		float plate = .5+.5*cos(floor((s+2.)/17.3)*21.7+floor(3.*UV.x)*14.);
		float wave = .5+.5*cos(.34907*s);
		wear = max(launches(UV,grit),track * (.09 + .42*stop + .23*landing));
		float join = 1.-.19*split-.11*joint;
		float truss = 1.-bridge*(.11+.22*pow(wave,4.)+.33*smoothstep(.47,.93,UV.x));
		ALBEDO = vec3(.109,.114,.117) * stone * join * truss * (.89+.084*plate+.04*apron);
		ALBEDO *= .78-.44*stop-.26*bridge-.08*landing;
		ROUGHNESS = .47+.23*rough-.09*wear;
		SPECULAR = .33;
	} else if (street) {
		float gallery = between(s,1526.,1792.,65.);
		float closed = between(s,1612.,1788.,42.);
		float shade = between(s,1126.,1188.,17.);
		float street_joint = band(mod(s,11.8)-5.9,.027,fwidth(s));
		wear = track*(.037 + .203*between(s,1162.,1213.,27.));
		float repairs = 1.-.16*joint-.13*street_joint+.08*cos(3.*stain+floor(s/11.8));
		vec3 tarmac = mix(vec3(.078,.085,.11),vec3(.075,.092,.139),shade);
		ALBEDO = mix(tarmac,vec3(.039,.046,.019),gallery) * stone * repairs;
		ROUGHNESS = .49+.33*rough-.094*wear;
		float lamps = .5+.5*cos(.62832*(s-1449.));
		EMISSION = closed * vec3(.005,.007,.001)*(.56+.44*lamps);
		EMISSION += shade*vec3(.029,.031,.045)*stone;
	} else {
		// Monza's new surface is much more uniform than the city streets.
		float turn = between(s,798.,894.,47.);
		float park = between(s,3000.,3896.,45.);
		wear = track * (.02+.13*turn);
		float strip = .965+.035*cos(floor(x/3.22+.42)*12.1)-.105*joint;
		float scatter = .79 + .39*(grit-.95) + .32*(stain-.62);
		ALBEDO = mix(vec3(.020,.033,.054),vec3(.039,.046,.052),park)*stone*strip*scatter;
		ALBEDO *= 1.-.68*between(s,3526.,3547.,7.);
		ROUGHNESS = .45+.31*rough-.065*mist;
		SPECULAR = .24;
	}
	ALBEDO *= 1.-wear;
	bump *= .20+.135*fine;
	if (water_uv.x>0.) {
		float depth = texture(track_water, UV*water_uv.xz+water_uv.yw).r;
		float wheel = band(abs(x+3.61)-.83,.32,pixel+.16);
		float film = smoothstep(.14,.6,depth+.92*(stain-.64)-.095*wheel);
		float ripple = (texture(asphalt_rough,world.xz*.83+water_time*.16).r-.66)*fine;
		bump *= .093+.08*film;
		vec3 ray = reflect(mat3(INV_VIEW_MATRIX)*(-VIEW),normalize(vec3(bump.x,1.,bump.y)));
		vec2 sky = vec2(.5 + atan(ray.z,ray.x+.00001)/TAU, .5-asin(clamp(ray.y+.16,-1.,1.))/PI);
		vec3 cloud = min(textureLod(overcast,sky,2.2).rgb,vec3(1.4));
		float glint = .32+.68*pow(1.-clamp(ray.y,0.,1.),3.);
		// Reflected sky behind the screen-space return. Water preferentially
		// remains at the edges of the cleared lines and in low patches.
		EMISSION = (vec3(.005,.01,.014)+.057*cloud)*glint*(.28+1.34*film+.31*ripple);
		ALBEDO *= .54-.17*film;
		ROUGHNESS = mix(.288,.104,film);
		SPECULAR = .36;
	}
	NORMAL = normalize(NORMAL+mat3(VIEW_MATRIX)*vec3(-bump.x,0.,bump.y));
}
