extends RefCounted
## Metres in the XZ plane. The survey supplies contact and timing geometry.
## It never sets the driver's heading, speed or lateral position.
const Road = preload("res://replay/road.gd")
const Vehicle = preload("res://replay/vehicle.gd")
const Surface = preload("res://drive/surface.gd")
const PitPath = preload("res://drive/pit_path.gd")
const Venues = preload("res://venues.gd")
const Roster = preload("res://drive/racing/roster.gd")

# The surveys have different origins, grid sides, baked road strips and
# timing gates. Only the circuit knows where those are. Distances are local
# survey stations, not official race lengths.
var id: int
var event_roster: Roster
var roster: Roster
var title: String
var directory: String
var event: String
var approach: int
var rolling_kmh: float
var checkpoints: Array
var turns: Array
var sections: Array
var gates: Array
var sectors: Array
var grid_range: Vector2i
var recorded_slot: int
var full_laps: int
var pace_ms: float
var marks: Array
var passing_zones: Array[Vector2i] = []
var queue_zone := Vector2i.ZERO
var gantry: int
var gantry_height := 6.226
var gantry_shift := 0.
var gantry_pitch := .76
var panels: Array
var pit_path: PitPath
var uniform_pit := false
var pit_blend := 0
var pit_side := 1.
var pit_in: int
var pit_out: int
var pit_kmh: int
var pit_approach_distance := 195.
var pit_approach_lane := 0.
var shared_entry_end := -1.
var entry_clearance := 0.
var limit_start: float
var limit_end: float
var merge_lane: float
var merge_start: float
var service_offset: float
var safety_bay: float
var safety_offset: float
var lanes := PackedVector2Array()
var tunnel := Vector2i.ZERO
var distances: Array:
	get:
		return [1, 3, 10, full_laps]

var road: Road
var vehicle: Vehicle
var points := PackedVector2Array()
var widths := PackedFloat32Array()
var surface: Surface
var length: int
var strips: int


func _init(survey: Road, session: int):
	id = session
	title = Venues.RACES[id].title
	directory = "res://art/%s/" % Venues.RACES[id].slug
	road = survey
	length = road.main_size
	load_course()
	var file := Venues.directory(id) + "road.json"
	var faces: Array = JSON.parse_string(FileAccess.get_file_as_string(file))
	for i in length:
		points.append(flat(road.line[i]))
	build_surface(faces)
	pit_path = PitPath.new(road, pit_in, pit_out, uniform_pit, pit_blend)
	# The guided target and rival planner need room to turn away before
	# reaching a wall. Look back from the narrowest point, including wrap.
	for i in length:
		var wall := surface.nearest[i]
		var edge := Vector2(surface.edge(i, -1.), surface.edge(i, 1.)) - Vector2.ONE * 1.42
		lanes.append(edge.min(wall - Vector2.ONE * 1.39))
	for j in length * 2:
		var i := length - 1 - j % length
		lanes[i] = lanes[i].min(lanes[(i + 1) % length] + Vector2.ONE * .047)
	vehicle = Vehicle.new(road, "", faces, id)
	assert(gates[-1] < pit_in and gates.has(sectors[0]) and gates.has(sectors[1]))


## This profile contains reviewed landmarks and pit geometry. Keep station indices integral even though JSON uses floats.
func load_course():
	var path := directory + "course.json"
	var course: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	event_roster = Roster.new(id, course)
	roster = event_roster
	assert(course.session == id and course.survey.stations == length)
	assert(course.survey.pit == road.line.size() - length)
	assert(course.survey.banking == road.banking.size())
	strips = int(course.survey.strips)
	event = course.event
	approach = int(course.approach)
	rolling_kmh = course.rolling_kmh
	for row in course.turns:
		turns.append([int(row[0]), int(row[1]), row[2], int(row[3])])
	for section in course.sections:
		for key in ["start", "finish", "kmh", "turn"]:
			section[key] = int(section[key])
		sections.append(section)
	checkpoints = indices(course.checkpoints)
	gates = indices(course.gates)
	sectors = indices(course.sectors)
	panels = indices(course.panels)
	recorded_slot = int(course.recorded_slot)
	grid_range = station_pair(course.grid_range)
	full_laps = roster.full_laps
	pace_ms = course.pace_ms
	for mark in course.marks:
		marks.append([int(mark[0]), mark[1]])
	for zone in course.passing_zones:
		passing_zones.append(station_pair(zone))
	queue_zone = station_pair(course.queue_zone)
	tunnel = station_pair(course.tunnel)
	gantry = int(course.gantry)
	gantry_height = course.gantry_height
	gantry_shift = course.get("gantry_shift", 0.)
	gantry_pitch = course.get("gantry_pitch", .76)

	var pit: Dictionary = course.pit
	pit_in = int(pit.pit_in)
	pit_out = int(pit.pit_out)
	pit_kmh = int(pit.pit_kmh)
	pit_side = pit.pit_side
	pit_approach_distance = pit.pit_approach_distance
	pit_approach_lane = pit.pit_approach_lane
	shared_entry_end = pit.shared_entry_end
	entry_clearance = pit.entry_clearance
	limit_start = pit.limit_start
	limit_end = pit.limit_end
	merge_lane = pit.merge_lane
	merge_start = pit.merge_start
	service_offset = pit.service_offset
	safety_bay = pit.safety_bay
	safety_offset = pit.safety_offset
	uniform_pit = pit.uniform_pit
	pit_blend = int(pit.get("blend", 0))


