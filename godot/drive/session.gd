extends Node3D
## One local driver. Only a deliberate recorded challenge opens a private
## historical view. Leaving Drive disposes the player, ghost and grid.
const Track = preload("res://drive/track.gd")
const Venues = preload("res://venues.gd")
const Catalog = preload("res://drive/catalog.gd")
const Car = preload("res://drive/car.gd")
const Controls = preload("res://drive/controls.gd")
const GrandPrix = preload("res://drive/grand_prix.gd")
const Interactive = preload("res://drive/racing/event.gd")
const SingleRace = preload("res://drive/single_race.gd")
const Saves = preload("res://drive/campaign/saves.gd")
const TimingRun = preload("res://drive/weekend/run.gd")
const Roster = preload("res://drive/racing/roster.gd")
const Trial = preload("res://drive/trial.gd")
const CornerPractice = preload("res://drive/corner_practice.gd")
const DriverViews = preload("res://drive/driver_views.gd")
const Dashboard = preload("res://sf1000/dashboard.gd")
const MEDIUM := Color("ffdc20")
static var _first_launch := true
var track: Track
var car: Car
var controls: Controls
var wheel_buttons := preload("res://drive/wheel_buttons.gd").new()
var menu := preload("res://drive/start_menu.gd").new()
var pending_start := false
var force_tests  # Optional panel provided by the Mac SF1000 launcher.
var dashboard: Dashboard
var dash_menu := preload("res://drive/dashboard_menu.gd").new()
var history := preload("res://drive/pause_history.gd").new()
var model: MeshInstance3D
var number := Roster.DEFAULT
var warmup: SingleRace
var campaigns: Saves
var championship: Saves.Championship
var round_index := -1
var weekend: SingleRace.Weekend
var timing: TimingRun
var posted := false
var save_error := ""
var discard_prompt := false
var pending_result: bool:
	get:
		return not posted and (championship or weekend) and finished
var camera: Camera3D
var panel := preload("res://drive/hud.gd").new()
var cue := preload("res://drive/brake_cue.gd").new()
var sound := preload("res://drive/engine.gd").new()
var started := false
var paused := true
var views := DriverViews.new()
var onboard: bool:
	get:
		return views.rig.onboard or views.rig.pod
	set(value):
		views.rig.onboard = value
		views.rig.pod = false
var clean := false
var reason := ""
var focused := true
var parent_view
var gp: GrandPrix
var interactive: Interactive
var rubber: Color:
	get:
		if timing:
			return Interactive.TYRES[timing.compound]
		if gp and gp.grid_loaded:
			return gp.opponents.starting_rubber
		return Interactive.TYRES[interactive.sim.player.compound] if interactive else MEDIUM
var shown_rubber := MEDIUM
var event_race:
	get:
		return gp if gp else interactive
var trial: Trial
var practice: CornerPractice
var corner_records := {}
var choosing := false
var pending_circuit := 0
var selected_corner := 0
var aids_locked: bool:
	get:
		return started and (trial != null or practice != null or timing != null)
var finished: bool:
	get:
		return (
			(event_race and event_race.finished)
			or (trial and trial.finished)
			or (timing and timing.finished)
			or (practice and practice.finished)
		)


static func launch(args: PackedStringArray) -> int:
	var i := args.find("--drive")
	if i >= 0 and i + 1 < args.size():
		for id in Catalog.entries:
			var item: Dictionary = Catalog.entries[id]
			if (
				args[i + 1].to_lower()
				in [item.slug, item.label.to_lower(), Venues.RACES[id].title.to_lower()]
			):
				return id
	return Venues.MONZA


func setup(
	viewer,
	road,
	cam: Camera3D,
	preferences: String,
	existing: Controls = null,
	previous_dashboard: Dashboard = null
):
	parent_view = viewer
	camera = cam
	controls = (
		existing if existing else Controls.new(preferences, "--wheel" in OS.get_cmdline_user_args())
	)
	track = Catalog.create(viewer.race.circuit, road)
	dashboard = previous_dashboard if previous_dashboard else Dashboard.new()
	views.setup(self)
	sound.muted = controls.config.get_value("driver", "muted", false) == true
	add_child(sound)
	car = Car.new(track)
	car.monitor_practice()
	select_car(Roster.DEFAULT)
	add_child(panel)
	panel.setup(self)
	history.setup(preferences)
	# Launch shortcuts opt in once. Returning from Tour must respect Turn off.
	if not previous_dashboard:
		var args := OS.get_cmdline_user_args()
		dashboard.setup(
			preferences,
			_first_launch and "--sf1000" in args,
			_first_launch and "--sf1000-usb" in args
		)
		if dashboard.state == Dashboard.State.UNPAIRED:
			dash_menu.open(self)
	_first_launch = false
	Input.joy_connection_changed.connect(_connection_changed)
	get_viewport().size_changed.connect(frame_camera)
	present()


