shader_type canvas_item;
render_mode unshaded;

// Fine beads on the onboard lens. Only the scene behind them is sampled.
// Controls, captions and the virtual mirrors are composited afterwards.
uniform sampler2D scene : hint_screen_texture, repeat_disable, filter_linear;
uniform float amount = 0.;
uniform float clock = 0.;
uniform float wind = 0.;

vec3 bead(vec2 p, vec2 radial, float t) {
	vec3 seed = fract(floor(p).xyx * vec3(.1031, .1030, .0973));
	seed += dot(seed, seed.yzx + 33.33);
	seed = fract((seed.xxy + seed.yxx) * seed.zyx);
	float age = fract(seed.z + t * (.14 + .4 * seed.y));
	float size = .021 + .052 * seed.y * seed.y;
	vec2 drift = mix(vec2(0., .17), radial * .29, wind);
	vec2 r = fract(p) - .5 + (seed.xy - .5) * .44 - drift * (age * age - .33);
	r.y *= .87;
	r.x += .003 * sin(r.y * 117. + seed.x * 12.);
	r /= size;
	float d = length(r);
	float rim = 1. - smoothstep(.78, 1.1, d);
	rim *= smoothstep(.0, .08, age) * (1. - smoothstep(.72, 1., age));
	rim *= smoothstep(.0, .21, amount - .9 * seed.x);
	return vec3(r * rim, rim);
}

void fragment() {
	vec2 centre = SCREEN_UV - .5;
	centre.x *= SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x;
	vec3 drop = bead(centre * 8.6 + 10.57, centre, clock);
	drop += bead(centre * 19.3 + 41.32, centre, clock * 1.61);
	float alpha = drop.z * (.25 + .73 * smoothstep(.11, .42, length(centre)));
	vec2 n = drop.xy;
	vec2 uv = SCREEN_UV + n * vec2(.009, .014);
	vec3 col = textureLod(scene, uv, 0.).rgb;
	float glint = 1. - smoothstep(.04, .34, length(n - vec2(-.22, -.5)));
	float reflection = smoothstep(.26, .77, n.y);
	col = col * (.81 + n.y * .29) + vec3(.8,.91,1.) * (.55 * glint + .32 * reflection);
	COLOR = vec4(col, clamp(alpha, .0, .9));
}
