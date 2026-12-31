extends SubViewport
## A still of the actual driver mesh. Render only when the choice changes.
## The preview has its own world, camera, axles and lighting. No race actor
## or circuit needs to be repositioned, streamed or ticked behind the menu.
const Vehicle = preload("res://replay/vehicle.gd")
const Roster = preload("res://drive/racing/roster.gd")
const Stint = preload("res://drive/racing/stint.gd")
var vehicle: Vehicle
var model: MeshInstance3D
var selected := ""


func setup(road):
	name = "Garage"
	size = Vector2i(1300, 600)
	msaa_3d = Viewport.MSAA_4X
	transparent_bg = true
	world_3d = World3D.new()
	gui_disable_input = true
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	vehicle = Vehicle.new(road, "")
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("d7e6ff")
	environment.ambient_light_energy = .82
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	world_3d.environment = environment
	var camera := Camera3D.new()
	camera.fov = 20.
	add_child(camera)
	camera.look_at_from_position(Vector3(4.45, 2.65, -6.7), Vector3(.16, .49, 0.))
	light(Vector3(3., 7., -4.), Color("fff4e1"), 1.38, true)
	light(Vector3(-4., 3., 4.), Color("c2ddff"), 1.8, false)


func light(at: Vector3, tint: Color, energy: float, shadows: bool):
	var lamp := DirectionalLight3D.new()
	add_child(lamp)
	lamp.light_color = tint
	lamp.light_energy = energy
	lamp.shadow_enabled = shadows
	lamp.directional_shadow_max_distance = 17.
	lamp.look_at_from_position(at, Vector3.ZERO)


func show_car(roster: Roster, number: int, rubber: String):
	var key := "%d/%d/%s" % [roster.id, number, rubber]
	if key == selected:
		return
	selected = key
	if model:
		vehicle.axles.clear()
		vehicle.projections.clear()
		model.free()
		model = null
	if number:
		vehicle.circuit = roster.id
		model = vehicle.make_car(number, roster.drivers[number].chassis, str(number))
		add_child(model)
		var color: Color = Stint.COLORS[rubber]
		model.material_override.set_shader_parameter("compound", color)
		vehicle.animate_wheels(model, 0., 0., 0., color, false)
		for axle in vehicle.axles[model]:
			for piece in axle.pivot.get_children():
				piece.material_override.set_shader_parameter("tread", Stint.pattern(rubber))
	render_target_update_mode = SubViewport.UPDATE_ONCE