# Transfer a paused display between circuits without reopening the HID device,
# losing an in-progress pairing check or leaving two writers running.
func take_dashboard() -> Dashboard:
	var current := dashboard
	current.hold()
	dashboard = null
	return current


func _exit_tree():
	if dashboard:
		dashboard.close()


func close():
	pending_start = false
	if menu.opened:
		menu.close(self)
	if force_tests and force_tests.opened:
		force_tests.cancel()
		force_tests.opened = false
	if dashboard:
		dashboard.hold()
	dash_menu.close()
	wheel_buttons.close()
	controls.locked_transmission = -1
	if views.editing:
		views.close()
	views.release()
	choosing = false
	practice = null
	timing = null
	cue.reset()
	if trial:
		trial.close()
		trial.free()
		trial = null
	if gp:
		sound.clear_field()
		gp.close()
		gp = null
	if interactive:
		sound.clear_field()
		interactive.close()
		interactive.free()
		interactive = null


func select_car(value: int):
	if model and number == value:
		return
	if model:
		track.vehicle.axles.erase(model)
		track.vehicle.projections.erase(model)
		model.free()
	number = value
	model = track.make_car(number, track.roster.drivers[number].chassis)
	model.name = "Player"
	shown_rubber = MEDIUM
	model.material_override.set_shader_parameter("compound", MEDIUM)
	add_child(model)


func race_choices(preview_season := false) -> SingleRace:
	if weekend or (championship and not preview_season):
		# A season-long substitution belongs only to that campaign.
		var field := track.event_roster
		var choice := SingleRace.new(field, number if field.drivers.has(number) else Roster.DEFAULT)
		if weekend and not championship:
			choice.distance = weekend.distance
			choice.pace = weekend.pace
			choice.performance = weekend.performance
			choice.rules = weekend.rules as SingleRace.Ruling.Level
			choice.weather = weekend.weather as SingleRace.Weather.Mode
		return choice
	var choice := SingleRace.new(track.roster, number)
	if interactive:
		choice.read_race(interactive.sim)
	elif warmup:
		choice.copy_settings(warmup)
	return choice


func open_start():
	if pending_result:
		return
	if not paused:
		pause("", "Start menu")
	# A Mac USB launch can spend several frames checking the base. Keep
	# the status panel visible through startup or a feedback shutdown.
	pending_start = dashboard.base.pending or dashboard.stopping
	if not pending_start:
		menu.open(self)


func prepare_race(settings: SingleRace, practice_laps := false):
	if not paused or pending_result or not settings.number or controls.wizard:
		return
	if dashboard.stopping or dashboard.locked or dashboard.base.pending:
		return
	if settings.weekend:
		practice_laps = settings.weekend.timed
	if track.id != settings.roster.id:
		parent_view.open_drive(settings.roster.id, settings, practice_laps)
	else:
		change_mode("solo" if practice_laps else "interactive", settings)


