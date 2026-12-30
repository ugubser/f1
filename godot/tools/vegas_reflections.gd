extends "res://tools/street_reflections.gd"
## Render the upper hemisphere of the existing Vegas scene along the road.
## The moving LED display is excluded from RGB. Alpha is its occlusion mask.
const COUNT := ROWS
const SPHERE := Vector3(-77., 36.2, -1262.)
const OUTPUT := "res://art/vegas/skyline.png"


func _initialize():
	run.call_deferred()


func run():
	var viewer = await scene(preload("res://venues.gd").VEGAS, 1)
	if not viewer:
		return
	var shader: ShaderMaterial
	for item in viewer.city.get_children():
		if item.name.begins_with("Boulevard"):
			shader = item.material_override
			break
	await expose(shader, 0.)
	for row in COUNT:
		var station := roundi(float(row) / COUNT * viewer.path.size())
		camera.position = viewer.race.road.line[station] + Vector3.UP * .58
		var nearby := camera.position.distance_to(SPHERE) < 1050.
		for side in 4:
			camera.rotation.y = -side * PI / 2.
			var base := await expose(shader, 0.)
			var lit: Image
			if nearby:
				lit = await expose(shader, 8.)
			record(row, side, base, lit)
		if row % 32 == 0:
			print("Panoramas ", row, " / ", COUNT, " · masked ", masked)
	if masked < 1000 or not atlas.detect_alpha():
		push_error("Failed to isolate the Sphere")
		quit(1)
		return
	var result := atlas.save_png(OUTPUT)
	print("Vegas skyline · ", COUNT, " panoramas, ", masked, " visible globe texels")
	viewer.queue_free()
	viewport.queue_free()
	await process_frame
	quit(int(result != OK))
