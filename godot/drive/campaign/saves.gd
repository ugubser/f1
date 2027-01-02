extends RefCounted
## Three independent local save slots. Alternate two checked snapshots in
## each slot so a failed write leaves the previous completed round usable.
const Calendar = preload("res://drive/campaign/calendar.gd")
const Championship = preload("res://drive/campaign/championship.gd")
const SingleRace = preload("res://drive/single_race.gd")
const Finish = Championship.Finish
const GP_FORMAT := 1
const WEEKEND_FORMAT := 2
const SIX_ROUND_FORMAT := 3
const FORMAT := 4
const COUNT := 3
const LIMIT := 4 * 1024 * 1024
var calendar := Calendar.new()
var previous_calendar: Calendar
var slots: Array[Championship] = []
var notices := PackedStringArray()
var sides := PackedInt32Array()
var directory := ""
var message := ""


func _init(preferences := ""):
	slots.resize(COUNT)
	notices.resize(COUNT)
	sides.resize(COUNT)
	sides.fill(-1)
	# Tests and the visual study can explicitly request an in-memory profile.
	if preferences:
		directory = preferences.get_basename() + "-campaigns"
		for i in COUNT:
			reload_slot(i)


func reload_slot(slot: int):
	if directory:
		var current := scan(slot)
		slots[slot] = current.season
		notices[slot] = current.notice
		sides[slot] = current.side


func latest() -> int:
	var at := -1
	for i in COUNT:
		if slots[i] and (at == -1 or slots[i].revision > slots[at].revision):
			at = i
	return at


func path(slot: int, side: int) -> String:
	return directory.path_join("season-%d-%s.json" % [slot + 1, "ab"[side]])


func decode(file: String) -> Dictionary:
	var input := FileAccess.open(file, FileAccess.READ)
	if not input or input.get_length() > LIMIT:
		return {}
	var json := JSON.new()
	if json.parse(input.get_as_text()) != OK or not json.data is Dictionary:
		return {}
	var envelope: Dictionary = json.data
	var text = envelope.get("season")
	if (
		not text is String
		or not envelope.get("checksum") is String
		or text.sha256_text() != envelope.checksum
	):
		return {}
	if json.parse(text) != OK or not json.data is Dictionary:
		return {}
	return json.data


static func format_for(data: Dictionary) -> int:
	if data.get("calendar") is Array and data.calendar.size() == Calendar.SESSIONS.size():
		return FORMAT
	if data.has("performance"):
		return SIX_ROUND_FORMAT
	return WEEKEND_FORMAT if data.get("weekends", false) else GP_FORMAT


func restore(data: Dictionary, slot: int) -> Championship:
	if (
		not Finish.equal_id(data.get("format"), format_for(data))
		or not Finish.equal_id(data.get("slot"), slot)
	):
		return null
	if not Finish.integer(data.get("revision"), 1, 9007199254740991):
		return null
	var schedule := calendar
	if data.format < FORMAT:
		if not previous_calendar:
			previous_calendar = Calendar.new(true)
		schedule = previous_calendar
	var season := Championship.new(schedule, slot)
	season.revision = int(data.revision)
	if not season.restore(data):
		return null
	return season


func scan(slot: int) -> Dictionary:
	var active: Championship
	var side := -1
	var damaged := false
	for i in 2:
		var file := path(slot, i)
		if not FileAccess.file_exists(file):
			continue
		var data := decode(file)
		# An earlier release must not roll back a newer campaign just
		# because its backup happens to use a format we can still read.
		if Finish.integer(data.get("format"), FORMAT + 1, 2147483647):
			return {
				"season": null,
				"side": -1,
				"notice": "Newer save format. Open with an updated copy of Drive."
			}
		var season := restore(data, slot)
		if not season:
			damaged = true
		elif not active or season.revision > active.revision:
			active = season
			side = i
	var notice := ""
	if damaged:
		notice = (
			"Recovered a valid save. Check the last result."
			if active
			else "Save unreadable or from another version. Slot protected."
		)
	return {"season": active, "side": side, "notice": notice}


