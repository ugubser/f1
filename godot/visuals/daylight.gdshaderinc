// Two columns of 256 panoramas from tools/daylight_reflections.gd. Sample the
// neighbours explicitly, including the column boundary and the lap seam.
uniform sampler2D daylight_skyline : source_color, filter_linear, repeat_disable;

vec3 daylight_view(float probe, vec2 view_uv) {
	vec2 cell = vec2(mod(floor(probe/256.),2.),mod(probe,256.));
	return textureLod(daylight_skyline,(cell+view_uv)/vec2(2.,256.),0.).rgb;
}

void daylight_reflection(inout Pavement road, float station, vec3 incoming, vec3 up, float coat) {
	// Retain the open sky above the captured arc and along the pit lane.
	vec3 ray = reflect(incoming,normalize(up+vec3(road.bump.x,0.,road.bump.y)));
	float slope = ray.y/max(.01,length(ray.xz));
	float visibility = ribbon.z*smoothstep(-.015,.028,slope)*(1.-smoothstep(.53,.68,slope));
	float yaw = fract(atan(ray.x,-ray.z+.00001)/TAU+.125);
	vec2 uv = clamp(vec2(yaw,slope/.68),vec2(.5/256.,.5/32.),vec2(255.5/256.,31.5/32.));
	float probe = station*512./float(textureSize(road_profile,0).x);
	vec3 skyline = mix(daylight_view(floor(probe),uv),daylight_view(floor(probe)+1.,uv),
		smoothstep(0.,1.,fract(probe)));
	float film = 1.-smoothstep(.101,.32,road.roughness);
	float grazing = pow(1.-clamp(slope,0.,1.),3.);
	// As the water disperses in the wheel tracks, return smoothly to the
	// actual albedo. Reduce the uniform sky response by the same fraction.
	vec3 reflection = skyline*(.11+.46*grazing)*(.29+.71*film);
	road.glow = mix(road.glow,reflection*coat,visibility);
	road.specular *= 1.-.81*visibility*coat;
}
