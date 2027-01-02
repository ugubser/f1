extends Node3D
## Match the lens centres on each baked signal bridge.
## The original lenses stay dark when each temporary pair goes out.
const Track = preload("res://drive/track.gd")
var lit := 0


func _init(track: Track):
	name = "StartSignals"
	var street := track.id == Track.Venues.MONACO
	var axis := track.direction(track.gantry)
	var forward := Vector3(axis.x, 0., axis.y)
	var right := forward.cross(Vector3.UP)
	var base := track.road.line[track.gantry]
	var c := base - forward * (2.465 if street else .545) + Vector3.UP * track.gantry_height
	var lens := CylinderMesh.new()
	lens.top_radius = .194 if street else .171
	lens.bottom_radius = lens.top_radius
	lens.height = .016
	lens.radial_segments = 16
	var red := StandardMaterial3D.new()
	red.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	# At the front of Monaco's grid the bridge is much closer to
	# the lens. Leave dark gaps between the columns even with HDR glow.
	red.albedo_color = Color(1.3 if street else 3.8, .026, .018)
	lens.material = red
	for column in 5:
		var pair := Node3D.new()
		pair.visible = false
		pair.position = c + right * ((column - 2) * (.74 if street else track.gantry_pitch) + track.gantry_shift)
		add_child(pair)
		for row in 2:
			var lamp := MeshInstance3D.new()
			lamp.mesh = lens
			lamp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			lamp.basis = Basis(right, forward, Vector3.UP)
			lamp.position = Vector3.UP * (row * (.58 if street else .456))
			pair.add_child(lamp)


func display(count: int):
	if lit == count:
		return
	lit = count
	for i in 5:
		get_child(i).visible = i < lit
