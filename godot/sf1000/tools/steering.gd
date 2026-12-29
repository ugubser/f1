extends RefCounted
## Attached only by the Mac USB checkout launcher. The child owns the
## physical switch, direction, strength limits, deadline and stop sequence.
const Sheet = preload("steering_hud.gd")
const Wheel = preload("res://drive/wheel.gd")
const REQUEST := {"spring": "S", "damper": "D"}
const STEPS := ["clear", "tap", "release", "rest", "centre", "hold", "holding", "active"]
const RESULTS := [
	"done", "released", "cancelled", "stale", "delayed", "input", "travel", "jump", "buttons",
	"busy", "timeout", "disconnected", "focus", "heartbeat", "late",
	"unavailable", "write_failed", "cut_power"
]
var opened := false
var effect := "spring"
var stage := "idle"
var position := 0.
var level := 0
var elapsed := 0
var stops := 0
var helper := ProjectSettings.globalize_path("res://build/tsxw-steering")
var child: Dictionary
var waiting_display := 0
var restore_usb := false
var locked := false
var ending := false
var stop_deadline := 0
var finished := false
var buffer := ""
var next_send := 0
var last_reply := 0
var result := {}
var baseline_at := -1
var active: bool:
	get:
		return baseline_at >= 0 or not child.is_empty()


func show(d):
	if not d or not d.paused or d.controls.wizard or d.wheel_buttons.opened or d.views.editing:
		return
	if d.dash_menu.opened or d.dashboard.locked or d.dashboard.stopping:
		return
	if d.interactive:
		d.interactive.buttons.release()
	# Suspend the one HID writer before exposing Prepare. The display
	# helper may still be finishing its shutdown report after pipe EOF.
	var dash = d.dashboard
	if dash.usb and dash.state in [dash.State.READY, dash.State.CHECKING]:
		dash.disable()
		restore_usb = true
	waiting_display = dash.releasing_pid
	opened = true
	d.panel.hover = ""
	d.panel.queue_redraw()


func selected(c) -> bool:
	if not c.wheel or c.disconnected or c.device < 0:
		return false
	var info := Input.get_joy_info(c.device)
	var vid := int(info.get("vendor_id", 0))
	var pid := int(info.get("product_id", 0))
	if vid and pid:
		return vid == Wheel.VENDOR and pid == 0xb692
	# SDL can omit numeric IDs. The helper still requires a unique B692,
	# the correct product and transport, plus the physical paddle sequence.
	return Wheel.recognised(c.name, info)


func available(d) -> bool:
	return (
		opened and d != null and d.paused and d.focused and selected(d.controls)
		and not d.controls.wizard
		and not locked and not waiting_display
	)


func action(d, key: String):
	if key == "force_tests" and not opened:
		show(d)
		return
	if not opened:
		return
	if key == "bench_back":
		if active:
			cancel()
		else:
			opened = false
	elif key == "bench_stop":
		cancel()
	elif not active and not locked:
		if key in ["bench_baseline", "bench_spring", "bench_damper"]:
			effect = key.trim_prefix("bench_")
			restore_result()
		elif key == "bench_prepare" and available(d):
			prepare()
	d.panel.hover = ""
	d.panel.queue_redraw()


func restore_result():
	var saved: Dictionary = result.get(effect, {})
	finished = not saved.is_empty()
	stage = saved.get("stage", "idle")
	elapsed = saved.get("elapsed", 0)
	level = saved.get("level", 0)
	stops = saved.get("stops", 0)
	position = 0.


func prepare():
	if active or locked:
		return
	result.erase(effect)
	restore_result()
	ending = false
	if effect == "baseline":
		# Only an on-screen timer. Leave the base's own behaviour alone.
		baseline_at = Time.get_ticks_msec() + 2000
		stage = "countdown"
		return
	if effect not in REQUEST:
		return
	var args := PackedStringArray(["--drive", str(OS.get_process_id())])
	child = OS.execute_with_pipe(helper, args, false)
	if child.is_empty():
		stage = "unavailable"
		return
	stage = "checking"
	buffer = ""
	next_send = 0
	last_reply = Time.get_ticks_msec()