func change_mode(mode: String, settings: SingleRace = null, fresh := false):
	if pending_result:
		return
	if menu.opened:
		menu.close(self)
	var current := "gp" if gp else ("trial" if trial else "solo")
	if practice:
		current = "corner"
	if interactive:
		current = "interactive"
	if not paused or controls.wizard:
		return
	if (
		current == mode
		and mode != "corner"
		and not settings
		and not fresh
		and not warmup
		and not weekend
	):
		return
	if (
		settings
		and (
			mode not in ["interactive", "solo"]
			or settings.roster.id != track.id
			or not settings.roster.drivers.has(settings.number)
		)
	):
		return
	close()
	championship = settings.championship if settings else null
	round_index = settings.round_index if settings else -1
	weekend = settings.weekend if settings else null
	posted = false
	track.roster = settings.roster if championship or weekend else track.event_roster
	save_error = ""
	discard_prompt = false
	warmup = settings if mode == "solo" and not weekend else null
	select_car(settings.number if settings else Roster.DEFAULT)
	started = false
	reason = ""
	history.cause = ""
	car.practice_set = null
	# Solo, recorded ghosts and the historical field keep their original
	# reference car, even after closing a weekend on the same circuit.
	car.tune = SingleRace.CarSpec.new()
	if warmup:
		car.tune = SingleRace.CarSpec.new(
			track.id, track.roster.drivers[number].chassis, warmup.performance
		)
	car.restart()
	if mode not in ["gp", "interactive"]:
		car.monitor_practice()
	if weekend and weekend.timed:
		timing = TimingRun.new(weekend, car)
	elif mode == "gp":
		gp = GrandPrix.new(parent_view.race, track)
	elif mode == "interactive":
		interactive = Interactive.new()
		add_child(interactive)
		interactive.setup(self, settings)
	elif mode == "trial":
		trial = Trial.new(car, parent_view.race.api, parent_view.preferences)
		add_child(trial)
		trial.configure(controls, false)
	elif mode == "corner":
		practice = CornerPractice.new(selected_corner, corner_records, track.sections)
		practice.reset(car)
	present()
	panel.queue_redraw()


func choose_corner():
	if trial and trial.fault_section >= 0 and not paused:
		pause("", "Corner selection")
	if (
		not paused
		or event_race
		or warmup
		or weekend
		or controls.wizard
		or (trial and not trial.finished and trial.fault_section < 0)
	):
		return
	if not choosing:
		if trial:
			selected_corner = (
				trial.fault_section
				if trial.fault_section >= 0
				else CornerPractice.biggest_loss(trial.sections)
			)
		elif practice:
			selected_corner = practice.index
	choosing = not choosing
	panel.hover = ""
	panel.queue_redraw()


func select_corner(which: int):
	if not choosing or which < 0 or which >= track.sections.size():
		return
	selected_corner = which
	choosing = false
	change_mode("corner")


func _notification(what: int):
	if what in [NOTIFICATION_WM_WINDOW_FOCUS_OUT, NOTIFICATION_APPLICATION_FOCUS_OUT]:
		focused = false
		menu.held.clear()
		if car:
			pause("Window lost focus")
			controls.wizard = null
	elif what in [NOTIFICATION_WM_WINDOW_FOCUS_IN, NOTIFICATION_APPLICATION_FOCUS_IN]:
		focused = true


func _connection_changed(id: int, connected: bool):
	var reconnecting := controls.disconnected
	if controls.connection_changed(id, connected):
		# The disconnected panel explains the pause until this device returns.
		pause("", "Controller disconnected")
		if controls.wheel:
			dashboard.wheel_removed()
	elif reconnecting and not controls.disconnected:
		reason = "Controller reconnected. Check the controls."
	panel.queue_redraw()


func pause(why := "", cause := "", before_speed := -1., impact := false):
	if not paused:
		history.record(self, cause if cause else why, before_speed)
	if not paused or why != "Window lost focus":
		reason = why
	dashboard.hold(impact)
	paused = true
	if force_tests:
		force_tests.cancel()
	wheel_buttons.close()
	views.release()
	if views.editing:
		views.close()
	elif started:
		views.recut()
	clean = false
	car.clear_inputs()
	cue.reset()
	sound.silence()
	if gp:
		gp.hold(car)
	if interactive:
		interactive.buttons.release()
		interactive.silence()
	if trial:
		trial.hold()
	panel.queue_redraw()


func resume():
	if (
		menu.opened
		or not focused
		or dashboard.locked
		or dashboard.stopping
		or dashboard.base.pending
		or not controls.ready()
		or car.stopped
		or choosing
		or views.editing
		or (force_tests and (force_tests.opened or force_tests.active))
		or dash_menu.opened
		or wheel_buttons.opened
	):
		return
	if (event_race and event_race.finished) or (gp and not gp.ready):
		return
	if trial and (trial.finished or not trial.available):
		return
	if (practice and practice.finished) or (timing and timing.finished):
		return
	controls.poll(0.)
	if not controls.neutral():
		# The setup panel derives its prompt from the current inputs.
		return
	controls.save()
	car.brake_seconds = Controls.PRESSURES[controls.pressure]
	car.return_seconds = Controls.RETURNS[controls.power_return]
	if controls.steering_help != car.assist.steering:
		car.assist.reset(car.lateral)
	car.assist.steering = controls.steering_help
	car.assist.braking = controls.braking_help
	if trial or practice or timing:
		# Keep timed runs in one comparison group even after a hotplug
		# or a change of device. Leave each device's preference intact.
		controls.locked_transmission = controls.transmission
	car.gearbox.select(controls.transmission, car.speed * 3.6)
	if trial:
		trial.configure(controls, started)
		trial.start()
	if practice:
		practice.configure(controls)
	paused = false
	dashboard.start_run(self)
	started = true
	reason = ""
	history.cause = ""
	cue.update(car)
	frame_camera()
	if gp:
		gp.opponents.refresh_fades(car, camera)
		gp.start()
	panel.queue_redraw()


