shader_type spatial;
render_mode skip_vertex_transform, cull_disabled, blend_mix, unshaded, depth_draw_never, shadows_disabled;

// The volume follows the driver, but each drop is anchored in world space.
// All cameras, including the rear viewports, see the same water passing by.
uniform vec3 velocity = vec3(0.);
uniform float seconds = 0.;
uniform float amount = 0.;
varying float density;

void vertex() {
	vec4 seed = INSTANCE_CUSTOM;
	vec3 box = vec3(38., 16., 38.);
	vec3 wind = vec3(-1.7, -7.6 - seed.y * 3.4, .94);
	vec3 centre = MODEL_MATRIX[3].xyz;
	vec3 offset = mod(seed.xyz * box + wind * seconds - centre, box) - .5 * box;
	vec3 at = (MODELVIEW_MATRIX * vec4(offset, 1.)).xyz;
	// Project the short exposure along the drop's velocity relative to
	// the camera. Forward motion fans the drops out from the vanishing point.
	vec3 motion = mat3(VIEW_MATRIX) * (wind - velocity);
	vec2 streak = motion.xy + at.xy * motion.z / max(.5, -at.z);
	vec2 side = vec2(streak.y, -streak.x) / max(.02, length(streak));
	float size = max(.004, -at.z * .0016);
	at.xy += streak * VERTEX.y * (.006 + .008 * seed.w) + side * VERTEX.x * size;
	VERTEX = at;
	float edge = 1. - smoothstep(12., 18.5, length(offset.xz));
	density = edge * smoothstep(1., 3.6, -at.z) * (1. - smoothstep(10., 24., -at.z));
	density *= smoothstep(-.01, .13, amount - seed.w) * (.32 + seed.z * .26);
}

void fragment() {
	vec2 p = UV * 2. - 1.;
	ALBEDO = vec3(.61, .73, .84);
	ALPHA = density * max(0., 1. - dot(p, p));
}
