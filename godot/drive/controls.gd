extends RefCounted
## Inputs belong to a Drive session. No global InputMap changes, replay
## preferences or device serial numbers are needed.
const Bindings = preload("res://drive/bindings.gd")
const Calibration = preload("res://drive/calibration.gd")
const Wheel = preload("res://drive/wheel.gd")
const Gearbox = preload("res://drive/gearbox.gd")
const DEAD_ZONES := [.03, .06, .09, .12, .16]
const RESPONSES := [1.95, 1.45, 1.0]
const FEELS := ["Gentle", "Balanced", "Direct"]
const PRESSURES := [.08, .14, .22, .32]
const RETURNS := [1.05, .65, .20]
const RETURN_NAMES := ["Gentle", "Smooth", "Quick"]
const BUTTONS := {
	"down_button": "Downshift",
	"up_button": "Upshift",
	"pause_button": "Start / pause",
	"camera_button": "Camera",
	"rear_button": "Rear look",
	"pit_button": "Pit request",
	"tyre_button": "Next set",
	"advice_button": "Engineer"
}
var config := ConfigFile.new()
var file := ""
var device := -1
var name := "Keyboard"
var identity := "keyboard"
var disconnected := false
var waiting_for_device := false
var waiting_for_wheel := false
var copilot := false
var reversing := false
var mode := Bindings.LEVER
var wheel: bool:
	get:
		return mode == Bindings.WHEEL
var dead_zones: Array:
	get:
		return Wheel.DEAD_ZONES if wheel else DEAD_ZONES
var clutch := 0.
var sideways := false
var steering_help := 2
var braking_help := 2
var preferred_transmission := Gearbox.Mode.AUTOMATIC
var locked_transmission := -1
var transmission: int:
	get:
		return locked_transmission if locked_transmission >= 0 else preferred_transmission
	set(value):
		if locked_transmission < 0 and value >= 0 and value < Gearbox.NAMES.size():
			preferred_transmission = value as Gearbox.Mode
			config.set_value(identity, _setting_key("transmission"), value)
			flush()
var transmission_key: String:
	get:
		return Gearbox.record_suffix(transmission)
var power_return := 1
var lever_demand := 0.
var binding: Bindings
var wizard: Calibration
var axes := PackedFloat32Array()
var _seen_axes := 0
var buttons: Array[int] = []
var value := Vector3.ZERO
var dead := 1
var response := 1
var pressure := 1
var notice := ""
var keyboard: bool:
	get:
		return device < 0 and not disconnected


func _init(preferences: String, prefer_wheel := false):
	axes.resize(JOY_AXIS_MAX)
	if preferences:
		file = preferences.get_basename() + "-drive.cfg"
		config.load(file)
	steering_help = help_setting("steering_help")
	braking_help = help_setting("braking_help")
	var devices := Input.get_connected_joypads()
	var selected := -1 if devices.is_empty() else devices[0]
	var previous: String = str(config.get_value("driver", "device", ""))
	if prefer_wheel:
		selected = -1
		for id in devices:
			if _is_wheel(id):
				selected = id
				if _device_key(id) == previous:
					break
	elif previous == "keyboard":
		selected = -1
	else:
		for id in devices:
			if previous == _device_key(id):
				selected = id
				break
	select(selected, prefer_wheel)
	# Only an implicit keyboard fallback may be replaced by a new device.
	# Keep a deliberate or saved Keyboard choice while the grid loads.
	waiting_for_wheel = prefer_wheel and selected < 0
	waiting_for_device = waiting_for_wheel or (devices.is_empty() and previous != "keyboard")


func help_setting(key_name: String) -> int:
	var level = config.get_value("driver", key_name, 2)
	return level if level is int and level >= 0 and level <= 2 else 2


func _device_key(id: int) -> String:
	return (
		(OS.get_name() + "/" + Input.get_joy_name(id) + "/" + Input.get_joy_guid(id)).sha256_text()
	)


static func is_copilot(platform: String, device_name: String) -> bool:
	return (
		platform == "macOS"
		and (
			device_name.strip_edges().to_upper()
			in ["THRUSTMASTER T.A320 COPILOT", "T.A320 COPILOT"]
		)
	)


func _is_wheel(id: int) -> bool:
	var info := Input.get_joy_info(id)
	if (
		OS.get_name() == "macOS" and int(info.get("vendor_id", 0)) == Wheel.VENDOR
		and int(info.get("product_id", 0)) == 0xb691
	):
		return false  # The startup interface has no steering axes.
	return (
		Wheel.recognised(Input.get_joy_name(id), info)
		or config.get_value(_device_key(id), "mode", "") == Bindings.WHEEL
	)


func reclaim_wheel(product: int):
	# SDL can announce the new controller either side of the mode reply.
	# Use its new device ID and reload the calibration for the active base.
	if not (waiting_for_device or waiting_for_wheel or (disconnected and wheel)):
		return
	for id in Input.get_connected_joypads():
		var info := Input.get_joy_info(id)
		if int(info.get("vendor_id", 0)) == Wheel.VENDOR and int(info.get("product_id", 0)) == product:
			select(id, true)
			return
	waiting_for_device = true
	waiting_for_wheel = true


