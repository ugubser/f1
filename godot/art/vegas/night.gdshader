shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

#include "res://visuals/asphalt.gdshaderinc"
#include "res://visuals/water.gdshaderinc"
uniform sampler2D gravel : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float scene_seconds = 0.;
// The light bake takes a second exposure of the globe to record which
// parts of its shell are visible through the nearby bridges and stands.
uniform float sphere_power = 1.;
uniform bool bay = false;
uniform bool floodlit = false;
uniform bool island = false;
uniform bool corniche = false;
uniform vec3 tower_origin;
uniform float pond_level = 0.;
uniform vec3 sun_direction;
uniform float day = 0.;
uniform int braking_count = 0;
uniform float braking_points[32];
uniform bool foliage = false;
varying vec3 world;
#include "res://art/monaco/wind.gdshaderinc"

void vertex() {
	if (foliage) {
		vec3 root = MODEL_MATRIX[3].xyz;
		float gust = gust_at(root.xz, scene_seconds);
		float flex = smoothstep(0., 7., VERTEX.y);
		VERTEX += vec3(.13, 0., -.06) * mat3(MODEL_MATRIX) * gust * flex;
		VERTEX.y += .09 * flex * sin(scene_seconds*3.2 + VERTEX.z + root.z);
	}
	if (floodlit && abs(COLOR.a - .24) < .012) {
		// Bend the crest slightly downwind, keeping the foot on the pond.
		float h = max(0., VERTEX.y - pond_level);
		float wave = sin(2.2*scene_seconds + VERTEX.x*.41 - h*.39);
		VERTEX.x += .0018*h*h*wave;
		VERTEX.y += .045*h*wave;
	}
	if (!bay && !floodlit && abs(COLOR.a - .8) < .03) {
		float beat = .5 + .5*cos(VERTEX.z*.116+scene_seconds*2.4);
		beat *= .78 + .22*sin(.19*VERTEX.x - scene_seconds*1.48);
		float height = .28 + .72*beat*beat;
		VERTEX.y = 11.76 + (VERTEX.y-11.76)*height;
	}
	world = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	ribbon = surface_profile(UV, world, COLOR.a);
}

float hash(vec2 p) {
	vec3 v = fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));
	v += dot(v,v.yzx+19.19);
	return fract((v.x+v.y)*v.z);
}

vec3 ribbons(vec2 p, float t) {
	float wave = sin(4.*p.x+5.*p.y+.85*t + 2.4*sin(3.*p.x+6.*p.y-t*.44));
	float curl = sin(10.*p.y - p.x*2. - t*.69);
	float f = .5+.33*wave+.17*curl;
	vec3 rgb = mix(vec3(.014,.002,.217), vec3(.005,.51,1.),smoothstep(.12,.4,f));
	rgb = mix(rgb,vec3(1.,.084,.007),smoothstep(.42,.56,f));
	rgb = mix(rgb,vec3(.67,.008,.43),smoothstep(.63,.87,f));
	return rgb + .86*exp(-abs(f-.46)*44.);
}

// Each reflection comes from a particular bank of windows. Intersect a
// perturbed view ray with a vertical strip, then break it up at pane scale.
float reflected_strip(vec2 p, vec3 ray, vec2 base, float width, float height) {
	vec2 delta = base - p;
	float along = dot(delta, ray.xz) / max(dot(ray.xz, ray.xz), .001);
	vec2 offset = delta - ray.xz * along;
	float y = ray.y * along;
	float hit = (1. - smoothstep(width*.52, width, length(offset)))
			* smoothstep(-8., 4., y) * (1. - smoothstep(height*.82, height, y));
	float pane = hash(floor(vec2((offset.x + offset.y)*.24, y*.28)));
	return step(0., along) * hit * (.19 + .81*pane*pane);
}

float braking(float station, float end) {
	return smoothstep(-13., 9., end - station) * (1. - smoothstep(42., 121., end - station));
}