static func indices(data: Array) -> Array:
	return data.map(func(i): return int(i))


static func station_pair(pair: Array) -> Vector2i:
	return Vector2i(int(pair[0]), int(pair[1]))


func can_pass(i: int) -> bool:
	for span in passing_zones:
		if i >= span.x and i <= span.y:
			return true
	return passing_zones.is_empty()


func line_scale(i: int) -> float:
	if i >= queue_zone.x and i < queue_zone.y:
		return .32
	return .61 if surface.street else 1.


func build_surface(faces: Array):
	assert(strips > 0 and faces.size() >= 2 * strips * length)
	var data: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(directory + "drive.json")
	)
	assert(data.walls_mm.size() == length)
	# On a banked deck the first and last transverse strips provide
	# the paint edges. Each strip contains two triangles per station.
	var last := 2 * length * (strips - 1)
	var edges := PackedVector2Array()
	for i in length:
		# Use the smaller half only for conservative broad-phase tests.
		var a: Array = faces[2 * i][0]
		var b: Array = faces[last + 2 * i][1]
		var pair := Vector2(
			points[i].distance_to(Vector2(a[0], a[2])), points[i].distance_to(Vector2(b[0], b[2]))
		)
		edges.append(pair)
		widths.append(minf(pair.x, pair.y))
	# The Shanghai separator narrows the painted road over a continuous
	# deck. The triangles still supply the tyre height on either side.
	for cap in data.get("paint_caps", []):
		var i := int(cap[0])
		var edge := edges[i]
		edge[int(cap[1] > 0)] = cap[2] * .001
		edges[i] = edge
		widths[i] = minf(edge.x, edge.y)
	surface = Surface.new(widths)
	surface.street = true
	surface.edges = edges
	for i in length:
		var wall: Array = data.walls_mm[i]
		surface.left.append(Vector4(wall[0] * .001, 25., 0., 0.))
		surface.right.append(Vector4(wall[1] * .001, 25., 0., 0.))
	surface.add_kerbs(data.kerbs)
	surface.build_nearest()


func make_car(number: int, pair: String) -> MeshInstance3D:
	return vehicle.make_car(
		number, pair, str(number), Color.WHITE, Venues.RACES[id].night, id == Venues.SINGAPORE
	)


func grid_progress(station: float) -> float:
	# The first rows can be beyond the timing stripe while the rest
	# have yet to cross it. Never place the back of the grid a lap ahead.
	return wrapf(station, -length * .5, length * .5)


func on_grid(index: int) -> bool:
	if index < 0 or index >= length:
		return false
	if grid_range.x > grid_range.y:
		return index >= grid_range.x or index <= grid_range.y
	return index >= grid_range.x and index <= grid_range.y


func spawn_axis(index: int) -> Vector2:
	return direction(index)


static func flat(p: Vector3) -> Vector2:
	return Vector2(p.x, p.z)


func direction(i: int) -> Vector2:
	return points[posmod(i - 3, length)].direction_to(points[(i + 3) % length])


func point(s: float) -> Vector2:
	var index := floori(s)
	return points[posmod(index, length)].lerp(points[posmod(index + 1, length)], s - index)


## Only search consecutive main-road segments. The parallel pit lane and
## the opposite side of a chicane must never become a shortcut.
func project(pos: Vector2, previous: float) -> float:
	var best := INF
	var result := previous
	var from := floori(previous)
	for j in range(from - 4, from + 5):
		var i := posmod(j, length)
		var a := points[i]
		var v := points[(i + 1) % length] - a
		var weight := clampf((pos - a).dot(v) / v.length_squared(), 0., 1.)
		var d := pos.distance_squared_to(a + v * weight)
		if d < best:
			best = d
			result = j + weight
	return fposmod(result, float(length))


