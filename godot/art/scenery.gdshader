shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

// The same phase is submitted once per presented race time for all four cameras.
uniform float scene_seconds = 0.0;
uniform int kind : hint_enum("Foliage", "Flags", "Yachts", "Fans") = 0;
varying vec3 world;

#include "res://art/monaco/wind.gdshaderinc"

void vertex() {
	float t = scene_seconds;
	if (kind == 0) {
		// Flex progressively up the trunk. Let long palm fronds move at their tips.
		vec3 root = MODEL_MATRIX[3].xyz;
		vec3 offset = VERTEX;
		if (length(root) < 0.001) {
			// The detailed hairpin palm is authored in world space.
			root = vec3(191., 19.16, -108.);
			offset -= root;
		}
		float crown = smoothstep(0.0, 7.0, offset.y);
		float tips = smoothstep(0.6, 3.3, length(offset.xz));
		float gust = gust_at(root.xz, t);
		float flutter = sin(t * 3.2 + dot(offset.xz, vec2(0.8, 1.1)) + root.z);
		vec3 wind = vec3(0.135, 0.0, -0.057) * (gust + 0.24 * flutter) * crown;
		VERTEX += wind * mat3(MODEL_MATRIX);
		VERTEX.y += tips * (0.09 * flutter + 0.07 * gust);
	} else if (kind == 1) {
		// UV spans hoist to fly and top edge to hem. Keep the hoist pinned.
		float x = UV.x;
		float wave = 8.4 * x - 5.1 * t + VERTEX.x * 0.37 + UV.y * 0.64;
		float fold = 14.2 * x - 8.7 * t + VERTEX.z * 0.19 - UV.y;
		float flutter = (0.29 * sin(wave) + 0.085 * sin(fold)) * (1.0 + 0.29 * gust_at(VERTEX.xz, t));
		VERTEX.z += x * flutter;
		VERTEX.y += x * (0.105 * cos(wave) + 0.065 * sin(3.1 * t + VERTEX.x));
		VERTEX.x -= x * x * (0.13 + 0.085 * cos(wave));
		NORMAL.x -= NORMAL.z * (flutter + x * (2.45 * cos(wave) + 1.2 * cos(fold))) * 0.42;
		NORMAL = normalize(NORMAL);
	} else if (kind == 2) {
		// UV is the hull's waterline pivot in world XZ, shared across spatial cells.
		float afloat = step(0.01, length(UV)); // Zero pivots stay on the quay.
		float phase = dot(UV, vec2(-0.21, 0.13));
		float breeze = gust_at(UV, t);
		float roll = 0.006 * sin(t * 1.37 + phase);
		float pitch = 0.004 * sin(t * 0.95 + phase * 0.81);
		vec3 pivot = vec3(UV.x, -0.84, UV.y);
		vec3 axis = vec3(pitch, 0.0, roll) * afloat;
		// First-order rotation for a moored hull (maximum angle below half a degree).
		VERTEX += cross(axis, VERTEX - pivot);
		NORMAL = normalize(NORMAL + cross(axis, NORMAL));
		VERTEX.y += afloat * (0.072 * sin(1.69 * t + phase) + 0.035 * breeze + 0.023 * sin(2.3 * t + phase * 2.3));
	} else {
		// One phase per spectator. The raised arm swings about the shoulder.
		float phase = UV.x;
		float lean = 0.028 * sin(t * 1.73 + phase);
		VERTEX.xz += vec2(lean, lean * 0.51) * (UV.y > 0.0 ? 1.0 : -UV.y);
		if (UV.y > 0.0) {
			float angle = 0.47 * sin(t * (4.6 + 0.23 * phase) + phase * 6.0);
			VERTEX.x += UV.y * sin(angle);
			VERTEX.y += UV.y * (cos(angle) - 1.0);
		}
	}
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

#include "res://art/surfaces.gdshaderinc"
