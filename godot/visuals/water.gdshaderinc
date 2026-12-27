// Interactive uses the actual cross-track water grid and the weather clock.
// Historical wet races supply a single measured wetness for the whole road.
uniform sampler2D track_water : filter_linear, repeat_enable;
uniform vec4 water_uv = vec4(0.);
uniform float rainfall = 0.;
uniform float water_time = 0.;
uniform sampler2D overcast : filter_linear_mipmap, repeat_enable;

float wet_finish(inout Pavement road, vec2 uv, vec3 position, vec3 incoming) {
	// The street deck extends under the walls. Align the tyre paths in
	// the 10 m water grid with the visible tarmac, including Fairmont.
	if (road_style == MONACO && ribbon.z > .5) {
		uv.x = clamp(.5 + (uv.x - .5) * road_width(uv, position) / 10., 0., 1.);
	}
	float depth = texture(track_water, uv*water_uv.xz+water_uv.yw).r;
	float film = smoothstep(.14,.6,depth+.92*(road.stain-.64)-.095*road.wear);
	float coat = smoothstep(.008,.47,depth);
	float ripple = (texture(asphalt_rough,position.xz*.83+water_time*.16).r-.66)*road.fine;
	road.bump *= mix(1., .093+.08*film, coat);
	vec3 ray = reflect(incoming,normalize(vec3(road.bump.x,1.,road.bump.y)));
	vec2 sky = vec2(.5 + atan(ray.z,ray.x+.00001)/TAU, .5-asin(clamp(ray.y+.16,-1.,1.))/PI);
	vec3 cloud = min(textureLod(overcast,sky,2.2).rgb,vec3(1.4));
	float glint = .32+.68*pow(1.-clamp(ray.y,0.,1.),3.);
	// Broken cloud reflection behind the screen-space return. When cars
	// clear a section it must regain the dry surface, even in a wet race.
	road.glow += (vec3(.005,.01,.014)+.057*cloud)*glint*(.28+1.34*film+.31*ripple)*coat;
	road.paint *= 1. - coat*(.46+.17*film);
	road.roughness = mix(road.roughness, mix(.288,.104,film), coat);
	road.specular = mix(road.specular,.36,coat);
	return coat;
}
