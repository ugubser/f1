extends Node3D
## One local bay for #16. Everything, including the lifting of the car,
## is evaluated from a pit visit and the fixed simulation clock.
const Kit = preload("res://art/monza/PitKit.glb")
const Pit = preload("res://drive/racing/player_pit.gd")
const Team = preload("res://drive/racing/wheel_team.gd")
const Mechanic = preload("res://drive/racing/mechanic.gd")
const CameraRig = preload("res://drive/driver_camera.gd")
var teams: Array[Team] = []
var operators: Array[Mechanic] = []
var jacks: Array[MeshInstance3D] = []
var red: MeshInstance3D
var green: MeshInstance3D
var visit: Pit.Visit
var closeup := false
var camera_side := -1.
var lift := 0.
var age := -2.


func _init(pit: Pit, model: MeshInstance3D):
	name = "FerrariBox"
	visible = false
	var course := pit.course
	var j := int(pit.driver.box)
	camera_side = -signf(course.track.service_offset)
	var axis := course.track.pit_path.axis_at(j)
	var forward := Vector3(axis.x, 0., axis.y)
	var right := forward.cross(Vector3.UP)
	var surface := course.track.road.line[course.length + j] + right * course.track.service_offset
	var vehicle := course.track.vehicle
	var height := vehicle.surface_distance(surface + Vector3.UP * .5, Vector3.DOWN)
	if height < INF:
		surface.y += .5 - height
	transform = Transform3D(Basis(forward, Vector3.UP, right), surface)
	var library := Kit.instantiate()
	var kit := {}
	for piece in library.get_children():
		kit[str(piece.name)] = piece.mesh
	library.free()
	for axle in vehicle.axles[model]:
		var team := Team.new(kit, axle, teams.size())
		teams.append(team)
		add_child(team)
	for side in 2:
		var worker := Mechanic.new(kit)
		operators.append(worker)
		jacks.append(worker.part("Jack"))
		add_child(worker)
	build_station()


func piece(geometry: PrimitiveMesh, p: Vector3, color: Color, lit := false) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	if lit:
		material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	geometry.material = material
	instance.mesh = geometry
	instance.position = p
	add_child(instance)
	return instance


func beam(p: Vector3, size: Vector3, color: Color) -> MeshInstance3D:
	var block := BoxMesh.new()
	block.size = size
	return piece(block, p, color)


func lamp(z: float, color: Color) -> MeshInstance3D:
	var lens := CylinderMesh.new()
	lens.height = .04
	lens.top_radius = .158
	lens.bottom_radius = .158
	var bulb := piece(lens, Vector3(3.38, 2.02, z), color, true)
	bulb.rotation.z = PI * .5
	return bulb


func build_station():
	var carbon := Color("151b22")
	var gold := Color("ffcd2a")
	# Mount the release light on the garage side so its post never
	# comes between the pit camera and the front tyre crew.
	var garage := -camera_side
	var post := beam(Vector3(3.46, 1.12, 2.72 * garage), Vector3(.11, 2.24, .11), carbon)
	post.name = "ReleasePost"
	beam(Vector3(3.46, 2.23, 1.32 * garage), Vector3(.10, .095, 2.91), carbon)
	beam(Vector3(3.46, 2.02, 0.), Vector3(.14, .46, .93), carbon)
	for side in [-1, 1]:
		beam(Vector3(3.46, 2.03, side * .47), Vector3(.14, .436, .02), gold)
		beam(Vector3(side * 1.79, .009, 0.), Vector3(.092, .008, 2.62), gold)
		beam(Vector3(0., .009, side * 1.105), Vector3(5.76, .008, .05), Color.WHITE)
		beam(Vector3(side * 2.77, .009, 0.), Vector3(.28, .008, .064), gold)
	red = lamp(.223, Color(4., .019, .01))
	green = lamp(-.223, Color(.018, 3.1, .39))


func clear():
	visible = false
	closeup = false
	lift = 0.
	age = -2.
	visit = null
	for team in teams:
		team.wheel.visible = true


func preview(away: bool):
	# The camera editor borrows the player model to test other positions.
	# A bookmarked corner must still show a complete car during service.
	if visit and visible == away:
		visible = not away
		for team in teams:
			team.wheel.visible = away or not team.old.visible or visit.fitted


func animate(pit: Pit):
	var offset := pit.index - pit.driver.box
	if not pit.in_lane or offset < -220. or offset > 138.:
		if visible:
			clear()
		return
	visible = true
	if visit != pit.visit:
		visit = pit.visit
		for team in teams:
			team.prepare(visit.arrival, visit.departure)
	closeup = offset >= -4.7 and offset < 4.2
	var go := pit.clear_to_go
	green.visible = go
	red.visible = not go
	var t := -sqrt(maxf(0., -offset) / 4.5)
	if visit.work_time > 0.:
		t = pit.car.running_time - visit.work_time
	elif pit.driver.row.ruling.outstanding:
		t = -1.
	t = clampf(t, -1., 3.)
	if t == age:
		return
	age = t
	lift = .068 * smoothstep(.05, .22, t) * (1. - smoothstep(2.18, 2.39, t))
	for team in teams:
		team.pose(t, lift, visit.fitted)
	for i in 2:
		jack(i, t)


func jack(i: int, t: float):
	var direction := Vector3.RIGHT if i == 0 else Vector3.LEFT
	var amount := smoothstep(-.64 if i == 0 else -.16, .08, t) * (1. - smoothstep(2.35, 2.72, t))
	var inward := 1. - amount
	var origin := direction * (2.69 + .26 * inward) + Vector3.BACK * inward * 1.49
	origin.y = .013 + lift * .3
	var tool := jacks[i]
	tool.transform = Transform3D(Mechanic.facing(direction), origin)
	var hip := origin + direction * 1.32
	hip.y = .823 + .052 * inward
	operators[i].pose(
		hip,
		-direction,
		.53,
		tool.transform * Vector3(.82, .986, .18),
		tool.transform * Vector3(.82, .986, -.18)
	)


func frame(camera: Camera3D, aspect: float):
	camera.fov = CameraRig.lens(45., aspect)
	camera.position = transform * Vector3(5.12, 3.11, 6.68 * camera_side)
	camera.look_at(transform * Vector3(0., .54, .0))
