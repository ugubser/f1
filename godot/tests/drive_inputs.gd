extends SceneTree
## Synthetic controller signals and measured Mac Studio stops. No hardware required.
const Controls = preload("res://drive/controls.gd")
const Bindings = preload("res://drive/bindings.gd")
const Calibration = preload("res://drive/calibration.gd")
var failures := 0
var checks := 0
var neutral := PackedFloat32Array([.01, -.01, .02, -.04, .01, 0., 0., 0., 0., 0.])
var wizard: Calibration


func check(condition: bool, reason: String):
	checks += 1
	if not condition:
		failures += 1
		push_error(reason)


func signal_at(axis: int, amount: float) -> PackedFloat32Array:
	var input := neutral.duplicate()
	input[axis] += amount
	return input


func hold(axes: PackedFloat32Array, frames := 20, pressed: Array[int] = []):
	for i in frames:
		wizard.tick(axes, pressed, 1. / 60.)


func move(axis: int, amount: float):
	hold(signal_at(axis, amount))
	hold(neutral)


func test_mapping(lever: bool, polarity: int):
	var gas := 7 if lever else 1
	var travel := -polarity * (1.72 if lever else .94)
	# A lever can be mounted either way and can have a reverse detent below idle.
	neutral[7] = .76 * polarity if lever else .58
	wizard = Calibration.new(neutral, lever)
	hold(neutral, 50, [6])
	check(wizard.step == Calibration.Step.REST, "Must release buttons before settling")
	hold(signal_at(2, -.55), 7)
	hold(neutral, 37)
	check(wizard.step == Calibration.Step.REST, "Must settle after moving")
	hold(neutral)
	move(4, .04)
	check(wizard.step == Calibration.Step.LEFT, "Noise mistaken for a twist")
	var diagonal := signal_at(2, .82)
	diagonal[1] = -.88
	hold(diagonal)
	hold(neutral)
	check(wizard.step == Calibration.Step.LEFT, "Diagonal input accepted")
	hold(signal_at(2, -.91 * polarity))
	check(wizard.step == Calibration.Step.LEFT, "Must return to centre")
	hold(neutral)
	check(wizard.step == Calibration.Step.RIGHT, "Left not learned")
	move(2, -.88 * polarity)
	move(0, .77 * polarity)
	check(wizard.step == Calibration.Step.RIGHT, "Same direction or different axis accepted")
	move(2, .77 * polarity)
	move(2, -.80 * polarity)
	check(wizard.step == Calibration.Step.THROTTLE, "Throttle bound to steering")
	hold(signal_at(gas, travel))
	check(wizard.step == Calibration.Step.THROTTLE, "Throttle must return to idle")
	hold(neutral, 20, [17])
	check(wizard.step == Calibration.Step.THROTTLE, "Held detent should not become brake")
	hold(neutral)
	check(wizard.step == Calibration.Step.BRAKE, "Independent throttle was not accepted")
	hold(neutral, 5, [6, 7])
	hold(neutral, 5, [7])
	hold(neutral)
	check(wizard.step == Calibration.Step.BRAKE, "Chord mistaken for a brake")
	hold(neutral, 2, [6])
	check(wizard.step == Calibration.Step.BRAKE, "Brake must be released")
	hold(neutral)
	var b := wizard.result
	check(wizard.step == Calibration.Step.DONE and b.valid(), "Incomplete calibration")
	check(b.throttle == gas and b.steering == 2 and b.brake == 6, "Wrong axis or button")
	check(b.read(neutral, false, .06, 1.) == Vector3.ZERO, "Neutral should coast")
	var both := signal_at(gas, travel)
	both[2] += .77 * polarity
	check(b.read(both, false, .06, 1.).is_equal_approx(Vector3(1, 1, 0)), "Right with throttle")
	check(b.read(both, true, .06, 1.).is_equal_approx(Vector3(1, 0, 1)), "Brake priority")
	both[2] = neutral[2] - .91 * polarity
	check(b.read(both, false, .06, 1.).is_equal_approx(Vector3(-1, 1, 0)), "Left with throttle")
	var half := b.read(signal_at(gas, travel * .5), false, .06, 1.)
	check(absf(half.y - .5) < .02, "Half throttle must be proportional")
	check(b.read(signal_at(gas, polarity * .18), false, .06, 1.) == Vector3.ZERO, "Reverse engaged")
	check(b.read(signal_at(2, .03), false, .06, 1.) == Vector3.ZERO, "No dead zone")
	var weak := signal_at(2, .42 * polarity)
	check(b.read(weak, false, .06, 1.9).x < b.read(weak, false, .06, 1.).x, "Sensitivity ignored")
	var clone := Bindings.new()
	check(clone.restore(b.save()) and clone.save() == b.save(), "Binding round trip")
	for corrupt in [
		{"steering": 7 if lever else 1},
		{"throttle": JOY_AXIS_MAX},
		{"brake": -2},
		{"full": NAN},
		{"centre": 4.},
		{"idle": b.full},
		{"left": b.right},
		{"right": "x"}
	]:
		check(not clone.restore(b.save().merged(corrupt, true)), "Invalid profile accepted")


