// Shared finish on the road tag only. The baked ribbon spans 0..1 across
// the road and one UV unit per surveyed station along it. The profile is
// fetched in the vertex stage so its cost is independent of screen size.
uniform int road_style = 0;
uniform sampler2D road_profile : filter_nearest, repeat_disable;
uniform sampler2D asphalt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D asphalt_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D asphalt_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D aggregate : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 ribbon;

// See Finish in visuals/surface.gd. Style zero keeps the original A/B baseline.
const int MONZA = 1;
const int MONACO = 2;
const int SINGAPORE = 3;
const int PARK = 4;
const int STREET = 5;
const int FLOODLIT = 6;
const int STRIP = 7;
const int BAKU = 8;
const int MIAMI = 9;

vec3 surface_profile(vec2 uv, vec3 position, float tag) {
	if (road_style == 0 || abs(tag - .1) > .01) return vec3(0.);
	int count = textureSize(road_profile, 0).x;
	int station = int(round(uv.y)) % max(count, 1);
	vec4 row = texelFetch(road_profile, ivec2(station, 0), 0);
	// A pit section can have the same UVs as the racing surface but is
	// physically far from that station. Suppress the fan and grid there.
	float on_track = 1. - smoothstep(14., 20., length(position.xz - row.xy));
	if (road_style == BAKU || road_style == MIAMI) {
		// Both circuits narrow on alternating sides. Keep the tyre marks
		// and start boxes on the surveyed line as the two margins change.
		vec2 ahead = texelFetch(road_profile,ivec2((station+2)%count,0),0).xy;
		vec2 back = texelFetch(road_profile,ivec2((station+count-2)%count,0),0).xy;
		vec2 dir = normalize(ahead-back);
		float across = dot(position.xz-row.xy,vec2(-dir.y,dir.x));
		return vec3(across,row.w,on_track);
	}
	return vec3(row.zw, on_track);
}

// Solve the UV Jacobian for world metres per lateral unit. This includes
// subdivisions of banked roads, even where a turn opens onto a wider straight.
float road_width(vec2 uv, vec3 position) {
	vec2 dx = dFdx(uv), dy = dFdy(uv);
	float det = abs(dx.x * dy.y - dx.y * dy.x);
	vec3 span = dFdx(position) * dy.y - dFdy(position) * dx.y;
	return clamp(length(span) / max(1e-10, det), 5., 28.);
}

float band(float d, float radius, float pixel) {
	float w = max(.002, pixel*.61);
	return (1.-smoothstep(max(0.,radius-w),radius+w,abs(d))) * min(1.,radius/w);
}

float between(float s, float a, float b, float feather) {
	return smoothstep(a-feather, a, s)*(1.-smoothstep(b,b+feather,s));
}

// Singapore's stagger and pole side are those of the painted grid.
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

float deposit(float x, float s, float pixel, float grit, float lane, float hand_fitted) {
	// Vary the point of turn-in while keeping the two contact patches
	// 1.65 metres apart. Use the filmed lines only in the fitted corners.
	float strength = 0.;
	for (int j=0; j<6; j++) {
		float n = float(j);
		float offset = (n-2.5)*.36 + .22*sin(.059*s+n*2.3);
		float weight = .62+.29*sin(s*.11 + n*6.81)+.09*cos(s*.53+n*2.);
		float fit = 0.;
		if (road_style == SINGAPORE) {
			fit = 1.24 - 3.85*smoothstep(2873.+n*9.1,2942.+n*2.,s);
			fit += .51*sin(.072*s+2.19*n)+.05*sin(.31*s+6.*n);
			fit *= 1.-smoothstep(2941.,2966.,s);
		} else if (road_style == MONZA) {
			fit = -3.5+6.3*smoothstep(804.+n*5.,886.,s);
		} else if (road_style == MONACO) {
			fit = 1.64-3.16*smoothstep(1173.+n*3.,1211.,s);
		}
		offset += mix(lane, fit, hand_fitted);
		float d = abs(x-offset)-.825;
		float sweep = band(d, .127+.041*sin(n*3.), pixel+.06);
		float feather = band(d, .254, pixel+.17);
		strength += (.68*sweep+.32*feather)*weight*(.75+.25*sin(s*.25+n*2.));
	}
	return min(1.32,strength)*(.74+.26*grit);
}

