extends RefCounted
## One optional display route for the lifetime of a Drive session. Only
## immutable snapshots reach the USB or Wi-Fi worker. Status is local.
enum State { OFF, UNPAIRED, CHECKING, READY, FAILED }
const Pairing = preload("res://sf1000/pairing.gd")
const Display = preload("res://sf1000/display.gd")
const USB = preload("res://sf1000/usb.gd")
const Racing = preload("res://sf1000/race_usb.gd")
const Base = preload("res://sf1000/base.gd")
const RECHECK_MS := 60000
var pair := Pairing.new()
var state := State.OFF
var note := ""
var output: Display
var _suspended: USB
var usb := false
var base := Base.new()
var mode := "all"
var firm := true
var base_error := ""
var feedback: Racing
var _resume_controller := -1
var last_feedback := ""
var last_steering := ""
var feedback_lost := false
var running: bool:
	get:
		return feedback != null and not feedback.child.is_empty()
var testing: bool:
	get:
		return output is USB and output.test_start >= 0
var stopping: bool:
	get:
		return feedback != null and (feedback.ending or feedback.final_impact)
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
		connect_usb(true)
	elif requested:
		connect_rim(pair.ip, pair.mac)


func _usb_path() -> String:
	if OS.has_feature("editor"):
		var file := "sf1000.exe" if OS.get_name() == "Windows" else "sf1000"
		return ProjectSettings.globalize_path("res://build/" + file)
	# The macOS archive keeps the native tools beside the app.
	var base := OS.get_executable_path().get_base_dir()
	return base.path_join("../../../Wheel Tools/sf1000").simplify_path()


func _race_path() -> String:
	return _usb_path().get_base_dir().path_join("tsxw-race")


func _base_path() -> String:
	return _usb_path().get_base_dir().path_join("tsxw-start")


func _wheel_ready(d) -> bool:
	return Racing.selected(d.controls)


func can_run(d) -> bool:
	return (
		usb and not locked and not testing and state == State.READY and output is USB
		and not feedback and "--ffb" not in OS.get_cmdline_user_args()
		and d.focused and not d.controls.wizard and not base.pending
		and not (d.force_tests and (d.force_tests.opened or d.force_tests.active))
		and _wheel_ready(d) and FileAccess.file_exists(_race_path())
	)


func _clear_feedback_result():
	last_feedback = ""
	last_steering = ""
	feedback_lost = false


func can_tune_rumble(d) -> bool:
	return firm and mode in ["all", "kerb", "collision"] and d.paused and can_run(d)


func choose_mode(d, choice: String):
	if not usb or not d.paused or not d.dash_menu.opened or locked or testing or feedback:
		return
	if "/" in choice:
		var parts := choice.split("/")
		if parts.size() != 2 or parts[0] not in ["kerb", "collision"] or parts[1] not in ["0", "1", "2"]:
			return
		if not can_tune_rumble(d) or mode not in ["all", parts[0]]:
			return
		d.controls.save_rumble(parts[0], int(parts[1]))
	elif choice in ["standard", "firm"]:
		firm = choice == "firm"
	elif choice == "off" or choice in Racing.MODES:
		mode = choice
	else:
		return
	_clear_feedback_result()


func start_run(d):
	if d.paused or not usb or locked or base.pending or not _wheel_ready(d):
		return
	# A base can reappear in wheel mode before Resume, but the display
	# helper still holds the previous HID handle. Open the new one once.
	if state == State.FAILED:
		connect_usb()
	if mode not in Racing.MODES:
		return
	if state == State.CHECKING and not feedback:
		_resume_controller = d.controls.device
		return
	if not can_run(d):
		return
	feedback = Racing.new(output as USB)
	feedback.mode = Racing.MODES.find(mode)
	feedback.firm = firm
	feedback.configure_rumble(d.controls)
	feedback.controller = d.controls.device
	feedback.kerb_entries = d.car.tyres.kerb_entries
	_clear_feedback_result()


