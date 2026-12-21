extends RefCounted
## Forward, height, downward pitch and vertical field of view. The first
## three fits use the G51a reference shots. Other venues share a neutral fit.
const Venues = preload("res://venues.gd")
const MONZA := Vector4(-.404, 1.205, 20.95, 50.53)
const MOUNTS := {
	Venues.MONZA: MONZA,
	Venues.MONACO: Vector4(-.536, 1.217, 18.8, 46.62),
	Venues.SINGAPORE: Vector4(-.449, 1.219, 20.9, 49.49),
}


static func mount(venue: int) -> Vector4:
	return MOUNTS.get(venue, Vector4(-.438, 1.214, 19.85, 49.))


static func frame(camera: Camera3D, body: Transform3D, pose: Vector4, aspect: float):
	camera.fov = rad_to_deg(2. * atan(tan(deg_to_rad(pose.w) * .5) * aspect))
	camera.near = .134
	camera.position = body * Vector3(pose.x, pose.y, 0.)
	var aim := body.basis.x - body.basis.y * tan(deg_to_rad(pose.z))
	camera.look_at(camera.position + aim * 20., body.basis.y)
