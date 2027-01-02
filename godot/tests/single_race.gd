extends SceneTree
## Playable grid integration check, including the real city, car artwork,
## simulation, wet-weather field, pit crew and both SF1000 wire formats.
## Run with -- --drive Monza. Append --one for the launch circuit alone.
const Catalog = preload("res://drive/catalog.gd")
const Roster = preload("res://drive/racing/roster.gd")
const SingleRace = preload("res://drive/single_race.gd")
const Event = preload("res://drive/racing/event.gd")
const Entry = preload("res://drive/racing/entry.gd")
const USB = preload("res://sf1000/usb.gd")
const Display = preload("res://sf1000/display.gd")
var viewer
var checks := 0
var failures := 0
var seats := 0
var prefix := ""


func _initialize():
	run.call_deferred()


func check(ok: bool, message: String):
	checks += 1
	if not ok:
		failures += 1
		if failures <= 15:
			push_error(prefix + message)


func check_timing():
	# Invalid laps and a disqualification cannot win fastest lap. An equal
	# time from a later lap must not replace the earlier one after ranking.
	var board := SingleRace.Race.Table.new()
	board.distance = 3
	var a := Entry.Result.new(4, "YOU", Color.ORANGE)
	var b := Entry.Result.new(16, "LEC", Color.RED)
	board.order.assign([b, a])
	board.player = a
	board.crossing(a, 1, 90000)
	board.crossing(b, 1, 91500)
	board.crossing(a, 2, 177000)
	board.crossing(b, 2, 178500)
	check(board.fastest() == a and a.best_lap == 2 and a.best_ms == 87000, "Tied fastest lap")
	a.ruling.outstanding = 5
	board.crossing(a, 3, 261000, false)
	b.ruling.cuts += 1
	board.crossing(b, 3, 264000)
	board.rank()
	check(a.road_place == 1 and board.position == 2 and a.score_ms == 266000, "Adjusted order")
	check(board.fastest() == a and a.best_ms == 87000 and b.best_ms == 87000, "Invalid lap")
	a.ruling.disqualified = true
	check(board.fastest() == b, "DSQ retained fastest lap")
	b.ruling.disqualified = true
	check(board.fastest() == null, "No eligible laps")


func check_art(model, spec: Dictionary):
	var number := int(spec.number)
	var material: ShaderMaterial = model.material_override
	var decals: Texture2D = material.get_shader_parameter("decals")
	check(decals == load("res://art/cars/%d.png" % number), "Livery #%d" % number)
	var chassis: String = "SF24Chassis" if spec.chassis == "16-55" else spec.chassis
	check(model.mesh == load("res://art/cars/%s.res" % chassis), "Body #%d" % number)
	check(model.has_node("Cockpit/yoke"), "Cockpit #%d" % number)
	if model.kit:
		var seat: int = model.kit.parts[0].material_override.get_shader_parameter("seat")
		if seat >= 0:
			var team := ""
			for key in Roster.Vehicle.catalog:
				if Roster.Vehicle.catalog[key].chassis == spec.chassis:
					team = key
					break
			check(Roster.Vehicle.catalog[team].numbers[seat] == number, "Cockpit trim #%d" % number)


func check_rim(d, spec: Dictionary):
	var n := int(spec.number)
	var roster: Roster = d.track.roster
	var wifi := Display.new()
	var participant := wifi.participant(d)
	var laps := wifi.laps(d)
	var session := wifi.session(d)
	var h := Display.H
	var label := participant.slice(h + 6, h + 54).get_string_from_utf8()
	check(participant[h + 4] == n and label == roster.driver_name(n), "UDP driver")
	check(participant[h + 3] == Display.TEAMS[roster.team(n)], "UDP team")
	check(session[h + 7] == Catalog.track_id_2020(d.track.id), "UDP circuit")
	check(laps[h + 44] == spec.slot and laps[h + 50] == spec.slot, "UDP position and grid")
	check(laps[h + 46] == (2 if spec.box.has("pitIndex") else 0), "UDP pit status")
	var usb: PackedByteArray = USB.new().packets(d)[0]
	check(usb.size() == 80 and usb.slice(0, 4).get_string_from_ascii() == "DRV2", "USB layout")
	check(usb.decode_u16(16) == spec.slot and usb.decode_u16(18) == roster.grid.size(), "USB order")
	check(usb.decode_u16(28) == d.event_race.board.distance, "USB distance")
	check(bool(usb[61] & 1) == spec.box.has("pitIndex"), "USB pit status")


