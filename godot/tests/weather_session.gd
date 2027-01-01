extends "control_session.gd"
## Drive the real Interactive grid, pit controls and cameras. Skipped frames
## still advance every car and gate at 120 Hz. --film renders selected spans.
const Weather = preload("res://drive/racing/weather.gd")
const MODE = Weather.Mode
const Stint = preload("res://drive/racing/stint.gd")
var original: Environment
var energy := 0.
var road: MeshInstance3D
var dry: ShaderMaterial


func reach(seconds: float):
	var sim := event.sim
	var limit := ceili((seconds - sim.time + 12.) * 8.)
	for i in limit:
		if sim.time >= seconds or drive.paused:
			break
		await step(false)
	check(sim.time >= seconds or event.finished, "Failed to reach %.2f s" % seconds)


# Weather follows the leader's distance. Different cars, traffic and a
# safety car can move the same tyre call by several seconds.
func wait_for_event(label: String, deadline: float, ready: Callable):
	var sim := event.sim
	for i in ceili((deadline - sim.time + 15.) * 8.):
		if ready.call() or drive.paused or sim.time >= deadline:
			break
		await step(false)
	print(label, " at %.2f s • lap %d" % [sim.time, sim.player.row.laps + 1])
	check(ready.call(), "Did not reach " + label)


func clip(title: String, label: String, seconds: float):
	frame_label(title)
	if movie:
		for i in roundi(60. * seconds):
			await step(true)
	else:
		for i in roundi(30. * seconds):
			await step(true)
		viewer.scenery.present(event.sim.time)
		await show(label)
		for i in roundi(30. * seconds):
			await step(true)


func check_coating(model, raining: bool):
	var value: float = model.material_override.get_shader_parameter("body_water")
	check(model.kit != null, "Missing cockpit in Interactive")
	check(value > 0. if raining else is_zero_approx(value), "Unexpected water on body")
	if model.kit:
		for part in model.kit.parts:
			var amount: float = part.material_override.get_shader_parameter("body_water")
			check(is_equal_approx(amount, value), "Cockpit and body disagree about the rain")


func check_dry():
	check(viewer.env == original and viewer.world.environment == original, "Environment leaked")
	check(is_equal_approx(viewer.sun.light_energy, energy), "Sunlight leaked")
	check(road.material_override == dry, "Water texture remained on the road")
	check(not drive.model.has_node("RainLight"), "Player lamp leaked")
	check(not drive.model.has_node("WheelSpray"), "Player spray leaked")
	check_coating(drive.model, false)
	for axle in drive.track.vehicle.axles[drive.model]:
		check(
			not axle.pivot.get_child(0).material_override.get_shader_parameter("tread"),
			"Tread leaked"
		)


func check_road():
	var fx := event.weather_view
	var sky := event.sim.weather
	check(fx.depth and fx.revision == sky.surface.revision, "Stale surface")
	check(fx.road == road.material_override and dry != fx.road, "City material not isolated")
	# The headless dummy texture retains its first upload after update().
	# Always verify sampling and UVs. Compare the live pixels on a renderer.
	var image: Image
	if DisplayServer.get_name() != "headless":
		image = fx.depth.get_image()
		check(image != null and not image.is_empty(), "Missing road texture")
	var uv: Vector4 = fx.road.get_shader_parameter("water_uv")
	for row in [0, 15, 106, 240, 255]:
		for column in [0, 7, 14]:
			var station: float = row * sky.surface.length / sky.surface.ROWS
			var lane: float = (column / 7. - 1.) * sky.surface.widths[int(station)]
			if not sky.surface.edges.is_empty():
				var limits: Vector2 = sky.surface.edges[int(station)]
				lane = lerpf(-limits.x, limits.y, column / 14.)
			var depth: float = sky.surface.sample(station, lane)
			var cell: float = sky.surface.water[row * sky.surface.BANDS + column]
			check(absf(cell - depth) < .001, "Road physics mismatch")
			if image:
				check(absf(image.get_pixel(column, row).r - depth) < .001, "Stale road texture")
			check(
				roundi((column / 14. * uv.x + uv.y) * fx.depth.get_width() - .5) == column,
				"Cross-track UV"
			)
			check(roundi((station * uv.z + uv.w) * fx.depth.get_height() - .5) == row, "Station UV")


