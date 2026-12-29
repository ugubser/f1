extends RefCounted
## A paused viewfinder can move the displayed car for a still. The simulated
## car, its clocks, opponents, ghost samples and controls are never repositioned.
const Rig = preload("res://drive/driver_camera.gd")
const Mirrors = preload("res://drive/mirrors.gd")
const Controls = preload("res://drive/controls.gd")
const SLOTS := ["A", "B", "C"]
const MODES := ["Off", "Wide", "Split"]
var bookmarks := "cameras"
var rig := Rig.new()
var mirror: Mirrors
var drive
var editing := false
var hidden := false
var focus := 0
var binding := false
var note := ""
var selected := 0
var marker := Vector4.ZERO
var key_held := false
var stick_held := false
var rear: bool:
	get:
		return key_held or stick_held


func setup(owner):
	drive = owner
	rig.track = drive.track
	rig.mount = Rig.Pod.mount(drive.track.id)
	if drive.track.id != Rig.Pod.Venues.MONZA:
		bookmarks += "-%d" % drive.track.id
	rig.restore(drive.controls.config.get_value("cameras", "active", {}))


func save():
	drive.controls.config.set_value("cameras", "active", rig.snapshot())
	drive.controls.flush()


func release():
	key_held = false
	stick_held = false
	binding = false
	rig.cut()
	if mirror:
		mirror.stop()


func recut():
	rig.cut()
	drive.frame_camera()
	if drive.gp:
		drive.gp.opponents.refresh_fades(drive.car, drive.camera)
	if drive.trial and drive.trial.ghost.visible:
		drive.trial.apply_fade(drive.camera)
	drive.panel.queue_redraw()


func show_mirror() -> bool:
	if rear or not rig.mirrors or DisplayServer.get_name() == "headless":
		return false
	if editing:
		return not hidden
	if drive.paused or drive.clean or (drive.interactive and drive.interactive.crew.closeup):
		return false
	if drive.practice and drive.practice.countdown > 0.:
		return false
	if drive.trial and (drive.trial.countdown > 0. or not drive.car.lap.number):
		return false
	return true


func service_view() -> bool:
	return (
		not editing
		and not rear
		and not rig.onboard
		and not rig.pod
		and drive.interactive
		and drive.interactive.crew.closeup
	)


func frame():
	var model: MeshInstance3D = drive.model
	var camera: Camera3D = drive.camera
	var time: float = drive.car.running_time
	var aspect: float = drive.get_viewport().get_visible_rect().size.aspect()
	if drive.interactive:
		drive.interactive.crew.preview(editing and selected != 0)
	if editing and selected != 0:
		model.transform = drive.track.pose(
			Vector2(marker.x, marker.y), Vector2.from_angle(marker.w), marker.z
		)
		drive.track.vehicle.animate_wheels(model, marker.z, 0., 0., drive.rubber, false)
	# A recovery or preview can move the car without advancing the clock.
	# Discard the old road grade and heading before framing a stationary cut.
	if drive.paused:
		rig.cut()
	if service_view():
		rig.cut()
		drive.interactive.crew.frame(camera, aspect)
	else:
		var s: float = marker.z if editing and selected else drive.car.station
		if drive.interactive and drive.interactive.sim.pit.in_lane and not (editing and selected):
			s = -1.
		rig.frame(camera, model.transform, time, aspect, rear, s)
	if show_mirror():
		if not mirror:
			mirror = Mirrors.new()
			drive.add_child(mirror)
		mirror.refresh(model.transform, time, editing or mirror.last < 0.)
	elif mirror:
		mirror.stop()


func current() -> Vector4:
	if selected != 0:
		return marker
	var car = drive.car
	return Vector4(car.position.x, car.position.y, car.station, car.heading)


func bookmark(slot: int) -> Dictionary:
	var shot = drive.controls.config.get_value(bookmarks, SLOTS[slot], {})
	if not shot is Dictionary or not shot.get("rig") is Dictionary:
		return {}
	var point = shot.get("marker")
	if (
		not point is Vector4
		or not point.is_finite()
		or point.z < 0.
		or point.z >= drive.track.length
	):
		return {}
	if Vector2(point.x, point.y).distance_to(drive.track.point(point.z)) > 40.:
		return {}
	return shot


