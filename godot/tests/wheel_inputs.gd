extends SceneTree
## Synthetic hardware layouts. No axis number below is a shipped preset.
const Controls = preload("res://drive/controls.gd")
const Bindings = preload("res://drive/bindings.gd")
const Calibration = preload("res://drive/calibration.gd")
const Wheel = preload("res://drive/wheel.gd")
const Check = preload("res://tools/check_wheel.gd")
const STEP = Calibration.Step
var wizard: Calibration
var rest := PackedFloat32Array()
var checks := 0
var failed := 0


func check(ok: bool, reason: String):
	checks += 1
	if not ok:
		failed += 1
		push_error(reason)


func hold(values: PackedFloat32Array, count := 15):
	for i in count:
		# A latched rotary must not prevent pedal calibration.
		wizard.tick(values, [24], 1. / 60.)


func moved(axis: int, value: float) -> PackedFloat32Array:
	var a := rest.duplicate()
	a[axis] = value
	return a


func move(axis: int, value: float):
	hold(moved(axis, value))
	hold(rest)


func test_identity():
	for name in ["Thrustmaster TS-XW Racer", "TS XW", "Ferrari SF1000", "TSXW"]:
		check(Wheel.recognised(name, {}), "Did not identify " + name)
	check(
		Wheel.recognised("Controller", {"raw_name": "Thrustmaster Advanced Mode Racer"}), "Raw name"
	)
	for product in Wheel.PRODUCTS:
		check(
			Wheel.recognised("", {"vendor_id": str(0x044f), "product_id": str(product)}),
			"SDL string IDs"
		)
		check(Wheel.recognised("", {"vendor_id": 0x044f, "product_id": product}), "USB IDs")
		check(not Wheel.recognised("", {"vendor_id": 1, "product_id": product}), "Different vendor")
	for name in ["Thrustmaster T.A320 Copilot", "Thrustmaster", "Controller", ""]:
		check(
			not Wheel.recognised(name, {"vendor_id": 0x044f, "product_id": 0x0405}),
			"Assumed wheel " + name
		)
	var input := Controls.new("", true)
	if Input.get_connected_joypads().is_empty():
		check(input.waiting_for_wheel and input.keyboard, "Wait for late USB enumeration")
		input.select(-1)
		check(
			not input.waiting_for_wheel and not input.waiting_for_device,
			"Preserve keyboard override"
		)


func test_diagnostic():
	var listing := '''+-o Root
    | +-o Other
    | | "idVendor" = 12
    | | "idProduct" = 55
    | +-o Controller
    | | "idProduct" = 46737
    | | "USB Serial Number" = "private"
    | | "idVendor" = 1103
    | +-o Unrelated
    | | "idVendor" = 1103
    | +-o Not the same node
    | | "idProduct" = 12
    | +-o Controller
    | | "idVendor" = 0x044f
    | | "idProduct" = 0xb696'''
	var ids := Check.usb_products(listing)
	check(ids == [0xb691, 0xb696], "USB registry selection and boundaries")
	var diag := Check.new()
	root.add_child(diag)
	diag.checked = true
	diag.usb = ids
	diag.meta = Check.info(
		"Personal device",
		{
			"vendor_id": "1103",
			"product_id": "46738",
			"serial_number": "private",
			"mapping_handled": false,
			"raw_name": "Other private name"
		}
	)
	var result := diag.report()
	check("044f:b692" in result and "Raw joystick" in result, "Missing report fields")
	check(
		"private" not in result and "Personal" not in result and "Other" not in result,
		"Leaked data"
	)
	check("Prepare" in diag._message(), "No startup suggestion")
	diag.usb = []
	check("Prepare" not in diag._message(), "Unsafe mode suggestion")
	diag.free()


