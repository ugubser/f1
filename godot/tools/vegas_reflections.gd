extends SceneTree
## Render the upper hemisphere of the existing Vegas scene along the road.
## The moving LED display is excluded from RGB. Alpha is its occlusion mask.
## Use a graphics driver and the regular 2024 tour without any replay cars.
const COUNT := 256
const WIDTH := 256
const HEIGHT := 32
const SIZE := 256
const SPHERE := Vector3(-77., 36.2, -1262.)
const OUTPUT := "res://art/vegas/skyline.png"
var viewport: SubViewport
var camera: Camera3D
var atlas := Image.create_empty(WIDTH, HEIGHT * COUNT, false, Image.FORMAT_RGBA8)
var pixels := PackedVector2Array()
var masked := 0


func _initialize():
	run.call_deferred()


func expose(mat: ShaderMaterial, power: float) -> Image:
	mat.set_shader_parameter("sphere_power", power)
	viewport.render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	return viewport.get_texture().get_image()


func record(row: int, side: int, base: Image, lit: Image):
	for y in HEIGHT:
		for x in WIDTH / 4:
			var p := pixels[y * (WIDTH / 4) + x]
			var color := Color(0, 0, 0, 0)
			# Prefilter a small solid angle. Fine breakup comes from the wet
			# material, not the seams between views or a single pixel lamp.
			for j in 3:
				for i in 3:
					var u := clampi(roundi(p.x + (i - 1) * 1.35), 0, SIZE - 1)
					var v := clampi(roundi(p.y + (j - 1) * .94), 0, SIZE - 1)
					var src := base.get_pixel(u, v)
					src.a = 1.
					if lit:
						var d := lit.get_pixel(u, v) - src
						src.a -= smoothstep(.13, .66, maxf(d.r, maxf(d.g, d.b)))
					color += src
			if color.a < 4.5:
				masked += 1
			atlas.set_pixel(side * (WIDTH / 4) + x, row * HEIGHT + y, color / 9.)


func run():
	if DisplayServer.get_name() == "headless":
		push_error("Skyline capture requires a graphics driver")
		quit(1)
		return
	var viewer = preload("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	if viewer.race.circuit != viewer.Venues.VEGAS:
		viewer.load_city(viewer.Venues.VEGAS)
	viewer.set_quality(3)
	viewer.env.ssr_enabled = false
	viewer.env.glow_enabled = false
	viewer.scenery.present(0.)
	var shader: ShaderMaterial
	for item in viewer.city.get_children():
		if item.name.begins_with("Boulevard"):
			shader = item.material_override
			break
	viewport = SubViewport.new()
	viewport.size = Vector2i(SIZE, SIZE)
	viewport.world_3d = viewer.get_world_3d()
	camera = Camera3D.new()
	camera.fov = 90.
	camera.far = 2200.
	root.add_child(viewport)
	viewport.add_child(camera)
	camera.current = true
	for y in HEIGHT:
		var slope := .68 * (y + .5) / HEIGHT
		for x in WIDTH / 4:
			var angle := ((x + .5) * 4. / WIDTH - .5) * PI / 2.
			pixels.append(
				Vector2(1. + tan(angle), 1. - slope / cos(angle)) * (.5 * SIZE) - Vector2.ONE * .5
			)
	await process_frame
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
