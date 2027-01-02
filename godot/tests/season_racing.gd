extends "street_racing.gd"
## Run a chosen round with the actual assists and 120 Hz field, including
## the garages and time lost in the pit lane. No position injection.
const Grid = preload("res://drive/weekend/grid.gd")


func _initialize():
	var args := OS.get_cmdline_user_args()
	var study := args[0] if args else "Bahrain"
	var id := 0
	for key in Catalog.entries:
		if Catalog.entries[key].study == study:
			id = key
	if not id:
		push_error("Unknown Drive circuit " + study)
		quit(1)
		return
	watch_traffic = true
	var survey := V.survey(id)
	var path := PackedVector3Array()
	for p in survey.path:
		path.append(Vector3(p[0], p[1], p[2]))
	track = Catalog.create(id, Road.new(path, survey.pit, survey))
	car = Car.new(track)
	car.assist.steering = 2
	car.assist.braking = 2
	var number := int(args[4]) if args.size() > 4 else 16
	sim = Race.new(car, number)
	var laps := int(args[1]) if args.size() > 1 else 3
	var level := int(args[2]) if args.size() > 2 else 0
	var sky := int(args[3]) if args.size() > 3 else MODE.DRY
	print(study, " #", number, " • ", track.full_laps, " race laps")
	if laps == 3 and args.size() == 1:
		race(3, 0, 1)
	else:
		distance_test(laps if laps else track.full_laps, level, sky, roundi(track.full_laps * .42))
	if id == V.SPIELBERG and args.size() == 1:
		sprint_queue()
	print("%s • %d checks • %d failures" % [study, checks, failures])
	quit(int(failures > 0))


func sprint_queue():
	# This grid came from the Equal cars campaign after Albon drove SQ1–SQ3.
	# He catches the field from the pit lane at over 260 km/h before Remus.
	var order := [1, 31, 77, 4, 63, 14, 27, 22, 55, 10, 3, 20, 18, 2, 16, 81, 44, 24, 11, 23]
	track.roster = Grid.assemble(track.roster, order, 1)
	car = Car.new(track)
	car.assist.steering = 2
	car.assist.braking = 2
	sim = Race.new(car, 23, 1)
	sim.select_performance(Race.CarSpec.Mode.EQUAL)
	sim.course.set_level(car, 0)
	check(sim.sprint and sim.player.row.queued, "Expected Albon to start from the pit lane")
	var input := Vector3.UP
	for step in 1800:
		if car.stopped or sim.player.row.done:
			break
		input.z = brake_for_traffic()
		sim.advance(.1, input, false)
	check(sim.player.row.done and not car.stopped, "Albon did not finish the Sprint")
	check(not sim.contact.count, "Caught the queue too late at Spielberg")