# Esc, the Stop button, loss of the window or wheel, and leaving Drive all
# cancel. Keep reading through teardown. Never kill a running motor helper.
func cancel():
	if baseline_at >= 0:
		baseline_at = -1
		stage = "cancelled"
	elif active and not ending and not finished:
		ending = true
		stop_deadline = Time.get_ticks_msec() + 750
		stage = "stopping"
		child.stdio.store_buffer("X".to_ascii_buffer())


func shutdown():
	cancel()
	if active:
		child.stdio.close()
		child.stderr.close()
		child.clear()
	opened = false


func unconfirmed():
	# A late reply must never clear the warning or restart the dashboard.
	locked = true
	stage = "cut_power"


func consume(line: String) -> bool:
	var fields := line.split(" ", false)
	if locked or finished or effect not in REQUEST or fields.size() != 6 or fields[0] not in ["test", "end"]:
		return false
	var final := fields[0] == "end"
	if fields[1] not in (RESULTS if final else STEPS):
		return false
	for i in range(2, 6):
		if not fields[i].is_valid_int():
			return false
	var x := int(fields[2])
	var strength := int(fields[3])
	var ms := int(fields[4])
	var sent := int(fields[5])
	if x < 0 or x > 65535 or strength < 0 or strength > (800 if effect == "spring" else 200):
		return false
	if ms < 0 or sent < 0 or sent > 2:
		return false
	var had_output := level > 0 or strength > 0 or sent > 0
	position = (x - 32768) / 32768.
	level = strength
	elapsed = ms
	stops = sent
	if not ending or final:
		stage = fields[1]
	finished = final
	if final:
		if stage == "cut_power" or ((had_output or stage in ["done", "released"]) and sent != 2):
			unconfirmed()
		result[effect] = {"stage": stage, "elapsed": ms, "level": level, "stops": sent}
	return true


func tick(d, now: int):
	_update_test(d, now)
	if not d:
		return
	if locked:
		restore_usb = false
		d.dashboard.lock_output()
	elif restore_usb and not (opened or active or waiting_display):
		restore_usb = false
		d.dashboard.connect_usb()


func _update_test(d, now: int):
	if waiting_display and not OS.is_process_running(waiting_display):
		waiting_display = 0
	if not active:
		return
	if not available(d):
		cancel()
		if not active:
			return
	if baseline_at >= 0:
		if now >= baseline_at:
			stage = "active"
			elapsed = mini(now - baseline_at, 5000)
			if elapsed == 5000:
				baseline_at = -1
				stage = "done"
				finished = true
				result[effect] = {"stage": stage, "elapsed": elapsed}
		return
	var running := OS.is_process_running(child.pid)
	var pipe: FileAccess = child.stdio
	var count := pipe.get_length()
	if count > 0:
		buffer += pipe.get_buffer(mini(4096, count)).get_string_from_ascii()
		while buffer.contains("\n"):
			var end := buffer.find("\n")
			if not consume(buffer.left(end)):
				cancel()
			else:
				last_reply = now
			buffer = buffer.substr(end + 1)
		if buffer.length() > 128:
			cancel()
	if not running:
		if not finished:
			unconfirmed()
		pipe.close()
		child.stderr.close()
		child.clear()
		return
	if ending and not finished and now >= stop_deadline:
		unconfirmed()
	elif not finished and now - last_reply >= 1800:
		cancel()
	if not finished and not ending and now >= next_send:
		next_send = now + 25
		if not pipe.store_buffer(REQUEST[effect].to_ascii_buffer()):
			cancel()


func draw(ui):
	Sheet.draw(ui, self)