func reset(fresh: bool):
	if controls.wizard or ((championship or weekend) and finished):
		return
	if timing:
		if started:
			timing.abandon(car)
			pause("", "Run abandoned")
			save_round()
		return
	choosing = false
	var cause := "Restart" if fresh else "Recovery requested"
	if interactive:
		if fresh:
			started = false
			pause("", cause)
			interactive.restart(interactive.board.distance)
		elif (
			started
			and not interactive.finished
			and not interactive.waiting()
			and not interactive.sim.pit.in_lane
			and not interactive.sim.control.suspended
		):
			pause("", cause)
			var clear := interactive.sim.recover()
			reason = "Back on track" if clear else "Track blocked. Restart from the grid."
			interactive.present()
		present()
		return
	if practice:
		pause("", cause)
		started = false
		controls.locked_transmission = -1
		practice.reset(car)
		present()
		if not fresh:
			resume()
		return
	if trial:
		pause("", cause)
		started = false
		controls.locked_transmission = -1
		trial.restart()
		trial.configure(controls, false)
		present()
		return
	if gp:
		if fresh:
			pause("", cause)
			gp.restart()
			started = false
			car.restart()
			present()
			return
		if gp.finished or gp.waiting() or not started:
			return
		gp.board.recoveries += 1
	pause("New run" if fresh else "Back on track", cause)
	if fresh:
		car.restart()
	else:
		car.recover()
	present()
	if not gp:
		resume()


func switch_circuit(id: int):
	if (
		championship
		or weekend
		or not paused
		or choosing
		or views.editing
		or controls.wizard
		or id not in Catalog.entries
	):
		return
	panel.tabs.reveal(id)
	if id == track.id:
		pending_circuit = 0
	elif started and pending_circuit != id:
		# One stray click on a paused race must not abandon the run.
		pending_circuit = id
	elif interactive or warmup:
		var choice := race_choices()
		choice.select_event(id)
		if not choice.number:
			menu.open(self, true, choice)
			return
		prepare_race(choice, warmup != null)
		return
	else:
		parent_view.open_drive(id)
		return
	panel.queue_redraw()


func setup_option(key: String) -> bool:
	var aid := key.get_slice("/", 0)
	if key == "choose" or (key == "results" and trial and trial.finished):
		choose_corner()
		return true
	if choosing:
		if key == "practise":
			select_corner(selected_corner)
		elif aid == "corner" and key.get_slice("/", 1).is_valid_int():
			select_corner(int(key.get_slice("/", 1)))
		return true
	if (
		aid in ["steering_help", "braking_help", "power_return", "transmission"]
		and key.get_slice("/", 1) in ["0", "1", "2"]
	):
		if paused and not aids_locked and not controls.wizard:
			controls.set(aid, int(key.get_slice("/", 1)))
			if trial:
				trial.configure(controls, false)
			panel.queue_redraw()
		return true
	if (
		aid == "distance"
		and not championship
		and not weekend
		and not started
		and key.get_slice("/", 1).is_valid_int()
	):
		var laps := int(key.get_slice("/", 1))
		if gp and laps in gp.board.distances:
			gp.configure(laps)
			if gp.grid_loaded and gp.ready:
				gp.prepare(car, camera)
		elif interactive and laps in track.distances:
			interactive.restart(laps)
			present()
		panel.queue_redraw()
		return true
	return false


func toggle_sound():
	sound.muted = not sound.muted
	sound.silence()
	if interactive:
		interactive.silence()
	controls.config.set_value("driver", "muted", sound.muted)
	controls.flush()


