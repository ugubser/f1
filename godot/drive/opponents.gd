extends RefCounted
## A presentation of the private recording, separate from the player's car.
## All positions come through the normal motion sampler and road projector.
const Track = preload("res://drive/track.gd")
const Car = preload("res://drive/car.gd")
const Standings = preload("res://drive/standings.gd")
const Road = preload("res://replay/road.gd")
const Field = preload("res://replay/field.gd")
const SEAT := Standings.SEAT

var replay: Field
var board: Standings
var track: Track
var grid := Transform3D.IDENTITY
var station := 0
var starting_rubber := Color("111319")
var pit := PackedFloat64Array()
var meshes := {}
var fades := {}
var dots := {}
var nearby := {}
var reference := false
var visible_count := 0
var hinted := false


func _init(field: Field, course: Track, table: Standings):
	replay = field
	track = course
	board = table
	# Preserve the projection along Monza's parallel straight. Where the
	# pit route cuts across the circuit, measure progress via its stripe.
	# Only the tower uses these values. The models follow recorded fixes.
	var road := track.road
	if not track.pit_path.uniform:
		for i in track.pit_path.points.size():
			var p := track.pit_path.progress(track.pit_path.distance_at(i))
			pit.append(fposmod(track.pit_in + p, track.length))
		return
	var s := float(road.nearest(road.line[track.length], Vector2.ZERO))
	for i in range(track.length, road.line.size()):
		s = track.project(Track.flat(road.line[i]), s)
		pit.append(s)


func load_grid() -> bool:
	var m = replay.motion
	if not m.state.get("geometry") or m.cars[SEAT].position != board.slot:
		return false
	var point := Road.RoadSample.new()
	var starters := {}
	for n in m.cars:
		if not board.course.targets.has(str(n)):
			continue
		if board.skipped and m.cars[n].position != board.course.restart.find(float(n)) + 1:
			return false
		starters[n] = m.cars[n]
		# Pit starters have no grid boxes. Only their timestamped lane
		# samples can place them, and the first fix may be after lights out.
		if board.course.targets[str(n)].has("pitStart"):
			continue
		var sample: Dictionary = m.sample(n, board.course.start)
		if not sample or sample.stale:
			return false
		var pose := track.road.sample_pose(sample, point)
		if pose == Transform3D.IDENTITY or not track.on_grid(point.station):
			return false
		if n == SEAT:
			grid = pose
			station = point.station
	# Freeze the player's starting sidewall. Future services belong to the
	# recorded car and must not silently change the player's tyres.
	var tyre = m.cars[SEAT].get("tire")
	starting_rubber = Color(Field.RUBBER.get(tyre.compound if tyre != null else "", "111319"))
	hinted = m.state.settings.overlays.get("estimatedLines", false)
	replay.build_models(starters, 2024)
	replay.paint_grid()
	for n in replay.models:
		var car: MeshInstance3D = replay.models[n]
		meshes[n] = [car]
		meshes[n].append_array(car.find_children("*", "MeshInstance3D", true, false))
		fades[n] = 0.
		if n == SEAT:
			for part in meshes[n]:
				if part.material_override:
					part.set_instance_shader_parameter("reference_car", true)
	return true


func clear():
	dots.clear()
	nearby.clear()
	meshes.clear()
	fades.clear()
	visible_count = 0
	replay.starting_grid.clear()
	replay.release_models()


func distance_at(p: Road.RoadSample) -> float:
	var a := place(p.station)
	var b := place(p.neighbor)
	return fposmod(a + wrapf(b - a, -track.length * .5, track.length * .5) * p.weight, track.length)


func place(index: int) -> float:
	return float(index) if index < track.length else pit[index - track.length]


func model_position(number: int) -> Vector3:
	return replay.models[number].position


func draw_field(car: Car, camera: Camera3D):
	visible_count = 0
	dots.clear()
	nearby.clear()
	var ms := car.running_time * 1000.
	var at: float = board.course.start + ms
	var motion = replay.motion
	for n in replay.models:
		var model: MeshInstance3D = replay.models[n]
		var row: Standings.Entry = board.field[n]
		row.done = ms >= row.end_ms
		row.pit = false
		row.missing = false
		if row.pit_launch:
			row.queued = ms < row.pit_launch.releaseMs
			if ms < row.pit_launch.firstFixMs:
				row.pit = true
				row.progress = -INF
				model.visible = false
				continue
		if row.done:
			model.visible = false
			row.progress = row.laps * track.length
			continue
		var sample: Dictionary = motion.sample(n, at)
		if row.queued and sample:
			# No staggered grid offset in the working lane.
			sample = sample.duplicate()
			sample.lateral = 0.
			sample.recorded_lateral = 0.
		if sample.is_empty() or sample.stale or not replay.place_car(n, sample):
			model.visible = false
			row.missing = true
			if n != SEAT:
				board.interrupted = true
			continue
		var projection: Road.RoadSample = replay.projections[model]
		row.pit = projection.station >= track.length
		var lap = motion.cars[n].lap
		var station_at := distance_at(projection)
		if ms == 0.:
			row.progress = track.grid_progress(station_at)
		else:
			board.observe(row, station_at, track.length, int(lap) if lap else 1)
		# Keep unwrapping the reference through the stripe while hidden.
		# Toggling at a lap boundary must not add or remove an entire lap.
		if n == SEAT and (not reference or ms == 0.):
			model.visible = false
			continue
		dots[n] = Track.flat(model.position)
		if n != SEAT:
			visible_count += 1
			if (
				not projection.held
				and sample.segment_ms > 0.
				and car.position.distance_squared_to(dots[n]) < 3600.
			):
				# Pitch is a cue from consecutive positions, never reported engine RPM.
				var speed: float = (
					100. * sample.course.length() / (sample.segment_ms * track.road.fit.length())
				)
				nearby[n] = speed if ms > 0. else 0.
	refresh_fades(car, camera)
	var progress := (car.lap.number - 1) * track.length + car.station
	# A reverse crossing before the next gate is behind the stripe.
	if not car.lap.next and car.station > track.length * .5:
		progress -= track.length
	board.rank(progress, ms == 0.)


## Also run on camera cuts while the recording is still on the grid. The
## setup camera is close enough to hide the car in the next starting box.
func refresh_fades(car: Car, camera: Camera3D):
	var forward := Vector2.from_angle(car.heading)
	for n in dots:
		var eye := camera.position.distance_to(replay.models[n].position)
		var alpha := fade(dots[n] - car.position, forward, eye)
		if n == SEAT:
			alpha = maxf(.58, alpha)
		if fades[n] != alpha:
			fades[n] = alpha
			for part in meshes[n]:
				if part.material_override:
					part.set_instance_shader_parameter("ghost_fade", alpha)
				else:
					part.transparency = alpha


## Fade over the player's footprint and the chase camera's line of sight.
## A recorded opponent can pass through either, never push the player.
static func fade(delta: Vector2, forward: Vector2, eye_distance: float) -> float:
	var along := forward.dot(delta)
	var across := absf(forward.cross(delta))
	var rear := -10. if eye_distance < 7. else -6.
	var front := 1. - smoothstep(3.5, 6.5, along)
	var inline := 1. - smoothstep(1.25, 2.65, across)
	var overlap := smoothstep(rear - 2., rear, along) * front * inline
	return maxf(.92 * overlap, 1. - smoothstep(2., 4., eye_distance))
