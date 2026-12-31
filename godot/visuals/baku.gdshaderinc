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