# Wait for all cars and the steward decisions. Publishing replaces the
# immutable snapshot. Keep round_index pointing at the race on screen.
func save_round():
	if not pending_result or (interactive and not interactive.sim.finished):
		return
	discard_prompt = false
	var ok := false
	if championship:
		if timing:
			ok = campaigns.progress(championship, round_index, timing.action)
		else:
			ok = campaigns.finish(championship, round_index, interactive.sim)
		if ok:
			championship = campaigns.slots[championship.slot]
			if weekend:
				weekend = championship.meetings[round_index]
	elif timing:
		ok = weekend.accept(timing.action)
	else:
		ok = weekend.complete_single(interactive.sim)
	if ok:
		posted = true
		save_error = ""
		if timing:
			timing.report = weekend.current.duplicate(true)
	else:
		save_error = campaigns.message if championship else "Could not verify the session result."
	panel.queue_redraw()


func can_quit() -> bool:
	if pending_result:
		# The window can close between the player's flag and the next frame.
		if interactive:
			interactive.sim.complete(320 * 120)
		save_round()
	return not pending_result


func show_weekend():
	if not weekend or pending_result or not paused:
		return
	menu.open(self)
	if menu.opened:
		menu.weekend.open(menu, self, weekend, championship, round_index)


func show_campaign():
	if not championship or pending_result:
		return
	menu.open(self)
	if menu.opened:
		menu.campaign.open(menu, self, championship.slot)


