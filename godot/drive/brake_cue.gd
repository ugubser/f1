extends RefCounted
## Advisory only. A button press and release take time. Once the driver
## starts braking, show one instruction until the exit speed is in reach.
enum Stage { APPROACH, PREPARE, BRAKE, HOLD, RELEASE, AUTO }
const Car = preload("res://drive/car.gd")
var stage := Stage.APPROACH
var turn := []
var distance := 0.
var target := 0
var automatic := false
var asked_at := -1.
var reaction := .24
var released_for := -1
var planned_speed := 0.
var planned_station := 0.


func reset():
	stage = Stage.APPROACH
	turn = []
	asked_at = -1.
	released_for = -1
	reaction = .24
	planned_speed = 0.
	planned_station = 0.


func update(car: Car):
	var next: Array = car.track.next_turn(car.station)
	if automatic != (car.assist.braking > 0):
		reset()
	# Two bends can be less than a second apart. Do not cancel a press
	# between the prompt and the driver's response just because the
	# navigation arrow moved on to the next bend.
	if stage == Stage.BRAKE and car.running_time - asked_at <= .65:
		next = turn
	if turn != next:
		released_for = -1
	turn = next
	target = car.assist.advice(turn)
	if car.tyres.condition != 1. or car.tune.corner != 1.:
		target = 5 * roundi(target * sqrt(car.tyres.condition) * car.tune.turn_speed / 5.)
	automatic = car.assist.braking > 0
	distance = turn[0] - car.station
	if distance < -car.track.length * .5:
		distance += car.track.length
	# Monza's hand-timed approaches assume standard brake pressure and
	# Smooth or Gentle power return. Faster settings can put the car back
	# on the power between the two chicane apexes.
	if (
		not automatic
		and (
			car.track.id != Car.Track.Venues.MONZA
			or car.return_seconds < .65
			or car.brake_seconds < .14
		)
	):
		profile_advice(car)
		return
	var v: float = car.speed
	var goal := target / 3.6
	var stopping: float = car.braking_distance(target)
	var near := stopping > 0. and distance - stopping < v * .95
	var active := stage == Stage.BRAKE or stage == Stage.HOLD or stage == Stage.RELEASE
	if car.manual_brake and (near or active):
		if stage == Stage.BRAKE and asked_at >= 0.:
			# A slow press does not imply a slow release. Leave a margin
			# for a quicker lift before the second Rettifilo apex.
			reaction = clampf(car.running_time - asked_at, .12, .22)
		if stage != Stage.RELEASE:
			stage = Stage.RELEASE if release_now(car, goal) else Stage.HOLD
			if stage == Stage.RELEASE:
				released_for = turn[0]
		return
	if stage == Stage.RELEASE:
		if car.brake > 0.:
			return
	if automatic:
		stage = Stage.AUTO if car.assist.brake_request > .03 else Stage.APPROACH
		if near and stage != Stage.AUTO:
			stage = Stage.PREPARE
		return
	# Ask for another press in the same turn only after substantial
	# re-acceleration. A few km/h of overshoot must not flash BRAKE.
	if (
		car.brake == 0.
		and v > goal + (6. if released_for == turn[0] else 1.5)
		and stopping >= distance
	):
		if stage != Stage.BRAKE:
			asked_at = car.running_time
		stage = Stage.BRAKE
	elif stage != Stage.BRAKE or v <= goal or not near:
		stage = Stage.PREPARE if near else Stage.APPROACH


func release_now(car: Car, goal: float) -> bool:
	# Estimate the remaining deceleration while the driver reacts and
	# pressure falls. Leave more room to accelerate if the stop was early.
	var speed: float = car.speed
	var delay := reaction + .5 * minf(.14, car.brake_seconds)
	var decel := brake_rate(car)
	if car.tyres.water_drag > 0.:
		# Slicks on a wet surface shed less speed during the driver's
		# reaction. Use the same grip and water resistance as the car.
		decel = decel * car.tyres.condition + car.tyres.water_drag
	var margin := clampf((distance - speed * delay) * .42, 0., goal * .22)
	return speed <= goal + decel * delay - margin


