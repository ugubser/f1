extends RefCounted
## Test-only steering, throttle and brake commands for the Monza checks.
const Car = preload("res://drive/car.gd")


static func command(car: Car, push := false) -> Vector3:
	var track := car.track
	# Pure pursuit with a conservative curve-speed and stopping-distance
	# estimate. An early turn, excess lock or late brake can fail this test.
	var look := .45 if push else .32
	var aim := track.point(car.station + clampf(car.speed * look, 7., 28.)) - car.position
	var bend := 2. * Vector2.from_angle(car.heading).cross(aim) / aim.length_squared()
	var steering := bend / minf(.131, 16.4 / maxf(1., car.speed * car.speed) + .0053)
	# The second profile looks further through a bend and brakes closer
	# to the car's limit. Exercise the flag from both ends of the field.
	var span := 16 if push else 4
	var target := 94. if push else 91.
	for offset in range(0, 250, 5):
		var i := int(car.station + offset) % track.length
		var a := track.direction(posmod(i - span, track.length))
		var b := track.direction((i + span) % track.length)
		var curve := absf(a.angle_to(b)) / (2. * span)
		var limit := sqrt(13. / maxf(.001, curve - .003))
		var decel := 14.5
		if push:
			limit = sqrt(16.4 / maxf(.001, curve - .0053))
			decel = .81 * (19. + .002355 * (car.speed * car.speed + limit * limit))
		var room := maxf(0., offset - (11. if push else 16.))
		target = minf(target, sqrt(limit * limit + 2. * decel * room))
	var braking := car.speed > target + (1. if push else .7)
	return Vector3(
		clampf(steering, -1., 1.), clampf((target - car.speed) * .36, 0., 1.), float(braking)
	)
