shader_type spatial;
render_mode cull_disabled;

uniform sampler2D decals : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 compound : source_color = vec3(0.08);
uniform bool stale = false;
// Drive only. Use a common screen-space mask on the chassis and wheels.
// Sorting overlapping translucent panels separately exposes the undertray.
instance uniform float ghost_fade = 0.0;
instance uniform bool reference_car = false;

uniform vec3 helmet : source_color;
uniform bool neutral = false;
uniform vec3 team_color : source_color;
uniform bool night = false;
uniform bool bay = false;
varying vec3 world;
uniform vec3 hub = vec3(0.0);
uniform bool rolling = false;
uniform float spin = 0.0;
uniform float tread = 0.0;
uniform float body_water = 0.0;
uniform float rain_light = 0.0;
varying vec3 local;

void vertex() {
	if (rolling) {
		float c = cos(spin);
		float s = sin(spin);
		mat2 turn = mat2(vec2(c, s), vec2(-s, c));
		VERTEX.xy = turn * VERTEX.xy;
		NORMAL.xy = turn * NORMAL.xy;
		// Keep the load patch under the hub as the sidewall rotates.
		VERTEX.y = max(VERTEX.y, -0.348);
	}
	local = VERTEX + hub;
	world = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz;
}

void fragment() {
	if (ghost_fade > 0.0) {
		float grain = fract(52.982 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711, 0.005837))));
		if (grain < ghost_fade) {
			discard;
		}
	}
	vec3 paint = neutral ? team_color : texture(decals, UV).rgb;
	// Same sidewall annulus as public/livery.js, in atlas pixel coordinates.
	float radius = length(UV * vec2(2048.0, 1024.0) - vec2(1576.0, 256.0));
	float aa = clamp(fwidth(radius), 0.6, 10.0);
	float ring = 1.0 - smoothstep(4.0 - aa, 4.0 + aa, abs(radius - 228.0));
	paint = mix(paint, compound, ring) * COLOR.rgb;
	if (COLOR.a < 0.75) {
		paint = COLOR.a < 0.25 ? COLOR.rgb : compound;
	}
	ALBEDO = stale ? mix(paint, vec3(0.28), 0.68) : paint;
	ROUGHNESS = 0.46;
	SPECULAR = 0.28;
	if (!stale) {
		float axle = local.x > 0.0 ? 1.74 : -1.83;
		float wheel = length(local.xy - vec2(axle, 0.36));
		float width = abs(local.z);
		bool tyre = width > (axle > 0.0 ? 0.67 : 0.59) && wheel < 0.364 && wheel > 0.241;
		bool visor = local.x > -0.175 && local.x < 0.094 && local.y > 0.71 && local.y < 0.84 && width < 0.17;
		bool crown = length((local - vec3(-0.105, 0.746, 0.0)) / vec3(0.168, 0.181, 0.162)) < 1.066 && local.y > 0.78;
		float near_detail = 1.0 - smoothstep(0.002, 0.014, length(fwidth(local)));
		if (rolling && wheel < .24 && width > .9965) {
			// Neutral centre-lock hardware over the team-specific wheel disc.
			ALBEDO = mix(vec3(.013,.014,.019), vec3(.29), step(.066,wheel)*step(wheel,.077));
			if (wheel > .207 && wheel < .217) ALBEDO = helmet * .4;
			METALLIC = .55;
			ROUGHNESS = .32;
		} else if (tyre) {
			float fibres = sin(width * 1182.0 + sin(local.x * 48.0) * 1.8);
			float wear = smoothstep(0.315, 0.357, wheel);
			ALBEDO *= 0.8 + wear * (0.54 + 0.26 * fibres * near_detail);
			ROUGHNESS = 0.73 - wear * 0.19;
			SPECULAR = 0.23;
			if (tread > 0. && rolling && wheel > .339) {
				// Keep drainage channels on the rotating rubber, with a
				// denser chevron and wider grooves on the full wet.
				float arc = atan(local.y - .36, local.x - axle) - spin;
				float track = (width - abs(hub.z)) / (axle > 0. ? .15 : .19);
				float depth = abs(track);
				float cut = abs(sin(arc * (tread > 1.5 ? 32. : 24.) + 4.6 * depth));
				float ribs = min(abs(depth - .53), abs(depth - .18));
				float groove = 1. - smoothstep(.16, .48, min(cut, ribs * 7.) / (.72 + tread * .23));
				groove *= 1. - smoothstep(.012, .044, length(fwidth(local)));
				ALBEDO *= 1. - .82 * groove;
				ROUGHNESS = .35 + .53 * groove;
				SPECULAR = .48 - .33 * groove;
			}
		} else if (visor) {
			ALBEDO = vec3(0.024, 0.051, 0.096);
			METALLIC = 0.74;
			ROUGHNESS = 0.11;
		} else if (crown) {
			float az = atan(local.z, local.x + 0.105);
			float h = local.y + 0.017*cos(2.0*az) + 0.012*sin(az);
			float ribbon = smoothstep(0.006,0.009,abs(h-0.87));
			ALBEDO = mix(vec3(0.93), mix(helmet,paint,0.14), ribbon);
			if (abs(h-0.843)<0.004 || abs(sin(az))<0.09) ALBEDO = vec3(0.016);
			CLEARCOAT = 0.85;
			ROUGHNESS = 0.16;
		} else if (width > 0.997 || (local.x < -2.15 && abs(local.y - 0.5) < 0.095 && width < 0.1)) {
			METALLIC = 0.79;
			ROUGHNESS = 0.26;
		} else if (max(max(paint.r, paint.g), paint.b) < 0.046) {
			vec2 weave = (local.xy + local.z * vec2(0.64, -0.64)) * 940.;
			float thread = sin(weave.x + weave.y) * sin(weave.x - weave.y) * near_detail;
			ALBEDO *= 1.0 + 0.31 * thread;
			ROUGHNESS = 0.37 + 0.085 * thread;
			SPECULAR = 0.40;
		} else {
			ROUGHNESS = 0.27;
			SPECULAR = 0.42;
			CLEARCOAT = 0.54;
			CLEARCOAT_ROUGHNESS = 0.19;
		}
		if (body_water > 0. && !tyre && !rolling) {
			ROUGHNESS *= 1. - .32 * body_water;
			CLEARCOAT = max(CLEARCOAT, .78 * body_water);
		}
		if (rain_light > 0. && local.x < -2.66 && !rolling) {
			// The 2024 chassis already carry seven LEDs on each wing tip
			// and a small bank of lights on the rear crash structure.
			bool centre = width < .041 && local.y > .298 && local.y < .424;
			bool tip = abs(width - .505) < .010 && local.y > .795 && local.y < .939 && local.x < -2.717;
			if ((centre || tip) && COLOR.r > 2. * COLOR.g) {
				EMISSION = vec3(8., .08, .018) * rain_light;
			}
		}
		if (night && !tyre && !rolling) {
			// Reflected truss streaks and coloured rooftop light on the lacquer.
			vec3 r = (INV_VIEW_MATRIX * vec4(reflect(-VIEW,NORMAL),0.)).xyz;
			float height = max(r.y,0.08);
			vec2 hit = world.xz + r.xz * 8.6 / height;
			float bank = pow(max(0.,cos(dot(hit,vec2(.058,.262)))),48.);
			float strip = smoothstep(760.,1000.,-world.x);
			vec3 tint = mix(vec3(.06,.35,1.),vec3(1.,.095,.28),.5+.5*sin(hit.y*.11));
			if (bay) tint = mix(vec3(.055,.72,1.),vec3(1.,.52,.16),.5+.5*sin(hit.x*.09));
			EMISSION += (0.065+0.81*pow(1.0-max(0.,dot(VIEW,NORMAL)),3.)) *
				(bank * vec3(.84,.92,1.) * height + strip*tint*.076*(1.-height));
		}
		AO = mix(0.54, 1.0, smoothstep(0.03, 0.33, local.y));
	}
	if (reference_car) {
		ALBEDO = mix(ALBEDO, vec3(0.15, 0.62, 1.0), 0.55);
		EMISSION += vec3(0.03, 0.14, 0.24);
	}
}
