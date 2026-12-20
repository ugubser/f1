extends Node3D
## Game marshal lights at Monza approach and exit stations. Each face is
## oriented towards approaching traffic and anchored to its surveyed verge.
const Monza = preload("res://drive/monza.gd")
const ControlRoom = preload("res://drive/racing/director.gd")
const PHASE = ControlRoom.Phase
const STATIONS := [
	120,
	530,
	756,
	1025,
	1212,
	1530,
	1810,
	2022,
	2240,
	2406,
	2650,
	2900,
	3150,
	3440,
	3700,
	3910,
	4120,
	4390,
	4710,
	4980,
	5255,
	5520
]
var screens: Array[MeshInstance3D] = []
var labels: Array[Label3D] = []
var dark := material("101924")
var amber := material("ffb514", true)
var green := material("21eb87", true)
var red := material("fa1241", true)
var last := -1


static func material(rgb: String, lit := false) -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(rgb)
	if lit:
		paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return paint


func block(size: Vector3, pos: Vector3) -> MeshInstance3D:
	var box := BoxMesh.new()
	box.size = size
	box.material = dark
	var part := MeshInstance3D.new()
	part.mesh = box
	part.position = pos
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return part


func _init(track: Monza):
	name = "MarshalLights"
	for s in STATIONS:
		var sign_side := (
			-1 if track.surface.left[s].x < track.surface.right[s].x or s < 665 or s > 5440 else 1
		)
		var edge := track.surface.barrier(s, sign_side == 1)
		var forward := track.road.tangent(s).normalized()
		var right := forward.cross(Vector3.UP).normalized()
		var post := Node3D.new()
		post.position = track.road.line[s] + right * ((edge + .09) * sign_side)
		post.basis = Basis(right, -forward.cross(right), -forward)
		post.rotate_object_local(Vector3.UP, -.22 * sign_side)
		add_child(post)
		post.add_child(block(Vector3(.102, 3.2, .09), Vector3(0., 1.60, 0.)))
		var at := Vector3(-.56 * sign_side, 2.82, .109)
		post.add_child(block(Vector3(1.57, 1.065, .16), at))
		var screen := block(Vector3(1.435, .938, .036), at + Vector3.BACK * .097)
		post.add_child(screen)
		screens.append(screen)
		var label := Label3D.new()
		label.font_size = 110
		label.pixel_size = .0059
		label.outline_size = 0
		label.modulate = Color("0b1220")
		label.position = at + Vector3.BACK * .13
		label.visible = false
		post.add_child(label)
		labels.append(label)


func display(control: ControlRoom, time: float):
	var phase := control.phase
	var clear := phase == PHASE.GREEN and time < control.green_until
	var blink := int(time * 4.) % 2 == 0
	var stamp := phase * 4 + int(clear) * 2 + int(blink and phase == PHASE.YELLOW)
	if stamp == last:
		return
	last = stamp
	for i in screens.size():
		var lamp := dark
		var code := ""
		if clear:
			lamp = green
		elif phase in [PHASE.STOPPING, PHASE.RED]:
			lamp = red
		elif control.vsc:
			lamp = amber
			code = "VSC"
		elif control.convoy or phase == PHASE.RESTART:
			lamp = amber
			code = "SC"
		elif blink and control.local(STATIONS[i]):
			lamp = amber
		screens[i].material_override = lamp
		labels[i].visible = not code.is_empty()
		if labels[i].visible:
			labels[i].text = code
