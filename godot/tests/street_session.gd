extends "weather_session.gd"
## Street circuit presentation checks with the same driver and service crew.
const MONACO := 9523
const MONZA := 9590
const SINGAPORE := 9606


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
	check(seen.size() == 7 and top <= 60.001 / 3.6 and top > 16., "Missing service phase")
	check(sim.player.visits == 1 and sim.player.compound == "HARD", "Did not fit hards")
	check(sim.board.player.laps == 1 and not sim.board.invalid_laps, "Incorrect pit crossing")


func release_circuit():
	var origin: int = drive.track.id
	var wet := event.weather_view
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
		drive.interactive.board.position == 4 and not drive.interactive.weather_view, "Leaked grid"
	)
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
