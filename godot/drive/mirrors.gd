extends SubViewport
## Both mirror layouts sample the same rear-facing render of the Drive world.
## A paused camera sheet needs a new image only when the shot changes.
const Rig = preload("res://drive/driver_camera.gd")
const WIDTH := 768
const HEIGHT := 144
const PERIOD := 1. / 30.
var eye := Camera3D.new()
var last := -1.


func _init():
	name = "RearView"
	size = Vector2i(WIDTH, HEIGHT)
	gui_disable_input = true
	handle_input_locally = false
	render_target_update_mode = UPDATE_DISABLED
	positional_shadow_atlas_size = 0
	mesh_lod_threshold = 3.
	eye.keep_aspect = Camera3D.KEEP_WIDTH
	eye.fov = Rig.REAR_LENS
	eye.near = .08
	eye.far = 350.
	add_child(eye)


func stop():
	render_target_update_mode = UPDATE_DISABLED
	last = -1.


func refresh(body: Transform3D, time: float, force: bool):
	if not force and time >= last and time - last < PERIOD - .00001:
		return
	last = time
	Rig.rear(eye, body)
	render_target_update_mode = UPDATE_ONCE


func draw(ui, split: bool, top: float, lights := false):
	var mid: float = ui.size.x * .5
	if split:
		# Modest overlap at the centre means a car directly behind us stays
		# visible in both mirrors. Both images retain the same angular scale.
		var width := 156. if lights else 236.
		var space := 374. if lights else (482. if ui.view.views.editing else 430.)
		for side in [-1, 1]:
			var x: float = mid + side * minf(mid - space, 320.) - width * .5
			var start := 352. if side < 0 else 0.
			window(
				ui,
				Rect2(x, top, width, roundf(width * HEIGHT / 416.)),
				Rect2(start, 0, 416, HEIGHT)
			)
	else:
		window(ui, Rect2(mid - 224., top, 448, 84), Rect2(0, 0, WIDTH, HEIGHT))


func window(ui, rect: Rect2, source: Rect2):
	ui.box(rect.grow(5), ui.DARK, 9)
	ui.draw_rect(rect.grow(1), Color("8191a3"))
	# A camera looking backwards projects the driver's right on screen left.
	# Reflect U here only. Holding rear look is an actual turn of the head.
	ui.draw_set_transform(Vector2(rect.end.x, rect.position.y), 0., Vector2(-1., 1.))
	ui.draw_texture_rect_region(get_texture(), Rect2(Vector2.ZERO, rect.size), source)
	ui.draw_set_transform(Vector2.ZERO, 0., Vector2.ONE)
	if not ui.view.views.editing:
		ui.button("mirror_left" if rect.end.x < ui.size.x * .5 else "mirrors", rect)
