extends RefCounted
## Navigation inside Start → Campaign. Drafts and the championship on
## screen can belong to a different slot from the car paused on track.
const Saves = preload("res://drive/campaign/saves.gd")
const Championship = Saves.Championship
const Calendar = Saves.Calendar
const SingleRace = Saves.SingleRace
const FIELDS := ["driver", "weekends", "distance", "pace", "rules", "weather", "performance"]
const PAGES := {
	"slots": "Saved seasons",
	"new": "New season",
	"hub": "Season overview",
	"drivers": "Driver standings",
	"teams": "Constructor standings",
	"scoring": "Championship points",
	"race": "Race result",
	"replace": "Replace season",
	"leave": "Leave session"
}
var store: Saves
var screen := ""
var slot := -1
var season: Championship
var draft: Championship
var field := ""
var round_index := -1
var message := ""
var pending := ""
var previous_table := ""


func open(menu, drive, position := -1):
	store = drive.campaigns
	menu.page = "campaign"
	message = ""
	if position >= 0 and store.slots[position]:
		slot = position
		hub(menu, drive)
	elif store.latest() < 0 and store.notices.count("") == Saves.COUNT:
		create(menu, drive, 0)
	else:
		slots(menu, drive, store.latest())
	menu.redraw(drive)


func show(menu, page: String, keys: Array, selected := ""):
	screen = page
	menu.actions = keys
	menu.focus = selected if selected in keys else keys[0]


func slots(menu, drive, selected: int):
	var keys := []
	for i in Saves.COUNT:
		var saved := store.slots[i]
		if saved or not store.notices[i]:
			keys.append("slot/%d" % i)
		if saved and (saved != drive.championship or drive.finished):
			keys.append("replace/%d" % i)
	keys.append("back")
	show(menu, "slots", keys, "slot/%d" % selected)


func create(menu, drive, position: int):
	slot = position
	draft = Championship.new(store.calendar, slot)
	if store.calendar.drivers.has(drive.number):
		draft.player = drive.number
	setup(menu, "driver")


func setup(menu, selected: String):
	var roster := store.calendar.lineup(0, draft.player)
	menu.draft = SingleRace.new(roster, draft.player)
	menu.draft.weather = draft.sky(0)
	menu.draft.performance = draft.performance
	menu.draft.pace = draft.pace
	menu.preview()
	show(menu, "new", FIELDS + ["create", "back"], selected)


func choices(menu, key: String) -> Array:
	if key == "driver":
		return store.calendar.numbers
	if key == "weekends":
		return [0, 1]
	if key == "weather":
		return range(Championship.MIXED + 1)
	return menu.choices(key)


func value(key: String) -> int:
	return draft.player if key == "driver" else int(draft.get(key))


func label(menu, key: String, option: int) -> String:
	if key == "driver":
		return store.calendar.drivers[option].name
	if key == "weekends":
		return "Race weekends" if option else "Grands Prix only"
	if key == "distance" and option == 3:
		return "Full distance"
	if key == "weather" and option == Championship.MIXED:
		return "Mixed calendar"
	return menu.label(key, option)


func pick(menu, key: String):
	field = key
	var keys := choices(menu, key).map(func(n): return "pick/%d" % n)
	keys.append("back")
	show(menu, "picker", keys, "pick/%d" % value(field))


func assign(menu, key: String, option: int):
	if key == "weekends":
		draft.weekends = bool(option)
	else:
		draft.set("player" if key == "driver" else key, option)
	setup(menu, key)


func cycle(menu, key: String, step: int):
	var options := choices(menu, key)
	assign(menu, key, options[posmod(options.find(value(key)) + step, options.size())])


func save(menu, drive):
	var replace := store.slots[slot] != null
	if replace and screen != "replace":
		show(menu, "replace", ["back", "overwrite"])
	elif store.create(slot, draft.options(), replace):
		hub(menu, drive)
	else:
		message = store.message
		setup(menu, "create")


func active(drive) -> bool:
	return drive.championship == season and not drive.finished


