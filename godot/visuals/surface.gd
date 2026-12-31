extends RefCounted
## Decorative rubber and paving only. Sample the *physical* ribbon once when
## loading a city. No dependency on a driver, event clock or starting grid.
# Keep the first three entries paired with the fitted G51a materials.
enum Finish { ORIGINAL, MONZA, MONACO, SINGAPORE, PARK, STREET, FLOODLIT, STRIP, BAKU, MIAMI }
const Venues = preload("res://venues.gd")
const VERGE = preload("res://visuals/verge.gdshader")
const DAYLIGHT_PROBES := [Venues.BAKU, Venues.MIAMI]
const CIRCUIT_FINISH := {
	Venues.MONZA: Finish.MONZA,
	Venues.MONACO: Finish.MONACO,
	Venues.SINGAPORE: Finish.SINGAPORE,
	Venues.VEGAS: Finish.STRIP,
	Venues.BAKU: Finish.BAKU,
	Venues.MELBOURNE: Finish.STREET,
	Venues.MIAMI: Finish.MIAMI,
	Venues.MADRID: Finish.STREET,
}


static func style(id: int) -> Finish:
	if CIRCUIT_FINISH.has(id):
		return CIRCUIT_FINISH[id]
	return Finish.FLOODLIT if Venues.RACES[id].night else Finish.PARK


static func apply(material: ShaderMaterial, id: int, line: PackedVector3Array):
	if id == Venues.SHANGHAI_2026:
		# 2026 has its own timing and pit alignment. The shared road mesh
		# still uses the original 5375 cross-sections for its texture UVs.
		line = PackedVector3Array()
		for p in Venues.survey(Venues.SHANGHAI).path:
			line.append(Vector3(p[0], p[1], p[2]))
	material.set_shader_parameter("road_style", style(id))
	material.set_shader_parameter("aggregate", preload("res://art/fairmont/asphalt_02_diff_1k.jpg"))
	material.set_shader_parameter("road_profile", ImageTexture.create_from_image(profile(line)))


static func verge(source: ShaderMaterial, monza: bool) -> ShaderMaterial:
	var grass := ShaderMaterial.new()
	grass.shader = VERGE
	for key in ["grass", "grass_normal"]:
		grass.set_shader_parameter(key, source.get_shader_parameter(key))
	grass.set_shader_parameter("local_tint", not monza)
	return grass


static func profile(line: PackedVector3Array) -> Image:
	var n := line.size()
	var turn := PackedFloat32Array()
	var stations := PackedColorArray()
	turn.resize(n)
	stations.resize(n)
	# A signed bend over two short chords suppresses survey noise. Positive
	# means right in XZ, in the same direction as increasing lateral UV.
	for i in n:
		var a := line[i] - line[i - 19]
		var b := line[(i + 19) % n] - line[i]
		var angle := Vector2(a.x, a.z).angle_to(Vector2(b.x, b.z))
		turn[i] = tanh(2.75 * angle)
	for i in n:
		var corner := turn[i]
		var approach := turn[(i + 57) % n]
		var exit := turn[i - 43]
		# Draw a fan from the outside of a corner to the apex, then back
		# out. Compress double bends so the marks stay inside the kerbs.
		var lane := .285 * tanh(1.72 * corner - 1.08 * approach - .88 * exit)
		var braking := maxf(absf(approach), .78 * absf(turn[(i + 105) % n]))
		var load := minf(1., braking + .74 * absf(corner))
		stations[i] = Color(line[i].x, line[i].z, lane, load)
	return Image.create_from_data(n, 1, false, Image.FORMAT_RGBAF, stations.to_byte_array())