func open():
	if drive.choosing or drive.controls.wizard or drive.car.stopped:
		return
	if (drive.practice and drive.practice.finished) or (drive.trial and drive.trial.finished):
		return
	if drive.event_race and drive.event_race.finished:
		return
	if not drive.paused:
		drive.pause("", "Driver views")
	release()
	editing = true
	hidden = false
	drive.panel.hover = ""
	focus = 0
	selected = 0
	note = ""
	recut()


func close():
	release()
	editing = false
	hidden = false
	selected = 0
	drive.panel.hover = ""
	save()
	drive.present()
	recut()


func rear_button() -> int:
	return drive.controls.auxiliary("rear_button")


func bind(button: int):
	var c: Controls = drive.controls
	if not c.binding or c.disconnected:
		binding = false
		return
	note = c.assign("rear_button", button)
	if note:
		return
	binding = false
	note = "Hold B%d to look behind." % button if button >= 0 else "Rear look uses Q."


func handle_button(event: InputEventJoypadButton) -> bool:
	if event.device != drive.controls.device:
		return false
	if binding and event.pressed:
		bind(event.button_index)
		drive.panel.queue_redraw()
		return true
	if event.button_index == rear_button() and (editing or not drive.paused):
		stick_held = event.pressed and drive.focused
		recut()
		return true
	return false


func handle(event: InputEvent) -> bool:
	if event is InputEventJoypadButton:
		return handle_button(event)
	if not event is InputEventKey:
		return false
	if event.keycode == KEY_Q and not event.echo and (editing or not drive.paused):
		key_held = event.pressed and drive.focused
		recut()
		return true
	if not editing or not event.pressed:
		return false
	if event.echo and event.keycode not in [KEY_LEFT, KEY_RIGHT]:
		return true
	match event.keycode:
		KEY_V, KEY_ESCAPE, KEY_ENTER, KEY_KP_ENTER:
			if binding:
				action("bind")
			elif hidden:
				action("preview")
			else:
				close()
		KEY_C:
			action("toggle_pod" if event.shift_pressed else "camera")
		KEY_H:
			action("preview")
		KEY_I:
			action("mirrors")
		KEY_UP, KEY_DOWN:
			focus = posmod(focus + (1 if event.keycode == KEY_DOWN else -1), 4)
			drive.panel.queue_redraw()
		KEY_LEFT, KEY_RIGHT:
			action(("add/" if event.keycode == KEY_RIGHT else "subtract/") + str(focus))
		KEY_1, KEY_2, KEY_3:
			action(("store/" if event.shift_pressed else "load/") + str(event.keycode - KEY_1))
		KEY_F11, KEY_G:
			drive.parent_view.act("fullscreen" if event.keycode == KEY_F11 else "quality")
	return true


func action(key: String):
	var parts := key.split("/")
	var index := int(parts[1]) if parts.size() == 2 else -1
	note = ""
	if parts[0] != "bind":
		binding = false
	match parts[0]:
		"views":
			if editing:
				close()
			else:
				open()
			return
		"toggle_pod", "pod":
			rig.pod = not rig.pod if key == "toggle_pod" else true
		"camera", "onboard", "chase":
			rig.onboard = not (rig.onboard or rig.pod) if key == "camera" else key == "onboard"
			rig.pod = false
		"mirrors", "mirror_left":
			rig.mirrors = (rig.mirrors + 1) % MODES.size()
		"mirror":
			if index in [0, 1, 2]:
				rig.mirrors = index
		"preview":
			hidden = not hidden
		"bind":
			binding = not binding
		"unbind":
			bind(-1)
		"reset_view":
			rig.defaults()
		"add", "subtract":
			if index in [0, 1, 2, 3]:
				focus = index
				rig.adjust(index, 1 if parts[0] == "add" else -1)
		"mark":
			if index >= 0 and index < drive.track.marks.size():
				selected = index
				var s: int = drive.track.marks[index][0]
				if s >= 0:
					var p: Vector2 = drive.track.points[s]
					marker = Vector4(p.x, p.y, s, drive.track.direction(s).angle())
				else:
					drive.present()
		"store":
			if index in [0, 1, 2]:
				var shot := {"marker": current(), "rig": rig.snapshot()}
				drive.controls.config.set_value(bookmarks, SLOTS[index], shot)
				drive.controls.flush()
				note = "Saved view %s at %d m." % [SLOTS[index], shot.marker.z]
		"load":
			if index in [0, 1, 2]:
				var shot := bookmark(index)
				if shot:
					rig.restore(shot.rig)
					marker = shot.marker
					selected = -index - 1
					note = "View %s loaded." % SLOTS[index]
		_:
			return
	if not editing:
		save()
	recut()
