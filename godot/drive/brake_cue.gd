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


func reset():
	stage = Stage.APPROACH
	turn = []
	asked_at = -1.
	released_for = -1
	reaction = .24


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
	var v: float = car.speed
	var goal := target / 3.6
	var stopping: float = car.braking_distance(target)
	var near := stopping > 0. and distance - stopping < v * .95
	var active := stage == Stage.BRAKE or stage == Stage.HOLD or stage == Stage.RELEASE
	if car.manual_brake and (near or active):
		if stage == Stage.BRAKE and asked_at >= 0.:
			reaction = clampf(car.running_time - asked_at, .12, .34)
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
	var decel := (19.28 + .00471 * speed * speed) * car.tune.braking
	if car.tyres.water_drag > 0.:
		# Slicks on a wet surface shed less speed during the driver's
		# reaction. Use the same grip and water resistance as the car.
		decel = decel * car.tyres.condition + car.tyres.water_drag
	var margin := clampf((distance - speed * delay) * .42, 0., goal * .22)
	return speed <= goal + decel * delay - margin