func tyre_check(d, now: int):
	if testing:
		output.stop_test()
	elif (
		not feedback and not locked and usb and state == State.READY and output is USB
		and d.paused and d.focused and d.dash_menu.opened and not d.controls.disconnected
	):
		output.start_test(now)


# Both the bench and the racing helper can latch this for the rest of the run.
# A failed stop must also prevent manual restarts through the SF1000 menu.
func lock_output():
	if not locked:
		_fail("Steering stop unconfirmed. Disconnect base power and quit Drive.")
		locked = true


func connect_usb(prepare := false):
	if locked or running or base.pending:
		return
	disable()
	usb = true
	state = State.CHECKING
	if prepare and OS.get_name() == "macOS" and base.begin(_base_path()):
		return
	_start_usb()


func recoverable(c) -> bool:
	return (
		usb and OS.get_name() == "macOS" and not locked and not running
		and (c.waiting_for_wheel or (c.wheel and c.disconnected))
		and FileAccess.file_exists(_base_path())
	)


func reconnect(d):
	if not d.focused or not d.paused or base.pending or not recoverable(d.controls):
		return
	connect_usb(true)


func wheel_removed():
	# An SDL reconnection can reuse the same controller ID. Invalidate
	# the old USB handle even when the game is already paused.
	if usb and not locked and not base.pending and not feedback:
		_fail_usb("Wheel disconnected. Reconnect the base to resume.")


func _base_tick(d):
	var allowed: bool = d != null and d.paused and d.focused and not locked and not running
	var result := base.poll(allowed)
	if not result:
		return
	if result == "ready":
		if d and d.paused:
			d.controls.reclaim_wheel(base.product)
		if usb:
			if base.product == 0xb693:
				_fail_usb("USB display requires a B692 or B696 wheel.")
			else:
				_start_usb()
		return
	var message: String = Base.MESSAGES.get(result, Base.MESSAGES.error)
	if usb:
		_fail_usb(message)
	base_error = message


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
	var sender := _suspended if _suspended else USB.new()
	_suspended = null
	if not sender.start(binary):
		_fail_usb("Cannot start the USB helper. Check the launcher and try again.")
		return
	output = sender
	state = State.READY


func _fail_usb(message: String):
	_fail(message)
	usb = true  # Leave USB help and retry visible after a failure.


func connect_rim(address: String, hardware: String):
	if locked or running:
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
	hold()
	if stopping:
		return
	_generation += 1
	_clear_feedback_result()
	base.close()
	base_error = ""
	_pending_ip = ""
	_pending_mac = ""
	wanted = false
	note = ""
	state = State.OFF
	_last_result = 0
	_release_sender()
	_suspended = null
	usb = false


func _release_sender(suspend := false):
	if output:
		if output is USB and not output.failed:
			releasing_pid = output.child.get("pid", 0)
		if suspend:
			_suspended = output as USB
			_suspended.suspend_output()
		else:
			output.stop()
		output = null


func forget():
	if locked or running:
		return
	disable()
	note = "Pairing cleared." if pair.store("", "") else "Could not clear the saved pairing."


func hold(impact := false):
	_resume_controller = -1
	if feedback:
		if feedback.child.is_empty():
			feedback = null
		elif not (impact and feedback.final_impact):
			feedback.cancel()
	if testing:
		output.stop_test()
	if output:
		output.hold()


func close():
	if feedback:
		feedback.shutdown()
		feedback = null
	disable()
	if _probe.is_started():
		_probe.wait_to_finish()