func hub(menu, drive, selected := ""):
	season = store.slots[slot]
	var keys := []
	if not season.finished:
		menu.cache_route(Calendar.SESSIONS[season.next])
		keys.append("grid")
		if not season.weekends and (not active(drive) or drive.warmup or not drive.started):
			keys.append("warmup")
	keys.append_array(["drivers", "teams"])
	for i in season.next:
		keys.append("race/%d" % i)
	keys.append("back")
	show(menu, "hub", keys, selected)


func launch(menu, drive, key: String):
	if season.current:
		menu.weekend.open(menu, drive, season.current, season, season.next)
		return
	var warmup := key == "warmup"
	if active(drive) and (drive.warmup != null) == warmup:
		menu.close(drive)
		return
	if menu.editing and not active(drive) and screen != "leave":
		pending = key
		show(menu, "leave", ["back", "leave"])
		return
	var plan := store.plan(season)
	if not plan:
		message = "This season has changed. Select a save to continue."
		slots(menu, drive, slot)
		return
	menu.close(drive)
	drive.prepare_race(plan, warmup)


func back(menu, drive):
	match screen:
		"slots":
			menu.draft = drive.race_choices(true)
			menu.preview()
			menu.home()
			menu.focus = "campaign"
		"hub", "new":
			slots(menu, drive, slot)
		"picker":
			setup(menu, field)
		"replace":
			setup(menu, "create")
		"leave":
			hub(menu, drive, pending)
		"drivers", "teams":
			hub(menu, drive, screen)
		"scoring":
			show_table(menu, previous_table)
			menu.focus = "scoring"
		"race":
			hub(menu, drive, "race/%d" % round_index)


func action(menu, drive, key: String):
	if key == "select":
		key = menu.focus
	if key in ["previous", "next"]:
		menu.move(1 if key == "next" else -1)
		return
	if key in ["left", "right"]:
		var step := 1 if key == "right" else -1
		if screen == "new" and menu.focus in FIELDS:
			cycle(menu, menu.focus, step)
		elif screen == "picker" and field == "driver" and menu.focus != "back":
			var n := store.calendar.numbers.size()
			var rows := ceili(n / 2.)
			var i: int = menu.actions.find(menu.focus)
			menu.focus = menu.actions[mini(n - 1, i + rows) if i < rows else i - rows]
		elif screen in ["drivers", "teams"]:
			show_table(menu, "drivers" if screen == "teams" else "teams")
		elif screen == "race":
			result(menu, posmod(round_index + step, season.next))
		else:
			menu.move(step)
		return
	message = ""
	if key == "back":
		back(menu, drive)
	elif screen == "new" and key.begins_with("value/") and key.get_slice("/", 1) in FIELDS:
		pick(menu, key.get_slice("/", 1))
	elif screen == "new" and key.get_slice("/", 0) in ["inc", "dec"]:
		var target := key.get_slice("/", 1)
		if target in FIELDS:
			cycle(menu, target, 1 if key.begins_with("inc/") else -1)
	elif key in menu.actions:
		var index := int(key.get_slice("/", 1))
		match key.get_slice("/", 0):
			"slot", "replace":
				if key.begins_with("replace/") or not store.slots[index]:
					create(menu, drive, index)
				else:
					slot = index
					hub(menu, drive)
			"pick":
				assign(menu, field, index)
			"create", "overwrite":
				save(menu, drive)
			"grid", "warmup", "leave":
				launch(menu, drive, pending if key == "leave" else key)
			"drivers", "teams":
				show_table(menu, key)
			"scoring":
				previous_table = screen
				show(menu, "scoring", ["back"])
			"race":
				if season.weekends:
					menu.weekend.open(menu, drive, season.meetings[index], season, index)
				else:
					result(menu, index)
			_:
				if key in FIELDS:
					pick(menu, key)


func show_table(menu, which: String):
	show(menu, which, ["back", "teams" if which == "drivers" else "drivers", "scoring"])


func result(menu, index: int):
	round_index = index
	var keys := ["back"]
	if season.next > 1:
		keys.append("race/%d" % posmod(index - 1, season.next))
	if season.next > 2:
		keys.append("race/%d" % posmod(index + 1, season.next))
	show(menu, "race", keys)
