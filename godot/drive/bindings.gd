extends RefCounted
## Signed end points preserve asymmetric travel and reversed axes. Never
## assume an unmapped flight stick uses the standard gamepad axes.
const LEVER := "lever"
const STICK := "stick"
const TRAVEL := .30
# Mac Studio, Godot 4.8, T.A320 Copilot. The idle stop reads differently
# after reverse. Cover both measured ranges plus one observed jitter span.
const COPILOT_AXIS := 3
const COPILOT_REVERSE := 16
const COPILOT_IDLE_LOW := .63
const COPILOT_IDLE_HIGH := .80
const COPILOT_FULL := -.96
const LEVER_HINT := "Move the lever once, then leave it at idle."
var copilot_lever := false
var steering := -1
var throttle := -1
var brake := -1
var centre := 0.
var left := 0.
var right := 0.
var idle := 0.
var full := 0.


func _init(mac_lever := false):
	# Re-evaluate the hardware on each connection, including saved profiles.
	copilot_lever = mac_lever


static func copilot_idle(raw: float) -> bool:
	return raw >= COPILOT_IDLE_LOW and raw <= COPILOT_IDLE_HIGH


func uses_copilot_stops() -> bool:
	# Preserve alternate axis assignments, reversed ranges and custom stops.
	return (
		copilot_lever and throttle == COPILOT_AXIS and copilot_idle(idle) and full <= COPILOT_FULL
	)


func at_idle(raw: float) -> bool:
	return copilot_idle(raw) if uses_copilot_stops() else absf(raw - idle) <= .07


func valid() -> bool:
	for axis in [steering, throttle]:
		if axis < 0 or axis >= JOY_AXIS_MAX:
			return false
	if steering == throttle or brake < 0 or brake >= JOY_BUTTON_MAX:
		return false
	if copilot_lever and throttle == COPILOT_AXIS and brake == COPILOT_REVERSE:
		return false
	for value in [centre, left, right, idle, full]:
		if not is_finite(value) or absf(value) > 1.001:
			return false
	return (
		(left - centre) * (right - centre) < 0.
		and minf(absf(left - centre), absf(right - centre)) >= TRAVEL
		and absf(full - idle) >= TRAVEL
	)


func restore(data: Variant) -> bool:
	if not data is Dictionary:
		return false
	for key in ["steering", "throttle", "brake"]:
		if not data.get(key) is int:
			return false
	for key in ["centre", "left", "right", "idle", "full"]:
		if typeof(data.get(key)) not in [TYPE_INT, TYPE_FLOAT]:
			return false
	steering = data.steering
	throttle = data.throttle
	brake = data.brake
	centre = data.centre
	left = data.left
	right = data.right
	idle = data.idle
	full = data.full
	return valid()


func save() -> Dictionary:
	return {
		"steering": steering,
		"throttle": throttle,
		"brake": brake,
		"centre": centre,
		"left": left,
		"right": right,
		"idle": idle,
		"full": full
	}


func use_copilot_preset(sideways := false):
	# SDL's usual X axis is a starting point. The setup screen shows the
	# actual signal and allows a separate calibration for each gesture.
	steering = 0 if sideways else 2
	throttle = COPILOT_AXIS if copilot_lever else 1
	brake = 6
	centre = 0.
	left = -1.
	right = 1.
	idle = .70 if copilot_lever else 0.
	full = -1.


func read(axes: PackedFloat32Array, braking: bool, dead_zone: float, response: float) -> Vector3:
	var travel := axes[steering] - centre
	var end := right if travel * (right - centre) >= 0. else left
	var amount := absf(travel / (end - centre))
	var angle := pow(clampf((amount - dead_zone) / (1. - dead_zone), 0., 1.), response)
	var gas := (
		inverse_lerp(COPILOT_IDLE_LOW, COPILOT_FULL, axes[throttle])
		if uses_copilot_stops()
		else (inverse_lerp(idle, full, axes[throttle]) - .035) / .95
	)
	return Vector3(
		angle if end == right else -angle,
		0. if braking else clampf(gas, 0., 1.),
		1. if braking else 0.
	)