func select(id: int, prefer_wheel := false):
	waiting_for_device = false
	waiting_for_wheel = false
	disconnected = false
	device = id
	name = "Keyboard" if id < 0 else Input.get_joy_name(id)
	if name.strip_edges().is_empty():
		name = "USB controller"
	copilot = is_copilot(OS.get_name(), name)
	identity = "keyboard" if id < 0 else _device_key(id)
	sideways = config.get_value(identity, "sideways", false) == true
	axes.fill(0.)
	_seen_axes = 0
	buttons.clear()
	var saved = config.get_value(identity, "mode", "")
	mode = Bindings.STICK if saved == Bindings.STICK else Bindings.LEVER
	if id >= 0 and (prefer_wheel or saved == Bindings.WHEEL or (not saved and _is_wheel(id))):
		mode = Bindings.WHEEL
	_load_tuning()
	load_binding()


func _load_tuning():
	preferred_transmission = saved_index("transmission", Gearbox.NAMES.size(), 0) as Gearbox.Mode
	dead = saved_index("dead", dead_zones.size())
	response = saved_index("response", RESPONSES.size(), 2 if wheel else 1)
	pressure = saved_index("pressure", PRESSURES.size(), 0 if wheel else 1)
	power_return = saved_index("power_return", RETURNS.size())


func _setting_key(key: String) -> String:
	return "wheel_" + key if wheel else key


func saved_index(key: String, count: int, fallback := 1) -> int:
	var setting = config.get_value(identity, _setting_key(key), fallback)
	return setting if setting is int and setting >= 0 and setting < count else fallback


func save_rumble(effect: String, strength: int):
	if wheel and ready() and effect in ["kerb", "collision"] and strength in [0, 1, 2]:
		config.set_value(identity, _setting_key(effect + "_strength"), strength)
		flush()


func choose_profile(key: String):
	var was_wheel := wheel
	if key == Bindings.WHEEL and not was_wheel:
		# Older profiles only stored "mode". Restore a push-forward stick
		# even if the user explores the wheel tab before their first drive.
		config.set_value(identity, "stick_mode", mode)
	if key in ["side", "twist"]:
		sideways = key == "side"
		if wheel:
			mode = (
				Bindings.STICK
				if config.get_value(identity, "stick_mode", "") == Bindings.STICK
				else Bindings.LEVER
			)
	else:
		mode = key
	if was_wheel != wheel:
		_load_tuning()
	load_binding()


func cycle_device():
	var devices := Input.get_connected_joypads()
	if disconnected:
		select(-1)
		return
	devices.append(-1)
	select(devices[(devices.find(device) + 1) % devices.size()])


func connection_changed(id: int, connected: bool) -> bool:
	if not connected and device == id:
		device = -1
		disconnected = true
		reversing = false
		clutch = 0.
		lever_demand = 0.
		wizard = null
		value = Vector3.ZERO
		buttons.clear()
		axes.fill(0.)
		return true
	if connected and disconnected and _device_key(id) == identity:
		select(id, wheel)
	elif connected and waiting_for_device and (not waiting_for_wheel or _is_wheel(id)):
		select(id, waiting_for_wheel)
	return false


func profile_key() -> String:
	# Retain existing 0.38 twist profiles without migrating or rewriting them.
	return "side_" + mode if sideways and not wheel else mode


func load_binding():
	wizard = null
	reversing = false
	clutch = 0.
	lever_demand = 0.
	value = Vector3.ZERO
	notice = ""
	binding = null
	if device < 0:
		return
	var candidate := Bindings.new(copilot and mode == Bindings.LEVER, wheel)
	if candidate.restore(config.get_value(identity, profile_key(), {})):
		binding = candidate
	elif copilot and not wheel:
		candidate.use_copilot_preset(sideways)
		binding = candidate
		notice = (
			"Move left and right to check A0. Calibrate if needed."
			if sideways
			else "Using the Mac Studio profile. Check each control."
		)


func save():
	if not ready():
		return
	waiting_for_device = false
	waiting_for_wheel = false
	config.set_value("driver", "device", identity)
	config.set_value("driver", "steering_help", steering_help)
	config.set_value("driver", "braking_help", braking_help)
	config.set_value(identity, _setting_key("pressure"), pressure)
	config.set_value(identity, _setting_key("power_return"), power_return)
	if not keyboard:
		if not wheel:
			config.set_value(identity, "sideways", sideways)
			config.set_value(identity, "stick_mode", mode)
		config.set_value(identity, profile_key(), binding.save())
		config.set_value(identity, "mode", mode)
		config.set_value(identity, _setting_key("dead"), dead)
		config.set_value(identity, _setting_key("response"), response)
	flush()


func flush():
	if file and config.save(file) != OK:
		notice = "Settings could not be saved to disk."