func calibrate(direction: int, combined: bool, clutch: bool) -> Bindings:
	var gas := 7
	var brake := 7 if combined else 1
	var steer := 5
	rest.resize(JOY_AXIS_MAX)
	rest.fill(0.)
	rest[gas] = .02 if combined else direction * .98
	rest[steer] = -.011
	if not combined:
		rest[brake] = -direction * .85
	rest[3] = 1.
	var axes := rest.duplicate()
	axes[3] = 0.
	wizard = Calibration.new(axes, false, false, false, true)
	hold(axes, 26)
	hold(rest, 6)
	wizard.confirm()
	check(wizard.step == STEP.REST, "Accepted unsettled rest")
	hold(rest, 40)
	check(wizard.step == STEP.REST, "Advanced before priming pedals")
	wizard.confirm()
	move(steer, .04)
	check(wizard.step == STEP.LEFT, "Travel too small")
	var both := moved(steer, .35)
	both[gas] = -direction
	hold(both)
	hold(rest)
	check(wizard.step == STEP.LEFT, "Accepted multiple axes at once")
	hold(moved(steer, -.185 * direction))
	check(wizard.step == STEP.LEFT, "Did not wait for centre")
	hold(rest)
	move(steer, -.18 * direction)
	move(3, 0.)
	check(wizard.step == STEP.RIGHT, "Accepted same direction or cross-axis steering")
	move(steer, .39 * direction)
	move(steer, -.45)
	check(wizard.step == STEP.THROTTLE, "Steering also became throttle")
	move(gas, -direction)
	check(wizard.step == STEP.BRAKE, "Missed accelerator")
	move(steer, .3)
	move(gas, -direction)
	check(wizard.step == STEP.BRAKE, "Steering or accelerator became brake")
	move(brake, direction)
	check(wizard.step == STEP.CLUTCH, "Brake pedal not learned")
	move(brake, direction)
	check(wizard.step == STEP.CLUTCH, "Duplicate clutch assignment")
	if clutch:
		move(3, -1.)
	else:
		wizard.confirm()
	var b := wizard.result
	check(wizard.step == STEP.DONE and b.valid(), "Failed calibration")
	if not b.valid():
		return b
	check(
		b.brake == -1 and b.pedals.brake == brake and b.steering == steer,
		"Mapped button instead of axis"
	)
	check(b.pedals.clutch == (3 if clutch else -1), "Clutch choice")
	check(b.read(rest, false, .02, 1.) == Vector3.ZERO, "Creep at rest")
	var test := moved(steer, -.92 * direction)
	test[gas] = -direction
	check(b.read(test, false, .02, 1.) == Vector3(-1, 1, 0), "Asymmetric travel and full gas")
	test[steer] = .75 * direction
	for fraction in [.01, .25, .5, .75, 1.]:
		test[brake] = lerpf(b.pedals.released, b.pedals.pressed, fraction)
		var command := b.read(test, false, .02, 1.)
		check(absf(command.z - fraction) < .026, "Brake must be proportional")
		check(command.x == 1. and (command.z == 0. or command.y == 0.), "Brake priority")
	test = moved(gas, -direction)
	if clutch:
		test[3] = 0.
		check(is_equal_approx(b.read(test, false, .02, 1.).y, .5), "Half clutch")
		test[3] = -1.
		check(
			b.read(test, false, .02, 1.) == Vector3.ZERO and not b.pedals.at_rest(test),
			"Clutch interlock"
		)
	test = moved(gas, lerpf(b.idle, b.full, .5))
	check(is_equal_approx(b.read(test, false, .02, 1.).y, .5), "Half accelerator")
	var copy := Bindings.new(false, true)
	check(copy.restore(b.save()) and copy.save() == b.save(), "Save and restore")
	check(not Bindings.new().restore(b.save()), "Wheel mistaken for stick")
	return b


func test_invalid(b: Bindings):
	var data := b.save()
	for edit in [
		{"brake": 6},
		{"pedals": {}},
		{"pedals": null},
		{"left": b.centre + .01},
		{"steering": -1},
		{"throttle": b.pedals.clutch},
		{"full": INF}
	]:
		check(
			not Bindings.new(false, true).restore(data.merged(edit, true)), "Invalid wheel profile"
		)
	for edit in [
		{"brake": -1},
		{"brake": b.steering},
		{"clutch": JOY_AXIS_MAX},
		{"clutch": b.pedals.brake},
		{"brake": b.throttle},
		{"clutch": "3"},
		{"pressed": b.pedals.released},
		{"engaged": -INF},
		{"released": 4.},
		{"disengaged": NAN},
		{"pressed": []}
	]:
		var damaged := data.duplicate(true)
		damaged.pedals.merge(edit, true)
		check(not Bindings.new(false, true).restore(damaged), "Corrupt pedal profile")


