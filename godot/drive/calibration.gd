extends RefCounted
## Only an unambiguous movement followed by a return to rest advances a step.
## The throttle lever's rest position is wherever the driver set idle.
enum Step { REST, LEFT, RIGHT, THROTTLE, BRAKE, DONE }
const Bindings = preload("res://drive/bindings.gd")
var step := Step.REST
var result: Bindings
var neutral := PackedFloat32Array()
var peak := PackedFloat32Array()
var quiet := 0.
var held := -1
var message := ""
var lever: bool
var sideways: bool


func _init(axes: PackedFloat32Array, use_lever: bool, copilot := false, use_sideways := false):
	lever = use_lever
	sideways = use_sideways
	result = Bindings.new(lever and copilot)
	neutral = axes.duplicate()
	peak.resize(axes.size())


func prompt() -> String:
	match step:
		Step.REST:
			return (
				"Leave the stick centred and the lever at idle."
				if lever
				else "Release the stick and all buttons."
			)
		Step.LEFT:
			return (
				"Move the stick left, then let go."
				if sideways
				else "Twist fully left, then let go."
			)
		Step.RIGHT:
			return (
				"Move the stick right, then let go."
				if sideways
				else "Twist fully right, then let go."
			)
		Step.THROTTLE:
			return (
				"Move the lever to full, then back to idle."
				if lever
				else "Push fully forward, then let go."
			)
		Step.BRAKE:
			return "Press and release your brake button."
	return "Check the controls before driving."


func _reset(hint: String = ""):
	quiet = 0.
	peak.fill(0.)
	message = hint


func _brake(buttons: Array[int]):
	if result.copilot_lever and Bindings.COPILOT_REVERSE in buttons:
		held = -2
		message = "Move out of reverse, then press the brake."
	elif buttons.size() > 1 or (held >= 0 and buttons.size() == 1 and held != buttons[0]):
		held = -2
		message = "Release all buttons, then press just one."
	elif held == -2:
		if buttons.is_empty():
			held = -1
			message = ""
	elif not buttons.is_empty():
		held = buttons[0]
		message = "Release button %d to confirm." % held
	elif held >= 0:
		result.brake = held
		if result.valid():
			step = Step.DONE


func tick(axes: PackedFloat32Array, buttons: Array[int], dt: float):
	if step == Step.DONE:
		return
	if step == Step.BRAKE:
		_brake(buttons)
		return
	var best := 0.
	var runner_up := 0.
	var axis := -1
	var movement := 0.
	for i in axes.size():
		var difference := axes[i] - neutral[i]
		if (
			result.copilot_lever
			and i == Bindings.COPILOT_AXIS
			and Bindings.copilot_idle(neutral[i])
			and Bindings.copilot_idle(axes[i])
		):
			# Either physical idle position is a valid return from full travel.
			difference = 0.
		movement = maxf(movement, absf(difference))
		if absf(difference) > absf(peak[i]):
			peak[i] = difference
		var distance := absf(peak[i])
		if distance > best:
			runner_up = best
			best = distance
			axis = i
		else:
			runner_up = maxf(distance, runner_up)
	if step == Step.REST:
		# SDL may report zero until the first movement. On this device zero
		# is partway through the lever travel, never a usable idle stop.
		var unset_lever := result.copilot_lever and is_zero_approx(axes[Bindings.COPILOT_AXIS])
		if movement > .04 or not buttons.is_empty() or unset_lever:
			neutral = axes.duplicate()
			var hint := "Release buttons and stay out of reverse." if not buttons.is_empty() else ""
			_reset(Bindings.LEVER_HINT if unset_lever else hint)
			return
		quiet += dt
		if quiet >= .65:
			neutral = axes.duplicate()
			_reset()
			step = Step.LEFT
		return
	if best < Bindings.TRAVEL:
		return
	if movement > .10 or not buttons.is_empty():
		message = (
			"Axis %d detected. Reach full travel, then return." % axis
			if buttons.is_empty()
			else "Release buttons and stay out of reverse."
		)
		quiet = 0.
		return
	_settle(axis, runner_up, best, dt)


func _settle(axis: int, runner_up: float, best: float, dt: float):
	quiet += dt
	if quiet < .18:
		return
	if runner_up >= best * .6:
		_reset("Two axes moved together. Try one at a time.")
		return
	var endpoint := clampf(neutral[axis] + peak[axis], -1., 1.)
	match step:
		Step.LEFT:
			result.steering = axis
			result.centre = neutral[axis]
			result.left = endpoint
			step = Step.RIGHT
		Step.RIGHT:
			if axis != result.steering or peak[axis] * (result.left - result.centre) >= 0.:
				_reset("Use the same axis in the opposite direction.")
				return
			result.right = endpoint
			step = Step.THROTTLE
		Step.THROTTLE:
			if axis == result.steering:
				_reset("Move the throttle without steering.")
				return
			if (
				result.copilot_lever
				and axis == Bindings.COPILOT_AXIS
				and Bindings.copilot_idle(neutral[axis])
				and endpoint > neutral[axis]
			):
				_reset("Advance the lever from idle toward full power.")
				return
			result.throttle = axis
			result.idle = neutral[axis]
			result.full = endpoint
			step = Step.BRAKE
	_reset()