// Anti-aliased two-colour checks, flags and chasing boundary lights.
// Keep the design periodic about the seam at the back of the globe.
vec3 racing_globe(vec2 p, float t, float fine) {
	vec2 angles = vec2(p.x, p.y);
	float stripe = p.y*3.4 + .74*sin(3.*p.x-.67*t);
	vec2 cell = vec2(p.x*12./3.14159265 - t*1.46, stripe*2.);
	vec2 squares = smoothstep(vec2(-.12),vec2(.12),sin(cell*3.14159265));
	float check = abs(squares.x-squares.y);
	float band = 1.-smoothstep(1.47,1.53,abs(stripe));
	vec3 checker = mix(vec3(.013,.012,.044),vec3(.91,.78,.67),check);
	vec3 display = mix(vec3(.032,.003,.24),vec3(.91,.019,.094),smoothstep(-1.9,1.9,stripe));
	display = mix(display,checker,band*.79);
	float runner = .5+.5*cos(7.*angles.x-t*3.);
	display += vec3(.12,.5,.83) * exp(-26.*abs(abs(stripe)-1.68))*(.27+runner);
	float show = smoothstep(.05,.72,cos(.39*t));
	vec3 color = mix(ribbons(angles,t),display,show);
	// A moving violet and gold crown follows the chequered wave.
	// Integer harmonics keep the two sides of the LED seam together.
	float pulse = 6.*p.x - t*.83;
	float line = abs(p.y - .24 - .21*cos(pulse) - .08*sin(2.*pulse+t*1.8));
	vec3 gold = mix(vec3(.76,.12,.012),vec3(1.,.85,.32),exp(-21.*line));
	vec3 crown = mix(vec3(.067,.001,.24),gold,exp(-9.*line));
	crown += vec3(.68,.09,.38)*exp(-38.*abs(line-.15));
	color = mix(color,crown,smoothstep(.34,.76,cos(.196*t-2.75)));
	// A 20 cm LED pitch must converge to one surface at the end of Koval.
	vec2 lamp = vec2(angles.x*392.,angles.y*391.);
	float dot_mask = smoothstep(.18,.51,length(fract(lamp)-.5));
	return color*(1.31+(.68-dot_mask)*fine*.74);
}


#include "res://visuals/night_water.gdshaderinc"

float rubber(vec2 uv) {
	float k = uv.y;
	float zone = braking(k, 339.) + braking(k, 481.) + braking(k, 874.)
			+ braking(k, 1709.) + braking(k, 1915.) + braking(k, 2118.)
			+ braking(k, 2517.) + braking(k, 2682.) + braking(k, 2784.)
			+ braking(k, 2964.) + braking(k, 3480.) + braking(k, 4214.)
			+ braking(k, 4587.);
	if (floodlit) {
		zone = 0.;
		for (int i=0; i<braking_count; i++) {
			zone = max(zone,braking(k, braking_points[i]));
		}
	} else if (!bay) {
		zone = braking(k, 278.) + braking(k, 565.) + braking(k, 1541.)
			+ braking(k, 2023.) + braking(k, 2205.) + braking(k, 3184.)
			+ braking(k, 5118.);
	}
	float lines = 0.;
	for (int i=0; i<4; i++) {
		float n = float(i);
		float wander = .024*sin(k*.039 + n*2.54) + .013*sin(k*.14 + n*.5);
		float x = abs(abs(uv.x - (.35 + n*.094) + wander) - .077);
		float intensity = .55 + .45*sin(k*.056 + n*2.24);
		lines += (1. - smoothstep(.004,.026,x)) * intensity;
	}
	return min(1.,lines) * (.063 + .38 * zone);
}

