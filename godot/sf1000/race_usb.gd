extends RefCounted
## One unpaused run. The native helper asks for each fresh
## snapshot. A stalled game cannot queue requests to be played later.
enum Mode { SPRING, DAMPER, KERB, ALL, COLLISION }
enum Flag { MOVING = 1, IMPACT = 2, CRASH = 4, FIRM = 8 }
enum Activity { IDLE, STEERING, KERB, HIT, RECOVERING }
const MODES := ["spring", "damper", "kerb", "all", "collision"]
const NAMES := ["Spring", "Damping", "Kerbs", "All effects", "Collisions"]
const STRENGTHS := ["1×", "1.5×", "2×"]
const USB = preload("res://sf1000/usb.gd")
const RESULTS := {
	"stopped": "Stopped",
	"focus": "Drive lost focus",
	"disconnected": "Wheel disconnected",
	"input": "Steering input timed out",
	"input-io": "Wheel input read failed",
	"input-format": "Unexpected steering report",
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
var mode: int = Mode.ALL
var firm := true
var kerb_strength := 0
var hit_strength := 0
var impact_level := 0
var impact_until := 0
var final_impact := false
var starts := Vector4i.ZERO
var wave_starts := 0
var game_gaps := 0
var renewal_gaps := 0
var input_gaps := 0
var delayed_reports := 0
var activity: int = Activity.IDLE
var pulse_title := ""
var pulse_seen_until := 0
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
var kerb_entries := 0


func _init(sender: USB = null):
	display = sender if sender else USB.new()


func configure_rumble(controls):
	# Settings belong to the calibrated wheel and stay fixed for one run.
	kerb_strength = controls.saved_index("kerb_strength", STRENGTHS.size(), 0) if firm and mode in [Mode.ALL, Mode.KERB] else 0
	hit_strength = controls.saved_index("collision_strength", STRENGTHS.size(), 0) if firm and mode in [Mode.ALL, Mode.COLLISION] else 0


func peak_limit() -> int:
	var kerb := ceili(733. * (1. + .5 * kerb_strength)) if firm else 333
	var hit := 800 + 400 * hit_strength
	return [800, 200, kerb, maxi(kerb, hit), hit][mode]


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
	final_impact = false
	impact_level = 0
	deadline = Time.get_ticks_msec() + 1000
	child.stdio.store_buffer("X".to_ascii_buffer())


func shutdown():
	cancel()
	if not child.is_empty():
		child.stdio.close()
		child.stderr.close()
		child.clear()


# Use the same load, grip and slip model as the Windows path.
static func targets(car) -> Vector2:
	var rubber = car.tyres
	var moving := smoothstep(0.5, 12., car.speed)
	var grip := clampf(rubber.grip * rubber.condition, 0., 1.)
	var load := clampf(absf(rubber.use_lat), 0., 1.)
	var slip := clampf(rubber.understeer + absf(rubber.rear_slip) * 3., 0., .85)
	var align := moving * grip * (1. - slip) * (420. + 360. * load)
	var drag := moving * (80. + 80. * (1. - grip) + (40. if rubber.on_kerb else 0.))
	return Vector2(align, drag)


static func on_track(d) -> bool:
	if not d.focused or d.controls.disconnected:
		return false
	if d.event_race and (d.event_race.waiting() or d.event_race.finished):
		return false
	if d.interactive:
		var sim = d.interactive.sim
		if sim.pit.locked or sim.pit.in_lane or sim.control.suspended or flag_is_red(sim.control):
			return false
	if "timing" in d and d.timing and (d.timing.countdown > 0. or d.timing.finished):
		return false
	if d.trial and (d.trial.finished or d.trial.countdown > 0.):
		return false
	# In corner practice the same physics step that hits a wall also
	# completes the attempt. Its final impact still belongs to this run.
	if d.practice and (d.practice.countdown > 0. or (d.practice.finished and not d.car.crashed)):
		return false
	return true


static func rolling(d) -> bool:
	return (
		not d.paused and not d.car.crashed and not d.car.stopped and d.car.gear >= 1
		and is_finite(d.car.speed) and d.car.speed >= 8. and on_track(d)
	)


# Each contact is consumed at most once, by the next live helper request.
# A crash stops simulation immediately. Only its final pulse can complete.
func collision(d, speed: float, now: int):
	if mode not in [Mode.ALL, Mode.COLLISION] or not frame or ending or finished or final_impact:
		return
	if d.paused or not on_track(d) or not is_finite(speed) or speed < 0.:
		return
	final_impact = d.car.crashed
	var level := 800
	if not final_impact and speed < 8.5:
		level = (733 if firm else 650) if speed >= 3. else (650 if firm else 500)
	impact_level = maxi(level, impact_level) if now < impact_until else level
	impact_until = now + 80000
	contact_until = 0


static func flag_is_red(control) -> bool:
	return control.phase in [control.Phase.STOPPING, control.Phase.RED]


func sample(d, now: int) -> PackedByteArray:
	display.track_lap(d)
	var data := "RAC4".to_ascii_buffer()
	data.resize(16)
	frame += 1
	data.encode_u32(4, frame)
	data[14] = mode + 1
	data[15] = (Flag.FIRM | (kerb_strength << 4) | (hit_strength << 6)) if firm else 0
	if rolling(d) and not final_impact:
		data[15] |= Flag.MOVING
		var force := targets(d.car)
		if force.is_finite():
			if mode in [Mode.SPRING, Mode.ALL] and force.x >= 200.:
				data.encode_u16(8, clampi(roundi(force.x * (1.4 if firm else 1.)), 333, 800))
			if mode in [Mode.DAMPER, Mode.ALL]:
				data.encode_u16(10, clampi(roundi(force.y * (2. if firm else 1.)), 79, 200))
		if mode in [Mode.KERB, Mode.ALL] and now < contact_until:
			data.encode_u16(12, 733 if firm else 333)
	if impact_level:
		if now < impact_until and on_track(d) and (not d.paused or final_impact):
			data[15] |= Flag.IMPACT
			if final_impact:
				data[15] |= Flag.CRASH
			data.encode_u16(12, impact_level)
		impact_level = 0
	data.append_array(display.packets(d)[0])
	display.frame += 1
	return data


func consume(line: String, d, now: int) -> bool:
	var fields := line.split(" ", false)
	var final := fields.size() in [14, 16] and fields[0] == "end"
	if finished or (not final and (fields.size() != 5 or fields[0] != "q")):
		return false
	for i in range(2 if final else 1, fields.size()):
		if not fields[i].is_valid_int() or int(fields[i]) < (-1 if i in [12, 13] else 0):
			return false
	if int(fields[2]) > peak_limit() or int(fields[2]) < peak_level or int(fields[3]) < effects:
		return false
	peak_level = int(fields[2])
	effects = int(fields[3])
	if final:
		if fields[1] not in RESULTS or int(fields[12]) > 10000:
			return false
		frames = int(fields[4])
		starts = Vector4i(int(fields[5]), int(fields[6]), int(fields[7]), int(fields[8]))
		wave_starts = int(fields[9])
		game_gaps = int(fields[10])
		renewal_gaps = int(fields[11])
		display.sent_life_bp = int(fields[12])
		display.sent_temp_milli = int(fields[13])
		if fields.size() == 16:
			input_gaps = int(fields[14])
			delayed_reports = int(fields[15])
		outcome = fields[1]
		finished = true
		return true
	if ending:
		return true
	if int(fields[1]) != frame + 1 or int(fields[4]) > Activity.RECOVERING:
		return false
	activity = int(fields[4])
	if activity == Activity.RECOVERING:
		contact_until = 0
		impact_level = 0
		pulse_seen_until = 0
		if final_impact:
			cancel()
			return true
	elif activity in [Activity.KERB, Activity.HIT]:
		pulse_title = "Kerb" if activity == Activity.KERB else "Impact"
		pulse_seen_until = now + 350000
	deadline = Time.get_ticks_msec() + 500
	return child.stdio.store_buffer(sample(d, now))


func surface(d, now: int):
	if mode not in [Mode.KERB, Mode.ALL]:
		return
	var moving := rolling(d)
	var touching: bool = moving and d.car.tyres.on_kerb
	if not moving:
		contact_until = 0
	# Opening the USB session can take longer than a brief contact. A
	# tyre still touching the kerb at the first request is fresh input.
	elif (touching and (not on_kerb or not frame)) or kerb_entries != d.car.tyres.kerb_entries:
		contact_until = now + 70000
	kerb_entries = d.car.tyres.kerb_entries
	on_kerb = touching


func tick(d, now: int):
	if final_impact and (now >= impact_until + 600000 or (impact_level and now >= impact_until)):
		cancel()
	if not ending:
		surface(d, now)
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
		if buffer.length() > 192:
			cancel()
	if finished:
		return
	if not running or (ending and Time.get_ticks_msec() >= deadline):
		outcome = "unsafe"
		finished = true
	elif Time.get_ticks_msec() >= deadline:
		cancel()


func hud_status(now: int) -> String:
	if not frame:
		return "FFB starting"
	if activity == Activity.RECOVERING:
		return "FFB waiting"
	if now < pulse_seen_until:
		return "FFB · " + pulse_title
	if activity == Activity.IDLE:
		return "FFB ready"
	return "FFB · " + title


func counts() -> String:
	return "Kerbs %d   ·   Collisions %d   ·   Cycles %d   ·   Gaps %d" % [
		starts.z, starts.w, wave_starts, game_gaps + renewal_gaps + input_gaps
	]


func summary() -> String:
	if outcome == "stopped":
		if mode in [Mode.SPRING, Mode.DAMPER]:
			return "Starts    Spring %d   ·   Damping %d   ·   Gaps %d" % [
				starts.x, starts.y, game_gaps + renewal_gaps + input_gaps
			]
		return counts()
	return "FFB off   ·   %s   ·   Kerbs %d   ·   Collisions %d" % [
		RESULTS.get(outcome, "Check the wheel"), starts.z, starts.w
	]
