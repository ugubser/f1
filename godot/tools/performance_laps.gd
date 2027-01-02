extends SceneTree
## Offline measurements for the garage and the timed sessions. Drive all
## chassis with identical controls through the actual physics and lap gates.
## --write replaces the reference book only after every lap succeeds.
const Catalog = preload("res://drive/catalog.gd")
const Car = preload("res://drive/car.gd")
const CarSpec = preload("res://drive/racing/performance.gd")
const FILE := "res://art/performance_laps.json"
var count := 0
var failures := 0


func _initialize():
	var write := "--write" in OS.get_cmdline_user_args()
	var book := {}
	if not write:
		book = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	for id in Catalog.entries:
		var survey := Catalog.Venues.survey(id)
		var path := PackedVector3Array()
		for point in survey.path:
			path.append(Vector3(point[0], point[1], point[2]))
		var track := Catalog.create(id, Catalog.Road.new(path, survey.pit, survey))
		var car := Car.new(track)
		car.assist.steering = 2
		car.monitor_practice()
		var measured := {}
		# Record the three cumulative crossings for the equal-car timing
		# baseline. Timing scales these to each entrant's target lap.
		var baseline := []
		for compound in ["MEDIUM", "SOFT"]:
			var levels := []
			for braking in [2, 1]:
				measure(car, compound, braking)
				levels.append(Array(car.lap.last_splits))
			baseline.append(levels)
		if not write:
			var ref: Array = book.get(str(id), {}).get("equal", [])
			if ref.size() != 2:
				failures += 1
				push_error("Missing equal-car reference %d" % id)
			else:
				for c in 2:
					for level in 2:
						for i in baseline[c][level].size():
							if absi(int(ref[c][level][i]) - baseline[c][level][i]) > 35:
								failures += 1
								push_error("Different sector %d %d %d %d" % [id, c, level, i])
		for frame in track.roster.teams:
			car.tune = CarSpec.new(id, frame, CarSpec.Mode.TEAMS)
			var times := []
			for compound in ["MEDIUM", "SOFT"]:
				for braking in [2, 1]:
					times.append(measure(car, compound, braking))
			measured[frame] = times
			if not write:
				var saved: Array = book.get(str(id), {}).get(frame, [])
				for index in times.size():
					if index >= saved.size() or absi(int(saved[index]) - times[index]) > 35:
						failures += 1
						push_error("Different lap %d %s %d" % [id, frame, index])
		if measured.size() != 10:
			failures += 1
		measured.equal = baseline
		book[str(id)] = measured
		print("%s • %d teams • %d laps" % [track.title, track.roster.teams.size(), count])
	if write and not failures:
		var out := FileAccess.open(FILE, FileAccess.WRITE)
		if not out or not out.store_string(JSON.stringify(book, "  ") + "\n"):
			failures += 1
	print("Performance laps • %d laps • %d failures" % [count, failures])
	quit(int(failures > 0))


func measure(car: Car, compound: String, braking: int) -> int:
	car.assist.braking = braking
	car.flying_start()
	car.practice_set.fit(compound, true)
	car.tyres.condition = car.practice_set.peak_grip
	for frame in 2400:
		if car.lap.number > 1 or car.stopped:
			break
		car.advance(.1, Vector3.UP)
	count += 1
	if not car.lap.last_valid or car.lap.last_splits.size() != 3:
		failures += 1
		push_error(
			"Invalid lap %s %s %s %d" % [car.track.title, car.tune.chassis, compound, braking]
		)
		return 0
	return car.lap.last_splits[2]