void fragment() {
	int finish = int(round(COLOR.a*10.));
	vec3 paint = pow(COLOR.rgb,vec3(2.2));
	float t = scene_seconds;
	float fine = 1.-smoothstep(.015,.145,length(fwidth(world)));
	ALBEDO = paint;
	ROUGHNESS = .74;
	SPECULAR = .24;
	if (road_style != 0 && abs(COLOR.a-.1) < .01) {
		Pavement road = road_finish(UV, world, vec3(1.));
		if ((bay || road_style == STRIP) && water_uv.x > 0.) {
			night_finish(road, UV, world, mat3(INV_VIEW_MATRIX)*(-VIEW), mat3(INV_VIEW_MATRIX)*NORMAL, t);
		}
		ALBEDO = road.paint;
		EMISSION = road.glow;
		ROUGHNESS = road.roughness;
		SPECULAR = road.specular;
		NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX)*vec3(-road.bump.x,0.,road.bump.y));
	} else if (finish == 1) {
		vec2 st = world.xz*.29;
		vec3 sample_color = texture(asphalt,st).rgb;
		vec2 bump = texture(asphalt_normal,st).xy*2.-1.;
		float rough = texture(asphalt_rough,st).r;
		float worn = smoothstep(.025,.19,abs(abs(UV.x-.5)-.126));
		ALBEDO = mix(paint,sample_color,.65)*(.86+.13*worn);
		if (floodlit) {
			// The uninterrupted resurfacing has shallow longitudinal joins.
			float track = rubber(UV);
			float seam = 1.-smoothstep(.002,.017,abs(fract(UV.x*3.+.07)-.5));
			ALBEDO *= (.364 + .025*rough) * (1. - track - fine*.115*seam);
			ROUGHNESS = .45 + .26*rough - .135*track;
		} else if (bay) {
			float track = rubber(UV);
			float seams = (1.-smoothstep(.017,.063,abs(fract(UV.y*.063)-.5)*15.87));
			float patch = hash(floor(vec2(UV.x*3., UV.y*.063)));
			ALBEDO *= (.82 + .06 * patch) * (1. - track - .13 * seams * fine);
			ROUGHNESS = .34 + .26*rough - .13*track;
		} else {
			// Patch edges and braking rubber catch only grazing reflections.
			float wear = rubber(UV);
			float seam = 1.-smoothstep(.009,.046,abs(fract(UV.x*4.3+.67)-.5));
			float joint = 1.-smoothstep(.006,.018,abs(fract(UV.y/21.)-.5));
			float patch = hash(floor(vec2(UV.x*4.3+.67,UV.y/21.)));
			ALBEDO *= (.42+.082*patch) * (1. - wear - fine*(.25*seam+.16*joint));
			ROUGHNESS = .28+.28*rough+.07*worn-.13*wear;
		}
		NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX)*vec3(bump.x,0.,bump.y)*.36);
		SPECULAR = .32;
	} else if (finish == 2 && floodlit && COLOR.a > .22) {
		float spray = hash(floor(vec2((world.x+world.z)*11., world.y*8. - 24.*t)));
		ALBEDO = paint*.34;
		EMISSION = paint*(.19+.28*spray);
		ROUGHNESS = .43;
	} else if (finish == 2 && (island || corniche)) {
		// A moving lens sees a different stretch of the illuminated shoreline.
		vec2 p = world.xz;
		float a = sin(dot(p,vec2(.33,.88)) + .94*t);
		float b = sin(dot(p,vec2(1.81,-2.17)) - 1.58*t + a);
		float c = sin(dot(p,vec2(4.43,2.8)) + 1.84*t + b) * fine;
		vec3 n = normalize(vec3(.028*a+.046*b+.031*c,1.,.043*b+.021*c));
		vec3 r = reflect(normalize(world-CAMERA_POSITION_WORLD),n);
		NORMAL = mat3(VIEW_MATRIX) * n;
		vec3 reflection;
		if (corniche) {
			if (p.y < -1670.) {
				reflection = vec3(.46,.29,.15)*reflected_strip(p,r,vec2(-395.,-2146.),68.,32.);
				reflection += vec3(.47,.37,.26)*reflected_strip(p,r,vec2(-553.,-2210.),104.,21.);
				reflection += vec3(.28,.35,.38)*reflected_strip(p,r,vec2(-440.,-1966.),29.,35.);
			} else {
				// Floodlit promenade and the two inner banks of the lagoon.
				reflection = vec3(.32,.049,.72)*reflected_strip(p,r,vec2(-321.,-521.),236.,17.);
				reflection += vec3(.03,.62,.19)*reflected_strip(p,r,vec2(-199.,147.),97.,16.);
				reflection += vec3(.05,.59,.21)*reflected_strip(p,r,vec2(-18.,211.),98.,14.);
				reflection += vec3(.42,.28,.17)*reflected_strip(p,r,vec2(-56.,-79.),161.,36.);
				reflection += vec3(.48,.33,.17)*reflected_strip(p,r,vec2(315.,910.),83.,264.);
			}
		} else {
			reflection = vec3(.141,.141,.92) * reflected_strip(p,r,vec2(140.,282.),58.,60.);
			reflection += vec3(.273,.11,.68) * reflected_strip(p,r,vec2(22.,290.),92.,51.);
			reflection += vec3(.53,.29,.17) * reflected_strip(p,r,vec2(62.,67.),168.,28.);
			reflection += vec3(.38,.28,.19) * reflected_strip(p,r,vec2(385.,344.),92.,29.);
			reflection += vec3(.39,.253,.11) * reflected_strip(p,r,vec2(170.,554.),162.,16.);
		}
		float sparkle = pow(max(0.,dot(sun_direction,r)),156.);
		ALBEDO = mix(vec3(.004,.026,.049),vec3(.024,.127,.141),day);
		EMISSION = (1.-.86*day) * (reflection*(.52+.2*b+.17*c) + vec3(.001,.005,.012));
		EMISSION += day * vec3(1.,.61,.19) * sparkle;
		ROUGHNESS = .225 + .057*a;
		SPECULAR = .5;
	} else if (finish == 2 && floodlit && pond_level > 0.) {
		vec2 p = world.xz;
		float ripple = sin(3.1*p.x+2.8*p.y+1.67*t);
		float wake = cos(5.2*p.y-3.3*p.x-2.64*t+ripple);
		vec3 n = normalize(vec3(.06*ripple,1.,.074*wake));
		NORMAL = mat3(VIEW_MATRIX) * n;
		ALBEDO = paint*.22;
		EMISSION = vec3(.01,.015,.022)*(.8+.19*ripple);
		ROUGHNESS = .27;
	} else if (finish == 2 && bay) {
		// Break the reflected window columns into interrupted bands with two crossing swells.
		vec2 p = world.xz;
		float a = sin(dot(p, vec2(.45, .73)) + t*.92);
		float b = sin(dot(p, vec2(-1.36, 2.31)) - t*1.35 + a);
		float c = sin(dot(p, vec2(1.63, 5.11)) + t*2.1 + b) * fine;
		vec3 n = normalize(vec3(.035*a+.046*b, 1., .06*b+.04*c));
		NORMAL = mat3(VIEW_MATRIX) * n;
		vec3 r = reflect(normalize(world-CAMERA_POSITION_WORLD), n);
		vec3 glow = vec3(.18,.10,.042) * reflected_strip(p,r,vec2(-1320.,880.),285.,248.);
		glow += vec3(.55,.32,.13) * reflected_strip(p,r,vec2(-1188.,608.),74.,38.);
		glow += vec3(.51,.31,.17) * reflected_strip(p,r,vec2(-971.,244.),90.,56.);
		glow += vec3(.18,.24,.41) * reflected_strip(p,r,vec2(-399.,901.),153.,207.);
		glow += vec3(.08,.18,.48) * reflected_strip(p,r,vec2(-545.,631.),51.,60.);
		glow += vec3(.16,.11,.60) * reflected_strip(p,r,vec2(-113.,258.),84.,165.);
		glow += vec3(.14,.11,.063) * reflected_strip(p,r,vec2(-639.,12.),215.,163.);
		glow += vec3(.07,.16,.34) * reflected_strip(p,r,vec2(-411.,452.),41.,18.);
		float dist = length(world-CAMERA_POSITION_WORLD);
		ALBEDO = vec3(.0014,.011,.018);
		ROUGHNESS = .32;
		SPECULAR = .18;
		METALLIC = .27;
		EMISSION = (glow * (.72 + .16*b + .09*c) + vec3(.0015,.004,.008))
				* (1. - smoothstep(780.,2380.,dist));
	} else if (finish == 2) {
		vec2 p = world.xz;
		float wave = sin(p.x*1.9+t*1.7+cos(p.y*2.7+t))*.5+.5;
		float cross_wave = cos(p.y*5.1 + .65*t + p.x*1.41);
		vec3 ray = reflect(normalize(world-CAMERA_POSITION_WORLD),
			normalize(vec3(.107*cross_wave,1.,.22*wave-.1)));
		vec3 glow = vec3(.74,.35,.079)*reflected_strip(p,ray,vec2(-1387.,-347.),162.,140.);
		glow += vec3(.65,.19,.029)*reflected_strip(p,ray,vec2(-843.,-280.),118.,119.);
		glow += vec3(.083,.138,.59)*reflected_strip(p,ray,vec2(-1020.,-167.),24.,61.);
		glow += vec3(.71,.38,.137)*reflected_strip(p,ray,vec2(-1097.,-312.),91.,22.);
		ALBEDO *= .083;
		ROUGHNESS = .23;
		METALLIC = .34;
		EMISSION = glow*(.35+.47*wave+.14*cross_wave) + vec3(.003,.006,.017);
	} else if (finish == 3 || finish == 4) {
		vec2 pane = floor(vec2((world.x+world.z)*.31,world.y*.29));
		float select = hash(pane);
		METALLIC = .51;
		ROUGHNESS = .19;
		ALBEDO = paint*.31;
		EMISSION = paint*(finish == 4 ? .27+.58*select : .04);
		if (finish == 3 && select>.82 && world.y>14.) {
			EMISSION += vec3(.35,.215,.111)*select;
		}
		if (!bay) {
			// Use the wall tangent so a diagonal wing still has rectangular
			// panes. Window size remains independent of the overall floor length.
			vec3 n = mat3(INV_VIEW_MATRIX) * NORMAL;
			vec2 grid = vec2(dot(world.xz,vec2(n.z,-n.x))*.39,world.y*.268);
			vec2 edge = abs(fract(grid)-.5);
			float frame = max(edge.x,edge.y);
			float window = 1.-smoothstep(.374,.451,frame);
			float light = hash(floor(grid)+floor(world.xz*.023));
			float dim = finish == 4 ? .12+.48*light : .024;
			vec3 hue = mix(vec3(.85,.54,.31),vec3(.56,.75,.94),step(.77,light));
			vec3 room = hue*(finish==3 ? smoothstep(.66,.95,light)*.26 : .063);
			float fade = 1.-smoothstep(360.,1450.,distance(world,CAMERA_POSITION_WORLD));
			EMISSION = (paint*dim + room)*mix(.54,.16+.84*window,fade);
			if (!floodlit && world.y > 17.) {
				// Lit rooms in warm and cool groups, with a few unlit floors.
				// Position and the wall normal keep them fixed across cameras.
				float floor_light = hash(vec2(floor(grid.y), floor(world.x*.003)));
				float suite = hash(floor(grid*vec2(.333,1.)));
				vec3 tint = mix(vec3(1.,.51,.18),vec3(.4,.69,1.),smoothstep(.63,.8,suite));
				float glow = .25*smoothstep(.56,.93,light)*smoothstep(.14,.33,floor_light);
				EMISSION += (1.-abs(n.y))*tint*glow*mix(.52,window,fade);
			}
			ALBEDO *= .44+.46*window;
			if (island) {
				vec3 ray = reflect(normalize(world-CAMERA_POSITION_WORLD), n);
				float glint = pow(max(0., dot(ray, sun_direction)), 78.);
				EMISSION *= 1.-day*.78;
				EMISSION += day * window * (vec3(.023,.048,.074) + glint * vec3(.99,.57,.24));
			}
		}
	} else if (finish == 5 || finish == 6) {
		EMISSION = paint*(finish == 6 ? 7. : 1.97);
		if (island) EMISSION *= 1. - .58 * day;
	} else if (finish == 7 && floodlit) {
		// The granular beds have a slight rake, even under the floodlights.
		vec3 stones = texture(gravel, world.xz*.78).rgb;
		float rake = .044 * sin(dot(world.xz,vec2(3.,18.))) * fine;
		ALBEDO = (.87 + rake) * mix(paint,stones,.57);
		ROUGHNESS = .93;
		SPECULAR = .095;
	} else if (finish == 7) {
		vec3 direction = normalize(world-vec3(-77.,36.2,-1262.));
		vec2 angles = vec2(atan(direction.z,direction.x),asin(clamp(direction.y,-1.,1.)));
		vec3 color = racing_globe(angles,t,1.-smoothstep(.071,.22,length(fwidth(world))));
		ALBEDO = vec3(.003);
		EMISSION = color * sphere_power;
	} else if (finish == 8 && corniche) {
		// Distant windows share the orientation of each individual wall.
		// Integrate down to the average light of a pane at aerial distances.
		vec3 n = mat3(INV_VIEW_MATRIX) * NORMAL;
		vec2 pos = vec2(dot(world.xz,vec2(n.z,-n.x))*.28,world.y*.31);
		float visible = 1.-smoothstep(.37,1.2,length(fwidth(pos)));
		float seed = hash(floor(pos) + floor(world.xz*.026));
		vec2 pane = abs(fract(pos)-.52);
		float glass = (1.-smoothstep(.17,.247,pane.x))*(1.-smoothstep(.21,.29,pane.y));
		if (COLOR.a > .82) {
			// The terrain triangulation carries the road footprint around
			// the irregular blocks beyond the main street lights.
			float glow = .7+.22*cos(world.z*.135+world.x*.08)+.08*sin(world.z*.061);
			EMISSION = vec3(.137,.062,.021) * glow;
		} else {
			float warm = hash(floor(world.xz*.048));
			vec3 lamp = mix(vec3(.45,.61,.75),vec3(.95,.48,.19),smoothstep(.15,.5,warm));
			float lit = mix(.061,glass*step(.64,seed),visible);
			EMISSION = lamp*(.18+.65*warm)*lit*(1.-abs(n.y));
			ALBEDO = paint*.19;
		}
	} else if (finish == 8 && island) {
		// The pane tint moves in a broad wave over the two linked shells.
		float wave = .5+.5*cos(.046*world.x-.024*world.z+.084*world.y-t*.47);
		vec3 tint = mix(vec3(.23,.021,.61),vec3(.012,.34,.97),wave);
		ALBEDO = mix(paint,vec3(.405,.492,.602),day);
		EMISSION = (paint*.53 + tint*.64) * (1.-day*.87);
		ROUGHNESS = .29;
		SPECULAR = .46;
	} else if (finish == 8 && floodlit) {
		// Seven separate display rings. Integer angular frequencies keep
		// the wave continuous across the back of the cylinder.
		vec3 p = world - tower_origin;
		float a = atan(p.z, p.x);
		float ring = floor((p.y - 7.) / 4.44);
		float x = 3.*a - .78*t + .34*ring;
		float sweep = sin(x + .45*sin(2.*a + .27*t));
		float pulse = pow(.5 + .5*cos(7.*a + .44*ring + t*1.55), 8.);
		float motif = abs(fract(a*4./3.14159265 + t*.061) - .5);
		float red = smoothstep(-.14, .12, sin(.254*t + .27*ring) - .49);
		vec3 hue = mix(vec3(.009,.071,.49),vec3(.028,.52,1.),.5+.5*sweep);
		hue = mix(hue,vec3(.93,.014,.035),red);
		float edge = .08 + .27*abs(sin(ring*.78 + t*.61));
		hue = mix(hue, vec3(.95,.95,1.), .92*(1.-smoothstep(edge-.034,edge+.034,motif)));
		ALBEDO = paint*.056;
		EMISSION = hue*(1.19+.42*pulse);
		ROUGHNESS = .33;
	} else if (finish == 8 && bay) {
		// Blue uplighting fades to porcelain white near the petal tips.
		float tip = smoothstep(10., 53., world.y);
		EMISSION = mix(vec3(.034, .132, .44), vec3(.58,.62,.73), tip);
		EMISSION *= .77 + .23*abs((mat3(INV_VIEW_MATRIX) * NORMAL).x);
	} else if (finish == 8) {
		EMISSION = paint*(.54+hash(floor(world.xy*3.+vec2(0.,t*15.)))*1.4);
	} else if (finish == 9 && floodlit) {
		vec2 q = world.xz*.39;
		float grain = texture(asphalt_rough,q).r;
		ALBEDO = paint*(.78+.32*(grain-.45));
		ROUGHNESS = .61+.23*grain;
		vec2 bump = texture(asphalt_normal,q).xy*2.-1.;
		NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX)*vec3(bump.x,0.,bump.y)*.27);
	} else if (finish == 9) {
		vec2 uv = vec2(world.z*.067,world.y*.074);
		float line = fract(uv.x-uv.y*.65-t*.28);
		ALBEDO = vec3(.004);
		EMISSION = ribbons(uv, t*1.5)*(.54+.65*step(.2,line)) + .9*step(.973,line);
	} else if (finish == 10 && floodlit) {
		float grit = hash(floor(world.xz*11.));
		float dust = hash(floor(world.xz*.47));
		float wind = texture(gravel,world.xz*vec2(.025,.1)).r;
		ALBEDO = paint * (.67 + .18*(grit - .5)*fine + .055*dust + .23*wind);
		if (corniche) ALBEDO *= .52;
		ROUGHNESS = .92;
	} else if (finish == 10 && bay) {
		// Park, excavation, quay and road boundaries come from the site.
		ALBEDO = paint * (.53 + .06*hash(floor(world.xz*.75))*fine);
	} else if (finish == 10) {
		// Keep the mapped pavements visible. Farther out use the block
		// lights of the valley, fading them in beyond the surveyed resorts.
		float outskirts = smoothstep(.71,1.38,length((world.xz+vec2(500.,720.))/vec2(1310.,1630.)));
		vec2 q = world.xz/vec2(156.,127.);
		vec2 parcel = floor(q);
		vec2 block = fract(q);
		float lane = step(.964,block.x)+step(.965,block.y);
		float dash = step(.68,fract((world.x+world.z)*.064));
		float warm = hash(parcel);
		float light = step(.69,hash(floor(world.xz*.073)));
		ALBEDO = paint*(.54+.095*warm);
		EMISSION = vec3(.21,.105,.046)*outskirts*(lane*dash*.73+light*.237*warm);
	} else {
		ALBEDO *= 1.+.12*hash(floor(world.xz*20.))*fine;
	}
}
