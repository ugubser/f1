// The off-screen LED banks are often above or behind the camera. Use the
// actual fixture locations from the Blender bake for the reflected highlights,
// including on Standard where screen-space reflections are disabled.
uniform sampler2D marina_lights : filter_nearest, repeat_disable;

float bank_light(vec3 ray, float s, vec3 p, float film) {
	float count = float(textureSize(marina_lights,0).x);
	float along = mod(s, count);
	vec2 before = texelFetch(road_profile, ivec2(int(mod(along-2.,count)),0), 0).xy;
	vec2 after = texelFetch(road_profile, ivec2(int(mod(along+2.,count)),0), 0).xy;
	vec2 direction = normalize(after-before);
	// Project towards the lamp plane along the local road tangent. The
	// angular separation from the actual light rejects rays across bends.
	float distance_up = 9.533 / max(.085,ray.y);
	float target = along + dot(direction,ray.xz)*distance_up;
	// Manual filtering avoids requiring filterable 32-bit float textures.
	vec4 a = texelFetch(marina_lights,ivec2(int(mod(target,count)),0),0);
	vec4 b = texelFetch(marina_lights,ivec2(int(mod(target+1.,count)),0),0);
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

void night_finish(inout Pavement road, vec2 uv, vec3 position, vec3 incoming) {
	float depth = texture(track_water, uv*water_uv.xz+water_uv.yw).r;
	float film = smoothstep(.14,.6,depth+.92*(road.stain-.64)-.095*road.wear);
	float coat = smoothstep(.008,.47,depth);
	road.bump *= mix(1., .15-.088*film, coat);
	rain_rings(road, position, coat);
	vec3 n = normalize(vec3(-road.bump.x,1.,road.bump.y));
	vec3 ray = reflect(incoming,n);
	float grazing = pow(1.-clamp(ray.y,0.,1.),3.);
	float bank = bank_light(ray,uv.y,position,film) * ribbon.z;
	road.glow += coat * (.25+.75*film) * (vec3(.011,.021,.042)*grazing
		+ vec3(1.,.975,.934)*bank*(.32+.64*grazing));
	road.paint *= 1. - coat*(.42+.20*film);
	road.roughness = mix(road.roughness, mix(.31,.144,film), coat);
	road.specular = mix(road.specular,.36,coat);
}
