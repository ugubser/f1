extends RefCounted
## Shared web artwork in the local frame of one surveyed lap per circuit.
const ROOT := "res://art/calendar/"
const Venues = preload("res://venues.gd")
var sites: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ROOT + "index.json"))
var names := {}


func _init():
	for title in sites:
		names[int(sites[title].id)] = title
		for variant in sites[title].get("variants", []):
			names[int(variant)] = title


func reference_id(title: String, session: int) -> int:
	var site: Dictionary = sites.get(title, {})
	return session if float(session) in site.get("variants", []) else int(site.get("id", -1))


## Only select installed artwork. Starting a tour never opens a replay or a live view.
func tour_id(args: PackedStringArray) -> int:
	var option := args.find("--tour")
	if option < 0:
		return Venues.MONACO
	var name := args[option + 1].strip_edges().to_upper() if option + 1 < args.size() else ""
	if name.replace("-", " ") in ["EMILIA ROMAGNA", "AUTODROMO ENZO E DINO FERRARI"]:
		return Venues.IMOLA
	if name in ["SAUDI ARABIA", "JEDDAH CORNICHE CIRCUIT"]:
		return Venues.JEDDAH
	if name in ["BAHRAIN", "BAHRAIN INTERNATIONAL CIRCUIT"]:
		return Venues.BAHRAIN
	if name.replace(" ", "") == "ABUDHABI":
		return Venues.ABUDHABI
	if name == "SHANGHAI" and tour_year(args) == 2026:
		return Venues.SHANGHAI_2026
	if name.replace(" ", "") == "SHANGHAI2026":
		return Venues.SHANGHAI_2026
	for id in ids():
		var site: Dictionary = Venues.RACES[id] if id in Venues.RACES else info(id)
		if name == site.title or name == names[id].to_upper() or name == str(id):
			return id
	push_warning("Unknown offline tour '%s'. Opening Monaco." % name)
	return Venues.MONACO


func tour_year(args: PackedStringArray, id: int = Venues.MONACO) -> int:
	var at := args.find("--year")
	if at >= 0 and at + 1 < args.size() and args[at + 1].is_valid_int():
		return int(args[at + 1])
	return Venues.reference_year(id)


func ids() -> Array:
	var result := Venues.RACES.keys()
	for id in names:
		if not result.has(id):
			result.append(id)
	return result


func info(id: int) -> Dictionary:
	var name: String = names[id]
	var site: Dictionary = sites[name]
	return {
		"title":
		(
			{
				"Spa-Francorchamps": "SPA",
				"Kuala Lumpur": "SEPANG"
			}
			. get(name, name.to_upper())
		),
		"slug": str(id),
		"sections": [],
		"night": site.light != "day",
		"details": [],
		"radii": [],
		"width": site.width,
		"light": site.light
	}


func survey(id: int) -> Dictionary:
	var data: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(ROOT + str(id) + ".json")
	)
	for p in data.path:
		p[1] += 1.42
	data.offset = [0., 0.]
	data.fit = [1., 0.]
	data.landmarks = []
	data.cameras = []
	return data


static func read_block(bytes: StreamPeerBuffer) -> PackedByteArray:
	return bytes.get_data(bytes.get_u32())[1]


static func surface(city: Node3D, arrays: Array, material: Material):
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var item := MeshInstance3D.new()
	item.mesh = mesh
	item.material_override = material
	city.add_child(item)


static func landscape(view, data: Dictionary):
	if not data.has("count"):
		return
	var prefix := ROOT + str(view.venue.slug)
	var bytes := StreamPeerBuffer.new()
	bytes.data_array = FileAccess.get_file_as_bytes(prefix + ".mesh.gz").decompress_dynamic(
		128 * 1024 * 1024, FileAccess.COMPRESSION_GZIP
	)
	for i in data.count:
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = read_block(bytes).to_vector3_array()
		arrays[Mesh.ARRAY_NORMAL] = read_block(bytes).to_vector3_array()
		arrays[Mesh.ARRAY_COLOR] = read_block(bytes).to_color_array()
		arrays[Mesh.ARRAY_TEX_UV] = read_block(bytes).to_vector2_array()
		arrays[Mesh.ARRAY_INDEX] = read_block(bytes).to_int32_array()
		var mat := ShaderMaterial.new()
		mat.shader = preload("res://art/calendar/site.gdshader")
		var street: bool = data.street and i == data.count - 1
		mat.set_shader_parameter("atlas", load(prefix + ("-street" if street else "") + ".png"))
		mat.set_shader_parameter("night", view.venue.night)
		mat.set_shader_parameter("street", street)
		surface(view.city, arrays, mat)
	assert(bytes.get_available_bytes() == 0)


