extends Node3D
## Match the two lower lenses in each column of Monza's baked signal bridge
## (palazzina.py and workshop.signal_bridge). The original mesh stays dark.
const Monza = preload("res://drive/monza.gd")
const STATION := 282
const HEIGHT := 7.94
var lit := 0


func _init(track: Monza):
	name = "StartSignals"
	var axis := track.direction(STATION)
	var forward := Vector3(axis.x, 0., axis.y)
	var right := forward.cross(Vector3.UP)
	var c := track.road.line[STATION] - forward * .545 + Vector3.UP * (HEIGHT - 1.01 - .704)
	var lens := CylinderMesh.new()
	lens.top_radius = .171
	lens.bottom_radius = .171
	lens.height = .016
	lens.radial_segments = 16
	var red := StandardMaterial3D.new()
	red.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	red.albedo_color = Color(3.8, .026, .018)
	lens.material = red
	for column in 5:
		var pair := Node3D.new()
		pair.visible = false
		pair.position = c + right * ((column - 2) * .76)
		add_child(pair)
		for row in 2:
			var lamp := MeshInstance3D.new()
			lamp.mesh = lens
			lamp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			lamp.basis = Basis(right, forward, Vector3.UP)
			lamp.position = Vector3.UP * (row * .456)
			pair.add_child(lamp)


func display(count: int):
	if lit == count:
		return
	lit = count
	for i in 5:
		get_child(i).visible = i < lit
