// The towers are built from individual stones in icheri.py. Preserve the
// colour of each one, including the darker backing visible in the joints.
// Only the fine pores and longer rain streaks come from the texture maps.
vec3 baku_stone(vec3 tint, vec2 uv, float finish, out vec2 bump) {
	float castle = step(.335,finish);
	vec2 grain = uv*vec2(2.19,1.8);
	float pores = texture(plaster,grain).g;
	float variation = texture(plaster,uv*vec2(.58,.126)).g;
	float flakes = texture(blocks,uv*.85).g;
	vec2 relief = texture(plaster_normal,grain).rg*2.-1.;
	bump = relief*mix(.22,.53,castle);
	float stone = mix(.834+.35*pores,.62+.22*pores+.94*flakes,castle);
	float patina = smoothstep(.21,.57,variation+.14*(pores-.56));
	return tint*stone*mix(vec3(.88,.837,.785),vec3(1.05,1.043,1.04),patina);
}

// The balcony glass reflects the opposite houses and an intermittent slice
// of sky above the narrow street. Keep the parallax behind the sill.
vec3 baku_glass(vec3 ray, vec2 wall, float curtain) {
	float roof = .27+.11*cos(8.*ray.x+5.*ray.z)+.025*sin(.84*wall.x);
	float sky = smoothstep(roof-.06,roof+.04,ray.y);
	float blind = .5+.5*cos(8.*ray.y+1.7*wall.x);
	vec3 houses = mix(vec3(.016,.02,.025),vec3(.076,.067,.053),blind);
	return mix(houses,vec3(.082,.143,.216),sky)*(.84-.46*curtain);
}

// Two columns of 256 panoramas from tools/baku_reflections.gd. Sample the
// neighbours explicitly, including the column boundary and the lap seam.
uniform sampler2D baku_skyline : source_color, filter_linear, repeat_disable;

vec3 baku_view(float probe, vec2 view_uv) {
	vec2 cell = vec2(mod(floor(probe/256.),2.),mod(probe,256.));
	return textureLod(baku_skyline,(cell+view_uv)/vec2(2.,256.),0.).rgb;
}

void baku_reflection(inout Pavement road, float station, vec3 incoming, vec3 up, float coat) {
	// Retain the open sky above the captured arc and along the pit lane.
	vec3 ray = reflect(incoming,normalize(up+vec3(road.bump.x,0.,road.bump.y)));
	float slope = ray.y/max(.01,length(ray.xz));
	float visibility = ribbon.z*smoothstep(-.015,.028,slope)*(1.-smoothstep(.53,.68,slope));
	float yaw = fract(atan(ray.x,-ray.z+.00001)/TAU+.125);
	vec2 uv = clamp(vec2(yaw,slope/.68),vec2(.5/256.,.5/32.),vec2(255.5/256.,31.5/32.));
	float probe = station*512./float(textureSize(road_profile,0).x);
	vec3 skyline = mix(baku_view(floor(probe),uv),baku_view(floor(probe)+1.,uv),
		smoothstep(0.,1.,fract(probe)));
	float film = 1.-smoothstep(.101,.32,road.roughness);
	float grazing = pow(1.-clamp(slope,0.,1.),3.);
	// As the water disperses in the wheel tracks, return smoothly to the
	// actual albedo. Reduce the uniform sky response by the same fraction.
	vec3 reflection = skyline*(.11+.46*grazing)*(.29+.71*film);
	road.glow = mix(road.glow,reflection*coat,visibility);
	road.specular *= 1.-.81*visibility*coat;
}

// Quay blocks and park paths use different modules. Fade the paving joints
// with pixel size to avoid a high-frequency pattern from the aerial camera.
vec3 baku_paving(vec3 tint, vec2 ground, float finish) {
	vec2 p = mat2(vec2(.914,.406),vec2(-.406,.914))*ground;
	vec2 unit = finish < .39 ? vec2(.54,.28) : vec2(.81,.57);
	vec2 q = p/unit;
	vec2 spread = fwidth(q);
	q.x += .5*mod(floor(q.y),2.);
	vec2 joint = abs(fract(q)-.5);
	float seam = max(band(.5-joint.x,.019,spread.x),band(.5-joint.y,.021,spread.y));
	float stone = fract(sin(dot(floor(q),vec2(1.417,67.1)))*299.4);
	float detail = 1.-smoothstep(.11,.64,max(spread.x,spread.y));
	float traffic = textureLod(paving,ground*.069,1.).g;
	float pores = texture(plaster,ground*.43).g;
	return tint*(.69+.22*pores+.27*traffic)*(1.+((stone-.5)*.15-.37*seam)*detail);
}
