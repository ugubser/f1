extends Node3D
## One gun operator, one mechanic taking off the old wheel and one fitting
## the new wheel. The tyre meshes and shader come from the player's car.
const Mechanic = preload("res://drive/racing/mechanic.gd")
const Stint = preload("res://drive/racing/stint.gd")
var hub: Vector3
var gunner: Mechanic
var removal: Mechanic
var fitter: Mechanic
var gun: MeshInstance3D
var wheel: MeshInstance3D
var old: MeshInstance3D
var fresh: MeshInstance3D
var outward: Vector3
var along: Vector3
var delay: float


func _init(kit: Dictionary, axle: Dictionary, index: int):
	hub = axle.hub
	hub.y = .348
	outward = Vector3.BACK * signf(hub.z)
	along = Vector3.RIGHT * signf(hub.x)
	delay = [0., .045, .085, .065][index]
	wheel = axle.pivot.get_child(0)
	old = copy_wheel()
	fresh = copy_wheel()
	gunner = Mechanic.new(kit)
	removal = Mechanic.new(kit)
	fitter = Mechanic.new(kit)
	gun = gunner.part("Gun")
	add_child(gunner)
	add_child(removal)
	add_child(fitter)


func copy_wheel() -> MeshInstance3D:
	var spare := MeshInstance3D.new()
	spare.mesh = wheel.mesh
	spare.material_override = wheel.material_override.duplicate()
	add_child(spare)
	return spare


func prepare(arrival: String, departure: String):
	old.material_override.set_shader_parameter("compound", Stint.COLORS[arrival])
	old.material_override.set_shader_parameter("tread", Stint.pattern(arrival))
	old.material_override.set_shader_parameter(
		"spin", wheel.material_override.get_shader_parameter("spin")
	)
	fresh.material_override.set_shader_parameter("compound", Stint.COLORS[departure])
	fresh.material_override.set_shader_parameter("tread", Stint.pattern(departure))


func pose(t: float, lift: float, fitted: bool):
	t -= delay
	var close := smoothstep(-.58, .165, t) * (1. - smoothstep(2.06, 2.57, t))
	var wait := 1. - close
	var take := smoothstep(.45, .8, t)
	var away := smoothstep(.72, 1.19, t)
	var bring := smoothstep(.98, 1.49, t)
	var attach := smoothstep(1.39, 1.79, t)
	var up := Vector3.UP * lift
	old.position = hub + along * (.83 * away) + outward * (.43 * take + wait * .68 * away)
	old.position.y += lift * (1. - away) + sin(PI * away) * .097
	fresh.position = (
		hub
		- along * (.83 * (1. - bring))
		+ outward * (.43 * (1. - attach) + wait * .68 * (1. - bring))
	)
	fresh.position.y += lift * bring + sin(PI * bring) * .091
	old.visible = t >= .45
	fresh.visible = not fitted
	wheel.visible = not old.visible or fitted
	# Pull the socket straight back to clear the wheel before moving it
	# across the car. The second burst locks the fresh wheel in place.
	var back := smoothstep(.35, .6, t) * (1. - smoothstep(1.6, 1.86, t))
	var point := hub + up + outward * (1.011 - absf(hub.z) + .51 * back + .78 * wait)
	gun.transform = Transform3D(Mechanic.facing(outward), point)
	var base := hub + outward * (1.13 + .29 * back + .62 * wait)
	base.y = .48 + .1 * wait
	gunner.pose(
		base,
		-outward,
		.64 - .26 * wait,
		gun.transform * Vector3(.15, .095, 0.),
		gun.transform * Vector3(.29, -.085, 0.)
	)
	hold(removal, old.position, along, wait, 1. - smoothstep(.64, 1., t))
	hold(fitter, fresh.position, -along, wait, smoothstep(1.09, 1.47, t))


func hold(worker: Mechanic, wheel_center: Vector3, side: Vector3, wait: float, reach: float):
	var base := hub + side * (.83 + .08 * reach) + outward * (.96 - .29 * reach + wait * .76)
	base.y = .57 + .11 * wait
	var target := wheel_center
	if (worker == removal and not old.visible) or (worker == fitter and not fresh.visible):
		target += outward * wait * .65
	var axis := (target - base).slide(Vector3.UP).normalized()
	var spread := axis.cross(Vector3.UP) * .18
	var top := target + Vector3.UP * .267 - axis * .113
	worker.pose(base, axis, .58 + .17 * reach, top - spread, top + spread)