# Lay continuous strips over the same vertices used for wheel contact.
static func pavement(view, road):
	# Merge the height of the fitted pit trace into the main surface where
	# the two strips meet. Timing elevations can disagree at a junction.
	for i in range(road.main_size, road.line.size()):
		var pos: Vector3 = road.line[i]
		var cell: Vector2i = road.cell_at(pos)
		var dist := 14.
		var height := pos.y
		for x in range(-1, 2):
			for y in range(-1, 2):
				for j in road.cells.get(cell + Vector2i(x, y), []):
					if j >= road.main_size:
						continue
					var delta: Vector3 = pos - road.line[j]
					var d := Vector2(delta.x, delta.z).length()
					if d < dist:
						dist = d
						height = road.line[j].y
		pos.y = lerpf(height, pos.y, smoothstep(view.venue.width * .5 + 2., 14., dist))
		road.line[i] = pos
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var faces := []
	var stripe := SurfaceTool.new()
	stripe.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in road.line.size():
		var j: int = road.shift(i, 1)
		if i == j:
			continue
		var main: bool = i < road.main_size
		var r: float = view.venue.width * .5 if main else 4.
		var lift := Vector3.ZERO if main else Vector3.DOWN * .02
		var a: Vector3 = road.line[i] + lift
		var b: Vector3 = road.line[j] + lift
		var ra: Vector3 = road.tangent(i).cross(Vector3.UP).normalized()
		var rb: Vector3 = road.tangent(j).cross(Vector3.UP).normalized()
		var v := [a - ra * r, a + ra * r, b + rb * r, b - rb * r]
		for k in [0, 1, 2, 0, 2, 3]:
			st.set_color(Color(.255, .263, .274, .1))
			st.set_uv(Vector2(1. if k in [1, 2] else 0., 0.))
			st.add_vertex(v[k])
		faces.append([v[0], v[1], v[2]])
		faces.append([v[0], v[2], v[3]])
		for side in [-1., 1.]:
			var edge: float = side * (r - .3)
			band(stripe, a + ra * edge, b + rb * edge, ra, rb, .16, .025, Color.WHITE)
			var bend: float = (
				road.tangent(road.shift(i, -4)).cross(road.tangent(road.shift(i, 4))).y
			)
			if main and absf(bend) > .074:
				band(
					stripe,
					a + ra * side * (r + .35),
					b + rb * side * (r + .35),
					ra,
					rb,
					.83,
					.018,
					Color("f43832") if i % 4 < 2 else Color.WHITE
				)
		if i == 0:
			band(stripe, a, b.lerp(a, .78), ra, rb, 2 * r, .04, Color.WHITE)
	for tool in [st, stripe]:
		tool.generate_normals()
		var node := MeshInstance3D.new()
		node.mesh = tool.commit()
		var mat: Material
		if tool == st:
			mat = preload("res://art/fairmont/stone.tres").duplicate()
			mat.set_shader_parameter("tunnel", false)
		else:
			mat = StandardMaterial3D.new()
			mat.vertex_color_use_as_albedo = true
			mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		node.material_override = mat
		view.city.add_child(node)
	return faces


static func band(
	tool: SurfaceTool,
	a: Vector3,
	b: Vector3,
	ra: Vector3,
	rb: Vector3,
	w: float,
	h: float,
	c: Color
):
	var v := [a - ra * w * .5, a + ra * w * .5, b + rb * w * .5, b - rb * w * .5]
	for k in [0, 1, 2, 0, 2, 3]:
		tool.set_color(c)
		tool.add_vertex(v[k] + Vector3.UP * h)


static func viewpoints(view):
	var n: int = view.path.size()
	var bounds := AABB(view.path[0], Vector3.ZERO)
	for p in view.path:
		bounds = bounds.expand(p)
	for k in 9:
		var i := floori(n * [0., .13, .31, .55, .78, 0., .22, .47, .89][k])
		var aim: Vector3 = view.point_at(i)
		var f: Vector3 = (view.point_at(i + 4) - aim).normalized()
		var eye := aim - f * 19 + f.cross(Vector3.UP) * 4. + Vector3.UP * 4.
		var title := "Trackside %02d" % (k + 1)
		if k == 5:
			aim = bounds.get_center()
			eye = aim + Vector3(0, 1, .43) * maxf(bounds.size.x, bounds.size.z) * 1.3
			title = "Full circuit"
		elif k % 2 == 1:
			eye = aim + Vector3(36, 68, 41)
			title = "Aerial %02d" % (k + 1)
		var pose := Transform3D(Basis.IDENTITY, eye).looking_at(aim)
		view.presets.append(
			{"pose": pose, "fov": 69., "title": title, "radius": eye.distance_to(aim)}
		)
		if k >= 6:
			view.details.append(title)


