extends Node3D
## One flying lap. A local best works entirely offline. Leclerc's car is
## sampled only from the independent, authenticated historical view.
const Trace = preload("res://drive/lap_trace.gd")
const CornerPractice = preload("res://drive/corner_practice.gd")
const Standings = preload("res://drive/standings.gd")
const RaceClock = preload("res://drive/race_clock.gd")
const Opponents = preload("res://drive/opponents.gd")
const Car = preload("res://drive/car.gd")
const Controls = preload("res://drive/controls.gd")
const Track = preload("res://drive/track.gd")
const COUNTDOWN := 3.
var version: String
var car: Car
var feed: RaceClock
var online := false
var available := true
var finished := false
var ghost_enabled := true
var countdown := COUNTDOWN
var interruption := ""
var key := ""
var prefix := ""
var best := Trace.new()
var target := PackedInt32Array()
var gap_ms := INF
var personal_best := false
var saved := false
var valid := false
var ghost: MeshInstance3D
var meshes := []
var fade := 0.
var reference_ms := 0
var reference_path := Trace.new()
var max_gap_ms := 0.
var matching_settings := true
var sections: Array[Vector2i] = []
var fault_section := -1


func _init(player: Car, api, preferences: String):
	car = player
	version = "%s-%d-v2" % [car.track.title.to_lower(), car.track.id]
	prefix = preferences.get_basename() + "-" if preferences else ""
	feed = RaceClock.new(api, Standings.new(car.track), true)
	ghost = car.track.make_car(16, "16-55")
	ghost.name = "LapGhost"
	ghost.visible = false
	add_child(ghost)
	meshes = [ghost]
	meshes.append_array(ghost.find_children("*", "MeshInstance3D", true, false))
	for part in meshes:
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if part.material_override:
			part.set_instance_shader_parameter("reference_car", true)
	restart()


func close():
	if online:
		feed.drain()
	car.trace = null
	car.track.vehicle.axles.erase(ghost)
	car.track.vehicle.projections.erase(ghost)


func restart():
	sections.clear()
	fault_section = -1
	finished = false
	personal_best = false
	saved = false
	valid = false
	interruption = ""
	ghost.visible = false
	if not online:
		ghost.material_override.set_shader_parameter("compound", Color("ffdc20"))
	gap_ms = INF
	reference_path = Trace.new()
	max_gap_ms = 0.
	countdown = COUNTDOWN
	car.flying_start()
	car.trace = Trace.new()
	matching_settings = true
	available = not online
	if online:
		if feed.error or not feed.api.active:
			feed.open()
		else:
			feed.hold(0.)
	set_target()


func select_reference(leclerc: bool):
	if online == leclerc:
		return
	if online:
		feed.drain()
	online = leclerc
	restart()


func path() -> String:
	return prefix + key + ".lap" if prefix else ""


func configure(c: Controls, started: bool):
	var group := (
		"%s-s%d-b%d-p%d" % [version, c.steering_help, c.braking_help, c.power_return]
		+ c.transmission_key
	)
	if started:
		if key != group:
			matching_settings = false
		return
	if key != group:
		key = group
		best = Trace.new()
		best.read_best(path(), key, car.track.length)
		set_target()


func set_target():
	target.clear()
	if online:
		var total := 0
		for sector in feed.reference.sectorsMs:
			total += int(sector)
			target.append(total)
	elif best.duration:
		target = best.splits.duplicate()
	reference_ms = target[-1] if not target.is_empty() else 0


func prepare():
	if online and not finished:
		available = feed.prepare(car.lap.elapsed)


func hold():
	if online and not finished:
		available = false
		feed.hold(car.lap.elapsed)


func start():
	interruption = ""
	if online and car.lap.number and feed.phase != RaceClock.Phase.DRAINED:
		feed.begin()


func allowance(delta: float) -> float:
	if countdown > 0.:
		countdown = maxf(0., countdown - minf(delta, .125))
		return 0.
	if not online or feed.phase == RaceClock.Phase.DRAINED:
		return delta
	if not car.lap.number:
		if not feed.api.loaded or feed.generation != feed.api.generation:
			interruption = "Recording interrupted on the approach."
			return 0.
		return delta
	var available := feed.allowance(car.lap.elapsed, car.remainder, delta)
	interruption = feed.interruption
	return available


