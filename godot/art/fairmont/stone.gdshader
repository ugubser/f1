shader_type spatial;
uniform bool tunnel = true;
uniform float damp : hint_range(0., 1.) = 0.;
#include "res://visuals/asphalt.gdshaderinc"
#include "res://visuals/water.gdshaderinc"
uniform vec3 asphalt_gain = vec3(1.0);
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform sampler2D plaster : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D plaster_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D plaster_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D blocks : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D paving : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D brick : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D gravel : source_color, filter_linear_mipmap_anisotropic;
#include "res://visuals/baku.gdshaderinc"
#include "res://visuals/daylight.gdshaderinc"
varying vec3 world;
varying vec3 axis;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	axis = MODEL_NORMAL_MATRIX * NORMAL;
	ribbon = surface_profile(UV, world, COLOR.a);
}

void fragment() {
	vec3 tint = OUTPUT_IS_SRGB ? COLOR.rgb : pow(COLOR.rgb, vec3(2.2));
	vec3 n = normalize(axis) * (FRONT_FACING ? 1.0 : -1.0);
	vec3 tangent = normalize(cross(abs(n.y) > 0.88 ? vec3(0.,0.,1.) : vec3(0.,1.,0.), n));
	vec3 up = cross(n, tangent);
	// Anchor mapping to world coordinates so adjacent slabs share the same pattern.
	vec2 wall = vec2(abs(n.x) > abs(n.z) ? -world.z : world.x, world.y);
	vec2 uv = (abs(n.y) > 0.88 ? world.xz : wall) * 0.33;
	vec2 bump = vec2(0.);
	bool refreshed = road_style != 0 && abs(COLOR.a-.1) < .01;
	if (refreshed) {
		Pavement road = road_finish(UV, world, asphalt_gain);
		if (water_uv.x > 0.) {
			vec3 incoming = mat3(INV_VIEW_MATRIX)*(-VIEW);
			float coat = wet_finish(road, UV, world, incoming);
			if (road_style == BAKU || road_style == MIAMI) {
				daylight_reflection(road, UV.y, incoming, n, coat);
			}
			rain_rings(road, world, coat);
		} else if (damp > 0.) {
			float film = damp * (.78 + .22*road.stain - .31*road.wear);
			road.paint *= 1. - film*.51;
			road.roughness = mix(road.roughness, .155 + .14*road.stain, film);
			road.bump *= 1. - film*.84;
		}
		ALBEDO = road.paint;
		EMISSION = road.glow;
		ROUGHNESS = road.roughness;
		SPECULAR = road.specular;
		NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX)*vec3(-road.bump.x,0.,road.bump.y));
	} else if (COLOR.a < 0.15) {
		uv = world.xz * 0.31;
		vec2 turned = mat2(vec2(0.8, -0.6), vec2(0.6, 0.8)) * uv * 0.72;
		vec3 stone = mix(texture(asphalt, uv).rgb, texture(asphalt, turned).rgb, 0.49);
		vec3 mottling = texture(asphalt, uv.yx * 0.234).rgb;
		// UV.x spans each road quad, so rubber follows the local bends.
		float across = (UV.x - 0.5) * 12.8 + 0.13 * sin(world.x * 0.083 + world.z * 0.09);
		float line = 1.0 - smoothstep(0.12, 0.8, abs(abs(across) - 0.88));
		float seam = 1.0 - smoothstep(0.0, 0.055 + fwidth(across), abs(abs(across)-3.26));
		stone *= 1.0 - 0.2 * seam;
		float wear = line * clamp(0.48 + mottling.r * 3.0, 0.0, 1.0);
		ALBEDO = asphalt_gain * (stone * 0.45 + mottling * 0.16 + tint * 0.35) * (1.0 - 0.23 * wear);
		ROUGHNESS = clamp(texture(asphalt_rough, uv).r * 0.65 + 0.3 - wear * 0.17, 0.46, 0.98);
		bump = (texture(asphalt_normal, uv).rg * 2.0 - 1.0) * vec2(-0.46, 0.46);
		if (water_uv.x > 0.) {
			vec2 sample_uv = UV * water_uv.xz + water_uv.yw;
			float depth = texture(track_water, sample_uv).r;
			// Drainage varies over metres, stone texture over centimetres.
			// The actual lines cleared by cars take priority over both.
			float grain = texture(asphalt_rough, uv * .29).r;
			float puddle = smoothstep(.23, .68, depth + .76 * (grain - .65) - .07 * wear);
			float coat = smoothstep(.008, .47, depth);
			float gloss = coat * (.8 + .2 * puddle);
			ALBEDO *= 1. - .58 * gloss;
			ROUGHNESS = mix(ROUGHNESS, .25 - .16 * puddle, gloss);
			SPECULAR = .5 + .13 * gloss;
			bump *= 1. - .963 * gloss;
			float detail = 1. - smoothstep(.018, .11, length(fwidth(world.xz)));
			if (detail * rainfall > .001) {
				vec2 rings = ripple(world.xz * 3.53, water_time * 2.91);
				rings += ripple(world.zx * 4.89 + .65, water_time * 3.19).yx;
				bump += rings * (.09 * detail * gloss * rainfall);
			}
		} else if (damp > 0.0) {
			// A broken water film dries faster on the tyre paths.
			float film = damp * (0.78 + 0.22 * texture(asphalt_rough, uv * 0.112).r - 0.31 * wear);
			ALBEDO *= 1.0 - film * 0.51;
			ROUGHNESS = mix(ROUGHNESS, 0.155 + 0.14 * mottling.r, film);
			bump *= 1.0 - film * 0.84;
		}
	} else if (COLOR.a < 0.3) {
		ALBEDO = tint * (0.31 + texture(plaster, uv).rgb * 0.92);
		ROUGHNESS = 0.42 + texture(plaster_rough, uv).r * 0.55;
		bump = (texture(plaster_normal, uv).rg * 2.0 - 1.0) * 0.41;
	} else if (COLOR.a < 0.60) {
		if (road_style == BAKU && COLOR.a < .375) {
			ALBEDO = baku_stone(tint, uv, COLOR.a, bump);
		} else if (COLOR.a < 0.375) {
			ALBEDO = texture(blocks, uv * 0.85).rgb * 1.1;
		} else if (COLOR.a < 0.425) {
			if (road_style == MIAMI) {
				// The marina has real plank joints and a stretched vinyl
				// surface beneath the yachts. Keep its printed turquoise.
				vec2 deck = world.xz * vec2(.41, 2.42);
				float grain = texture(plaster, deck).g;
				bool timber = COLOR.a < .395;
				ALBEDO = tint * (.79 + .41 * grain);
				bump = (texture(plaster_normal,deck).rg * 2. - 1.) * (timber ? .23 : .048);
			} else if (road_style == BAKU) {
				ALBEDO = baku_paving(tint, world.xz, COLOR.a);
			} else {
				ALBEDO = texture(paving, uv).rgb * 0.86;
			}
		} else if (COLOR.a < 0.475) {
			ALBEDO = texture(brick, uv * 2.0).rgb;
		} else if (COLOR.a < 0.525) {
			ALBEDO = texture(gravel, world.xz * 0.94).rgb * 1.2;
		} else {
			float wear = texture(asphalt_rough, world.xz * 0.72).r;
			ALBEDO = tint * (0.26 + 0.82 * wear);
		}
		ROUGHNESS = road_style == MIAMI && COLOR.a > .39 && COLOR.a < .425 ? .39 : .84;
	} else if (COLOR.a < 0.625) {
		// Mirrored façades on the bay. The sloping crown catches sky
		// while the upright panels reflect the darker horizon.
		vec3 ray = reflect(-(INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz, n);
		float sky = smoothstep(-0.26, 0.36, ray.y);
		float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0., 1.), 3.0);
		ALBEDO = tint * (0.87 + 0.31 * sky);
		EMISSION = mix(vec3(.016,.033,.044), vec3(.065,.135,.20), sky) * (0.71 + 0.43 * edge);
		ROUGHNESS = 0.18;
		METALLIC = 0.47;
	} else if (COLOR.a < 0.7) {
		// Recessed blinds and mullions seen through reflective glazing.
		vec2 room = wall + (INV_VIEW_MATRIX * vec4(VIEW,0.0)).xy * 0.045;
		float blinds = smoothstep(0.4,0.8, sin(room.y*56.0)) * (1.0-smoothstep(0.025,0.1,fwidth(wall.y)));
		float curtain = smoothstep(0.66,0.97,abs(sin(room.x*0.93))) * (0.76+0.19*cos(room.x*23.0));
		float lit = step(0.87, fract(sin(dot(floor(wall / vec2(3.4,3.15)),vec2(71.9,23.4))) * 597.0));
		ALBEDO = mix(tint * (0.36 + 0.1 * blinds), vec3(0.34,0.29,0.22), curtain*0.56);
		EMISSION = vec3(0.085, 0.049, 0.017) * lit;
		ROUGHNESS = 0.14;
		METALLIC = 0.58;
		if (road_style == BAKU) {
			vec3 ray = reflect(mat3(INV_VIEW_MATRIX)*(-VIEW), n);
			EMISSION += baku_glass(ray,wall,curtain);
			METALLIC = .43;
		}
	} else {
		float scrub = texture(asphalt_rough, uv * 1.24).r;
		ALBEDO = tint * (0.61 + 0.49 * scrub);
		METALLIC = 0.68;
		ROUGHNESS = 0.22 + 0.2 * scrub;
	}
	// Fade out indirect daylight under the concrete roof, more gently at the open bays.
	if (!refreshed && tunnel && world.x > 62.0 && world.y > 5.9 && world.y < 12.5 && world.z > -120.0 && world.z < 188.0) {
		float roof = smoothstep(-120.,-102.,world.z)*smoothstep(62.,84.,world.x);
		AO = 1.0 - roof * (0.38 + 0.48 * smoothstep(28., 60., world.z));
	}
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * (tangent * bump.x + up * bump.y));
}
