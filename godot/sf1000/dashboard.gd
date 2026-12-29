extends RefCounted
## One optional display route for the lifetime of a Drive session. Only
## immutable snapshots reach the USB or Wi-Fi worker. Status is local.
enum State { OFF, UNPAIRED, CHECKING, READY, FAILED }
const Pairing = preload("res://sf1000/pairing.gd")
const Display = preload("res://sf1000/display.gd")
const USB = preload("res://sf1000/usb.gd")
const RECHECK_MS := 60000
var pair := Pairing.new()
var state := State.OFF
var note := ""
var output: Display
var usb := false
var locked := false
var releasing_pid := 0
var wanted := false
var needs_attention: bool:
	get:
		return state == State.FAILED or _last_result < 0
var _probe := Thread.new()
var _generation := 0
var _checking := -1
var _pending_ip := ""
var _pending_mac := ""
var _recheck := 0
var _last_result := 0


func setup(preferences: String, requested: bool, wired := false):
	pair.setup(preferences)
	if wired:
		connect_usb()
	elif requested:
		connect_rim(pair.ip, pair.mac)


func _usb_path() -> String:
	if OS.has_feature("editor"):
		var file := "sf1000.exe" if OS.get_name() == "Windows" else "sf1000"
		return ProjectSettings.globalize_path("res://build/" + file)
	# The macOS archive keeps the two native tools beside the app.
	var base := OS.get_executable_path().get_base_dir()
	return base.path_join("../../../Wheel Tools/sf1000").simplify_path()


# Checkout steering diagnostics can latch this for the rest of the run.
# A failed stop must also prevent manual restarts through the SF1000 menu.
func lock_output():
	if not locked:
		_fail("Steering stop unconfirmed. Disconnect base power and quit Drive.")
		locked = true


func connect_usb():
	if locked:
		return
	disable()
	usb = true
	state = State.CHECKING
	_start_usb()


func _start_usb():
	# The previous helper needs to finish its shutdown report and release
	# the device lock. Never wait for a process on the game thread.
	if releasing_pid and OS.is_process_running(releasing_pid):
		return
	releasing_pid = 0
	var binary := _usb_path()
	if not FileAccess.file_exists(binary):
		_fail_usb("USB helper missing. Run the USB launcher or restore Wheel Tools.")
		return
	var sender := USB.new()
	if not sender.start(binary):
		_fail_usb("Cannot start the USB helper. Check the launcher and try again.")
		return
	output = sender
	state = State.READY


func _fail_usb(message: String):
	_fail(message)
	usb = true  # Leave USB help and retry visible after a failure.


func connect_rim(address: String, hardware: String):
	if locked:
		return
	disable()
	address = address.strip_edges()
	hardware = Pairing.canonical_mac(hardware.strip_edges())
	if not address and not hardware:
		state = State.UNPAIRED
		note = "Enter both addresses from the wheel’s Wi-Fi menu."
		return
	if not Display.local_address(address):
		_fail("Use the wheel’s private IPv4 address.")
		return
	if not hardware:
		_fail("Check the six pairs of digits in the Wi-Fi MAC address.")
		return
	wanted = true
	_pending_ip = address
	_pending_mac = hardware
	state = State.CHECKING
	_start_check()


func _start_check():
	if _probe.is_started():
		return
	_checking = _generation
	if _probe.start(_verify.bind(_pending_ip, _pending_mac)) != OK:
		_fail("Could not start the local check. Try again.")


func _verify(address: String, hardware: String) -> String:
	if OS.get_name() != "macOS":
		return "Wi-Fi pairing requires macOS. USB controls work independently."
	if not Pairing.check(address, hardware):
		return "No matching rim. Check Wi-Fi and both addresses, then retry."
	return ""


func _open_sender(address: String) -> Display:
	var sender := Display.new()
	return sender if sender.open(address) else null


func _verified(now_ms: int):
	if not output:
		output = _open_sender(_pending_ip)
		if not output:
			_fail("Could not start telemetry. Try again.")
			return
		if not pair.store(_pending_ip, _pending_mac):
			note = "Paired for this run. Could not save the addresses."
	state = State.READY
	_recheck = now_ms + RECHECK_MS


func _fail(message: String):
	disable()
	state = State.FAILED
	note = message


func disable():
	_generation += 1
	_pending_ip = ""
	_pending_mac = ""
	wanted = false
	note = ""
	state = State.OFF
	_last_result = 0
	if output:
		if output is USB and not output.failed:
			releasing_pid = output.child.get("pid", 0)
		output.stop()
		output = null
	usb = false


func forget():
	disable()
	note = "Pairing cleared." if pair.store("", "") else "Could not clear the saved pairing."


func hold():
	if output:
		output.hold()


func close():
	disable()
	if _probe.is_started():
		_probe.wait_to_finish()


func update(drive, now_usec: int) -> bool:
	var before := state
	var previous := _last_result
	var now_ms := now_usec / 1000
	if _probe.is_started() and not _probe.is_alive():
		var result = _probe.wait_to_finish()
		if _checking == _generation:
			if result is String and result.is_empty():
				_verified(now_ms)
			else:
				_fail(result if result is String else "Could not check the wheel. Try again.")
		elif state == State.CHECKING and not usb:
			_start_check()
	if usb:
		if state == State.CHECKING:
			_start_usb()
		if output:
			var sender := output as USB
			sender.poll()
			if sender.failed:
				_fail_usb("Wheel unavailable. Check wheel mode and close other USB tests.")
			else:
				sender.update(drive, now_usec)
	elif output:
		# Pause delivery when an old match expires, including after sleep.
		if state == State.READY and now_ms >= _recheck and drive and not drive.paused:
			output.hold()
			state = State.CHECKING
			_start_check()
		elif state == State.READY:
			output.update(drive, now_usec)
			_last_result = output.result()
	return before != state or previous != _last_result


func status(paused: bool) -> String:
	if locked:
		return "Output locked"
	if usb:
		if state == State.CHECKING:
			return "Opening USB…"
		if state == State.READY:
			return "USB · Telemetry starts when you drive" if paused else "USB · 20 Hz"
		return "USB unavailable"
	match state:
		State.CHECKING:
			return "Checking the paired wheel…"
		State.UNPAIRED:
			return "Pair your wheel"
		State.READY:
			if _last_result < 0:
				return "Send failed · Check Local Network access"
			if paused:
				return "Matched · Telemetry starts when you drive"
			return "Sending · 20 Hz" if _last_result == 1 else "Matched"
	return "Output off"