func update(camera: Camera3D, previous_lap: int):
	# Keep the first miss. Finishing an invalid lap should still offer
	# practice at the corner where the driver first ran into trouble.
	if (
		matching_settings
		and fault_section < 0
		and (car.stopped or (car.lap.number == 1 and not car.lap.valid))
	):
		fault_section = CornerPractice.section_at(car.station, car.track.sections)
	if car.lap.number > 1:
		finish()
		return
	if not car.lap.number:
		return
	if not matching_settings:
		car.lap.invalidate()
	if not previous_lap and online:
		feed.begin()
	var ms := car.lap.elapsed * 1000.
	if reference_ms and ms >= reference_ms:
		ghost.visible = false
		if online:
			# Keep the gap at the player's station after the recording ends.
			# The timing stripe is the last known crossing even if the final
			# recorded coordinate was a few metres short.
			if not reference_path.times.is_empty() and reference_path.times[-1] < reference_ms:
				reference_path.stations.append(car.track.length)
				reference_path.times.append(reference_ms)
			feed.drain()
		var passage := (
			reference_path.time_at(car.station, max_gap_ms) if online else best.time_at(car.station)
		)
		gap_ms = ms - passage if passage >= 0. else INF
		return
	gap_ms = INF
	if online:
		show_recorded(ms)
	elif best.duration:
		show_best(ms)
	else:
		return
	if ghost.visible:
		apply_fade(camera)
		ghost.visible = ghost_enabled


func fault_name() -> String:
	return car.track.sections[fault_section].name if fault_section >= 0 else ""


func finish():
	finished = true
	ghost.visible = false
	if online:
		feed.drain()
	valid = matching_settings and car.lap.last_valid and car.trace.valid(car.track.length)
	# Compare with the previous best before replacing it. Recorded
	# sections need real timing at both gates, even if the lap was faster.
	if valid:
		sections = CornerPractice.compare(
			car.trace,
			reference_path if online else best,
			max_gap_ms if online else INF,
			car.track.sections
		)
	personal_best = valid and (not best.duration or car.trace.duration < best.duration)
	if personal_best:
		best = car.trace
		saved = best.save_best(path(), key)


func show_best(ms: float):
	var q := best.pose_at(ms)
	var s := minf(q.w, car.track.length - .001)
	ghost.transform = car.track.pose(Vector2(q.x, q.y), Vector2.from_angle(q.z), s)
	ghost.visible = true
	var curve := car.track.vehicle.curvature(car.track.road, int(s))
	car.track.vehicle.animate_wheels(ghost, s, 0., curve, Color("ffdc20"), false)
	var passage := best.time_at(car.station)
	gap_ms = ms - passage if passage >= 0. else INF


func show_recorded(ms: float):
	var motion = feed.api.motion
	var sample: Dictionary = motion.sample(16, feed.origin + ms)
	ghost.visible = false
	if sample.is_empty() or sample.stale:
		return
	var vehicle := car.track.vehicle
	var projection = vehicle.projections[ghost]
	var pose := car.track.road.sample_pose(sample, projection)
	if pose == Transform3D.IDENTITY:
		return
	ghost.transform = pose
	ghost.visible = true
	var tire = motion.cars[16].tire
	var rubber := Color.WHITE if tire and tire.compound == "HARD" else Color("ffdc20")
	ghost.material_override.set_shader_parameter("compound", rubber)
	vehicle.present(ghost, car.track.road, rubber, false)
	# A live estimate compares times at the trailing car's station. Neither
	# driver needs a future pose. The actual splits always use recorded times.
	if projection.held or projection.station >= car.track.length:
		return
	max_gap_ms = motion.state.rendering.maxGapMs
	var s: float = (
		projection.station
		+ (
			wrapf(
				projection.neighbor - projection.station,
				-car.track.length * .5,
				car.track.length * .5
			)
			* projection.weight
		)
	)
	if s < 0. or s >= car.track.length or (ms < 2000. and s > car.track.length * .5):
		return
	if ms > reference_ms - 2000. and s < car.track.length * .5:
		return
	if reference_path.times.is_empty() or ms - reference_path.times[-1] >= 32.:
		if reference_path.times.is_empty() and ms >= 32.:
			reference_path.times.append(0)
			reference_path.stations.append(0.)
		reference_path.times.append(roundi(ms))
		var previous := (
			reference_path.stations[-1] if not reference_path.stations.is_empty() else 0.
		)
		reference_path.stations.append(maxf(s, previous))
	var behind := car.station <= s
	var crossing := (
		reference_path.passage_at(car.station, s, ms, max_gap_ms)
		if behind
		else car.trace.passage_at(s, car.station, ms, max_gap_ms)
	)
	if crossing >= 0.:
		gap_ms = (ms - crossing) * (1. if behind else -1.)


func apply_fade(camera: Camera3D):
	var dist := camera.position.distance_to(ghost.position)
	var delta := Track.flat(ghost.position) - car.position
	var amount := maxf(.57, Opponents.fade(delta, Vector2.from_angle(car.heading), dist))
	# A matching lap can put two identical sets of bodywork and tyres
	# at the same point. Keep the timing and map marker, fade every pixel.
	amount = maxf(amount, 1. - smoothstep(1., 2.5, delta.length()))
	if amount == fade:
		return
	fade = amount
	for part in meshes:
		if part.material_override:
			part.set_instance_shader_parameter("ghost_fade", fade)
		else:
			part.transparency = fade