func check_grid(d, spec: Dictionary):
	var n := int(spec.number)
	var event: Event = d.interactive
	var roster: Roster = d.track.roster
	check(d.paused and not d.started and not d.menu.opened, "Started without input")
	check(d.number == n and event.board.player.number == n, "Wrong driver")
	check(event.board.position == spec.slot and event.sim.player.human, "Starting place")
	check(event.sim.player.spec.code == spec.code, "Driver replaced")
	check(event.crew.name == "Box_%d" % n, "Garage")
	check(event.crew.operators[0].kit.number == str(n), "Mechanic number")
	check(event.crew.operators[0].suit.get_child_count() == str(n).length(), "Missing number mesh")
	check(
		event.models.size() == roster.grid.size() - 1 and not event.models.has(n),
		"Duplicate player"
	)
	var teammate := roster.teammate(n)
	if teammate:
		check(event.models.has(int(teammate.number)), "Missing teammate")
	else:
		check(n == 23 and roster.id == 9488, "Unexpected solo entry")
	check(event.dots.size() == roster.grid.size() - 1 and not event.dots.has(n), "Map field")
	check(
		(
			d.track.vehicle.axles.size() == roster.grid.size()
			and d.track.vehicle.projections.size() == roster.grid.size()
		),
		"Stale car"
	)
	check_art(d.model, spec)
	for other in event.models:
		check_art(event.models[other], roster.drivers[other])
	check_rim(d, spec)
	d.action("weather/2")
	var wet := event.weather_view
	check(
		wet.field.models.size() == roster.grid.size() and wet.field.models[n] == d.model,
		"Wet player"
	)
	if n != Roster.DEFAULT:
		check(wet.field.models[16] == event.models[16], "Wet Ferrari disappeared")
	d.action("restart")
	check(not is_instance_valid(wet) and event.board.player.number == n, "Restart")
	check(event.board.position == spec.slot and event.sim.preset == 2, "Lost restart settings")
	d.action("weather/0")
	check(not event.weather_view and not d.model.has_node("RainLight"), "Stale rain")
	check(not viewer.race.api.active and viewer.race.api.generation == 0, "Recording fetched")
	check(viewer.race.models.is_empty(), "Simulated cars in replay")


func run():
	check_timing()
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	if not viewer.drive:
		push_error("Use -- --drive Monza")
		quit(1)
		return
	var d = viewer.drive
	d.controls.select(-1)
	var controller = d.controls
	var dashboard = d.dashboard
	check(d.menu.page == "home", "Start screen")
	var ids := Catalog.entries.keys()
	if "--one" in OS.get_cmdline_user_args():
		ids = [d.track.id]
	for id in ids:
		var roster := Roster.new(id)
		for spec in roster.grid:
			var n := int(spec.number)
			seats += 1
			prefix = "%s %s #%d · " % [Catalog.entries[id].label, spec.code, n]
			d.action("start/single" if d.menu.opened else "single_race")
			if d.track.id != id:
				d.action("start/circuit")
				d.action("start/pick/%d" % id)
			check(d.menu.draft.roster.id == id and d.menu.draft.laps == 10, "Default race")
			d.action("start/driver")
			d.action("start/pick/%d" % n)
			check(d.menu.draft.number == n and d.menu.draft.code == spec.code, "Selector")
			d.action("start/grid")
			d = viewer.drive
			check(d.controls == controller and d.dashboard == dashboard, "Inputs lost")
			check(d.track.id == id and d.interactive.board.distance == 10, "Event")
			check_grid(d, spec)
			await process_frame
		check(d.track.roster.grid == roster.grid, "Modified roster")
		print("Checked all ", roster.grid.size(), " seats in ", d.track.title)
	d.action("start")
	d.action("start/trial")
	check(d.trial != null and not d.interactive and d.number == 16, "Historical seat")
	check(d.track.vehicle.axles.size() <= 2, "Rival axles survived")
	d.action("solo")
	check(d.number == 16 and d.track.vehicle.axles.size() == 1, "Practice car")
	viewer.queue_free()
	await process_frame
	await process_frame
	print("Single Race • %d seats • %d checks • %d failures" % [seats, checks, failures])
	quit(int(failures > 0))