func check_tread(rubber: String):
	check_set(rubber)
	var pattern := Stint.pattern(rubber)
	for axle in drive.track.vehicle.axles[drive.model]:
		var mat: ShaderMaterial = axle.pivot.get_child(0).material_override
		check(mat.get_shader_parameter("tread") == pattern, "Wheel grooves " + rubber)


func controls_and_rain():
	await choose("weather/2")
	var sim := event.sim
	var fx := event.weather_view
	check(sim.weather.mode == MODE.RAIN and fx.field.models.size() == 20, "Missing rain grid")
	check(
		fx.field.spray.emitters.size() == 20 and fx.field.lights.size() == 20,
		"Missing plume or lamp"
	)
	check_tread("INTERMEDIATE")
	check_road()
	check(viewer.env != original and viewer.env.fog_density > .0005, "No mist in the rain")
	check(fx.rain.visible and not fx.lens.visible, "Onboard lens at grid")
	for set_name in Stint.COMPOUNDS:
		await choose("start_set/" + set_name)
		check_tread(set_name)
	await choose("start_set/INTERMEDIATE")
	await choose("next_set/HARD")
	key(KEY_T)
	check(sim.pit.next_tyre == "INTERMEDIATE", "Missing intermediate on T")
	key(KEY_T)
	check(sim.pit.next_tyre == "WET", "Missing wet on T")
	key(KEY_T)
	check(sim.pit.next_tyre == "SOFT", "No way back to slicks")
	await show("rain-grid")
	await lights(false)
	drive.action("weather/0")
	check(sim.weather.mode == MODE.RAIN, "Weather changed after start")
	await reach(3.)
	check(fx.sound.playing and fx.sound.rush.playing, "Silent rain or tyres")
	check(fx.field.spray.emitters[16].visible, "Missing player spray")
	check(fx.field.spray.emitters[4].visible, "Missing rival spray")
	check_coating(drive.model, true)
	check_coating(fx.field.models[4], true)
	check(fx.lens.size == root.get_visible_rect().size, "Lens extent")
	await show("rain-straight")
	key(KEY_M)
	check(not fx.sound.playing and not fx.sound.rush.playing, "Mute left weather playing")
	await step(false)
	check(not fx.sound.playing, "Rain restarted while muted")
	key(KEY_M)
	await reach(12.5)
	check_road()
	await show("rain-chase")
	key(KEY_C)
	check(drive.onboard and fx.lens.visible, "No rain on the onboard lens")
	await show("rain-onboard")
	key(KEY_C, true, true)
	check(drive.views.rig.pod and fx.lens.visible, "Missing TV pod rain")
	await show("rain-pod")
	key(KEY_C, true, true)
	check(drive.onboard and not drive.views.rig.pod, "Lost wet onboard view")
	key(KEY_Q)
	check(drive.views.rear and not fx.lens.visible, "Front lens on rear view")
	await show("rain-rear")
	key(KEY_Q, false)
	key(KEY_I)
	await show("rain-mirrors")
	viewer.set_quality(1)
	await show("rain-light")
	viewer.set_quality(3)
	key(KEY_C)
	key(KEY_ESCAPE)
	var frozen := [sim.tick, fx.elapsed, sim.weather.surface.water.duplicate()]
	drive.update(.1)
	check(frozen == [sim.tick, fx.elapsed, sim.weather.surface.water], "Weather moved in pause")
	check(not fx.sound.playing and not fx.sound.rush.playing, "Rain playing behind pause")
	await show("rain-pause")
	await grid()
	check(not is_instance_valid(fx) and event.weather_view.elapsed == 0., "Restart kept weather")
	await choose("weather/0")
	check(not event.weather_view and sim.pit.compounds.size() == 3, "Wet controls on dry grid")
	check_dry()
	key(KEY_I)
	key(KEY_I)


