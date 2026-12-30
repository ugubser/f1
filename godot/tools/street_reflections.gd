extends SceneTree
## Filter four square renders into a low-resolution upper hemisphere.
## Each 256-row column stores a complete set of 32-pixel panoramas.
## A second column doubles the spatial sampling without exceeding 8192.
const ROWS := 256
const WIDTH := 256
const HEIGHT := 32
const SIZE := 256
var viewport: SubViewport
var camera: Camera3D
var atlas: Image
var pixels := PackedVector2Array()
var masked := 0


func scene(circuit: int, columns: int):
	if DisplayServer.get_name() == "headless":
		push_error("Skyline capture requires a graphics driver")
		quit(1)
		return null
	var viewer = preload("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	if viewer.race.circuit != circuit:
		viewer.load_city(circuit)
	viewer.set_quality(3)
	viewer.env.ssr_enabled = false
	viewer.env.glow_enabled = false
	viewer.scenery.present(0.)
	atlas = Image.create_empty(WIDTH * columns, HEIGHT * ROWS, false, Image.FORMAT_RGBA8)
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
	return viewer


func expose(mat: ShaderMaterial = null, power := 0.) -> Image:
	if mat:
		mat.set_shader_parameter("sphere_power", power)
	viewport.render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	return viewport.get_texture().get_image()


func record(row: int, side: int, base: Image, lit: Image = null):
	var col := floori(float(row) / ROWS)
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
			atlas.set_pixel(
				col * WIDTH + side * (WIDTH / 4) + x, (row % ROWS) * HEIGHT + y, color / 9.
			)