func calibrate():
	if device < 0:
		return
	notice = ""
	wizard = Calibration.new(axes, mode == Bindings.LEVER, copilot, sideways, wheel)
	clutch = 0.
	lever_demand = 0.
	value = Vector3.ZERO


func ready() -> bool:
	return not disconnected and wizard == null and (keyboard or binding != null)


func auxiliary(key_name: String) -> int:
	if keyboard or disconnected or not binding:
		return -1
	var button = config.get_value(identity, _setting_key(key_name), -1)
	if not button is int or button < 0 or button >= JOY_BUTTON_MAX or button == binding.brake:
		return -1
	if copilot and button == Bindings.COPILOT_REVERSE:
		return -1
	return button


func assign(key_name: String, button: int) -> String:
	# Store buttons separately from axis calibration, per physical device.
	if not ready() or keyboard or not BUTTONS.has(key_name):
		return "Choose a calibrated controller."
	if button < -1 or button >= JOY_BUTTON_MAX:
		return "Choose another button."
	if button >= 0:
		if button == binding.brake or (copilot and button == Bindings.COPILOT_REVERSE):
			return "Brake and reverse are reserved."
		for other in BUTTONS:
			if other != key_name and button == auxiliary(other):
				return "B%d is assigned to %s." % [button, BUTTONS[other]]
	config.set_value(identity, _setting_key(key_name), button)
	flush()
	return ""


func neutral() -> bool:
	if not ready() or reversing or clutch > 0.:
		return false
	# A driver paused mid-corner can keep the wheel at the same angle.
	# Pedal samples still have to show idle, including after reconnection.
	if not is_zero_approx(value.y) or not is_zero_approx(value.z):
		return false
	if not wheel and not is_zero_approx(value.x):
		return false
	if keyboard:
		return not (key(KEY_A, KEY_LEFT) or key(KEY_D, KEY_RIGHT))
	if binding.pedals and not binding.pedals.at_rest(axes):
		return false
	# A pulled-back stick produces no power but must be centred to resume.
	return binding.at_idle(axes[binding.throttle])


func recentre():
	if not wheel or not ready() or not binding:
		return
	if (
		lever_demand > 0.
		or value.z > 0.
		or clutch > 0.
		or not binding.at_idle(axes[binding.throttle])
		or not binding.pedals.at_rest(axes)
	):
		notice = "Release all pedals before setting centre."
		return
	# Allow a small zero adjustment while parked, never redefine steering
	# lock or discard the existing range on an accidental click.
	var old := binding.centre
	var travel := minf(absf(binding.left - old), absf(binding.right - old))
	binding.centre = axes[binding.steering]
	if absf(binding.centre - old) > .15 * travel or not binding.valid():
		binding.centre = old
		notice = "Too far from centre. Straighten or recalibrate."
		return
	apply_buttons(false, false)
	notice = "Wheel centred. Steering limits are unchanged."
	save()


static func key(a: Key, b: Key) -> bool:
	return Input.is_physical_key_pressed(a) or Input.is_key_pressed(b)


# Some macOS axes stay at zero until moved. Avoid showing a nearly full
# pedal bar for that startup value. Never infer idle or weaken neutral().
func awaiting_pedal(axis: int, rest: float) -> bool:
	return axis >= 0 and absf(rest) > Wheel.REST_MARGIN and (_seen_axes & (1 << axis)) == 0


func poll(delta: float):
	if disconnected:
		return
	if keyboard:
		var brake := key(KEY_S, KEY_DOWN)
		var turn := int(key(KEY_D, KEY_RIGHT)) - int(key(KEY_A, KEY_LEFT))
		lever_demand = float(key(KEY_W, KEY_UP))
		value = Vector3(turn, 0. if brake else lever_demand, float(brake))
		return
	for i in axes.size():
		axes[i] = Input.get_joy_axis(device, i)
		if axes[i] != 0.:
			_seen_axes |= 1 << i
	if wizard:
		buttons.clear()
		for button in JOY_BUTTON_MAX:
			if Input.is_joy_button_pressed(device, button):
				buttons.append(button)
		wizard.tick(axes, buttons, minf(delta, .1))
		if wizard.step == Calibration.Step.DONE:
			binding = wizard.result
			wizard = null
			notice = "Calibrated. Test steering and braking at full throttle."
			if wheel:
				notice = ""
			save()
		else:
			return
	if binding:
		apply_buttons(
			binding.brake >= 0 and Input.is_joy_button_pressed(device, binding.brake),
			binding.copilot_lever and Input.is_joy_button_pressed(device, Bindings.COPILOT_REVERSE)
		)


func apply_buttons(braking: bool, reverse_button: bool):
	reversing = (
		binding.copilot_lever and binding.throttle == Bindings.COPILOT_AXIS and reverse_button
	)
	value = binding.read(axes, braking, dead_zones[dead], RESPONSES[response])
	lever_demand = 0. if reversing else binding.demand(axes)
	clutch = binding.pedals.clutch_in(axes) if binding.pedals else 0.
	if reversing:
		value.y = 0.