# Switch owners only after the previous process has exited. A failed
# stop forbids all output.
func _drive_feedback(d, now: int):
	if feedback.child.is_empty():
		if output:
			_release_sender(true)
			state = State.CHECKING
			feedback.deadline = Time.get_ticks_msec() + 2000
		if releasing_pid and OS.is_process_running(releasing_pid):
			if Time.get_ticks_msec() >= feedback.deadline:
				feedback = null
				_fail_usb("Close other wheel tools and retry USB.")
			return
		releasing_pid = 0
		if not feedback.launch(_race_path()):
			feedback = null
			last_feedback = "Feedback off   ·   Could not open the racing helper"
			feedback_lost = true
			_start_usb()
			return
	feedback.tick(d, now)
	if not feedback.finished:
		if feedback.frame > 0:
			state = State.READY
		return
	var unsafe := feedback.outcome == "unsafe"
	var removed: bool = feedback.outcome == "disconnected" or (d != null and d.controls.disconnected)
	last_feedback = feedback.summary()
	if feedback.mode == Racing.Mode.ALL:
		last_steering = "Spring %d   ·   Damping %d" % [feedback.starts.x, feedback.starts.y]
	feedback_lost = d != null and not d.paused
	var sent := feedback.display.sent_tyres()
	print("TS-XW ", feedback.title, " ", "Firm" if feedback.firm else "Standard",
		" · kerb ", Racing.STRENGTHS[feedback.kerb_strength], " · collision ", Racing.STRENGTHS[feedback.hit_strength],
		" · ", feedback.outcome, " · Spring ", feedback.starts.x, " · Damping ", feedback.starts.y,
		" · ", feedback.counts(), " (game ", feedback.game_gaps, ", renewal ", feedback.renewal_gaps,
		", input ", feedback.input_gaps, ", delayed reports ", feedback.delayed_reports,
		")", " · " + sent if sent else "", " · ", feedback.effects, " effect writes · ",
		feedback.frames, " display updates · peak request ", feedback.peak_level, " / 10000")
	releasing_pid = feedback.child.pid
	feedback.shutdown()
	feedback = null
	if unsafe:
		lock_output()
		if d:
			d.pause(note, "Steering stop unconfirmed")
			d.dash_menu.open(d)
	elif removed:
		wheel_removed()
	else:
		state = State.CHECKING
		_start_usb()


func update(drive, now_usec: int) -> bool:
	var before := state
	var previous := _last_result
	var now_ms := now_usec / 1000
	if base.pending:
		_base_tick(drive)
		return true
	if _probe.is_started() and not _probe.is_alive():
		var result = _probe.wait_to_finish()
		if _checking == _generation:
			if result is String and result.is_empty():
				_verified(now_ms)
			else:
				_fail(result if result is String else "Could not check the wheel. Try again.")
		elif state == State.CHECKING and not usb:
			_start_check()
	if feedback:
		if (
			not drive or not drive.focused or drive.controls.device != feedback.controller
			or not _wheel_ready(drive)
			or (drive.paused and not feedback.child.is_empty() and not feedback.final_impact)
		):
			hold()
		if feedback and (stopping or (drive and not drive.paused)):
			_drive_feedback(drive, now_usec)
			return true
	if usb:
		if state == State.CHECKING:
			_start_usb()
		if _resume_controller >= 0 and state != State.CHECKING:
			var selected := _resume_controller
			_resume_controller = -1
			if drive and state == State.READY and drive.controls.device == selected:
				start_run(drive)
				if feedback:
					return true
		if output:
			var sender := output as USB
			sender.poll()
			if sender.failed:
				_fail_usb("Wheel unavailable. Check wheel mode and close other USB tests.")
			elif testing:
				if (
					not drive or not drive.paused or not drive.focused or not drive.dash_menu.opened
					or drive.controls.disconnected
				):
					sender.stop_test()
				else:
					sender.test_tick(now_usec)
				return true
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
		if base.pending:
			return "Starting wheel…" if base.starting else "Checking wheel…"
		if testing:
			return "USB · Tyre display check"
		if stopping:
			return "Stopping feedback…"
		if feedback:
			return "USB · " + feedback.title + (" on next start" if paused else "")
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
