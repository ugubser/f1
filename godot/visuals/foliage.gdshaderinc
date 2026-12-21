// Place broad shade on the inside of the canopy and a warmer translucent
// rim on exposed leaves. Variation is anchored to each tree, never to time.
uniform bool detailed = false;
uniform bool floodlit = false;
varying vec3 branch;

vec3 branch_light(vec3 origin, vec3 vertex, vec3 normal) {
	float seed = fract(sin(dot(origin.xz, vec2(3.27,.87))) * 731.62);
	float outer = smoothstep(.6,4.8,length(vertex.xz));
	float sky = clamp(.48+.28*normal.y+.23*outer,.12,1.);
	return vec3(seed,sky,vertex.y);
}

vec3 leaf_tint(vec3 hue, vec3 light, float face) {
	vec3 seasonal = mix(vec3(.80,.96,1.02),vec3(1.04,1.,.77),light.x);
	vec3 lamp = floodlit ? vec3(.94,1.03,1.12) : vec3(1.08,1.,.91);
	float rim = (1.-abs(face)) * light.y;
	return hue * seasonal * mix(vec3(.55,.64,.71),lamp,light.y) * (1.+.21*rim);
}
