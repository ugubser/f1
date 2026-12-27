extends RefCounted
## Drive adjustments are local. A cut never borrows motion from the last shot.
const Track = preload("res://drive/track.gd")
const Pod = preload("res://visuals/tv_pod.gd")
const COCKPIT := ["lens", "height", "forward", "pitch"]
const POD := ["pod_lens", "pod_height", "pod_forward", "pod_pitch"]
const CHASE := ["chase_lens", "lift", "gap", "damping"]
# Label, minimum, maximum, increment, factory value, suffix. Distances in cm.
const RANGE := {
	"lens": ["Vertical FOV", 40, 80, 1, 65, "°"],
	"height": ["Eye height", 90, 144, 2, 112, " cm"],
	# The SF-24's halo pillar extends to x = .569 m at the lowest eye height.
	"forward": ["Eye forward", 60, 108, 2, 88, " cm"],
	"pitch": ["Look down", -2, 12, 1, 5, "°"],
	# Offsets from the matched TV fit preserve its sub-degree precision.
	"pod_lens": ["FOV offset", -7, 12, 1, 0, "°"],
	"pod_height": ["Raise mount", -4, 12, 1, 0, " cm"],
	"pod_forward": ["Move forward", -10, 7, 1, 0, " cm"],
	"pod_pitch": ["Tilt down", -6, 4, 1, 0, "°"],
	"chase_lens": ["Vertical FOV", 38, 70, 1, 49, "°"],
	"lift": ["Height", 180, 480, 10, 300, " cm"],
	"gap": ["Distance", 620, 1200, 10, 880, " cm"],
	"damping": ["Stabilisation", 0, 100, 5, 65, "%"],
}
const REAR_LENS := 102.
var settings := {}
var onboard := false
var pod := false
var mount := Pod.MONZA
var track: Track
var mirrors := 1
var last_time := -1.
var heading := 0.
var elevation := 0.
var grade := 0.


func _init():
	restore({})


func restore(saved: Variant):
	var values: Dictionary = saved if saved is Dictionary else {}
	onboard = values.get("onboard") == true
	pod = values.get("pod") == true
	var mode = values.get("mirrors")
	mirrors = mode if mode is int and mode >= 0 and mode <= 2 else 1
	for key in RANGE:
		var value = values.get(key)
		var limits: Array = RANGE[key]
		settings[key] = (
			value if value is int and value >= limits[1] and value <= limits[2] else limits[4]
		)
	cut()


func snapshot() -> Dictionary:
	var values := settings.duplicate()
	values.onboard = onboard
	values.pod = pod
	values.mirrors = mirrors
	return values


func title() -> String:
	return "TV pod" if pod else ("Onboard" if onboard else "Chase")


func controls() -> Array:
	return POD if pod else (COCKPIT if onboard else CHASE)


func adjust(index: int, steps: int):
	var key: String = controls()[index]
	var limits: Array = RANGE[key]
	settings[key] = clampi(settings[key] + limits[3] * steps, limits[1], limits[2])


func defaults():
	for key in controls():
		settings[key] = RANGE[key][4]


func cut():
	last_time = -1.


static func lens(vertical: float, aspect: float) -> float:
	# The shared camera keeps width. Hold the vertical angle on a wide display.
	return rad_to_deg(2. * atan(tan(deg_to_rad(vertical) * .5) * aspect))


static func rear(camera: Camera3D, body: Transform3D):
	# A virtual rear-facing lens just beyond the wing keeps the player's
	# bodywork clear without hiding the car from any other viewport.
	camera.position = body * Vector3(-3.1, 1.28, 0.)
	camera.look_at(camera.position - body.basis.x * 22. - body.basis.y * 1.24, body.basis.y)


func frame(
	camera: Camera3D, body: Transform3D, time: float, aspect: float, behind: bool, station := -1.
):
	camera.near = .07
	if behind:
		rear(camera, body)
		camera.fov = lens(57., aspect)
		cut()
	elif pod:
		var delta := Vector4(
			settings.pod_forward * .01,
			settings.pod_height * .01,
			settings.pod_pitch,
			settings.pod_lens
		)
		Pod.frame(camera, body, mount + delta, aspect)
		cut()
	elif onboard:
		camera.fov = lens(settings.lens, aspect)
		camera.position = body * Vector3(settings.forward * .01, settings.height * .01, 0.)
		var slope := tan(deg_to_rad(settings.pitch))
		camera.look_at(camera.position + (body.basis.x - body.basis.y * slope) * 20., body.basis.y)
		cut()
	else:
		camera.fov = lens(settings.chase_lens, aspect)
		chase(camera, body, time, station)


func chase(camera: Camera3D, body: Transform3D, time: float, station: float):
	var forward := body.basis.x
	var yaw := atan2(forward.z, forward.x)
	var height := body.origin.y
	var weight: float = settings.damping * .01
	var dt := time - last_time
	if weight == 0. or last_time < 0. or dt < 0. or dt > .2:
		heading = yaw
		grade = forward.y
		elevation = height
	elif dt > 0.:
		# Filter roll, grade, heave and steering oscillations, never progress.
		# Bound the swing on turn-in so the car stays framed even at 30 Hz.
		var blend := 1. - exp(-dt / (.16 * weight))
		var lag := angle_difference(yaw, heading) * (1. - blend)
		heading = yaw + clampf(lag, -.12 * weight, .12 * weight)
		grade = lerpf(grade, forward.y, blend)
		elevation = clampf(lerpf(elevation, height, blend), height - .22, height + .22)
	last_time = time
	var up := body.basis.y.slerp(Vector3.UP, weight)
	var axis := Vector3(cos(heading), 0., sin(heading)) * sqrt(maxf(0., 1. - grade * grade))
	axis.y = grade
	var pivot := Vector3(body.origin.x, elevation, body.origin.z)
	camera.position = pivot - axis * (settings.gap * .01) + up * (settings.lift * .01)
	if track and station >= 0.:
		camera.position = track.contain_eye(camera.position, station)
	camera.look_at(pivot + axis.lerp(forward, .42) * 5.5 + up * .55)
