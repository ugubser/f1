shader_type spatial;
render_mode skip_vertex_transform, cull_disabled, unshaded, blend_mix, depth_draw_never, shadows_disabled;

// A deterministic sample of the droplets shed by both rear tyres.
// Reconstruct each droplet from its age so playback can run backwards.
uniform float seconds;
uniform float speed;
uniform float curvature;
uniform float phase;
uniform float strength = 0.0;
varying float density;
varying vec2 spin;
varying float glint;

void vertex() {
	vec4 seed = INSTANCE_CUSTOM;
	float sign_side = seed.w * 2.0 - 1.0;
	glint = float(INSTANCE_ID % 4 < 2);
	float lifetime = mix(0.27, 0.47, seed.y) * mix(1.0, 0.54, glint);
	float t = fract(phase + seed.x + seconds / lifetime);
	float age = t * lifetime;
	// Droplets lose forward momentum to drag while the tyre advances.
	float lag = speed * (age - 0.113 * (1.0 - exp(-age / 0.113)));
	float turn = clamp(-0.5 * curvature * lag * lag, -4.0, 4.0);
	float spread = (seed.z - 0.5) * (0.28 + 0.32 * lag);
	float lift = mix(2.2, 7.6, seed.y) * clamp(speed * 0.028, 0.0, 1.25);
	float height = max(0.07, 0.175 + age * (lift - 4.905 * age));
	vec3 center = vec3(-2.08 - lag, height, sign_side * (0.795 + lag * 0.037) + turn + spread);
	vec3 view = (MODELVIEW_MATRIX * vec4(center, 1.)).xyz;
	float size = 0.18 + (2.46 + seed.z) * t;
	// A second, shorter-lived layer catches light close to the tread.
	size = mix(size, mix(0.026, 0.114, seed.z) * (0.4 + t), glint);
	VERTEX = view + vec3(VERTEX.xy * vec2(size * mix(1.32, 0.44, glint), size), 0.0);
	density = strength * smoothstep(0., 0.13, t) * (1. - smoothstep(0.43, 1., t));
	density *= smoothstep(2.6, 8.2, -view.z);
	float angle = 6.2831853 * (seed.z + t * 0.41);
	spin = vec2(cos(angle), sin(angle));
}

void fragment() {
	vec2 p = mat2(spin, vec2(-spin.y, spin.x)) * (UV * 2. - 1.);
	float cloud = max(0., 1. - dot(p, p));
	float wisp = 0.8 + 0.2 * sin(p.x * 8.2 + sin(p.y * 6.5) * 1.72);
	ALBEDO = mix(vec3(0.49, 0.503, 0.526), vec3(0.82), glint);
	ALPHA = mix(0.104, 0.48, glint) * cloud * cloud * wisp * density;
}