func test_preferences(b: Bindings):
	var file := "user://wheel-input-%d.cfg" % OS.get_process_id()
	var c := Controls.new(file)
	c.select(-1)
	c.device = 7
	c.identity = "test-device"
	c.copilot = true
	c.choose_profile("side")
	c.choose_profile("stick")
	c.dead = 4
	c.save()
	c.config.erase_section_key(c.identity, "stick_mode")
	var stick := c.binding.save()
	check(c.assign("rear_button", 0).is_empty(), "Stick button")
	c.choose_profile("wheel")
	check(not c.ready() and c.profile_key() == "wheel", "Invented wheel profile")
	c.binding = b
	check(c.dead == 1 and c.response == 2 and c.pressure == 0, "Wheel defaults")
	c.dead = 2
	c.response = 0
	c.pressure = 3
	c.save()
	check(c.auxiliary("rear_button") == -1, "Wheel inherited joystick buttons")
	check(c.assign("rear_button", 1).is_empty(), "Wheel rear")
	check(c.assign("pause_button", 1) != "", "Duplicate buttons")
	check(c.assign("camera_button", 6).is_empty(), "Free button on wheel")
	c.choose_profile("side")
	check(
		c.binding.save() == stick and c.dead == 4 and c.auxiliary("rear_button") == 0,
		"Stick settings changed"
	)
	c = Controls.new(file)
	c.select(-1)
	c.device = 7
	c.identity = "test-device"
	c.choose_profile("wheel")
	# ConfigFile shortens some floats to their round-trippable decimal form.
	check(c.ready() and c.binding.pedals != null, "Persisted wheel profile")
	for key in ["steering", "throttle", "brake", "centre", "left", "right", "idle", "full"]:
		check(is_equal_approx(c.binding.get(key), b.get(key)), "Saved wheel " + key)
	for key in b.pedals.save():
		check(is_equal_approx(c.binding.pedals.get(key), b.pedals.get(key)), "Saved pedal " + key)
	check(c.dead == 2 and c.response == 0 and c.pressure == 3, "Wheel tuning")
	check(
		c.auxiliary("camera_button") == 6 and c.auxiliary("rear_button") == 1, "Saved wheel buttons"
	)
	c.axes = rest.duplicate()
	c.apply_buttons(false, false)
	check(c.neutral(), "Rest should permit resume")
	var initial := c.binding.centre
	c.axes = moved(b.pedals.clutch, .94)
	c.axes[b.steering] += .008
	c.apply_buttons(false, false)
	check(c.clutch > 0. and not c.neutral(), "Partial clutch near idle permitted resume")
	c.recentre()
	check(c.binding.centre == initial, "Accepted a new centre with clutch in")
	c.axes = moved(b.steering, b.right)
	c.apply_buttons(false, false)
	c.recentre()
	check(c.binding.centre == initial, "Accepted a new centre at full steering lock")
	c.axes = moved(b.steering, initial + .018)
	c.apply_buttons(false, false)
	c.recentre()
	check(c.neutral() and is_equal_approx(c.binding.centre, initial + .018), "Recentre")
	c.load_binding()
	check(is_equal_approx(c.binding.centre, initial + .018), "Recentre persistence")
	check(
		is_equal_approx(c.binding.left, b.left) and is_equal_approx(c.binding.right, b.right),
		"Recentring changed steering lock"
	)
	for axis in [b.throttle, b.pedals.brake, b.pedals.clutch]:
		c.axes = moved(axis, 0.)
		c.apply_buttons(false, false)
		check(not c.neutral(), "Missing pedal sample")
	c.calibrate()
	check(
		c.connection_changed(7, false) and not c.wizard and not c.ready(), "Disconnect during setup"
	)
	check(
		c.value == Vector3.ZERO and c.clutch == 0. and c.lever_demand == 0., "Unplug cleared input"
	)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(c.file))


func _initialize():
	run.call_deferred()


func run():
	test_identity()
	test_diagnostic()
	for direction in [-1, 1]:
		for combined in [true, false]:
			for clutch in [false, true]:
				calibrate(direction, combined, clutch)
	if wizard.result.valid():
		test_invalid(wizard.result)
		test_preferences(wizard.result)
	print("Wheel input checks: ", checks, " · failures: ", failed)
	quit(int(failed > 0))
