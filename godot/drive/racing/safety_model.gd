extends Node3D
## The light bar, high stop lamp and four independent wheels follow the
## fixed-step escort. No collision body or replay driver is added here.
const Kit = preload("res://art/monza/SafetyCar.glb")
const Escort = preload("res://drive/racing/escort.gd")
var wheels: Array[MeshInstance3D] = []
var marker: Array[StandardMaterial3D] = []
var stop: StandardMaterial3D
var glow := OmniLight3D.new()


func _init():
	name = "SafetyCar"
	visible = false
	var body := Kit.instantiate()
	add_child(body)
	var wheel: MeshInstance3D = body.get_node("Wheel")
	for axle in [-1.35, 1.35]:
		for side in [-.867, .867]:
			var part := MeshInstance3D.new()
			part.mesh = wheel.mesh
			part.position = Vector3(axle, .355, side)
			wheels.append(part)
			add_child(part)
	wheel.free()
	for node in ["AmberL", "AmberR", "Brake"]:
		var lamp: MeshInstance3D = body.get_node(node)
		var material := StandardMaterial3D.new()
		material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		lamp.material_override = material
		if node == "Brake":
			stop = material
		else:
			marker.append(material)
	var lettering: MeshInstance3D = body.get_node("Livery")
	var ink := StandardMaterial3D.new()
	ink.cull_mode = BaseMaterial3D.CULL_DISABLED
	ink.albedo_color = Color("f1f5fc")
	lettering.material_override = ink
	glow.position = Vector3(-.29, 1.57, 0.)
	glow.light_color = Color("ff9b12")
	glow.omni_range = 2.3
	glow.shadow_enabled = false
	add_child(glow)


func show_car(car: Escort, time: float):
	visible = car.visible
	if not visible:
		return
	transform = car.pose()
	for part in wheels:
		part.rotation.z = -fmod(car.travel / .355, TAU)
	var pulse := int(time * 12.) % 8
	for i in 2:
		var on := car.flash and (pulse == 4 * i or pulse == 4 * i + 2)
		marker[i].albedo_color = Color(5., 1.05, .006) if on else Color("803810")
	glow.visible = car.flash and pulse % 2 == 0
	glow.position.z = -.36 if pulse < 4 else .36
	glow.light_energy = 1.7
	stop.albedo_color = Color(4., .008, .004) if car.braking else Color("cb1734")
