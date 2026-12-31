extends "res://tools/street_reflections.gd"
## Bake the overcast city from the road, without cars or wet reflections.
## Pass the slug after -- (baku or miami). Each circuit owns its own atlas.
const Venues = preload("res://venues.gd")
const Surface = preload("res://visuals/surface.gd")
const Weather = preload("res://drive/racing/weather.gd")
const Atmosphere = preload("res://drive/racing/weather_view.gd")
const COUNT := ROWS * 2


func _initialize():
	var args := OS.get_cmdline_user_args()
	if args.size() == 1:
		for id in Surface.DAYLIGHT_PROBES:
			if Venues.RACES[id].slug == args[0]:
				run.call_deferred(id)
				return
	push_error("Supply a supported circuit slug after --")
	quit(1)


func run(id: int):
	var viewer = await scene(id, 2)
	if not viewer:
		return
	# Borrow the Interactive sky without an event, water grid or rain volume.
	var air := Atmosphere.new()
	viewer.add_child(air)
	var conditions := Weather.new(Weather.Mode.DRY, 1, PackedFloat32Array())
	conditions.cloud = .96
	conditions.fog = .18
	conditions.rain = .46
	air.prepare(viewer, conditions)
	air.atmosphere()
	await expose()
	for row in COUNT:
		var station := roundi(float(row) / COUNT * viewer.path.size())
		camera.position = viewer.race.road.line[station] + Vector3.UP * .38
		for side in 4:
			camera.rotation.y = -side * PI / 2.
			record(row, side, await expose())
		if row % 32 == 0:
			print("Panoramas ", row, " / ", COUNT)
	air.close()
	atlas.convert(Image.FORMAT_RGB8)
	var result := atlas.save_png(Venues.directory(id) + "skyline.png")
	print(Venues.RACES[id].title, " skyline · ", COUNT, " panoramas")
	viewer.queue_free()
	viewport.queue_free()
	await process_frame
	quit(int(result != OK))