func action(key: String):
	if force_tests and (force_tests.opened or (key == "force_tests" and not dash_menu.opened)):
		force_tests.action(self, key)
		return
	if dash_menu.action(self, key) or wheel_buttons.action(self, key):
		return
	if key.begins_with("start/"):
		menu.action(self, key.trim_prefix("start/"))
		return
	if pending_result:
		if key in ["pause", "confirm", "campaign", "weekend"]:
			save_round()
		elif save_error and key in ["discard", "tour"]:
			if discard_prompt:
				# Only an explicit, repeated discard can leave a failed save.
				# The last good snapshot still starts this round on the grid.
				var slot := championship.slot if championship else -1
				if slot >= 0:
					campaigns.reload_slot(slot)
				posted = true
				change_mode("solo", null, true)
				menu.open(self)
				if menu.opened and slot >= 0:
					menu.campaign.open(menu, self, slot)
			else:
				discard_prompt = true
				panel.queue_redraw()
		if key not in ["results", "best_laps", "earlier", "later", "fullscreen"]:
			return
	if (
		(championship or weekend)
		and (
			key.get_slice("/", 0)
			in [
				"edit_driver",
				"single_race",
				"distance",
				"pace",
				"rules",
				"weather",
				"drill",
				"tracks",
				"circuit",
				"interactive",
				"solo",
				"gp",
				"trial"
			]
		)
	):
		return
	if key == "weekend" or (weekend and finished and key in ["pause", "confirm"]):
		show_weekend()
		return
	if key == "campaign" or (championship and finished and key in ["pause", "confirm"]):
		show_campaign()
		return
	if key == "start":
		open_start()
		return
	if key in ["single_race", "edit_driver"]:
		menu.open(self, true)
		if key == "edit_driver" and menu.opened:
			menu.picker("driver")
		return
	if menu.opened:
		menu.close(self)
	if key == "return_grid" and warmup:
		prepare_race(warmup)
		return
	if key in ["tracks/back", "tracks/more"]:
		if paused and not choosing and not views.editing and not controls.wizard:
			pending_circuit = 0
			panel.tabs.browse(1 if key == "tracks/more" else -1)
			panel.queue_redraw()
		return
	if key.begins_with("circuit/"):
		switch_circuit(int(key.get_slice("/", 1)))
		return
	pending_circuit = 0
	if views.editing:
		views.action(key)
		return
	if interactive and interactive.buttons.action(self, key):
		return
	if setup_option(key):
		return
	match key:
		"views", "camera", "toggle_pod", "mirrors", "mirror_left":
			views.action(key)
		"solo", "gp", "trial", "interactive":
			change_mode(key)
		"best", "leclerc":
			if trial and paused and not started:
				trial.select_reference(key == "leclerc")
				present()
		"pace/0", "pace/1", "pace/2":
			if interactive and not started:
				interactive.sim.course.set_level(car, int(key.get_slice("/", 1)))
		"rules/0", "rules/1", "rules/2":
			if interactive and not started:
				interactive.sim.select_rules(int(key.get_slice("/", 1)))
		"drill/0", "drill/1", "drill/2", "drill/3":
			if interactive and not started:
				interactive.sim.control.drill = int(key.get_slice("/", 1))
		"weather/0", "weather/1", "weather/2", "weather/3", "weather/4":
			if interactive and not started:
				interactive.sim.select_weather(int(key.get_slice("/", 1)))
				interactive.present()
				present()
		"earlier", "later":
			if interactive and interactive.finished and interactive.decisions:
				interactive.page = maxi(0, interactive.page + (-1 if key == "earlier" else 1))
		"reference":
			if trial:
				trial.ghost_enabled = not trial.ghost_enabled
				if not trial.ghost_enabled:
					trial.ghost.visible = false
			if gp and not gp.finished:
				gp.opponents.reference = not gp.opponents.reference
				if paused and gp.ready and gp.feed.api.loaded:
					gp.opponents.draw_field(car, camera)
		"best_laps", "results", "personal", "recorded":
			if gp and gp.finished:
				gp.show_recorded = not gp.show_recorded if key == "results" else key == "recorded"
			elif interactive and interactive.finished and key in ["results", "best_laps"]:
				var target := (
					Interactive.Report.BEST_LAPS
					if key == "best_laps"
					else Interactive.Report.STEWARDS
				)
				interactive.report = (
					Interactive.Report.ORDER if interactive.report == target else target
				)
				interactive.page = 0
		"retry":
			if gp and gp.feed.error:
				gp.feed.open()
			elif trial and trial.online and trial.feed.error:
				trial.feed.open()
		"tour", "race":
			if dashboard.running or dashboard.locked:
				return
			parent_view.open_session(-1 if key == "tour" else track.id)
			return
		"pause", "confirm":
			if controls.wizard:
				controls.wizard.confirm()
				controls.poll(0.)
			elif paused and dashboard.recoverable(controls):
				dashboard.reconnect(self)
			elif practice and practice.finished:
				reset(false)
			elif (event_race and event_race.finished) or (trial and trial.finished):
				reset(true)
			elif not paused:
				pause("", "Pause clicked")
			elif not controls.ready():
				controls.calibrate()
			elif gp and gp.feed.error:
				gp.feed.open()
			elif trial and trial.online and trial.feed.error:
				trial.feed.open()
			elif car.stopped:
				controls.poll(0.)
				if controls.neutral():
					reset(false)
			else:
				resume()
		"reset", "restart":
			reset(key == "restart")
		"clean":
			if not paused:
				clean = not clean
				frame_camera()
		"quality", "fullscreen":
			parent_view.act(key)
		"mute":
			toggle_sound()
		"device":
			controls.cycle_device()
			reason = ""
		"keyboard":
			controls.select(-1)
			reason = ""
		"stick", "lever", "side", "twist", "wheel":
			controls.choose_profile(key)
		"calibrate":
			controls.calibrate()
		"recentre":
			if paused:
				controls.poll(0.)
				controls.recentre()
		"cancel":
			controls.wizard = null
		"dead":
			controls.dead = (controls.dead + 1) % controls.dead_zones.size()
		"response":
			controls.response = (controls.response + 1) % Controls.RESPONSES.size()
		"pressure":
			controls.pressure = (controls.pressure + 1) % Controls.PRESSURES.size()
	if trial and not started:
		trial.configure(controls, false)
	panel.queue_redraw()


func shift(direction: int):
	if (
		paused
		or not focused
		or not controls.ready()
		or car.stopped
		or (event_race and event_race.waiting())
		or (trial and trial.countdown > 0.)
		or (practice and practice.countdown > 0.)
		or (timing and timing.countdown > 0.)
		or (interactive and (interactive.sim.pit.in_lane or interactive.sim.control.suspended))
	):
		return
	car.gearbox.request(direction, car.speed * 3.6, car.throttle)
	panel.queue_redraw()