static func illuminate(view):
	var dusk: bool = view.venue.light == "dusk"
	var sky := ShaderMaterial.new()
	sky.shader = preload("res://art/vegas/dusk.gdshader")
	view.env.sky.sky_material = sky
	view.env.glow_enabled = true
	view.env.glow_intensity = .54
	view.env.fog_light_color = Color("c37b62") if dusk else Color("374874")
	view.env.fog_density = .00016
	view.env.ambient_light_energy = .23
	view.sun.light_energy = .49 if dusk else .18
	for i in range(0, view.path.size(), 12):
		preload("res://night.gd").lamp(
			view, view.path[i] + Vector3.UP * 7.7, Color("dfedff"), 9., 24.
		)


# Solve a similarity transform from world metres to session metres. Compare
# arc length samples at each possible timing-line phase, then refine the phase.
static func samples(points: PackedVector2Array, n: int) -> Dictionary:
	var distance := PackedFloat64Array([0.])
	for i in points.size():
		distance.append(distance[-1] + points[i].distance_to(points[(i + 1) % points.size()]))
	var result := PackedVector2Array()
	var center := Vector2.ZERO
	var j := 0
	for i in n:
		var d := distance[-1] * i / n
		while j + 1 < points.size() and distance[j + 1] < d:
			j += 1
		var f: float = (d - distance[j]) / maxf(.001, distance[j + 1] - distance[j])
		var p := points[j].lerp(points[(j + 1) % points.size()], f)
		result.append(p)
		center += p / n
	for i in n:
		result[i] -= center
	return {"p": result, "center": center, "length": distance[-1]}


static func register(path: PackedVector3Array, rows: Array) -> Dictionary:
	if rows.size() < 3:
		return {}
	const N := 512
	var x := PackedVector2Array()
	var y := PackedVector2Array()
	for p in path:
		x.append(Vector2(p.x, p.z))
	for p in rows:
		y.append(Vector2(p[1], -p[2]) * .1)
	# A feed can include the first fix of the next lap. Counting the
	# short reverse trip to close the loop shifts every distance sample.
	# Only trim a fix on the first straight whose incoming segment has
	# already crossed the first point. Never change the recorded rows.
	if y.size() > 3:
		var seam := y[-1] - y[0]
		var first := y[1] - y[0]
		if (
			seam.dot(first) > 0.
			and seam.length() < first.length()
			and (y[-2] - y[0]).dot(first) < 0.
			and Geometry2D.get_closest_point_to_segment(y[0], y[-2], y[-1]).distance_to(y[0]) < .2
		):
			y.resize(y.size() - 1)
	var a := samples(x, N)
	var b := samples(y, N)
	if a.length < 100 or absf(b.length / a.length - 1.) > .065:
		return {}
	var best := INF
	var phase := 0.
	var fit := Vector2.ZERO
	for level in [1., .125, .015625]:
		var start := phase
		for k in range(0, N, 1) if level == 1 else range(-8, 9):
			var delta: float = start + k * level
			var sum := Vector2.ZERO
			var norm := 0.
			var step := 4 if level == 1 else 1
			for i in range(0, N, step):
				var u: Vector2 = a.p[i]
				var j := posmod(i + floori(delta), N)
				var v: Vector2 = b.p[j].lerp(b.p[(j + 1) % N], delta - floor(delta))
				sum += Vector2(u.dot(v), u.cross(v))
				norm += u.length_squared()
			var trial := sum / norm
			var error := 0.
			for i in range(0, N, step):
				var u: Vector2 = a.p[i]
				var j := posmod(i + floori(delta), N)
				var v: Vector2 = b.p[j].lerp(b.p[(j + 1) % N], delta - floor(delta))
				error += v.distance_squared_to(
					Vector2(u.dot(Vector2(trial.x, -trial.y)), trial.x * u.y + trial.y * u.x)
				)
			error *= float(step) / N
			if error < best:
				best = error
				fit = trial
				phase = delta
		best = INF if level > .02 else best
	if best > 5. * 5. or absf(fit.length() - 1.) > .04:
		return {}
	var center: Vector2 = a.center
	var offset: Vector2 = (
		b.center - Vector2(fit.x * center.x - fit.y * center.y, fit.y * center.x + fit.x * center.y)
	)
	return {"offset": offset, "fit": fit, "error": sqrt(best)}


# An unknown layout can still render a ribbon from its own timed points.
static func fallback(shape: Dictionary) -> Dictionary:
	var path := []
	var pit := []
	for p in shape.points:
		path.append(
			[p[1] * .1, 1.42 + (p[3] * .1 if p.size() > 3 and p[3] != null else 0.), -p[2] * .1]
		)
	if shape.get("pitLane"):
		for p in shape.pitLane.points:
			pit.append([p[0] * .1, p[2] * .1, -p[1] * .1])
	return {
		"venue":
		{
			"title": "SESSION",
			"slug": "session",
			"night": false,
			"width": 12.,
			"details": [],
			"radii": [],
			"sections": []
		},
		"path": path,
		"pit": pit,
		"offset": [0, 0],
		"fit": [1, 0],
		"landmarks": [],
		"cameras": []
	}