func test_settings():
	var path := "user://check-%d.cfg" % OS.get_process_id()
	var input := Controls.new(path)
	check(input.waiting_for_device == Input.get_connected_joypads().is_empty(), "Initial device")
	input.select(-1)
	check(input.keyboard and input.ready(), "Keyboard fallback")
	check(not input.waiting_for_device, "Explicit keyboard choice can be replaced")
	input.save()
	input = Controls.new(path)
	check(input.keyboard and not input.waiting_for_device, "Saved keyboard choice lost")
	# Inject a test identity without asking the OS for a nonexistent joystick.
	input.device = 9
	input.identity = "fixture"
	input.binding = Bindings.new()
	input.binding.use_copilot_preset()
	input.mode = Bindings.STICK
	input.pressure = 3
	input.dead = 2
	input.response = 0
	input.steering_help = 1
	input.braking_help = 0
	input.power_return = 2
	input.save()
	input.mode = Bindings.LEVER
	input.binding = wizard.result
	input.save()
	var restored := Controls.new(path)
	restored.identity = "fixture"
	restored.device = 9
	restored.mode = Bindings.LEVER
	restored.load_binding()
	check(restored.binding and restored.binding.throttle == 7, "Saved lever profile")
	check(restored.steering_help == 1 and restored.braking_help == 0, "Saved aids")
	check(restored.saved_index("power_return", 3) == 2, "Saved power return")
	restored.config.set_value("driver", "braking_help", -1)
	check(restored.help_setting("braking_help") == 2, "Unsafe saved aid")
	check(
		restored.saved_index("pressure", 4) == 3 and restored.saved_index("dead", 5) == 2,
		"Saved tuning"
	)
	restored.mode = Bindings.STICK
	restored.load_binding()
	check(restored.binding and restored.binding.throttle == 1, "Overwrite of stick profile")
	restored.axes[1] = .64
	check(not restored.neutral(), "Pulled-back stick should block resume")
	restored.axes[1] = 0.
	check(restored.neutral(), "Idle should allow resume")
	restored.value = Vector3(0, 1, 0)
	restored.lever_demand = 1.
	check(not restored.connection_changed(2, false), "Paused on unrelated unplug")
	check(
		(
			restored.connection_changed(9, false)
			and restored.value == Vector3.ZERO
			and restored.lever_demand == 0.
		),
		"Unplug clears inputs"
	)
	check(
		not restored.ready() and not restored.keyboard, "Unplug must not auto-select another device"
	)
	restored.cycle_device()
	check(restored.keyboard and restored.ready(), "Keyboard after disconnect")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(input.file))


