extends RefCounted
## The TS-XW exposes the rim and the pedals plugged into the base as one
## controller. Names and USB IDs suggest a profile, never an axis order.
const VENDOR := 0x044f
const PRODUCTS := [0xb691, 0xb692, 0xb693, 0xb696]
# 90 degrees on a 1080 degree wheel gives about 0.167. Learn the driver's
# intended steering lock without asking for a turn to the mechanical stop.
const STEERING_TRAVEL := .15
const PEDAL_TRAVEL := .30
const REST_MARGIN := .07
const DEAD_ZONES := [.01, .02, .03, .05, .08]
var brake := -1
var released := 0.
var pressed := 0.
var clutch := -1
var engaged := 0.
var disengaged := 0.


static func recognised(device_name: String, info: Dictionary) -> bool:
	# Godot 4.8's SDL backend returns decimal strings for the USB fields.
	if int(info.get("vendor_id", 0)) == VENDOR and int(info.get("product_id", 0)) in PRODUCTS:
		return true
	for title: String in [device_name, str(info.get("raw_name", ""))]:
		var key := title.to_upper().replace(" ", "").replace("-", "")
		if "TSXW" in key or "SF1000" in key or "THRUSTMASTERADVANCEDMODERACER" in key:
			return true
	return false


static func valid_pedal(axis: int, rest: float, down: float) -> bool:
	return (
		axis >= 0
		and axis < JOY_AXIS_MAX
		and is_finite(rest)
		and is_finite(down)
		and absf(rest) <= 1.001
		and absf(down) <= 1.001
		and absf(down - rest) >= PEDAL_TRAVEL
	)


func valid(steering: int, throttle: int, idle: float, full: float) -> bool:
	if brake == steering or not valid_pedal(brake, released, pressed):
		return false
	# Some drivers combine accelerator and brake on opposite halves of one
	# axis. Accept that only if both share neutral and travel opposite ways.
	if brake == throttle and (released != idle or (full - idle) * (pressed - released) >= 0.):
		return false
	if clutch == -1:
		return engaged == 0. and disengaged == 0.
	return clutch not in [steering, throttle, brake] and valid_pedal(clutch, engaged, disengaged)


func restore(data: Variant) -> bool:
	if not data is Dictionary:
		return false
	for key in ["brake", "clutch"]:
		if not data.get(key) is int:
			return false
	for key in ["released", "pressed", "engaged", "disengaged"]:
		if typeof(data.get(key)) not in [TYPE_INT, TYPE_FLOAT]:
			return false
	brake = data.brake
	released = data.released
	pressed = data.pressed
	clutch = data.clutch
	engaged = data.engaged
	disengaged = data.disengaged
	return true


func save() -> Dictionary:
	return {
		"brake": brake,
		"released": released,
		"pressed": pressed,
		"clutch": clutch,
		"engaged": engaged,
		"disengaged": disengaged
	}


static func pedal(value: float, rest: float, down: float) -> float:
	# Ignore small resting noise at either end of the measured travel.
	return clampf((inverse_lerp(rest, down, value) - .025) / .95, 0., 1.)


func braking(axes: PackedFloat32Array) -> float:
	return pedal(axes[brake], released, pressed)


func clutch_in(axes: PackedFloat32Array) -> float:
	return pedal(axes[clutch], engaged, disengaged) if clutch >= 0 else 0.


func at_rest(axes: PackedFloat32Array) -> bool:
	# A missing or unprimed axis can be on the wrong side of the rest
	# position. Require a real idle sample even when demand clamps to zero.
	if absf(axes[brake] - released) > REST_MARGIN:
		return false
	return clutch < 0 or absf(axes[clutch] - engaged) <= REST_MARGIN
