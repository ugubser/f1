extends SceneTree
## Also runs as an external script against the shipping PCK.
const Catalog = preload("res://drive/catalog.gd")
const Venues = preload("res://venues.gd")
const Session = preload("res://drive/session.gd")
const Road = preload("res://replay/road.gd")
const Car = preload("res://drive/car.gd")
const Course = preload("res://drive/racing/course.gd")
const Race = preload("res://drive/racing/race.gd")
const Contact = preload("res://drive/racing/contact.gd")
const Board = preload("res://drive/standings.gd")
var checks := 0
var failures := 0


func check(ok: bool, detail: String):
	checks += 1
	if not ok:
		failures += 1
		push_error(detail)


func _initialize():
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Catalog.SOURCE))
	var seen := {}
	for name in data.studies:
		var row: Dictionary = data.studies[name]
		var id := int(row.session)
		check(not seen.has(id) and Venues.RACES.has(id), name + " session")
		seen[id] = true
		check(Venues.reference_year(id) == row.year, name + " year")
		check(Venues.RACES[id].slug == row.slug, name + " art")
		var survey := Venues.survey(id)
		check(not survey.path.is_empty() and not survey.landmarks.is_empty(), name + " survey")
		if id in Catalog.entries:
			check_course(id, survey)
		elif not Catalog.entries.values().any(func(other): return other.slug == row.slug):
			check(
				Session.launch(["--drive", row.slug]) == Venues.MONZA, name + " stays out of Drive"
			)
	check(seen.size() == Venues.RACES.size(), "Missing survey variant")
	check(data.drive.size() == Catalog.entries.size(), "Duplicate Drive entry")
	check(Catalog.track_id_2020(-1) == 255, "Unassigned SF1000 track")
	check(Session.launch(["--drive"]) == Venues.MONZA, "Default launch")
	print(
		(
			"Verified %d surveys, %d playable, %d checks, %d failures"
			% [seen.size(), Catalog.entries.size(), checks, failures]
		)
	)
	quit(int(failures > 0))


func check_course(id: int, survey: Dictionary):
	var entry: Dictionary = Catalog.entries[id]
	var name: String = entry.label
	check(Session.launch(["--drive", name]) == id, name + " launch from label")
	check(Session.launch(["--drive", entry.slug]) == id, name + " launch from slug")
	var path := PackedVector3Array()
	for p in survey.path:
		path.append(Vector3(p[0], p[1], p[2]))
	var track := Catalog.create(id, Road.new(path, survey.pit, survey))
	var source: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(track.directory + "course.json")
	)
	check(not source.has("draft") and source.session == id, name + " reviewed course")
	check(
		track.length == path.size() and track.turns.size() == survey.landmarks.size(),
		name + " corners"
	)
	var numbered := 14 if id == Venues.HUNGARORING else track.turns.size()
	check(track.event_roster.corners == numbered, name + " numbered turns")
	check(track.sectors.size() == 2 and track.gates[-1] < track.pit_in, name + " gates")
	for i in track.sectors:
		check(i is int and track.gates.has(i), name + " integer sector gate")
	if Venues.RACES[id].has("crossing"):
		crossing_check(track, Venues.RACES[id].crossing)
	var recorded := Board.new(track)
	var local := Course.new(Car.new(track))
	check(recorded.full + recorded.skipped == track.full_laps, name + " race distance")
	check(recorded.course.reference.sessionKey == id, name + " reference lap")
	var size := 19 if id == Venues.MELBOURNE else 20
	check(
		local.slots.size() == size and local.grid[recorded.slot - 1].number == 16, name + " player"
	)
	for i in local.indices:
		check(
			track.on_grid(i) or i >= track.length and i < track.road.line.size(),
			name + " starting position"
		)
	# The measured coordinates can put two cars in contact before
	# the lights change. Test the actual local starting transforms.
	for i in local.slots.size():
		for j in i:
			var a: Transform3D = local.slots[i]
			var b: Transform3D = local.slots[j]
			var delta := a.basis.inverse() * (a.origin - b.origin)
			check(
				absf(delta.x) >= 5.65 or absf(delta.z) > 2.1,
				name + " grid clearance %d / %d" % [j + 1, i + 1]
			)
	var pit := track.pit_path
	check(
		is_equal_approx(pit.progress(pit.stripe), float(track.length - track.pit_in)),
		name + " stripe"
	)
	for i in range(pit.last):
		check(pit.metres[i] < pit.metres[i + 1], name + " pit distance")
	if id == Venues.MONACO:
		check(
			recorded.full == 76 and recorded.withdrawn.size() == 4 and track.full_laps == 78,
			"Monaco restart"
		)
	if id == Venues.MIAMI:
		check(
			is_equal_approx(pit.stripe, 304.179) and track.recorded_slot == 2,
			"Miami start and stripe"
		)


func crossing_check(track, crossing: Vector2i):
	var sim := Race.new(Car.new(track))
	var low := sim.player
	var high := sim.rivals[0]
	var pair: Array[Race.Entry] = [low, high]
	for driver in pair:
		driver.lane = 0.
		driver.speed = 54.
		driver.pit_start = INF
	if crossing.x < track.length:
		low.row.progress = crossing.x
	else:
		low.row.pit = true
		low.pit_start = track.pit_in
		var path = track.pit_path
		low.row.progress = track.pit_in + path.progress(path.distance_at(crossing.x - track.length))
	high.row.progress = crossing.y
	sim.course.sample(low)
	sim.course.sample(high)
	check(low.position.distance_to(high.position) < 1., "Survey decks must cross")
	check(Contact.overlap(low, high) != Vector3.ZERO, "Expected overlap in plan view")
	sim.traffic.plan(pair, 0.)
	check(sim.traffic.pairs.is_empty(), "Collision through the bridge")
	check(low.wake == 0. and high.wake == 0., "Slipstream through the bridge")
	# An ordinary rear-end collision on the upper deck must still be detected.
	low.row.pit = false
	low.pit_start = INF
	low.row.progress = high.row.progress - 3.
	low.lane = 0.
	sim.course.sample(low)
	sim.traffic.plan(pair, 0.)
	check(sim.traffic.pairs.size() == 2, "Lost traffic on same deck")
	check(Contact.overlap(low, high) != Vector3.ZERO, "Lost contact on same deck")
