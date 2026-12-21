shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

#include "res://art/cars/reference.gdshaderinc"

uniform sampler2D enamel : source_color, filter_linear_mipmap_anisotropic;
uniform int kind; // 0 = fairing, 1 = shell, 2 = steering wheel
uniform bool night;
uniform float body_water;
uniform bool stale;
uniform bool scarlet;
uniform bool monza;
uniform bool monaco;
uniform int seat = -1;
uniform float pace;
uniform float station;
varying vec3 local;
varying vec3 world;

// The three numbered panels in cockpit.mjs each have a 2x2 grid, in
// catalogue order. Remap their vertices only. Other panels use the full UVs.
vec2 plate(vec2 uv, vec4 rect) {
	vec2 xy = uv * 2048. - rect.xy;
	if (any(lessThan(xy, vec2(-.5))) || any(greaterThan(xy, rect.zw + .5))) return uv;
	// The tapered nose panel is laid out facing the cockpit. Turn only
	// its number towards an observer standing in front of the car.
	if (kind == 0) xy = rect.zw - xy;
	if (seat < 0) return (rect.xy + xy) / 2048.;
	vec2 offset = vec2(float(seat % 2), float(seat / 2)) * rect.zw * .5;
	return (rect.xy + offset + 4. + xy * (.5 - 8. / rect.zw)) / 2048.;
}

void vertex() {
	if (kind == 0) UV = plate(UV, vec4(1532., 1220., 487., 762.));
	if (seat >= 0) {
		if (kind == 1) UV = plate(UV, vec4(12., 1014., 1016., 1016.));
		if (kind == 2) UV = plate(UV, vec4(1426., 661., 610., 329.));
	}
	local = VERTEX;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
}

void fragment() {
	if (hidden_sample(FRAGCOORD.xy)) discard;
	vec3 base = texture(enamel, UV).rgb * COLOR.rgb;
	// The two skins have opposite windings at the folded edge. Illuminate
	// the side of each sheet facing the camera, including the cockpit well.
	if (dot(NORMAL, VIEW) < 0.) NORMAL = -NORMAL;
	float incidence = clamp(dot(VIEW,NORMAL), 0., 1.);
	float rim = pow(1. - incidence, 3.);
	vec3 refl = mat3(INV_VIEW_MATRIX)*reflect(-VIEW,NORMAL);
	float fine = 1.-smoothstep(.001, .003, length(fwidth(local)));
	float dark = 1. - smoothstep(.021, .076, max(max(base.r, base.g), base.b));
	vec2 tow = vec2(local.x+local.z,local.z-local.x+local.y*1.4)*1140.;
	float weave = sin(tow.x)*sin(tow.y)*fine;
	float overhead = smoothstep(-.07,.45,refl.y);
	ALBEDO = base * (1. + dark*.28*weave);
	ROUGHNESS = mix(.29,.405+.05*weave,dark);
	SPECULAR = .33;
	CLEARCOAT = .46;
	CLEARCOAT_ROUGHNESS = .24;
	if (kind == 0) {
		float cavity = 1.-smoothstep(.19,.36,abs(local.z));
		AO = 1.-.72*cavity*(1.-smoothstep(.65,.756,local.y));
		// The silver inset faces back. Tint it with the adjacent bodywork.
		if (abs(local.z) > .46 && local.x < .37 && local.y>.71) {
			float edge = smoothstep(.625,.695,abs(local.z));
			vec3 swatch = scarlet ? vec3(.44,.026,.01) : vec3(.58,.18,.028);
			if (seat >= 0) swatch = textureLod(enamel, vec2(1576., 362.)/2048., 2.).rgb * .62;
			ALBEDO = mix(vec3(.044,.062,.078),swatch,edge);
			METALLIC = .78;
			ROUGHNESS = .14;
		}
	} else if (kind == 1) {
		ROUGHNESS = .196;
		CLEARCOAT = .92;
		CLEARCOAT_ROUGHNESS = .12;
	} else {
		CLEARCOAT = .14;
		ROUGHNESS = .5;
		AO = .68;
		if (abs(local.z) > .12 && COLOR.r > .9 && COLOR.g < .45 && scarlet) {
			ALBEDO = vec3(.77,.018,.012);
		}
		if (local.y > .058 && local.y < .066 && abs(local.z) < .08 && COLOR.r > .8) {
			float n = local.z/.16+.5;
			vec3 bulb = n < .36 ? vec3(.04,1.,.25) : n < .7 ? vec3(1.,.042,.026) : vec3(.23,.39,1.);
			ALBEDO = vec3(.025);
			EMISSION = bulb * smoothstep(n-.04,n+.05,pace) * 1.5;
		}
	}
	ROUGHNESS *= 1. - .23 * body_water;
	CLEARCOAT = min(1., CLEARCOAT + .18 * body_water);
	if (night) {
		// Broken sweeps of the overhead light banks on curved lacquer.
		float high = max(.12,refl.y);
		float axis = station + dot(refl.xz, vec2(3.2, 7.1))/high;
		float pool = pow(max(0.,cos(axis*.49)),17.)*high;
		float bank = .5 + .5*cos(dot(world.xz + refl.xz * 8.2/high,vec2(.32,.14)));
		float lac = kind == 1 ? .29 : kind == 0 ? .126 : .028;
		float aa = 1.-smoothstep(.21,2.5,fwidth(axis));
		EMISSION += vec3(.88,.92,1.) * (lac+.54*rim) * (pool*aa+.34*bank*bank);
	} else {
		float sky = (.32+.68*overhead) * (.72+.28*sin(dot(refl.xz,vec2(4.,7.))));
		float tunnel = monaco ? smoothstep(1440.,1540.,station)*(1.-smoothstep(1796.,1836.,station)) : 0.;
		EMISSION += mix(vec3(.055,.085,.13),vec3(.13,.091,.028),tunnel) * rim*sky;
	}
	if (monza) {
		float sky = (.32+.68*overhead) * (.72+.28*sin(dot(refl.xz,vec2(4.,7.))));
		// A bright slit of sky ahead of the banking, then shade under the deck.
		float opening = smoothstep(3280.,3440.,station)*(1.-smoothstep(3512.,3528.,station));
		float line = 1. - smoothstep(.08,.61,abs(dot(refl.xz, vec2(.66,.75))));
		EMISSION += vec3(.49,.49,.52) * sky * opening * line * (.21+.7*rim);
		float shade = smoothstep(3513.,3529.,station)*(1.-smoothstep(3544.,3552.,station));
		ALBEDO *= 1.-.44*shade;
		EMISSION *= 1.-.8*shade;
	}
	if (stale) {
		ALBEDO = mix(base, vec3(.28), .68);
		EMISSION = vec3(0.);
		CLEARCOAT = 0.;
	}
	reference_tint(ALBEDO, EMISSION);
}