func handle(event: InputEvent):
	# A paddle can also be mapped to pause, camera or pit request. Consume
	# every shortcut while testing, even before the first paddle press.
	if force_tests and force_tests.opened:
		if event is InputEventKey and event.pressed and not event.echo:
			if event.keycode == KEY_ESCAPE:
				action("bench_back")
			elif event.keycode == KEY_SPACE:
				action("bench_stop")
		elif event is InputEventMouseButton or event is InputEventMouseMotion:
			panel_pointer(event)
		return
	if dash_menu.handle(self, event):
		return
	if menu.handle(self, event):
		return
	if views.handle(event):
		return
	if interactive and interactive.buttons.handle(self, event):
		return
	if wheel_buttons.handle(self, event):
		return
	if event is InputEventKey and event.pressed and not event.echo:
		if choosing:
			match event.keycode:
				KEY_ESCAPE, KEY_P, KEY_TAB:
					choose_corner()
				KEY_UP, KEY_DOWN:
					var step := 1 if event.keycode == KEY_DOWN else -1
					selected_corner = posmod(selected_corner + step, track.sections.size())
					panel.hover = ""
					panel.queue_redraw()
				KEY_ENTER, KEY_KP_ENTER, KEY_SPACE:
					select_corner(selected_corner)
			return
		match event.keycode:
			KEY_F3:
				action("start")
			KEY_Z, KEY_X:
				if not event.is_command_or_control_pressed() and not event.alt_pressed:
					shift(1 if event.keycode == KEY_X else -1)
			KEY_ESCAPE:
				if controls.wizard:
					action("cancel")
				elif practice and practice.finished:
					reset(true)
				elif not paused:
					pause("", "Keyboard pause")
				elif weekend and not pending_result:
					action("weekend")
				elif championship and not pending_result:
					action("campaign")
				else:
					action("tour")
			KEY_SPACE, KEY_ENTER, KEY_KP_ENTER:
				if paused:
					action("pause")
				else:
					pause("", "Keyboard pause")
			KEY_BRACKETLEFT, KEY_BRACKETRIGHT:
				var ids := Catalog.entries.keys()
				var step := 1 if event.keycode == KEY_BRACKETRIGHT else -1
				switch_circuit(ids[posmod(ids.find(track.id) + step, ids.size())])
			KEY_C:
				action("toggle_pod" if event.shift_pressed else "camera")
			KEY_V:
				action("views")
			KEY_I:
				action("mirrors")
			KEY_L:
				action("best_laps" if interactive and interactive.finished else "reference")
			KEY_P:
				if warmup and paused:
					action("return_grid")
				elif interactive:
					action("pit")
				else:
					choose_corner()
			KEY_T:
				if interactive:
					action("tyre")
			KEY_B:
				if interactive:
					action("advice")
			KEY_TAB:
				action("results")
			KEY_R:
				if started:
					action("restart" if event.shift_pressed else "reset")
			KEY_H:
				action("clean")
			KEY_M:
				action("mute")
			KEY_G:
				action("quality")
			KEY_F11:
				action("fullscreen")
	elif event is InputEventMouseButton or event is InputEventMouseMotion:
		panel_pointer(event)


func panel_pointer(event: InputEvent):
	var hit := panel.hit_test(event.position)
	if hit != panel.hover:
		panel.hover = hit
		if choosing and hit.begins_with("corner/"):
			selected_corner = int(hit.get_slice("/", 1))
		panel.queue_redraw()
	if (
		hit
		and event is InputEventMouseButton
		and event.pressed
		and event.button_index == MOUSE_BUTTON_LEFT
	):
		action(hit)


func update(delta: float):
	var previous := controls.value
	if focused:
		controls.poll(delta)
	if interactive and interactive.finished and not interactive.sim.finished:
		# The player's elapsed time is locked. Classify any cars still to
		# cross the line in short bursts while the results panel is visible.
		interactive.sim.complete(120)
		panel.queue_redraw()
	if pending_result and not save_error:
		save_round()
	if trial and paused and not trial.finished:
		var available := trial.available
		var status := trial.feed.status
		var error := trial.feed.error
		trial.prepare()
		if available != trial.available or status != trial.feed.status or error != trial.feed.error:
			panel.queue_redraw()
	if gp and paused:
		var ready := gp.ready
		var status := gp.feed.status
		var error := gp.feed.error
		if gp.prepare(car, camera):
			present()
			gp.opponents.refresh_fades(car, camera)
		if ready != gp.ready or status != gp.feed.status or error != gp.feed.error:
			panel.queue_redraw()
	if not paused:
		advance(delta, controls.value, controls.keyboard)
	var changed := dashboard.update(self, Time.get_ticks_usec())
	if pending_start and not dashboard.base.pending and not dashboard.stopping:
		pending_start = false
		if not dashboard.locked and not dashboard.needs_attention and not controls.disconnected:
			menu.open(self)
	if (
		menu.opened
		and (dashboard.base.pending or dashboard.locked or (controls.disconnected and not finished))
	):
		menu.close(self)
	if changed or not paused or not controls.keyboard or controls.value != previous:
		panel.queue_redraw()


