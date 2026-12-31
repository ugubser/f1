extends Node3D
## Pose the Blender kit in pit-box coordinates. Limbs point along local Y,
## while suits, helmets, boots and tools face X. Targets stay on the tool
## or the tyre even if the frame only samples part of a service animation.
var kit: Dictionary
var suit: MeshInstance3D
var helmet: MeshInstance3D
var limbs := []


func _init(prototypes: Dictionary):
	kit = prototypes
	suit = part("Suit")
	var number: String = kit.number
	for i in number.length():
		var digit := MeshInstance3D.new()
		digit.name = "Number%d" % i
		digit.mesh = kit["Digit" + number[i]]
		digit.position.z = .128 * (i - (number.length() - 1) * .5)
		suit.add_child(digit)
	helmet = part("Helmet")
	for i in 2:
		limbs.append(
			{
				"upper": part("Upper"),
				"sleeve": part("Sleeve"),
				"hand": part("Glove"),
				"thigh": part("Thigh"),
				"shin": part("Calf"),
				"knee": part("Pad"),
				"boot": part("Boot")
			}
		)


func part(key: String) -> MeshInstance3D:
	var model := MeshInstance3D.new()
	model.mesh = kit[key]
	add_child(model)
	return model


static func facing(forward: Vector3, lean := 0.) -> Basis:
	var axis := Vector3(forward.x, 0., forward.z).normalized()
	return Basis(axis, Vector3.UP, axis.cross(Vector3.UP)).rotated(axis.cross(Vector3.UP), -lean)


static func link(model: MeshInstance3D, start: Vector3, end: Vector3, size: float):
	var orientation := Basis(Quaternion(Vector3.UP, start.direction_to(end)))
	orientation.y *= start.distance_to(end) / size
	model.transform = Transform3D(orientation, start)


static func hinge(a: Vector3, b: Vector3, pole: Vector3, first: float, second: float) -> Vector3:
	var axis := a.direction_to(b)
	var distance := maxf(.001, a.distance_to(b))
	var along := (first * first - second * second + distance * distance) / (2. * distance)
	var h := sqrt(maxf(0., first * first - along * along))
	return a + axis * along + pole.slide(axis).normalized() * h


func pose(hip: Vector3, forward: Vector3, lean: float, left: Vector3, right: Vector3):
	var upright := facing(forward)
	var bend := facing(forward, lean)
	suit.transform = Transform3D(bend, hip)
	helmet.transform = Transform3D(facing(forward, lean * .53), hip + bend * Vector3(.045, .69, 0.))
	for i in 2:
		var limb: Dictionary = limbs[i]
		var side := -1. if i == 0 else 1.
		var hand := left if i == 0 else right
		var shoulder := hip + bend * Vector3(.02, .443, side * .212)
		var pole := upright * Vector3(-.45, -.86, side * .72)
		var elbow := hinge(shoulder, hand, pole, .31, .29)
		link(limb.upper, shoulder, elbow, .31)
		link(limb.sleeve, elbow, hand, .29)
		limb.hand.transform = Transform3D(upright, hand)
		var pelvis := hip + upright.z * side * .102
		var offset := (-.46 if i == 0 else .21) if hip.y < .8 else (-.22 if i == 0 else .17)
		var ankle := hip + upright * Vector3(offset, .086 - hip.y, side * .235)
		var knee := hinge(pelvis, ankle, forward + upright.z * side * .25, .44, .445)
		link(limb.thigh, pelvis, knee, .44)
		link(limb.shin, knee, ankle, .445)
		limb.boot.transform = Transform3D(upright, ankle - Vector3.UP * .086)
		limb.knee.transform = Transform3D(upright, knee)
