extends RefCounted
## Owner of the optional telemetry session. Pairing checks and UDP writes
## never run in the physics loop. Status reports local output, not receipt.
enum State { OFF, UNPAIRED, CHECKING, READY, FAILED }
const Pairing = preload("res://sf1000/pairing.gd")
const Display = preload("res://sf1000/display.gd")
const RECHECK_MS := 60000
var pair := Pairing.new()
var state := State.OFF
var note := ""
var output: Display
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


func setup(preferences: String, requested: bool):
	pair.setup(preferences)
	if requested:
		connect_rim(pair.ip, pair.mac)


func connect_rim(address: String, hardware: String):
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
		output.stop()
		output = null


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
		elif state == State.CHECKING:
			_start_check()
	if output:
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