struct Pavement {
	vec3 paint;
	vec3 glow;
	vec2 bump;
	float roughness;
	float specular;
	float wear;
	float stain;
	float fine;
};

Pavement road_finish(vec2 uv, vec3 position, vec3 gain) {
	float s = uv.y;
	float fit = 0.;
	float width = road_width(uv, position);
	if (road_style == MONZA) fit = between(s, 630., 956., 92.);
	if (road_style == MONACO) fit = between(s, 1110., 1220., 42.);
	if (road_style == SINGAPORE) fit = between(s, 2770., 2960., 42.);
	float main = ribbon.z;
	fit *= main;
	float fitted_width = road_style == SINGAPORE ? 10.6 : road_style == MONACO ? 10.1 : 12.8;
	width = mix(width, fitted_width, fit);
	float x = (uv.x-.5) * width;
	vec2 st = position.xz * .274;
	vec2 across = mat2(vec2(.74,-.67),vec2(.67,.74))*st;
	// Differentiate the interpolated coordinate, never the derivative used
	// to recover the width. Keep distant lines below the subpixel limit.
	float pixel = fwidth(uv.x)*width;
	float rough = texture(asphalt_rough,st).r;
	vec3 chip = mix(texture(asphalt,st).rgb,texture(asphalt,across*.57).rgb,.47);
	float raw = dot(chip,vec3(2.3,5.5,1.2));
	float stain = texture(asphalt_rough, st*.096).r;
	float fine = 1.-smoothstep(.019,.172,length(fwidth(position)));
	vec2 bump = texture(asphalt_normal, st).xy*2.-1.;
	// The diffuse map averages .22 in linear light, the coarser mix
	// .11. Centre both before applying the fitted brightness so the
	// lighter chips survive filtering instead of clipping together.
	float granules = texture(aggregate,across*.87).g - .11;
	float patches = clamp(texture(aggregate,st.yx*.091).g - .11, -.088, .145);
	float grit = clamp(1.47 + .69*(raw-2.05) + 1.68*granules, .37, 2.64);
	float stone = clamp(1.38 + .53*(grit-1.47) + 1.78*patches, .67, 2.26);
	stain = clamp(stain + .71*patches, .45, 1.);
	rough = clamp(rough-.6*granules-.34*patches,.52,1.);
	bump *= 1.43;
	float joint = band(abs(x-.24)-2.17,.026,pixel);
	float drift = .026*sin(s*.092)+.035*cos(s*.029);
	float lane = ribbon.x * width * main;
	if (road_style == BAKU || road_style == MIAMI) lane = (x-ribbon.x)*main;
	float mist = max(0.,1.-.46*abs(x-1.4*drift-lane));
	float track = deposit(x+drift,s,pixel,grit,lane,fit);
	float stress = ribbon.y * main * (1.-fit);
	float wear = 0.;
	vec3 colour = vec3(0.);
	vec3 glow = vec3(0.);
	float micro = 0.;
	float shine = .28;
	if (road_style == SINGAPORE) {
		float bridge = between(s,2780.,2871.,11.) * main;
		float stop = between(s,2876.,2944.,36.) * main;
		float landing = between(s,4528.,4676.,33.) * main;
		float apron = 1.-smoothstep(.14,.44,abs(uv.x-.49));
		float split = band(mod(s+2.,17.3)-8.65,.038,fwidth(s));
		float plate = .5+.5*cos(floor((s+2.)/17.3)*21.7+floor(3.*uv.x)*14.);
		float wave = .5+.5*cos(.34907*s);
		wear = max(main * launches(uv,grit),track * (.09 + .42*stop + .23*landing + .19*stress));
		float join = 1.-.19*split-.11*joint;
		float truss = 1.-bridge*(.11+.22*pow(wave,4.)+.33*smoothstep(.47,.93,uv.x));
		colour = vec3(.109,.114,.117) * stone * join * truss * (.89+.084*plate+.04*apron);
		colour *= .78-.44*stop-.26*bridge-.08*landing;
		micro = .47+.23*rough-.09*wear;
		shine = .33;
	} else if (road_style == MIAMI) {
		// The Gardens surface is pale and coarse. Follow the surveyed
		// line through the two narrow apexes, away from the painted run-off.
		float line = x-lane;
		float stops = max(between(s,244.,327.,17.),between(s,1418.,1514.,24.));
		stops = max(stops,max(between(s,2922.,3035.,18.),between(s,4661.,4792.,18.)));
		float ramp = max(between(s,3331.,3381.,12.),between(s,3454.,3492.,6.));
		float feather = band(abs(line+.22*sin(s*.138))-.82,.166,pixel+.067);
		float lockup = band(line+.94+.34*cos(.114*s),.147,pixel+.035);
		lockup *= max(between(s,2985.,3013.,3.),between(s,4730.,4769.,5.));
		// Twenty alternating boxes at 8 m intervals across the UV seam.
		float grid = mod(89.-s+2675.,5350.)-2675.;
		float row = floor(grid/8.);
		float launch = band(abs(line+2.75*(1.-2.*mod(row,2.)))-.82,.166,pixel);
		launch *= step(0.,row)*step(row,19.)*between(grid-row*8.,.82,3.67,.58);
		wear = track*(.099+.153*stress+.098*stops+.126*ramp);
		wear += main*(.23*feather*max(stops,ramp)+.35*lockup+.29*launch)*min(1.2,grit*.68);
		float edge = smoothstep(.34,.50,abs(uv.x-.5));
		float joins = band(abs(line+.12)-2.45,.029,pixel);
		float mixdown = .98+.21*(grit-1.)+.154*(stain-.56)-.094*joins+.081*edge;
		colour = gain * vec3(.11,.106,.097) * stone * mixdown;
		micro = .51+.24*rough-.165*wear-.042*mist;
		shine = .29;
	} else if (road_style == BAKU) {
		float old_town = between(s,2330.,2980.,32.)*main;
		float heavy = max(between(s,173.,269.,27.), between(s,1373.,1475.,30.));
		heavy = max(heavy,max(between(s,3625.,3693.,22.),between(s,3986.,4053.,24.)));
		float stop = max(heavy,max(between(s,2416.,2480.,14.),between(s,2642.,2680.,11.)));
		float sweep = band(abs(x-lane+.19*sin(s*.162))-.82,.154,pixel+.067);
		float skid = band(x-lane-.872+.76*sin(s*.071+.53),.139,pixel+.035);
		float lockup = max(between(s,2462.,2475.,2.),between(s,3666.,3683.,3.));
		wear = track*(.128+.203*stress+.062*old_town+.098*stop);
		wear += main*(.21*stop*sweep+.39*skid*lockup)*clamp(grit*.67,.52,1.18);
		// Two staggered files straddle the lap seam, from pole at +66.
		float grid = mod(66.-s+2981.,5962.)-2981.;
		float row = floor(grid/8.);
		float d = grid-row*8.;
		float launch = abs(ribbon.x-2.75*(1.-2.*mod(row,2.))+.036*d+.063*sin(row))-.81;
		float patch = band(launch,.17,pixel)*between(d,.52,3.36+.35*cos(row),.21);
		wear += main*patch*step(0.,row)*step(row,19.)*(.26+.068*grit);
		wear = min(.76,wear);
		float channel = band(abs(x)-.5*width+.39,.129,pixel);
		float crack = band(x+2.23+.14*sin(.14*s)+.15*(stain-.67),.022,pixel);
		float joint_s = s+.27*x+.32*stain;
		float splice = band(mod(joint_s,31.4)-15.7,.032,fwidth(uv.y));
		float panel = cos(17.93*floor(joint_s/31.4+.5)+4.16*floor((x+.48)/3.31));
		colour = gain*mix(vec3(.101,.103,.106),vec3(.121,.12,.113),old_town);
		colour *= stone * (.925+panel*.044-.16*splice-.19*crack-.18*channel-.081*joint);
		colour *= clamp(1.+.19*(grit-1.47)+.44*patches,.75,1.31);
		micro = .45+.33*rough-.154*wear-.061*mist;
		shine = .265;
	} else if (road_style == MONACO) {
		float gallery = between(s,1526.,1792.,65.) * main;
		float closed = between(s,1612.,1788.,42.) * main;
		float shade = between(s,1126.,1188.,17.) * main;
		float street_joint = band(mod(s,11.8)-5.9,.027,fwidth(s));
		wear = track*(.037 + .203*between(s,1162.,1213.,27.) + .17*stress);
		float repairs = 1.-.16*joint-.13*street_joint+.08*cos(3.*stain+floor(s/11.8));
		vec3 tarmac = mix(vec3(.077,.082,.096),vec3(.075,.092,.139),shade);
		colour = mix(tarmac,vec3(.033,.039,.015),gallery) * stone * repairs;
		micro = .49+.33*rough-.094*wear;
		float lamps = .5+.5*cos(.62832*(s-1449.));
		glow = closed * vec3(.005,.007,.001)*(.56+.44*lamps);
		glow += shade*vec3(.035,.035,.048)*stone;
	} else if (road_style == MONZA) {
		float turn = between(s,798.,894.,47.) * main;
		float park = between(s,3000.,3896.,45.) * main;
		wear = track * (.062+.13*turn+.155*stress);
		float strip = .965+.035*cos(floor(x/3.22+.42)*12.1)-.105*joint;
		float scatter = clamp(1.115+.16*(grit-1.47)+.16*(stain-.93),.83,1.41);
		colour = mix(vec3(.020,.033,.054),vec3(.039,.046,.052),park)*stone*strip*scatter;
		colour *= 1.-.68*between(s,3526.,3547.,7.)*main;
		micro = .45+.31*rough-.065*mist;
		shine = .24;
	} else {
		bool street = road_style == STREET || road_style == STRIP;
		bool lamps = road_style == FLOODLIT || road_style == STRIP;
		float pitch = street ? 18.6 : 36.4;
		float span = mod(s+4., pitch);
		float piece = floor((s+4.)/pitch);
		float seam = band(span-pitch*.5,.029,fwidth(s));
		float patch = .5+.5*cos(piece * 8.83 + floor((x+.17)/3.65)*12.27);
		float strip = 1.-.096*joint;
		if (street) strip *= .90+.11*patch-.135*seam;
		else strip *= .975+.032*patch;
		float polish = .91+.24*(grit-.88)+.18*(stain-.52);
		wear = track * (.069+stress*(lamps ? .35 : .245));
		if (lamps) {
			colour = road_style == STRIP ? vec3(.042,.043,.052) : vec3(.036,.038,.042);
			micro = (street ? .314 : .43) + .25*rough - .134*wear;
			shine = .32;
		} else {
			// Preserve the individual asphalt tint from the circuit survey.
			colour = gain * (street ? vec3(.084,.09,.107) : vec3(.078,.089,.103));
			micro = .49+.26*rough-.13*wear-.03*mist;
			shine = .26;
		}
		colour *= stone * strip * polish;
	}
	return Pavement(colour*(1.-wear),glow,bump*(.20+.135*fine),micro,shine,wear,stain,fine);
}
