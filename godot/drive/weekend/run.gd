extends RefCounted
## One timed attempt. The approach and flying lap use the actual Drive
## car and sector gates. The clock stands still between attempts.
const Weekend = preload("res://drive/weekend/meeting.gd")
const Car = preload("res://drive/car.gd")
const Timing = Weekend.Timing
const Cause = Weekend.Cause
var stage: String
var compound: String
var allowance: int
var target: Array
var personal: Array
var ordinal: int
var best_run: int
var position: int
var entrants: int
var countdown := 3.
var flying := false
var action := {}
var report := {}
var finished: bool:
	get:
		return not action.is_empty()


func _init(w: Weekend, car: Car):
	assert(w.can_run)
	stage = w.stage
	allowance = w.remaining
	compound = Timing.compound(stage)
	target = w.clock.sectors(stage, w.current.target)
	personal = w.current.best.duplicate()
	ordinal = w.current.runs + 1
	best_run = w.current.best_run
	position = w.current.position if personal else 0
	entrants = w.current.order.size()
	car.tune = Timing.CarSpec.new(w.field.id, w.field.drivers[w.player].chassis, w.performance)
	car.flying_start()
	if not car.practice_set:
		car.monitor_practice()
	car.practice_set.fit(compound, true)
	car.tyres.condition = car.practice_set.peak_grip


func waiting(delta: float) -> bool:
	if countdown <= 0.:
		return false
	countdown = maxf(0., countdown - clampf(delta, 0., .125))
	return true


func left(car: Car) -> int:
	if finished:
		return maxi(0, allowance - int(action.elapsed))
	return maxi(0, allowance - roundi(car.running_time * 1000.))


func end_run(elapsed: int, cause: int, splits := []):
	if not finished:
		action = {
			"stage": stage,
			"kind": "run",
			"elapsed": maxi(1, elapsed),
			"cause": cause,
			"flying": flying,
			"splits": splits
		}


func abandon(car: Car):
	end_run(roundi(car.running_time * 1000.), Cause.ABANDONED)


func observe(car: Car):
	var elapsed := roundi(car.running_time * 1000.)
	var lap := car.lap
	flying = lap.number > 0
	if lap.number > 1:
		# The last physics frame may include a fraction of the next lap.
		var crossing := roundi((car.running_time - lap.elapsed) * 1000.)
		var time := roundi(lap.last_time * 1000.)
		if crossing - time >= allowance or time > Weekend.MAX_MS:
			end_run(crossing, Cause.EXPIRED)
		elif not lap.last_valid or lap.last_splits.size() != 3:
			end_run(crossing, Cause.LIMITS)
		else:
			end_run(crossing, Cause.VALID, Array(lap.last_splits))
	elif car.stopped:
		end_run(elapsed, Cause.IMPACT if car.crashed else Cause.OFF_TRACK)
	elif lap.number == 0:
		if elapsed >= allowance:
			end_run(allowance, Cause.EXPIRED)
	elif (
		roundi((car.running_time - lap.elapsed) * 1000.) >= allowance
		or lap.elapsed * 1000. > Weekend.MAX_MS
	):
		end_run(elapsed, Cause.EXPIRED)
