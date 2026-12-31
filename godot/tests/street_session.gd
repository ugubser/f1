extends "weather_session.gd"
## Street circuit presentation checks with the same driver and service crew.
const MONACO := 9523
const MONZA := 9590
const SINGAPORE := 9606
const VEGAS := 9644
const BAKU := 9598
const MIAMI := 9507
var dry_materials: int


func section(label: String, seconds: float):
	frame_label(label)
	if movie:
		for i in roundi(seconds * 60.):
			await step(true)
	else:
		viewer.scenery.present(event.sim.time)
		await show(label)
		for i in roundi(seconds * 8.):
			await step(false)


func drive_to(lap: int, station: float):
	var sim := event.sim
	var target := (lap - 1) * sim.course.length + station
	for i in 1700:
		if sim.player.row.progress >= target or drive.paused:
			break
		await step(false)
	check(sim.player.row.progress >= target, "Did not reach L%d at %d" % [lap, station])


func visit_garage():
	var sim := event.sim
	var pit := sim.pit
	var bay := sim.player.box
	var end := sim.course.track.pit_path.last
	var seen := {}
	var top := 0.
	for i in 4600:
		if drive.paused or (pit.visit and not pit.in_lane):
			break
		var j := pit.index
		var live := j < 56. or absf(j - bay) < 30. or j > end - 80.
		# Keep the limiter, drive past the garages and the merge visible
		# as separate shots even on a long pit lane.
		if movie:
			live = (
				live
				or absf(j - drive.track.limit_start) < 18.
				or absf(j - bay - 125.) < 18.
				or j > end - 155.
			)
		if pit.in_lane:
			var label := ""
			if pit.limited:
				top = maxf(top, drive.car.speed)
			if pit.driver.stopped:
				if sim.time > pit.visit.work_time + 1.:
					label = "service"
			elif j < 44.:
				label = "turn-in"
			elif pit.limited and not pit.visit.fitted:
				label = "limiter"
			elif j > bay + 21. and j < bay + 25.:
				label = "release"
			elif j > bay + 118. and j < bay + 133.:
				label = "pit-straight"
			elif j > end - 151. and j < end - 91.:
				label = "pit-exit"
			elif j > end - 45.:
				label = "merge"
			if label and not seen.has(label):
				seen[label] = true
				frame_label(label)
				await show(label)
				if label == "service":
					check_release_post()
					var pos := sim.player.pose(drive.track).origin
					check(pos.distance_to(event.crew.position) < .1, "Parked outside service bay")
					check(event.crew.closeup and event.crew.lift > .04, "No wheel change")
					check(pit.limited and pit.locked and not drive.car.speed, "Service interlock")
				if label == "limiter":
					key(KEY_P)
					key(KEY_T)
					check(pit.requested == 1 and pit.next_tyre == "HARD", "Changed locked stop")
		await step(live)
	print("Pit views ", seen.keys(), " • peak ", top * 3.6, " km/h")
	check(
		seen.size() == 7 and top <= sim.course.limit + .0003 and top > sim.course.limit - .67,
		"Missing service phase"
	)
	check(sim.player.visits == 1 and sim.player.compound == "HARD", "Did not fit hards")
	check(sim.board.player.laps == 1 and not sim.board.invalid_laps, "Incorrect pit crossing")


func release_circuit():
	var origin: int = drive.track.id
	var wet := event.weather_view
	var preset := event.sim.preset
	var holder = drive.controls
	var car = drive.model
	await choose("circuit/%d" % MONZA)
	check(viewer.drive == drive and drive.pending_circuit == MONZA, "Accidental race loss")
	await show("switch")
	await choose("circuit/%d" % MONZA)
	await process_frame
	drive = viewer.drive
	check(not is_instance_valid(wet) and not is_instance_valid(car), "Leaked wet circuit")
	check(drive.track.id == MONZA and drive.interactive and drive.controls == holder, "Monza")
	check(
		drive.interactive.board.position == 4 and drive.interactive.sim.preset == preset,
		"New grid must keep the selected preset"
	)
	if drive.interactive.weather_view:
		check(drive.interactive.weather_view.elapsed == 0., "Weather progress leaked across cities")
	await choose("weather/0")
	check(not drive.interactive.weather_view, "Wet grid still present on dry circuit")
	await choose("distance/53")
	check(drive.interactive.board.distance == 53, "Monza GP distance")
	await choose("circuit/%d" % origin)
	await process_frame
	drive = viewer.drive
	check(drive.track.id == origin and drive.controls == holder, "Return to street circuit")
	check(not viewer.race.api.active and not viewer.race.models, "Opened replay from local mode")
	await choose("solo")
	await show("dry-again")
	check(not drive.interactive and not drive.model.has_node("WheelSpray"), "Leaked event")


func street_grid(id: int, full: int, slot: int, boxes: int, panels: int, pools := 0) -> bool:
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.set_quality(3)
	drive = viewer.drive
	if not drive or drive.track.id != id:
		push_error("Launch Drive on the test circuit")
		return false
	drive.controls.select(-1)
	if drive.sound.muted:
		drive.action("mute")
	await process_frame
	original = viewer.env
	energy = viewer.sun.light_energy
	var night: bool = pools > 0
	for node in viewer.city.get_children():
		if node.name.begins_with("Boulevard" if night else "Surfaces"):
			road = node
			dry = road.material_override
			break
	film_start = Engine.get_process_frames()
	dry_materials = viewer.scenery.materials.size()
	await open_single()
	event = drive.interactive
	check(event.paint.count == boxes and event.models.size() == 19, "Incomplete grid")
	check(
		event.board.position == slot and event.board.order[slot - 1].number == 16,
		"Player grid slot"
	)
	check(event.lights.screens.size() == panels, "Marshal panels")
	check(
		viewer.venue.night == night and viewer.lights.get_child_count() >= pools, "Circuit lights"
	)
	for car in event.models.values() + [drive.model]:
		var shell: ShaderMaterial = car.material_override
		check(
			(
				shell.get_shader_parameter("night") == night
				and shell.get_shader_parameter("bay") == (id == SINGAPORE)
			),
			"Car lighting"
		)
		check(
			car.kit.parts[0].material_override.get_shader_parameter("night") == night,
			"Cockpit lighting"
		)
	await choose("distance/%d" % full)
	drive.action("distance/78")
	check(event.board.full == full and event.board.distance == full, "Full race distance")
	await show("full")
	await choose("distance/10")
	await choose("plan/4")
	check(
		(
			event.sim.pit.requested == 4
			and is_equal_approx(event.sim.player.stint.wear_rate, full * .1)
		),
		"Strategy"
	)
	await show("strategy")
	await choose("distance/3")
	await choose("plan/1")
	return true


func next_weather():
	await grid()
	if not movie:
		await controls_and_rain()
		check(viewer.scenery.materials.size() == dry_materials, "Weather material leaked")
		await fog()
		await choose("weather/0")
		check_dry()
