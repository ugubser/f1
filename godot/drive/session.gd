extends Node3D
## One local driver. Only a deliberate Grand Prix selection opens a private
## historical view. Leaving Drive disposes the player and the entire grid.
const Monza = preload("res://drive/monza.gd")
const Car = preload("res://drive/car.gd")
const Controls = preload("res://drive/controls.gd")
const GrandPrix = preload("res://drive/grand_prix.gd")
const Vehicle = preload("res://replay/vehicle.gd")
const MEDIUM := Color("ffdc20")
var track: Monza
var car: Car
var controls: Controls
var model: MeshInstance3D
var camera: Camera3D
var panel := preload("res://drive/hud.gd").new()
var sound := preload("res://drive/engine.gd").new()
var started := false
var paused := true
var onboard := false
var clean := false
var reason := ""
var focused := true
var parent_view
var gp: GrandPrix


func setup(viewer, road, cam: Camera3D, preferences: String):
	parent_view = viewer
	camera = cam
	controls = Controls.new(preferences)
	sound.muted = controls.config.get_value("driver", "muted", false) == true
	add_child(sound)
	track = Monza.new(road)
	car = Car.new(track)
	model = track.vehicle.make_car(16, "16-55", "16")
	model.name = "Player"
	model.material_override.set_shader_parameter("compound", MEDIUM)
	add_child(model)
	add_child(panel)
	panel.setup(self)
	Input.joy_connection_changed.connect(_connection_changed)
	get_viewport().size_changed.connect(frame_camera)
	present()


func close():
	if gp:
		sound.clear_field()
		gp.close()
		gp = null


func change_mode(grand_prix: bool):
	if not paused or controls.wizard or grand_prix == (gp != null):
		return
	close()
	started = false
	reason = ""
	car.restart()
	if grand_prix:
		gp = GrandPrix.new(parent_view.race, track)
	present()
	panel.queue_redraw()


func _notification(what: int):
	if what in [NOTIFICATION_WM_WINDOW_FOCUS_OUT, NOTIFICATION_APPLICATION_FOCUS_OUT]:
		focused = false
		if car:
			pause("Window lost focus")
			controls.wizard = null
	elif what in [NOTIFICATION_WM_WINDOW_FOCUS_IN, NOTIFICATION_APPLICATION_FOCUS_IN]:
		focused = true


func _connection_changed(id: int, connected: bool):
	var reconnecting := controls.disconnected
	if controls.connection_changed(id, connected):
		# The disconnected panel explains the pause until this device returns.
		pause()
	elif reconnecting and not controls.disconnected:
		reason = "Controller reconnected. Check the controls."
	elif connected and controls.waiting_for_device and not started:
		controls.select(id)
	panel.queue_redraw()


func pause(why := ""):
	paused = true
	clean = false
	reason = why
	car.clear_inputs()
	sound.silence()
	if gp:
		gp.hold(car)
	panel.queue_redraw()


func resume():
	if not focused or not controls.ready() or car.stopped:
		return
	if gp and (gp.finished or not gp.ready):
		return
	controls.poll(0.)
	if not controls.neutral():
		# The setup panel derives its prompt from the current inputs.
		return
	controls.save()
	car.brake_seconds = Controls.PRESSURES[controls.pressure]
	paused = false
	started = true
	reason = ""
	frame_camera()
	if gp:
		gp.opponents.refresh_fades(car, camera)
		gp.start()
	panel.queue_redraw()


func reset(fresh: bool):
	if controls.wizard:
		return
	if gp:
		if fresh:
			gp.restart()
			started = false
			car.restart()
			pause()
			present()
			return
		if gp.finished or gp.waiting() or not started:
			return
		gp.board.recoveries += 1
	if fresh:
		car.restart()
	else:
		car.recover()
	pause("New run" if fresh else "Back on track")
	present()
	if not gp:
		resume()


