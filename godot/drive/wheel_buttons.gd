extends RefCounted
## Button numbers depend on the rim and the input backend. Bind explicitly,
## sharing the same rear and strategy actions as the existing camera and pit UI.
const Controls = preload("res://drive/controls.gd")
var opened := false
var listening := ""
var note := ""


func close():
	opened = false
	listening = ""
	note = ""


func action(drive, key: String) -> bool:
	if key != "wheel_buttons" and not opened:
		return false
	var c: Controls = drive.controls
	if not drive.paused or not c.wheel or not c.ready():
		close()
		return true
	if key == "wheel_buttons":
		if drive.interactive:
			drive.interactive.buttons.release()
		opened = true
	elif key == "wheel_done":
		close()
	elif key in Controls.BUTTONS:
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
	if not c.wheel or not c.ready() or event.device != c.device or not drive.focused:
		return false
	if opened:
		if listening and event.pressed:
			note = c.assign(listening, event.button_index)
			if not note:
				listening = ""
			drive.panel.queue_redraw()
		return true
	if not event.pressed or drive.views.editing or drive.choosing:
		return false
	return _press(drive, c, event.button_index)


func _press(drive, c: Controls, button: int) -> bool:
	if button == c.auxiliary("pause_button"):
		# A wheel switch must never discard a run or restart from a result.
		if drive.paused:
			drive.resume()
		else:
			drive.pause()
	elif button == c.auxiliary("camera_button"):
		drive.action("camera")
	else:
		return false
	return true
