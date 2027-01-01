extends RefCounted
## Button numbers depend on the rim and the input backend. Bind explicitly,
## sharing the same rear and strategy actions as the existing camera and pit UI.
const Controls = preload("res://drive/controls.gd")
const PADDLES := {"down_button": -1, "up_button": 1}
var opened := false
var listening := ""
var note := ""
var held: Array[int] = []


func close():
	opened = false
	listening = ""
	note = ""
	held.clear()


func action(drive, key: String) -> bool:
	if key not in ["wheel_buttons", "gearbox"] and not opened:
		return false
	var c: Controls = drive.controls
	if not drive.paused or c.wizard or drive.choosing or drive.views.editing:
		close()
		return true
	if key in ["wheel_buttons", "gearbox"]:
		if drive.interactive:
			drive.interactive.buttons.release()
		drive.views.release()
		opened = true
	elif key == "wheel_done":
		close()
	elif key.begins_with("transmission/"):
		listening = ""
		note = ""
		drive.setup_option(key)
	elif key in Controls.BUTTONS and c.ready() and not c.keyboard and (c.wheel or key in PADDLES):
		listening = "" if listening == key else key
		note = ""
	elif key == "wheel_clear" and listening:
		note = c.assign(listening, -1)
		listening = ""
	drive.panel.queue_redraw()
	return true


func handle(drive, event: InputEvent) -> bool:
	if opened and event is InputEventKey:
		if event.pressed and not event.echo:
			if event.keycode in [KEY_ESCAPE, KEY_ENTER, KEY_KP_ENTER]:
				action(drive, listening if listening else "wheel_done")
			elif event.keycode in [KEY_DELETE, KEY_BACKSPACE]:
				action(drive, "wheel_clear")
		return true
	if not event is InputEventJoypadButton:
		return false
	var c: Controls = drive.controls
	if (
		c.keyboard
		or not c.ready()
		or event.device != c.device
		or not drive.focused
		or drive.views.editing
		or drive.choosing
	):
		return false
	if not event.pressed:
		held.erase(event.button_index)
		return opened
	if opened:
		if listening:
			note = c.assign(listening, event.button_index)
			if not note:
				listening = ""
			drive.panel.queue_redraw()
		return true
	return _press(drive, c, event.button_index)


func _press(drive, c: Controls, button: int) -> bool:
	if drive.paused and not c.wizard and button == c.auxiliary("pit_button"):
		drive.action("weekend" if drive.weekend else ("return_grid" if drive.warmup else "start"))
		return true
	for key in PADDLES:
		if button == c.auxiliary(key):
			if button not in held:
				held.append(button)
				if drive.interactive and drive.interactive.finished:
					drive.action("best_laps" if key == "up_button" else "results")
				else:
					drive.shift(PADDLES[key])
			return true
	if not c.wheel:
		return false
	if button == c.auxiliary("pause_button"):
		# A wheel switch must never discard a run or restart from a result.
		if drive.weekend and drive.finished:
			drive.action("weekend")
		elif drive.championship and drive.finished:
			drive.action("campaign")
		elif drive.paused:
			drive.resume()
		else:
			drive.pause("", "Wheel pause button")
	elif button == c.auxiliary("camera_button"):
		drive.action("camera")
	else:
		return false
	return true