func test_copilot():
	# Godot 4.8 on the Mac Studio, 15 December 2026. The idle stop sits
	# higher on the way back from reverse than on the way back from full.
	var name := "Thrustmaster T.A320 Copilot"
	check(not Controls.is_copilot("Linux", name), "Mac preset on another platform")
	check(not Controls.is_copilot("macOS", "Other stick"), "Mac preset on another stick")
	var c := Controls.new("")
	c.device = 9
	c.identity = "test-copilot"
	c.copilot = Controls.is_copilot("macOS", name)
	c.mode = Bindings.LEVER
	c.load_binding()
	check(c.ready() and c.binding.throttle == 3 and c.binding.brake == 6, "Missing lever preset")
	if not c.ready():
		return
	c.axes.fill(0.)
	c.apply_buttons(false, false)
	check(not c.neutral(), "No lever sample should block starting")
	c.calibrate()
	wizard = c.wizard
	hold(c.axes, 60)
	check(wizard.step == Calibration.Step.REST, "Learned an uninitialized lever as idle")
	c.axes[3] = .662745
	hold(c.axes, 60)
	check(wizard.step == Calibration.Step.LEFT, "Did not accept idle after first movement")
	c.load_binding()
	c.axes[2] = .0039
	var idle := [.662745, .664046, .694118, .749192, .749020, .764706]
	var preset := c.binding.save()
	for start in [.70, .662745, .749192, .764706]:
		c.config.set_value(c.identity, c.mode, preset.merged({"idle": start}, true))
		c.load_binding()
		for rest in idle:
			c.axes[3] = rest
			c.apply_buttons(false, false)
			check(c.neutral() and c.value == Vector3.ZERO, "Idle creep or blocked resume")
		for full in [-1., -.968627]:
			c.axes[3] = full
			for twist in [-1., 1.]:
				c.axes[2] = twist
				c.apply_buttons(false, false)
				check(c.value == Vector3(twist, 1, 0), "Power with twist")
				c.apply_buttons(true, false)
				check(c.value == Vector3(twist, 0, 1), "Power under brake")
				check(c.lever_demand == 1., "Brake lost lever demand")
				c.apply_buttons(false, false)
				check(c.value == Vector3(twist, 1, 0), "Brake release lost throttle")
		c.axes[2] = .0039
		c.axes[3] = -.035102
		c.apply_buttons(false, false)
		check(c.value.y > .40 and c.value.y < .45 and not c.neutral(), "Lever midpoint")
		c.apply_buttons(false, true)
		check(
			c.value == Vector3.ZERO and not c.neutral() and c.lever_demand == 0.,
			"Reverse switch during travel"
		)
		c.axes[3] = 1.
		c.apply_buttons(false, false)
		check(c.value == Vector3.ZERO and not c.neutral(), "Bottom without reverse switch")
	c.axes[3] = .662745
	c.apply_buttons(false, true)
	check(not c.neutral(), "Reverse switch allowed start near idle")
	c.apply_buttons(false, false)
	check(c.neutral(), "Release of reverse switch")
	c.calibrate()
	wizard = c.wizard
	neutral = c.axes.duplicate()
	hold(neutral, 55)
	move(2, -1.0039)
	move(2, .9961)
	hold(signal_at(3, 1. - neutral[3]), 20, [16])
	hold(neutral)
	check(wizard.step == Calibration.Step.THROTTLE, "Reverse learned as full throttle")
	hold(signal_at(3, -1. - neutral[3]))
	hold(signal_at(3, .764706 - neutral[3]))
	check(wizard.step == Calibration.Step.BRAKE, "Return at other end of idle band")
	hold(neutral, 5, [16])
	hold(neutral)
	check(wizard.step == Calibration.Step.BRAKE, "Reverse switch became the brake")
	hold(neutral, 5, [4])
	hold(neutral)
	check(wizard.step == Calibration.Step.DONE and wizard.result.brake == 4, "Custom brake")
	c.config.set_value(c.identity, c.mode, wizard.result.save())
	c.load_binding()
	check(c.binding.brake == 4 and c.binding.uses_copilot_stops(), "Saved lever binding lost")
	c.sideways = true
	c.load_binding()
	check(c.binding.steering == 0 and c.binding.throttle == 3, "Side preset")
	c.axes[0] = -.98
	c.axes[2] = 1.
	c.axes[3] = -1.
	c.apply_buttons(false, false)
	check(c.value.x < -.95 and c.value.y == 1., "Twist leaked into horizontal steering")
	c.axes[0] = 0.
	c.axes[2] = 0.
	c.axes[3] = .67
	c.calibrate()
	wizard = c.wizard
	neutral = c.axes.duplicate()
	hold(neutral, 55)
	check(wizard.prompt().contains("stick left"), "Wrong calibration prompt")
	move(4, -.98)
	move(4, .91)
	move(3, -1.67)
	hold(neutral, 5, [7])
	hold(neutral)
	check(wizard.step == Calibration.Step.DONE and wizard.result.steering == 4, "Remap side axis")
	c.binding = wizard.result
	c.wizard = null
	c.save()
	c.sideways = false
	c.load_binding()
	check(
		c.binding.steering == 2 and c.binding.brake == 4, "Side remap overwrote twist calibration"
	)
	c.sideways = true
	c.load_binding()
	check(c.binding.steering == 4 and c.binding.brake == 7, "Did not restore side calibration")
	c.mode = Bindings.STICK
	c.load_binding()
	check(c.binding.steering == 0 and c.binding.throttle == 1, "Side / forward combination")
	c.sideways = false
	c.mode = Bindings.STICK
	c.load_binding()
	check(c.binding.throttle == 1 and c.binding.brake == 6, "Missing push-forward preset")
	c.axes[1] = -1.
	c.apply_buttons(false, false)
	check(c.value == Vector3(0, 1, 0), "Push-forward override")
	c.mode = Bindings.LEVER
	c.copilot = false
	c.load_binding()
	check(not c.binding.uses_copilot_stops(), "Hardware-specific limits persisted in profile")


func _initialize():
	for lever in [false, true]:
		for polarity in [-1, 1]:
			test_mapping(lever, polarity)
	test_settings()
	test_copilot()
	print("Drive input checks: ", checks, " • failures: ", failures)
	quit(int(failures > 0))
