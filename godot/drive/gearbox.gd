extends RefCounted
## Eight forward ratios, expressed as km/h at the rev limit. The automatic
## power band and shift cuts retain the handling of existing 0.48.0 ghosts.
enum Mode { AUTOMATIC, ASSISTED, MANUAL }
const NAMES := ["Automatic", "Assisted manual", "Manual"]
const SHORT := ["Auto", "Assisted", "Manual"]
const LIMITS := [0., 105., 143., 181., 217., 252., 284., 311., 348.]
const TOP := 8
const REDLINE := 12300.
const IDLE := 4100.
const LIGHTS_START := 6300.
const LIGHTS_FULL := 11760.
const HOLD_SECONDS := .70
var mode := Mode.AUTOMATIC
var gear := 1
var rpm := IDLE
var shift_time := 0.
var clutch := 0.
var limited := false
var guided := false
var notice := ""
var rejected := false
var _notice_time := 0.
var _manual_hold := 0.


static func record_suffix(setting: int) -> String:
	# Preserve exact keys and filenames of earlier automatic laps.
	return ["", "-assisted", "-manual"][setting]


func reset(kmh := 0.):
	gear = 1
	while gear < TOP and kmh > LIMITS[gear]:
		gear += 1
	shift_time = 0.
	guided = false
	_manual_hold = 0.
	clear()
	_sample(kmh, 0.)


func clear():
	clutch = 0.
	limited = false
	rejected = false
	_notice_time = 0.
	notice = ""


func select(setting: int, kmh: float):
	if setting == mode or setting < 0 or setting >= NAMES.size():
		return
	mode = setting as Mode
	reset(kmh)


func lights() -> int:
	return clampi(roundi(inverse_lerp(LIGHTS_START, LIGHTS_FULL, rpm) * 100.), 0, 100)


func _downshift_kmh() -> float:
	var limit: float = LIMITS[gear - 1]
	# The shift lights fill before redline. Use a lower threshold for
	# downshifts, even in the close ratios on Monza's long straights.
	return minf(limit - 12., limit * .91)


func suggested() -> int:
	if mode == Mode.AUTOMATIC or guided or shift_time > 0.:
		return 0
	if gear < TOP and rpm >= LIGHTS_FULL:
		return gear + 1
	if gear > 1 and rpm < REDLINE * _downshift_kmh() / LIMITS[gear]:
		return gear - 1
	return 0


func _message(text: String, blocked: bool):
	notice = text
	rejected = blocked
	_notice_time = .85 if blocked else .46


func request(direction: int, kmh: float, gas: float) -> bool:
	# Only a fresh press can shift. Never queue a refused downshift for
	# later in a braking zone or let double taps skip several ratios.
	if mode == Mode.AUTOMATIC or direction not in [-1, 1] or shift_time > 0.:
		return false
	var target := gear + direction
	if target < 1 or target > TOP:
		_message("First gear" if target < 1 else "Top gear", true)
		return false
	if direction < 0 and kmh > LIMITS[target]:
		_message("Too fast for %d" % target, true)
		return false
	_shift(direction)
	_manual_hold = HOLD_SECONDS
	_sample(kmh, gas)
	_message(("Up to " if direction > 0 else "Down to ") + str(gear), false)
	return true


func _shift(direction: int):
	gear += direction
	shift_time = .062 if direction > 0 else .042
	limited = false


func _sample(kmh: float, gas: float):
	var coupled: float = REDLINE * kmh / LIMITS[gear]
	rpm = clampf(maxf(IDLE + 2700. * gas, coupled), IDLE, REDLINE)


func tick(kmh: float, gas: float, dt: float, guided_lane := false):
	guided = guided_lane
	_manual_hold = maxf(0., _manual_hold - dt)
	shift_time = maxf(0., shift_time - dt)
	_notice_time = maxf(0., _notice_time - dt)
	if _notice_time <= 0.:
		notice = ""
		rejected = false
	var automatic := mode == Mode.AUTOMATIC or guided_lane
	var assisted := mode == Mode.ASSISTED
	if automatic or assisted:
		limited = false
		if gear < TOP and kmh > LIMITS[gear] and shift_time == 0.:
			_shift(1)
			if assisted and not guided_lane:
				_message("Auto up to %d" % gear, false)
		elif (
			gear > 1
			and (
				(automatic and kmh < LIMITS[gear - 1] - 12.)
				or (not automatic and _manual_hold <= 0. and kmh < _downshift_kmh())
			)
		):
			_shift(-1)
			if assisted and not guided_lane:
				_message("Auto down to %d" % gear, false)
	else:
		# A small hysteresis keeps a held gear on the limiter without
		# clamping vehicle speed or adding energy after a collision.
		limited = kmh >= LIMITS[gear] * (.985 if limited else 1.)
	_sample(kmh, gas)


func coupling(kmh: float) -> float:
	# Peak tractive effort is the existing power envelope. Short-shifting
	# drops the engine below that band, reducing both pull and overrun.
	if gear == 1 or mode == Mode.AUTOMATIC or guided:
		return 1.
	return clampf(kmh / LIMITS[gear - 1], 0., 1.)


func drive_factor(ratio: float) -> float:
	if limited:
		return 0.
	var power := .18 + .82 * ratio * ratio
	return power * (.45 if shift_time > 0. else 1.)


func engine_braking(ratio: float) -> float:
	return (1. - clutch) * ratio * ratio
