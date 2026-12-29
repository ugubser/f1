extends RefCounted
## One explicitly enabled run. The native helper asks for each fresh
## snapshot. A stalled game cannot queue requests to be played later.
const MODES := ["spring", "damper", "kerb"]
const NAMES := ["Spring", "Damping", "Kerbs"]
const USB = preload("res://sf1000/usb.gd")
const RESULTS := {
	"stopped": "Stopped",
	"focus": "Drive lost focus",
	"disconnected": "Wheel disconnected",
	"input": "Steering input interrupted",
	"timeout": "Frame arrived late",
	"pipe": "Game link interrupted",
	"write": "USB write failed",
	"unavailable": "TS-XW unavailable",
	"busy": "Close other wheel tools",
	"unsafe": "Stop unconfirmed"
}

var child: Dictionary
var frame := 0
var display: USB
var mode := 0
var controller := -1
var title: String:
	get:
		return NAMES[mode]
var ending := false
var finished := false
var outcome := ""
var peak_level := 0
var effects := 0
var frames := 0
var deadline := 0
var buffer := ""
var contact_until := 0
var on_kerb := false


func _init(sender: USB = null):
	display = sender if sender else USB.new()


static func selected(c) -> bool:
	if not c.wheel or c.disconnected or c.device < 0 or not c.ready():
		return false
	var info := Input.get_joy_info(c.device)
	return (
		OS.get_name() == "macOS"
		and int(info.get("vendor_id", 0)) == 0x044f
		and int(info.get("product_id", 0)) == 0xb692
	)


func launch(binary: String) -> bool:
	var args := PackedStringArray(["--drive", str(OS.get_process_id()), MODES[mode]])
	child = OS.execute_with_pipe(binary, args, false)
	deadline = Time.get_ticks_msec() + 3000
	return not child.is_empty()


func cancel():
	if child.is_empty() or ending or finished:
		return
	ending = true
	deadline = Time.get_ticks_msec() + 1000
	child.stdio.store_buffer("X".to_ascii_buffer())


func shutdown():
	cancel()
	if not child.is_empty():
		child.stdio.close()
		child.stderr.close()
		child.clear()


# The same load, grip and slip model as the Windows path. The Mac has
# one observed slot. Never ask it to mix a spring with a damper or pulse.
static func targets(car) -> Vector2:
	var rubber = car.tyres
	var moving := smoothstep(0.5, 12., car.speed)
	var grip := clampf(rubber.grip * rubber.condition, 0., 1.)
	var load := clampf(absf(rubber.use_lat), 0., 1.)
	var slip := clampf(rubber.understeer + absf(rubber.rear_slip) * 3., 0., .85)
	var align := moving * grip * (1. - slip) * (420. + 360. * load)
	var drag := moving * (80. + 80. * (1. - grip) + (40. if rubber.on_kerb else 0.))
	return Vector2(align, drag)


static func rolling(d) -> bool:
	if d.paused or not d.focused or d.car.crashed or d.car.stopped or d.controls.disconnected:
		return false
	if not is_finite(d.car.speed) or d.car.speed < 8. or d.car.gear < 1:
		return false
	if d.event_race and (d.event_race.waiting() or d.event_race.finished):
		return false
	if d.interactive:
		var sim = d.interactive.sim
		if sim.pit.locked or sim.pit.in_lane or sim.control.suspended or flag_is_red(sim.control):
			return false
	if d.trial and (d.trial.finished or d.trial.countdown > 0.):
		return false
	if d.practice and (d.practice.finished or d.practice.countdown > 0.):
		return false
	return true


static func flag_is_red(control) -> bool:
	return control.phase in [control.Phase.STOPPING, control.Phase.RED]


func target(car, now: int) -> int:
	if MODES[mode] == "kerb":
		return 333 if now < contact_until else 0
	var force := targets(car)
	if not force.is_finite():
		return 0
	if mode == 0:
		return clampi(roundi(force.x), 333, 800) if force.x >= 200. else 0
	return clampi(roundi(force.y), 79, 200)


func sample(d, now: int) -> PackedByteArray:
	display.track_lap(d)
	var data := "RAC1".to_ascii_buffer()
	data.resize(12)
	frame += 1
	data.encode_u32(4, frame)
	data[10] = mode + 1
	if rolling(d):
		data[11] = 1
		data.encode_u16(8, target(d.car, now))
	data.append_array(display.packets(d)[0])
	display.frame += 1
	return data


func consume(line: String, d, now: int) -> bool:
	var fields := line.split(" ", false)
	var final := fields.size() == 5 and fields[0] == "end"
	if finished or (not final and (fields.size() != 4 or fields[0] != "q")):
		return false
	for i in range(2 if final else 1, fields.size()):
		if not fields[i].is_valid_int() or int(fields[i]) < 0:
			return false
	if int(fields[2]) > [800, 200, 333][mode] or int(fields[2]) < peak_level or int(fields[3]) < effects:
		return false
	peak_level = int(fields[2])
	effects = int(fields[3])
	if final:
		if fields[1] not in RESULTS:
			return false
		frames = int(fields[4])
		outcome = fields[1]
		finished = true
		return true
	if ending:
		return true
	if int(fields[1]) != frame + 1:
		return false
	deadline = Time.get_ticks_msec() + 500
	return child.stdio.store_buffer(sample(d, now))


func tick(d, now: int):
	if not ending and MODES[mode] == "kerb":
		var moving := rolling(d)
		var touching: bool = moving and d.car.tyres.on_kerb
		if not moving:
			contact_until = 0
		elif touching and not on_kerb:
			contact_until = now + 70000
		on_kerb = touching
	var running := OS.is_process_running(child.pid)
	var pipe: FileAccess = child.stdio
	var count := pipe.get_length()
	if count > 0:
		buffer += pipe.get_buffer(mini(count, 1024)).get_string_from_ascii()
		while buffer.contains("\n"):
			var end := buffer.find("\n")
			if not consume(buffer.left(end), d, now):
				cancel()
			buffer = buffer.substr(end + 1)
		if buffer.length() > 128:
			cancel()
	if finished:
		return
	if not running or (ending and Time.get_ticks_msec() >= deadline):
		outcome = "unsafe"
		finished = true
	elif Time.get_ticks_msec() >= deadline:
		cancel()


func summary() -> String:
	if outcome == "stopped":
		return "%s off   ·   %d effect writes   ·   %d display updates" % [title, effects, frames]
	return "%s off   ·   %s" % [title, RESULTS.get(outcome, "Check the wheel")]