func advance(delta: float, input: Vector3, digital: bool):
	if paused:
		return
	car.gearbox.clutch = controls.clutch
	if (practice and practice.waiting(delta)) or (timing and timing.waiting(delta)):
		return
	var previous_lap := car.lap.number
	var before_speed := car.speed
	if trial:
		delta = trial.allowance(delta)
		if trial.interruption:
			pause(trial.interruption, "Trial recording interrupted")
			return
		if delta <= 0.:
			return
	if gp:
		var available := gp.allowance(delta, car)
		if gp.feed.interruption:
			gp.board.interrupted = true
			pause(gp.feed.interruption, "Recording interrupted")
			return
		if available <= 0.:
			if gp.countdown > 0.:
				sound.mix_state(car, delta)
				sound.mix_field(gp.opponents, delta)
			return
		delta = available
	car.impact_speed = -1.
	if interactive:
		interactive.advance(delta, input, digital, sound.muted)
	else:
		car.advance(delta, input, digital, practice)
	if car.impact_speed >= 0. and dashboard.feedback:
		dashboard.feedback.collision(self, car.impact_speed, Time.get_ticks_usec())
	present()
	if gp:
		gp.update(car, camera, previous_lap)
	if trial:
		trial.update(camera, previous_lap)
	if timing:
		timing.observe(car)
	if timing and timing.finished:
		pause(
			"",
			timing.Weekend.CAUSES[timing.action.cause] if timing.action.cause else "Flying lap",
			before_speed,
			car.crashed
		)
		if car.crashed and not sound.muted:
			sound.road.hit_wall()
		save_round()
	elif (event_race and event_race.finished) or (trial and trial.finished):
		pause("", "Finish")
		save_round()
	elif car.stopped:
		var incident := "Barrier impact" if car.crashed else "Outside track limits"
		pause(
			"Car contact" if interactive and interactive.sim.contact.crash else incident,
			"",
			before_speed,
			car.crashed
		)
		if car.crashed and not sound.muted:
			sound.road.hit_wall()
	elif practice and practice.finished:
		pause("", "Corner finished")
	else:
		sound.mix_state(car, delta)
		if gp:
			sound.mix_field(gp.opponents, delta)
		if interactive:
			sound.mix_field(interactive, delta)


func present():
	if not paused:
		if interactive and interactive.sim.pit.locked:
			cue.reset()
		else:
			cue.update(car)
	if interactive and interactive.sim.pit.in_lane:
		model.transform = interactive.sim.player.pose(track)
	else:
		model.transform = car.pose()
	if rubber != shown_rubber:
		shown_rubber = rubber
		model.material_override.set_shader_parameter("compound", rubber)
	track.vehicle.animate_wheels(
		model, car.distance, car.yaw, car.curvature, rubber, false, car.station, car.speed
	)
	if interactive and interactive.crew.lift > 0.:
		model.position.y += interactive.crew.lift
	if interactive:
		interactive.show_weather(self)
	frame_camera()


func frame_camera():
	camera.near = .07
	if interactive and interactive.weather_view:
		interactive.weather_view.optics(self)
	if not started and not views.editing:
		# Offset the stationary three-quarter view to leave the setup sheet clear.
		var aim := model.transform * Vector3(0., .58, 0.)
		camera.position = model.transform * Vector3(6.2, 1.66, -5.3)
		var planning := interactive != null and interactive.board.distance > 1
		if planning:
			camera.position = model.transform * Vector3(3.55, 1.09, -8.95)
		camera.position = track.contain_eye(camera.position, car.station)
		var side := (aim - camera.position).cross(Vector3.UP).normalized()
		camera.fov = 68.
		if planning:
			var drop := .51 if not controls.keyboard and controls.ready() else .27
			camera.look_at(aim - side * 2.94 - Vector3.UP * drop)
		else:
			camera.look_at(aim - side * 2.58)
		return
	views.frame()