func showers():
	await choose("weather/1")
	var sim := event.sim
	var fx := event.weather_view
	var sky := sim.weather
	frame_label("Ten laps at Monza · Showers")
	await show("showers-grid", 2.4)
	await lights(false)
	await reach(2.5)
	check(not fx.rain.visible and not fx.sound.playing and not sky.surface.mean, "Wet dry start")
	await clip("Dry start", "dry", 3.)
	await wait_for_event(
		"Intermediates call",
		390.,
		func(): return sim.advice() == "INTERMEDIATE" and "inters" in event.engineer.line
	)
	check(sim.advice() == "INTERMEDIATE" and not sim.pit.requested, "No independent engineer call")
	check(
		event.engineer.rain_due and "inters" in event.engineer.line,
		"Radio missed rain or tyre call"
	)
	await clip("Lap 4 · Engineer call", "call", 2.6)
	key(KEY_B)
	check(sim.pit.requested == 4 and sim.pit.next_tyre == "INTERMEDIATE", "Keyboard booking")
	await show("accepted")
	await reach(368.)
	key(KEY_C)
	await clip("First drops on the lens", "showers-onboard", 3.)
	key(KEY_C)
	await wait_for_event("Intermediates service", 480., func(): return sim.pit.driver.stopped)
	await clip("Changing to intermediates", "inters", 4.6)
	check_tread("INTERMEDIATE")
	check(sim.player.row.ruling.used_rain_tyres, "Rain-tyre exemption missing")
	await wait_for_event(
		"Wet call", 625., func(): return sim.advice() == "WET" and event.engineer.heavy_due
	)
	check(sim.advice() == "WET" and event.engineer.heavy_due, "No heavy rain warning")
	if not movie:
		key(KEY_ESCAPE)
		await show("wet-plan")
		await choose("advice")
		drive.controls.value = Vector3.ZERO
		key(KEY_SPACE)
		check(not drive.paused, "Could not resume weather plan")
	else:
		key(KEY_B)
	check(sim.pit.requested == 6 and sim.pit.next_tyre == "WET", "Book full wets")
	await wait_for_event("Weather yellow", 650., func(): return sim.control.water_caution)
	await clip("Standing water · Safety car", "water", 5.4)
	check(
		sim.control.water_caution and sim.control.convoy and sky.interrupted, "Weather safety car"
	)
	await show("safety")
	check_road()
	await wait_for_event("Wet service", 760., func(): return sim.pit.driver.stopped)
	await clip("Blue sidewalls · Full wets", "full-wets", 4.6)
	check_tread("WET")
	check(
		event.crew.teams[0].fresh.material_override.get_shader_parameter("tread") == 2.,
		"Slick spare"
	)
	await reach(724.)
	key(KEY_C)
	await clip("In the spray", "spray", 4.)
	key(KEY_C)
	await clip("Heavy rain", "heavy", 3.)
	check(sky.rain > .8 and sky.surface.mean > .72, "No standing water")
	await wait_for_event(
		"Rolling restart",
		925.,
		func(): return sim.control.phase == PHASE.RESTART and sky.rain < .01
	)
	await clip("Restart on a drying track", "restart", 4.5)
	check(sky.rain < .01 and sky.surface.mean > .2, "Instant dry road")
	check(not fx.rain.visible and fx.sound.rush.playing, "Missing residual water")
	await wait_for_event("Slick call", 980., func(): return sim.advice() == "SOFT")
	check(sim.advice() == "SOFT", "No return to slicks")
	await clip("Lap 8 · Back to slicks", "drying", 3.)
	if not movie and capture:
		await choose("advice")
	else:
		key(KEY_B)
	check(sim.pit.requested == 8 and sim.pit.next_tyre == "SOFT", "Book slicks")
	await wait_for_event(
		"Slicks fitted", 1100., func(): return sim.player.compound == "SOFT" and not sim.pit.in_lane
	)
	check_tread("SOFT")
	check(sim.player.visits == 3 and sim.contact.count == 0, "Unclean shower race")
	await clip("Racing line clears first", "line", 3.)
	await wait_for_event("Final lap", 1260., func(): return sim.player.row.laps == 9)
	await clip("Last lap", "last", 4.)
	await reach(1300.)
	check(sim.player.row.done and not sim.player.row.ruling.disqualified, "Wet classification")
	frame_label("Three tyre changes")
	await finish("showers-result")
	await grid()
	check(not is_instance_valid(fx) and sim.weather.surface.peak == 0., "Standing water on restart")
	check(not sim.weather.interrupted and not event.engineer.rain_due, "Old warning after restart")


