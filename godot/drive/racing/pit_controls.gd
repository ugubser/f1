extends RefCounted
## Optional buttons for the local race. All strategy actions
## also work with the keyboard and clickable controls.
const Controls = preload("res://drive/controls.gd")
const KEYS := {"pit_button": "pit", "tyre_button": "tyre", "advice_button": "advice"}
var binding := ""
var note := ""


func release():
	binding = ""
	note = ""


func handle(drive, event: InputEvent) -> bool:
	if drive.views.editing or not drive.focused or drive.controls.wizard:
		return false
	if event is InputEventKey and event.pressed and not event.echo and binding:
		if event.keycode in [KEY_ESCAPE, KEY_DELETE, KEY_BACKSPACE]:
			if event.keycode != KEY_ESCAPE:
				drive.controls.assign(binding, -1)
			release()
			drive.panel.queue_redraw()
			return true
	if not event is InputEventJoypadButton or event.device != drive.controls.device:
		return false
	if binding and event.pressed:
		note = drive.controls.assign(binding, event.button_index)
		if not note:
			release()
		drive.panel.queue_redraw()
		return true
	if event.pressed and not drive.paused:
		for key in KEYS:
			if event.button_index == drive.controls.auxiliary(key):
				drive.action(KEYS[key])
				return true
	return false


func action(drive, key: String) -> bool:
	var c: Controls = drive.controls
	var sim = drive.interactive.sim
	if key in KEYS:
		if drive.paused and not c.keyboard and c.ready() and not drive.interactive.finished:
			binding = "" if binding == key else key
			note = ""
			drive.panel.queue_redraw()
		return true
	release()
	var option := key.get_slice("/", 0)
	if option not in ["start_set", "next_set", "pit", "tyre", "plan", "advice"]:
		return false
	if c.wizard or drive.interactive.finished or drive.car.stopped:
		return true
	var rubber := key.get_slice("/", 1)
	match option:
		"start_set":
			if not drive.started:
				sim.choose_start(rubber)
				drive.present()
		"next_set":
			sim.choose_next(rubber)
		"plan":
			if not drive.started and rubber.is_valid_int():
				sim.pit.book(int(rubber))
		"pit":
			sim.pit.toggle()
		"advice":
			sim.accept_advice()
		"tyre":
			var sets: Array = sim.pit.compounds
			var i := sets.find(sim.pit.next_tyre)
			sim.choose_next(sets[(i + 1) % sets.size()])
	drive.panel.queue_redraw()
	return true