func write_snapshot(season: Championship, side: int) -> bool:
	if DirAccess.make_dir_recursive_absolute(directory) != OK:
		return false
	var file := path(season.slot, side)
	var temp := file + ".%d.tmp" % OS.get_process_id()
	var output := FileAccess.open(temp, FileAccess.WRITE)
	if not output:
		return false
	var data := season.serialize()
	data.format = format_for(data)
	data.slot = season.slot
	data.revision = season.revision
	var text := JSON.stringify(data)
	var payload := JSON.stringify({"season": text, "checksum": text.sha256_text()})
	output.store_string(payload)
	output.flush()
	var written := output.get_error() == OK
	output.close()
	if (
		written
		and restore(decode(temp), season.slot)
		and DirAccess.rename_absolute(temp, file) == OK
	):
		return true
	DirAccess.remove_absolute(temp)
	return false


func publish(season: Championship, creating := false) -> bool:
	var slot := season.slot
	var side := 1 if sides[slot] == 0 else 0
	var current := slots[slot]
	var previous := current.revision if current else 0
	var newest := latest()
	season.revision = 1 if newest < 0 else slots[newest].revision + 1
	if directory:
		var disk := scan(slot)
		if (
			(disk.season.revision if disk.season else 0) != previous
			or (not disk.season and disk.notice)
		):
			message = "This save changed on disk. Reopen Drive to load it."
			return false
		if not write_snapshot(season, side):
			message = "Could not save. Check disk space and write access, then retry."
			return false
		# Seed the backup with the new season too, so a later recovery
		# cannot revive a different driver from a replaced slot.
		if creating:
			write_snapshot(season, 1 - side)
	sides[slot] = side
	notices[slot] = ""
	slots[slot] = season
	message = ""
	return true


func create(slot: int, options: Dictionary, replace := false) -> bool:
	if slot < 0 or slot >= COUNT or (slots[slot] and not replace):
		message = "Choose an empty slot or confirm replacement."
		return false
	var season := Championship.new(calendar, slot)
	var data := season.serialize()
	for key in season.options():
		if key == "performance" and not options.has(key):
			continue
		data[key] = options.get(key, false if key == "weekends" else null)
	if data.weekends:
		data.meetings = [[]]
	if not season.restore(data):
		message = "Check the driver and race settings."
		return false
	return publish(season, true)


func plan(season: Championship) -> SingleRace:
	if season.finished or season != slots[season.slot]:
		return null
	var grid := season.calendar.lineup(season.next, season.player)
	var settings := SingleRace.new(grid, season.player)
	if season.current:
		settings.enter_weekend(season.current)
	else:
		settings.distance = season.distance
		settings.rules = season.rules
		settings.pace = season.pace
		settings.performance = season.performance
		settings.weather = season.sky(season.next)
	settings.championship = season
	settings.round_index = season.next
	return settings


func progress(season: Championship, index: int, action: Dictionary) -> bool:
	if slots[season.slot] != season or not season.current or index != season.next:
		message = "This season has already changed."
		return false
	var data := season.serialize()
	data.meetings[index].append(action)
	var updated := Championship.new(season.calendar, season.slot)
	if not updated.restore(data):
		message = "Could not verify the session. Check the current stage."
		return false
	return publish(updated)


func finish(season: Championship, index: int, sim: Championship.Race) -> bool:
	if slots[season.slot] != season:
		message = "This season has already changed."
		return false
	if sim.sprint and season.current:
		return progress(season, index, season.current.sprint_action(sim))
	var result := season.result(sim, index)
	var updated := Championship.new(season.calendar, season.slot)
	if not result or not updated.restore(season.serialize(result)):
		message = "The full classification is not available."
		return false
	return publish(updated)
