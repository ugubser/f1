extends RefCounted
## Capture the transition itself. Subsequent focus changes, a hotplug or
## a neutral-pedal prompt must never overwrite what actually stopped the run.
const LIMIT := 128 * 1024
var path := ""
var cause := ""
var recent: Array[String] = []
var writable := true


func setup(preferences: String):
	if not preferences:
		return
	path = preferences.get_basename() + "-pauses.log"
	if FileAccess.file_exists(path):
		var f := FileAccess.open(path, FileAccess.READ)
		if f:
			var length := mini(f.get_length(), 2048)
			f.seek_end(-length)
			for line in f.get_buffer(length).get_string_from_utf8().split("\n", false):
				if line.get_slice_count("    ") == 7:
					_remember(line)


func _remember(line: String):
	recent.push_front(line)
	if recent.size() > 3:
		recent.pop_back()


static func mode(d) -> String:
	if d.weekend:
		var stage: String = (
			d.timing.stage if d.timing else ("Sprint" if d.interactive.sim.sprint else "GP")
		)
		return (
			"%s %s #%d"
			% ["R%d" % (d.round_index + 1) if d.championship else "Weekend", stage, d.number]
		)
	if d.championship:
		return "Campaign R%d #%d%s" % [d.round_index + 1, d.number, " warm-up" if d.warmup else ""]
	if d.interactive:
		return "Single Race #%d" % d.number
	if d.warmup:
		return "Warm-up #%d" % d.number
	if d.gp:
		return "Recorded GP"
	if d.trial:
		return "Time trial"
	return "Corner" if d.practice else "Solo"


func record(d, why: String, before_speed := -1.):
	cause = why if why else "Paused"
	var lap: int = d.car.lap.number
	var speed: float = before_speed if before_speed >= 0. else d.car.speed
	var line := (
		"%s    %s    %s    %s    %s    %.2f s    %d km/h"
		% [
			Time.get_datetime_string_from_system(false, true),
			cause,
			d.track.title,
			mode(d),
			"Lap %d" % lap if lap else "Out lap",
			d.car.running_time,
			roundi(speed * 3.6)
		]
	)
	_remember(line)
	if not path:
		return
	var exists := FileAccess.file_exists(path)
	var f := FileAccess.open(path, FileAccess.READ_WRITE if exists else FileAccess.WRITE)
	if f and f.get_length() >= LIMIT:
		f.close()
		f = FileAccess.open(path, FileAccess.WRITE)
	if not f:
		writable = false
		return
	if not exists and OS.get_name() in ["macOS", "Linux"]:
		FileAccess.set_unix_permissions(
			path, FileAccess.UNIX_READ_OWNER | FileAccess.UNIX_WRITE_OWNER
		)
	f.seek_end()
	f.store_line(line)
	f.flush()
	writable = f.get_error() == OK
