shader_type spatial;
render_mode cull_disabled;

uniform float scene_seconds = 0.0;
uniform bool lake = false;
uniform bool caspian = false;
varying vec2 p;

#include "res://art/monaco/wind.gdshaderinc"

void vertex() {
	p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

float hash(vec2 uv) {
	vec3 h = fract(vec3(uv.xyx) * vec3(0.1031, 0.1030, 0.0973));
	h += dot(h, h.yzx + 33.33);
	return fract((h.x + h.y) * h.z);
}

float swell(vec2 coords) {
	vec2 cell = floor(coords);
	vec2 f = smoothstep(vec2(0.0), vec2(1.0), fract(coords));
	return mix(mix(hash(cell), hash(cell + vec2(1, 0)), f.x),
		mix(hash(cell + vec2(0, 1)), hash(cell + vec2(1)), f.x), f.y);
}

void fragment() {
	// Two irregular trains of ripples. Reduce high frequencies at a distance.
	float a = swell(p * vec2(0.45, 1.8) + vec2(scene_seconds * 0.47, scene_seconds * 0.74));
	float b = swell(p * vec2(1.2, 3.7) - vec2(scene_seconds * 0.4, scene_seconds * 1.3));
	float fine = 1.0 - smoothstep(0.15, 0.88, length(fwidth(p)));
	float wave = ((a - 0.5) + (b - 0.5) * fine) * (1.0 + 0.24 * gust_at(p, scene_seconds));
	float strength = 1.0 - smoothstep(0.6, 3.0, length(fwidth(p)));
	float depth = swell(p * 0.033);
	vec3 sea = mix(vec3(0.02, 0.24, 0.33), vec3(0.04, 0.47, 0.52), depth);
	if (caspian) {
		// Bands of rough water cross the bay obliquely to the near ripples.
		vec2 wind = mat2(vec2(.84,.54),vec2(-.54,.84))*p;
		float chop = swell(wind*vec2(.048,.196)+scene_seconds*vec2(.09,.31));
		float swath = swell(wind*vec2(.008,.032)-scene_seconds*.04);
		sea = mix(vec3(.055,.269,.308),vec3(.11,.47,.49),.46*swath+.37*depth+.17*chop);
		wave = .64*wave+.76*(chop-.5);
		strength = 1.-smoothstep(1.,8.,length(fwidth(p)));
	} else if (lake) {
		// Inland water is darker, with broad variations below the ripples.
		float bed = .66 * swell(p * .009) + .34 * depth;
		sea = mix(vec3(.028,.155,.185),vec3(.065,.245,.27),bed);
	}
	sea += wave * strength * vec3(0.09, 0.16, 0.19);
	ALBEDO = OUTPUT_IS_SRGB ? sea : pow(max(sea, vec3(0.0)), vec3(2.2));
	vec3 slope = vec3((a-0.5)*0.32, 0.0, wave*0.27) * strength;
	NORMAL = normalize(mat3(VIEW_MATRIX) * (vec3(0.,1.,0.) + slope));
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0., 1.), 4.);
	ALBEDO = mix(ALBEDO, vec3(0.34, 0.49, 0.63), edge * 0.51);
	SPECULAR = lake ? .47 : .73;
	METALLIC = 0.12;
	ROUGHNESS = lake ? mix(.27,.36,b) : mix(0.19, 0.32, b);
	if (caspian) {
		SPECULAR = .58;
		ROUGHNESS = mix(.21,.32,wave*.5+.5);
	}
}