## The chase eye can swing beyond the street wall on a long camera arm.
## Constrain the eye, never the car. Search locally to avoid the pit deck.
func contain_eye(eye: Vector3, station: float) -> Vector3:
	if not surface.street:
		return eye
	var p := flat(eye)
	var s := station
	for j in 4:
		s = project(p, s)
	var forward := direction(int(s))
	var side := Vector2(-forward.y, forward.x)
	var lateral := side.dot(p - point(s))
	var wall := surface.barrier(int(s), lateral > 0.) - .42
	var shift := maxf(0., absf(lateral) - wall) * signf(lateral)
	return eye - Vector3(side.x, 0., side.y) * shift


func limit(i: int, offset: float, axis: Vector2) -> float:
	var wall := surface.nearest[i]
	var forward := direction(i)
	var extent := absf(forward.dot(axis)) * 1.04 + absf(forward.cross(axis)) * 3.05
	return (wall.y if offset > 0. else wall.x) - extent - .24


## Test the leading and trailing outside corners against the local wall.
## On a tight street hairpin the island can touch the sidepod first.
## XY is the outward normal, Z is the depth that needs resolving.
func contact(pos: Vector2, axis: Vector2, station: float, offset: float) -> Vector3:
	if absf(offset) < limit(int(station), offset, axis):
		return Vector3.ZERO
	var side := signf(offset)
	var edge := Vector2(-axis.y, axis.x)
	if axis.dot(direction(int(station))) < 0.:
		edge = -edge
	var hit := Vector3.ZERO
	for span in [-2.86, 0., 2.96] if surface.street else [-2.86, 2.96]:
		var tip: Vector2 = pos + axis * span + edge * side * 1.02
		var s := project(tip, station)
		var i := int(s)
		var a := surface.barrier(i, side > 0.)
		var b := surface.barrier((i + 1) % length, side > 0.)
		if not is_finite(a + b):
			continue
		var fwd := direction(i)
		var delta := side * fwd.cross(tip - point(s)) + .05 - lerpf(a, b, s - i)
		if delta > hit.z:
			var normal := (Vector2(-fwd.y, fwd.x) * side - fwd * (b - a)).normalized()
			hit = Vector3(normal.x, normal.y, delta)
	return hit


func out_of_bounds(i: int, offset: float) -> bool:
	return absf(offset) > surface.edge(i, offset) + 10.


func recovery(station: float) -> int:
	var result := approach
	for checkpoint in checkpoints:
		if station < checkpoint:
			break
		result = checkpoint
	return result


func next_turn(station: float) -> Array:
	for turn in turns:
		if station < turn[0] + 8:
			return turn
	return turns[0]


## Fit the chassis plane under the four wheel centres. Off the edge of the
## asphalt a missing wheel uses the local road grade up to the recovery limit.
func pose(pos: Vector2, axis: Vector2, station: float) -> Transform3D:
	var i := floori(station)
	var at := road.line[i].lerp(road.line[(i + 1) % length], station - i)
	var tangent := road.tangent(i)
	var right := Vector2(-axis.y, axis.x)
	var slopes := flat(tangent) * tangent.y / maxf(.5, flat(tangent).length_squared())
	var y := at.y + slopes.dot(pos - flat(at))
	var fl := wheel_height(pos, axis * 1.74 - right * .832, y, slopes, station)
	var fr := wheel_height(pos, axis * 1.74 + right * .832, y, slopes, station)
	var rl := wheel_height(pos, axis * -1.83 - right * .791, y, slopes, station)
	var rr := wheel_height(pos, axis * -1.83 + right * .791, y, slopes, station)
	var grade := ((fl + fr) - (rl + rr)) * .5 / 3.57
	var roll := ((fr - fl) / 1.664 + (rr - rl) / 1.582) * .5
	var x := Vector3(axis.x, grade, axis.y).normalized()
	var z := Vector3(right.x, roll, right.y)
	var up := z.cross(x).normalized()
	var floor_y := (fl + fr + rl + rr) * .25 + grade * .045
	return Transform3D(Basis(x, up, x.cross(up)), Vector3(pos.x, floor_y + .032, pos.y))


func wheel_height(
	pos: Vector2, offset: Vector2, height: float, slopes: Vector2, station: float
) -> float:
	var p := pos + offset
	var y := height + offset.dot(slopes)
	var gap := vehicle.surface_distance(Vector3(p.x, y + .5, p.y), Vector3.DOWN)
	if absf(gap - .5) < .25:
		y += .5 - gap
	var s := project(p, station)
	return y + surface.rise(int(s), direction(int(s)).cross(p - point(s)))
