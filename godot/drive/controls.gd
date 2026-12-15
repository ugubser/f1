extends RefCounted
## Inputs belong to a Drive session. No global InputMap changes, replay
## preferences or device serial numbers are needed.
const Bindings = preload("res://drive/bindings.gd")
const Calibration = preload("res://drive/calibration.gd")
const DEAD_ZONES := [.03, .06, .09, .12, .16]
const RESPONSES := [1.95, 1.45, 1.0]
const FEELS := ["Gentle", "Balanced", "Direct"]
const PRESSURES := [.08, .14, .22, .32]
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
	axes.fill(0.)
	buttons.clear()
	var saved = config.get_value(identity, "mode", Bindings.LEVER)
	mode = Bindings.STICK if saved == Bindings.STICK else Bindings.LEVER
	dead = saved_index("dead", DEAD_ZONES.size())
	response = saved_index("response", RESPONSES.size())
	pressure = saved_index("pressure", PRESSURES.size())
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
		wizard = null
		value = Vector3.ZERO
		buttons.clear()
		axes.fill(0.)
		return true
	if connected and disconnected and device_key(id) == identity:
		select(id)
	return false


func load_binding():
	wizard = null
	reversing = false
	value = Vector3.ZERO
	notice = ""
	binding = null
	if device < 0:
		return
	var candidate := Bindings.new(copilot and mode == Bindings.LEVER)
	if candidate.restore(config.get_value(identity, mode, {})):
		binding = candidate
	elif copilot:
		candidate.use_copilot_preset()
		binding = candidate
		notice = "Using the Mac Studio profile. Check each control."


func save():
	if not ready():
		return
	waiting_for_device = false
	config.set_value("driver", "device", identity)
	config.set_value(identity, "pressure", pressure)
	if not keyboard:
		config.set_value(identity, mode, binding.save())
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
	wizard = Calibration.new(axes, mode == Bindings.LEVER, copilot)
	value = Vector3.ZERO


func ready() -> bool:
	return not disconnected and wizard == null and (keyboard or binding != null)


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
		value = Vector3(turn, float(key(KEY_W, KEY_UP) and not brake), float(brake))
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
	value = binding.read(axes, braking, DEAD_ZONES[dead], RESPONSES[response])
	if reversing:
		value.y = 0.
