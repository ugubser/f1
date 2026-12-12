// World-space wind front shared by cloth, vegetation and the harbour surface.
float gust_at(vec2 coords, float t) {
	return sin(t * 1.65 + dot(coords, vec2(-0.097, 0.041)));
}