func action(key: String):
	match key:
		"solo", "gp":
			change_mode(key == "gp")
		"distance/1", "distance/3", "distance/53":
			if gp and not started:
				gp.configure(int(key.get_slice("/", 1)))
				if gp.grid_loaded and gp.ready:
					gp.prepare(car, camera)
		"reference":
			if gp and not gp.finished:
				gp.opponents.reference = not gp.opponents.reference
				if paused and gp.ready and gp.feed.api.loaded:
					gp.opponents.draw_field(car, camera)
		"results", "personal", "recorded":
			if gp and gp.finished:
				gp.show_recorded = not gp.show_recorded if key == "results" else key == "recorded"
		"retry":
			if gp and gp.feed.error:
				gp.feed.open()
		"tour":
			parent_view.open_session(-1)
			return
		"race":
			parent_view.open_session(preload("res://venues.gd").MONZA)
			return
		"pause":
			if gp and gp.finished:
				reset(true)
			elif not paused:
				pause()
			elif not controls.ready():
				if not controls.wizard:
					controls.calibrate()
			elif gp and gp.feed.error:
				gp.feed.open()
			elif car.stopped:
				controls.poll(0.)
				if controls.neutral():
					reset(false)
			else:
				resume()
		"camera":
			onboard = not onboard
			frame_camera()
			if gp:
				gp.opponents.refresh_fades(car, camera)
		"reset", "restart":
			reset(key == "restart")
		"clean":
			if not paused:
				clean = not clean
		"quality", "fullscreen":
			parent_view.act(key)
		"mute":
			sound.muted = not sound.muted
			sound.silence()
			controls.config.set_value("driver", "muted", sound.muted)
			controls.flush()
		"device":
			controls.cycle_device()
			reason = ""
		"stick", "lever":
			controls.mode = key
			controls.load_binding()
		"calibrate":
			controls.calibrate()
		"cancel":
			controls.wizard = null
		"dead":
			controls.dead = (controls.dead + 1) % Controls.DEAD_ZONES.size()
		"response":
			controls.response = (controls.response + 1) % Controls.RESPONSES.size()
		"pressure":
			controls.pressure = (controls.pressure + 1) % Controls.PRESSURES.size()
	panel.queue_redraw()


func handle(event: InputEvent):
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_ESCAPE:
				if controls.wizard:
					action("cancel")
				elif not paused:
					pause()
				else:
					action("tour")
			KEY_SPACE, KEY_ENTER, KEY_KP_ENTER:
				action("pause")
			KEY_C:
				action("camera")
			KEY_L:
				action("reference")
			KEY_TAB:
				action("results")
			KEY_R:
				if started:
					action("restart" if event.shift_pressed else "reset")
			KEY_H:
				action("clean")
			KEY_M:
				action("mute")
			KEY_G:
				action("quality")
			KEY_F11:
				action("fullscreen")
	elif event is InputEventMouseButton or event is InputEventMouseMotion:
		var hit := panel.hit_test(event.position)
		if hit != panel.hover:
			panel.hover = hit
			panel.queue_redraw()
		if (
			hit
			and event is InputEventMouseButton
			and event.pressed
			and event.button_index == MOUSE_BUTTON_LEFT
		):
			action(hit)


func update(delta: float):
	var previous := controls.value
	if focused:
		controls.poll(delta)
	if gp and paused:
		var ready := gp.ready
		var status := gp.feed.status
		var error := gp.feed.error
		if gp.prepare(car, camera):
			present()
			gp.opponents.refresh_fades(car, camera)
		if ready != gp.ready or status != gp.feed.status or error != gp.feed.error:
			panel.queue_redraw()
	if not paused:
		advance(delta, controls.value, controls.keyboard)
	if not paused or not controls.keyboard or controls.value != previous:
		panel.queue_redraw()


func advance(delta: float, input: Vector3, digital: bool):
	if paused:
		return
	var previous_lap := car.lap.number
	if gp:
		var available := gp.allowance(delta, car)
		if gp.feed.interruption:
			gp.board.interrupted = true
			pause(gp.feed.interruption)
			return
		if available <= 0.:
			if gp.countdown > 0.:
				sound.mix_state(car, delta)
				sound.mix_field(gp.opponents, delta)
			return
		delta = available
	car.advance(delta, input, digital)
	present()
	if gp:
		gp.update(car, camera, previous_lap)
	if gp and gp.finished:
		pause()
	elif car.stopped:
		pause("Outside track limits")
	else:
		sound.mix_state(car, delta)
		if gp:
			sound.mix_field(gp.opponents, delta)


func present():
	model.transform = car.pose()
	track.vehicle.animate_wheels(model, car.distance, car.yaw, car.curvature, MEDIUM, false)
	frame_camera()


func frame_camera():
	camera.near = .07
	if not started:
		# Offset the stationary three-quarter view to leave the setup sheet clear.
		var aim := model.transform * Vector3(0., .58, 0.)
		camera.position = model.transform * Vector3(6.2, 1.66, -5.3)
		var side := (aim - camera.position).cross(Vector3.UP).normalized()
		camera.fov = 68.
		camera.look_at(aim - side * 2.58)
		return
	var aspect := get_viewport().get_visible_rect().size.aspect()
	var vertical := 65. if onboard else 49.
	camera.fov = rad_to_deg(2. * atan(tan(deg_to_rad(vertical) * .5) * aspect))
	Vehicle.follow(camera, model.transform, onboard)
