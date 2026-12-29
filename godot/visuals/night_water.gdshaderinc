// The off-screen LED banks are often above or behind the camera. Use the
// actual fixture locations from the Blender bake for the reflected highlights,
// including on profiles without screen-space reflections.
uniform sampler2D street_lights : filter_nearest, repeat_disable;

uniform float fixture_height = 9.533;
uniform sampler2D strip_skyline : source_color, filter_linear, repeat_enable;

float bank_light(vec3 ray, float s, vec3 p, float film) {
	float count = float(textureSize(street_lights,0).x);
	float along = mod(s, count);
	vec2 before = texelFetch(road_profile, ivec2(int(mod(along-2.,count)),0), 0).xy;
	vec2 after = texelFetch(road_profile, ivec2(int(mod(along+2.,count)),0), 0).xy;
	vec2 direction = normalize(after-before);
	// Project towards the lamp plane along the local road tangent. The
	// angular separation from the actual light rejects rays across bends.
	float distance_up = fixture_height / max(.085,ray.y);
	float target = along + dot(direction,ray.xz)*distance_up;
	// Manual filtering avoids requiring filterable 32-bit float textures.
	vec4 a = texelFetch(street_lights,ivec2(int(mod(target,count)),0),0);
	vec4 b = texelFetch(street_lights,ivec2(int(mod(target+1.,count)),0),0);
	vec4 lamp = mix(a,b,fract(target));
	if (a.w*b.w == 0. || distance(a.xyz,b.xyz)>4.) {
		lamp = fract(target) < .5 ? a : b;
		lamp.w *= abs(2.*fract(target)-1.);
	}
	vec3 delta = lamp.xyz-p;
	float d = max(1.,length(delta));
	vec3 miss = ray - delta/d;
	vec2 across = vec2(-direction.y,direction.x);
	vec2 error = vec2(dot(miss.xz,across),dot(miss.xz,direction));
	vec2 blur = vec2(.41, .68)/d + mix(vec2(.045,.088),vec2(.016,.043),film);
	error /= blur;
	float core = dot(error,error) + 130.*miss.y*miss.y;
	return lamp.w*smoothstep(.07,.155,ray.y)*(.91*exp(-core)+.09*exp(-.13*core));
}

// Upper-hemisphere views at 256 points along the racing line, captured
// from this city in tools/vegas_reflections.gd. Blend in distance, never
// across the vertical border between two adjacent 32-row panoramas.
vec3 strip_reflection(vec3 ray, float station, vec3 position, float time) {
	float slope = ray.y / max(.01, length(ray.xz));
	float horizon = smoothstep(-.02,.024,slope) * (1. - smoothstep(.53,.68,slope));
	float yaw = atan(ray.x,-ray.z) / 6.28318531 + .125;
	float rows = float(textureSize(strip_skyline,0).y) / 32.;
	float probe = station * rows / float(textureSize(road_profile,0).x);
	float v = clamp(slope/.68,.5/32.,31.5/32.);
	vec2 coords = vec2(yaw, (floor(probe)+v)/rows);
	vec4 a = textureLod(strip_skyline,coords,0.);
	vec4 b = textureLod(strip_skyline,coords+vec2(0.,1./rows),0.);
	vec4 view = mix(a,b,smoothstep(0.,1.,fract(probe)));
	// Intersect the actual 79.7 m shell. The second exposure excludes
	// portions hidden behind a stand, wall or bridge. Never reflect an
	// old frame of the animation, even when the driver pauses or looks back.
	vec3 to_globe = vec3(-77.,36.2,-1262.) - position;
	float depth = dot(to_globe,ray);
	vec3 away = depth * ray - to_globe;
	float disc = 79.7*79.7 - dot(away,away);
	if (view.a < .999 && depth > 0. && disc > 0.) {
		vec3 hit = normalize(away - ray*sqrt(disc));
		vec2 angles = vec2(atan(hit.z,hit.x),asin(clamp(hit.y,-1.,1.)));
		view.rgb += (1.-view.a)*smoothstep(0.,360.,disc)*racing_globe(angles,time,0.);
	}
	return view.rgb * horizon;
}

void night_finish(inout Pavement road, vec2 uv, vec3 position, vec3 incoming, vec3 up, float time) {
	float depth = texture(track_water, uv*water_uv.xz+water_uv.yw).r;
	float film = smoothstep(.14,.6,depth+.92*(road.stain-.64)-.095*road.wear);
	float coat = smoothstep(.008,.47,depth);
	road.bump *= mix(1., .15-.088*film, coat);
	rain_rings(road, position, coat);
	// Use the deck normal on the cambered Vegas streets.
	vec3 normal = road_style == STRIP ? up : vec3(0.,1.,0.);
	vec3 n = normalize(normal + vec3(-road.bump.x,0.,road.bump.y));
	vec3 ray = reflect(incoming,n);
	float grazing = pow(1.-clamp(ray.y,0.,1.),3.);
	float bank = bank_light(ray,uv.y,position,film) * ribbon.z;
	road.glow += coat * (.25+.75*film) * (vec3(.011,.021,.042)*grazing
		+ vec3(1.,.975,.934)*bank*(.32+.64*grazing));
	if (road_style == STRIP && ribbon.z > 0. && coat > .001) {
		vec3 city = strip_reflection(ray,uv.y,position,time);
		road.glow += ribbon.z * city * coat * (.19+.81*film) * (.18+.46*grazing);
	}
	road.paint *= 1. - coat*(.42+.20*film);
	road.roughness = mix(road.roughness, mix(.31,.144,film), coat);
	road.specular = mix(road.specular,.36,coat);
}