func brake_rate(car: Car) -> float:
	return (19.28 + .00471 * car.speed * car.speed) * car.tune.braking


## A turn label can be tens of metres away from the tightest part of a bend.
## Use the same survey profile as the steering guide to time a button press.
## This only changes the HUD. It never sets pedal inputs or moves the car.
func profile_advice(car: Car):
	var speed := car.speed
	var grip := sqrt(car.tyres.condition) * car.tune.turn_speed
	var awaiting := stage == Stage.BRAKE and car.running_time - asked_at < .65
	if car.manual_brake:
		# A driver slowing voluntarily on a straight has no target apex.
		if stage in [Stage.APPROACH, Stage.RELEASE]:
			return
		if awaiting:
			reaction = clampf(car.running_time - asked_at, .10, .52)
		if not awaiting and stage != Stage.HOLD:
			plan_release(car, grip)
		stage = Stage.RELEASE if can_release(car, grip) else Stage.HOLD
		return
	if stage == Stage.RELEASE and car.brake > 0.:
		return
	# Preview through the reaction and pressure ramp. In slow corners a
	# fully advanced lever can add speed even while the prompt is visible.
	var lag := maxf(0., reaction - .32)
	var reserve := maxf(0., .65 - car.return_seconds) * .35 + lag * .5
	var lead := maxf(.31, reaction) + car.brake_seconds * .5 + .07 + reserve
	var here := car.assist.speed_at(car.station) * grip
	var ahead := car.assist.speed_at(car.station + speed * lead) * grip
	# At hairpin speeds a further 200 ms on the power can use most
	# of the margin. Account for actual throttle during the return ramp.
	var power := .20 * car.throttle * (1. - smoothstep(11., 24., here))
	var gain := (lag + power) * 13. * (1. - smoothstep(25., 45., speed))
	# Leave room between presses. A brief tap sheds several m/s, and the
	# player can carry more speed than the Early assist on fast sections.
	var entry := ahead * lerpf(1.10, 1.23, smoothstep(35., 65., ahead))
	var exit := here * lerpf(1.025, 1.25, smoothstep(14., 35., here))
	var brake_now := speed + gain > minf(entry, exit) + .8
	if (brake_now or awaiting) and speed > 3. and car.brake == 0.:
		if stage != Stage.BRAKE:
			asked_at = car.running_time
			plan_release(car, grip)
		stage = Stage.BRAKE
	else:
		var preview := car.assist.speed_at(car.station + speed * (lead + .95)) * grip
		stage = Stage.PREPARE if speed > minf(ahead, preview) else Stage.APPROACH


func plan_release(car: Car, grip: float):
	# Find the minimum through the next braking zone, including a closely
	# spaced second apex. Keep the target for the whole button press.
	var horizon := car.braking_distance(0.) + 35.
	planned_speed = INF
	for i in range(0, ceili(horizon), 3):
		var speed := car.assist.speed_at(car.station + i) * grip
		if speed < planned_speed:
			planned_speed = speed
			planned_station = car.station + i


func can_release(car: Car, grip: float) -> bool:
	# Allow the driver to lift slightly faster than they pressed.
	var delay := reaction - .04 + .5 * minf(.14, car.brake_seconds)
	var decel := brake_rate(car) * car.tyres.condition + car.tyres.water_drag
	var remaining := maxf(0., car.speed - decel * delay)
	var at := car.station + .5 * (car.speed + remaining) * delay
	var half := car.track.length * .5
	var metres := wrapf(planned_station - at, -half, half)
	var goal := planned_speed - clampf(metres * .36, 0., planned_speed * .20)
	if metres < 0.:
		goal = maxf(planned_speed, car.assist.speed_at(at) * grip)
	return remaining <= goal