func storm():
	await choose("weather/3")
	var sim := event.sim
	var fx := event.weather_view
	await lights(false)
	await reach(2.)
	await clip("Storm · Reduced visibility", "storm-chase", 3.)
	key(KEY_C)
	await clip("Onboard in the pack", "storm-onboard", 3.4)
	key(KEY_C)
	await wait_for_event("Storm red", 490., func(): return sim.control.suspended)
	await clip("Poor visibility · Red flag", "storm-stop", .9)
	check(sim.control.suspended and sim.control.storm_hold, "Missing weather suspension")
	var stopped := sim.time
	var amount := sim.weather.rain
	var wet := sim.weather.surface.mean
	var elapsed := fx.elapsed
	var spray: MultiMeshInstance3D = fx.field.spray.emitters[16]
	check(not spray.visible and fx.rain.visible, "Spray from a stationary car")
	await show("red")
	if not movie:
		key(KEY_ESCAPE)
		drive.controls.value = Vector3.ZERO
		drive.update(.1)
		check(fx.elapsed == elapsed and amount == sim.weather.rain, "User pause changed storm")
		await show("red-pause")
		key(KEY_SPACE)
	await clip("The storm passes under red", "storm-clear", 5.5)
	check(sim.time == stopped and sim.control.suspended and fx.elapsed > elapsed, "Red clock")
	check(sim.weather.rain < amount and sim.weather.surface.mean < wet, "Storm stayed at peak")
	await clip("Rolling restart", "storm-restart", 4.)
	check(not sim.control.suspended and sim.control.convoy, "Restart missing")
	check(sim.time > stopped and not sim.control.storm_hold, "Clock did not resume")
	key(KEY_ESCAPE)
	await grid()


func fog():
	await choose("weather/4")
	var fx := event.weather_view
	check(not fx.field and not fx.rain and not fx.sound, "Rain effects in fog")
	check(event.sim.pit.compounds.size() == 3, "Wet compounds in a dry fog")
	check(viewer.env.fog_density > .005 and event.sim.weather.fog > .6, "Fog missing")
	await lights(false)
	await reach(2.5)
	key(KEY_C)
	await clip("Fog", "fog", 3.)
	check("visibility" in event.engineer.line, "No engineer warning in fog")
	check(not drive.car.tyres.water_drag, "Fog added water drag")
	key(KEY_C)
	key(KEY_ESCAPE)
	await grid()


func run():
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.set_quality(3)
	viewer.open_drive()
	drive = viewer.drive
	drive.controls.select(-1)
	if drive.sound.muted:
		drive.action("mute")
	await process_frame
	original = viewer.env
	energy = viewer.sun.light_energy
	for mesh in viewer.city.get_children():
		if mesh.name.begins_with("Surfaces"):
			road = mesh
			dry = mesh.material_override
			break
	film_start = Engine.get_process_frames()
	await open_single()
	event = drive.interactive
	check(not event.weather_view and event.sim.weather.mode == MODE.DRY, "Dry must be default")
	await choose("distance/10")
	if not movie:
		await controls_and_rain()
	await showers()
	await storm()
	await fog()
	print("End frame • ", Engine.get_process_frames() - film_start)
	await choose("weather/2")
	var wet := event.weather_view
	var player = drive.model
	await choose("solo")
	check_dry()
	check(not is_instance_valid(wet), "Wet scene leaked into solo practice")
	await open_single()
	event = drive.interactive
	check(not event.weather_view, "Conditions carried over")
	await choose("weather/3")
	drive.action("trial")
	check_dry()
	check(not drive.interactive and not viewer.race.api.active, "Weather opened replay")
	drive.action("solo")
	await open_single()
	event = drive.interactive
	await choose("weather/2")
	wet = event.weather_view
	viewer.open_session(-1)
	await process_frame
	check(not is_instance_valid(player) and not is_instance_valid(wet), "Weather in Tour")
	check(viewer.env == original and road.material_override == dry, "Tour scene changed")
	check(not viewer.race.api.active and not viewer.race.models, "Not offline")
	viewer.queue_free()
	await process_frame
	print("Weather session • ", checks, " checks • failures = ", failures)
	quit(int(failures > 0))
