extends RefCounted
## Inputs belong to a Drive session. No global InputMap changes, replay
## preferences or device serial numbers are needed.
const Bindings = preload("res://drive/bindings.gd")
const Calibration = preload("res://drive/calibration.gd")
const DEAD_ZONES := [.03, .06, .09, .12, .16]
const RESPONSES := [1.95, 1.45, 1.0]
const FEELS := ["Gentle", "Balanced", "Direct"]
const PRESSURES := [.08, .14, .22, .32]
const RETURNS := [1.05, .65, .20]
const RETURN_NAMES := ["Gentle", "Smooth", "Quick"]
const BUTTONS := {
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
var copilot := false
var reversing := false
var mode := Bindings.LEVER
var sideways := false
var steering_help := 2
var braking_help := 2
var power_return := 1
var lever_demand := 0.
var binding: Bindings
var wizard: Calibration
var axes := PackedFloat32Array()
var buttons: Array[int] = []
var value := Vector3.ZERO
var dead := 1
var response := 1
var pressure := 1
var notice := ""
var keyboard: bool:
	get:
		return device < 0 and not disconnected


func _init(preferences: String):
	axes.resize(JOY_AXIS_MAX)
	if preferences:
		file = preferences.get_basename() + "-drive.cfg"
		config.load(file)
	steering_help = help_setting("steering_help")
	braking_help = help_setting("braking_help")
	var devices := Input.get_connected_joypads()
	var selected := -1 if devices.is_empty() else devices[0]
	var previous: String = str(config.get_value("driver", "device", ""))
	if previous == "keyboard":
		selected = -1
	else:
		for id in devices:
			if previous == device_key(id):
				selected = id
				break
	select(selected)
	# Only an implicit keyboard fallback may be replaced by a new device.
	# Keep a deliberate or saved Keyboard choice while the grid loads.
	waiting_for_device = devices.is_empty() and previous != "keyboard"


func help_setting(key_name: String) -> int:
	var level = config.get_value("driver", key_name, 2)
	return level if level is int and level >= 0 and level <= 2 else 2


func device_key(id: int) -> String:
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


func select(id: int):
	waiting_for_device = false
	disconnected = false
	device = id
	name = "Keyboard" if id < 0 else Input.get_joy_name(id)
	copilot = is_copilot(OS.get_name(), name)
	identity = "keyboard" if id < 0 else device_key(id)
	sideways = config.get_value(identity, "sideways", false) == true
	axes.fill(0.)
	buttons.clear()
	var saved = config.get_value(identity, "mode", Bindings.LEVER)
	mode = Bindings.STICK if saved == Bindings.STICK else Bindings.LEVER
	dead = saved_index("dead", DEAD_ZONES.size())
	response = saved_index("response", RESPONSES.size())
	pressure = saved_index("pressure", PRESSURES.size())
	power_return = saved_index("power_return", RETURNS.size())
	load_binding()


func saved_index(key: String, count: int) -> int:
	var setting = config.get_value(identity, key, 1)
	return setting if setting is int and setting >= 0 and setting < count else 1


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
		lever_demand = 0.
		wizard = null
		value = Vector3.ZERO
		buttons.clear()
		axes.fill(0.)
		return true
	if connected and disconnected and device_key(id) == identity:
		select(id)
	return false


func profile_key() -> String:
	# Retain existing 0.38 twist profiles without migrating or rewriting them.
	return "side_" + mode if sideways else mode


func load_binding():
	wizard = null
	reversing = false
	lever_demand = 0.
	value = Vector3.ZERO
	notice = ""
	binding = null
	if device < 0:
		return
	var candidate := Bindings.new(copilot and mode == Bindings.LEVER)
	if candidate.restore(config.get_value(identity, profile_key(), {})):
		binding = candidate
	elif copilot:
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
	config.set_value("driver", "device", identity)
	config.set_value("driver", "steering_help", steering_help)
	config.set_value("driver", "braking_help", braking_help)
	config.set_value(identity, "pressure", pressure)
	config.set_value(identity, "power_return", power_return)
	if not keyboard:
		config.set_value(identity, "sideways", sideways)
		config.set_value(identity, profile_key(), binding.save())
		config.set_value(identity, "mode", mode)
		config.set_value(identity, "dead", dead)
		config.set_value(identity, "response", response)
	flush()


func flush():
	if file and config.save(file) != OK:
		notice = "Settings could not be saved to disk."


func calibrate():
	if device < 0:
		return
	notice = ""
	wizard = Calibration.new(axes, mode == Bindings.LEVER, copilot, sideways)
	value = Vector3.ZERO


func ready() -> bool:
	return not disconnected and wizard == null and (keyboard or binding != null)


func auxiliary(key_name: String) -> int:
	if keyboard or disconnected or not binding:
		return -1
	var button = config.get_value(identity, key_name, -1)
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
	config.set_value(identity, key_name, button)
	flush()
	return ""


func neutral() -> bool:
	if not ready() or reversing or not value.is_zero_approx():
		return false
	if keyboard:
		return not (key(KEY_A, KEY_LEFT) or key(KEY_D, KEY_RIGHT))
	# A pulled-back stick produces no power but must be centred to resume.
	return binding.at_idle(axes[binding.throttle])


static func key(a: Key, b: Key) -> bool:
	return Input.is_physical_key_pressed(a) or Input.is_key_pressed(b)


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
			save()
		else:
			return
	if binding:
		apply_buttons(
			Input.is_joy_button_pressed(device, binding.brake),
			binding.copilot_lever and Input.is_joy_button_pressed(device, Bindings.COPILOT_REVERSE)
		)


func apply_buttons(braking: bool, reverse_button: bool):
	reversing = (
		binding.copilot_lever and binding.throttle == Bindings.COPILOT_AXIS and reverse_button
	)
	value = binding.read(axes, false, DEAD_ZONES[dead], RESPONSES[response])
	lever_demand = 0. if reversing else value.y
	if braking or reversing:
		value.y = 0.
	value.z = float(braking)
