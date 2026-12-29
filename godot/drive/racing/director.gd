extends RefCounted
## Local race control. Incident thresholds, drill timing and shortened
## recoveries are gameplay choices. Historical race control has its own feed.
enum Phase { GREEN, YELLOW, VSC, ENDING, SAFETY, IN_LAP, RESTART, STOPPING, RED }
enum Drill { OFF, VIRTUAL, ESCORT, SUSPEND }
const Car = preload("res://drive/car.gd")
const Course = preload("res://drive/racing/course.gd")
const Entry = preload("res://drive/racing/entry.gd")
const Escort = preload("res://drive/racing/escort.gd")
const Weather = preload("res://drive/racing/weather.gd")
const DRILLS := ["Off", "VSC", "Safety car", "Red flag"]
const TITLES := [
	"GREEN FLAG",
	"YELLOW FLAG",
	"VIRTUAL SAFETY CAR",
	"VSC ENDING",
	"SAFETY CAR",
	"SAFETY CAR IN THIS LAP",
	"ROLLING RESTART",
	"RED FLAG",
	"RACE SUSPENDED"
]
const HOLD_TICKS := 7 * 120
const DRILL_AT := 16.
const ENDING_SECONDS := 12.
var course: Course
var escort: Escort
var reference: PackedFloat32Array
var reference_time := PackedFloat64Array([0.])
var phase := Phase.GREEN
var drill := Drill.OFF
var rehearsed := false
var target := Phase.GREEN
var site := 0.
var since := -100.
var count := 0
var hold_ticks := 0
var history := PackedStringArray()
var green_until := -1.
var local_clear := -1.
var neutralised := false
var restart_at := 0.
var blue := ""
var weather: Weather
var storm_hold := false
var water_caution := false
var vsc: bool:
	get:
		return phase == Phase.VSC or phase == Phase.ENDING
var convoy: bool:
	get:
		return phase == Phase.SAFETY or phase == Phase.IN_LAP
var suspended: bool:
	get:
		return phase == Phase.RED


func _init(route: Course, pace: PackedFloat32Array, practice: int, sky: Weather = null):
	weather = sky
	course = route
	escort = Escort.new(route)
	drill = practice
	reference = pace
	for speed in pace:
		reference_time.append(reference_time[-1] + 1. / (speed * .66))


func transition(next: Phase, time: float):
	phase = next
	since = time
	count += 1
	history.append("%02d:%02d   %s" % [int(time) / 60, int(time) % 60, TITLES[phase]])
	if phase == Phase.GREEN:
		green_until = time + 4.
		water_caution = false
	if phase == Phase.RED:
		hold_ticks = HOLD_TICKS


func local(station: float) -> bool:
	var gap := wrapf(site - station, -course.length * .5, course.length * .5)
	return phase == Phase.YELLOW and gap < 430. and gap > -120.


func incident(closing: float, station: float, time: float):
	if closing < 5. or phase in [Phase.RED, Phase.STOPPING]:
		return
	var next := Phase.GREEN
	if closing >= 30.:
		next = Phase.STOPPING
	elif closing >= 18.:
		next = Phase.SAFETY
	elif closing >= 12.:
		next = Phase.VSC
	if phase == Phase.GREEN:
		if time < green_until and next == Phase.GREEN:
			return
		warn(station, next, time)
	elif phase == Phase.YELLOW:
		if next > target:
			target = next
			site = station
	elif next == Phase.STOPPING:
		escort.visible = false
		transition(Phase.STOPPING, time)
	elif next == Phase.SAFETY and vsc:
		warn(station, next, time)


func warn(station: float, next: Phase, time: float):
	site = fposmod(station, course.length)
	target = next
	transition(Phase.YELLOW, time)


func visibility(station: float, time: float):
	var severity := weather.danger()
	if not severity or phase in [Phase.RED, Phase.STOPPING]:
		return
	if severity == 1 and phase != Phase.GREEN:
		return
	weather.interrupted = true
	var cause := "VISIBILITY" if severity == 2 else "STANDING WATER"
	history.append("%02d:%02d   %s" % [int(time) / 60, int(time) % 60, cause])
	if severity == 2:
		storm_hold = true
		escort.visible = false
		transition(Phase.STOPPING, time)
	else:
		water_caution = true
		warn(station + 260., Phase.SAFETY, time)


func leader(field: Array[Entry]) -> Entry:
	var first: Entry
	for driver in field:
		if driver.row.done or driver.row.queued:
			continue
		if not first or driver.row.progress > first.row.progress:
			first = driver
	return first


func deploy(field: Array[Entry], time: float):
	var first := leader(field)
	if not first:
		transition(Phase.GREEN, time)
		return
	escort.deploy(first, field)
	transition(Phase.SAFETY, time)


func wait_tick(field: Array[Entry], time: float):
	# Suspension is simulation time outside the race and service clocks.
	hold_ticks -= 1
	if storm_hold and hold_ticks % 20 == 0:
		weather.suspension(1. - float(hold_ticks) / HOLD_TICKS, field)
	if not hold_ticks:
		storm_hold = false
		deploy(field, time)
		plan(field, time, false)


func tick(field: Array[Entry], time: float, flag: bool):
	escort.advance(reference)
	if phase == Phase.GREEN:
		if drill != Drill.OFF and not rehearsed and time >= DRILL_AT and not flag:
			rehearsed = true
			var next: Phase = [Phase.GREEN, Phase.VSC, Phase.SAFETY, Phase.STOPPING][drill]
			warn(leader(field).station + 255., next, time)
		return
	var age := time - since
	match phase:
		Phase.YELLOW:
			if age >= (8. if target == Phase.GREEN else 5.):
				if target == Phase.SAFETY:
					deploy(field, time)
				else:
					transition(target, time)
		Phase.VSC:
			if age >= 23.:
				transition(Phase.ENDING, time)
		Phase.ENDING:
			if age >= ENDING_SECONDS:
				transition(Phase.GREEN, time)
		Phase.STOPPING:
			for driver in field:
				if not driver.row.done and absf(driver.speed) > .001:
					return
			transition(Phase.RED, time)
		Phase.SAFETY:
			if not escort.flash:
				# Decide before extinguishing the amber lights. Stay out
				# another lap while the downpour is still feeding pools.
				if weather and weather.rain > .74 and weather.surface.mean > .63 and not flag:
					escort.to_pits += course.length
				else:
					transition(Phase.IN_LAP, time)
		Phase.IN_LAP:
			if escort.in_lane:
				transition(Phase.RESTART, time)
				var first := leader(field)
				if first:
					restart_at = first.row.progress + (course.length - first.station)
				for driver in field:
					# Nobody may pass before the timing stripe. Do not
					# hold a distant backmarker for an additional lap.
					var left := course.length - driver.station
					if left < course.length * .4:
						driver.release_line = driver.row.progress + left
		Phase.RESTART:
			var first := leader(field)
			if not first or first.row.progress >= restart_at or flag:
				transition(Phase.GREEN, time)


func sector_time(driver: Entry) -> float:
	var s := driver.station
	var i := int(s)
	var lap := floorf(driver.row.progress / course.length)
	return lap * reference_time[-1] + lerpf(reference_time[i], reference_time[i + 1], s - i)


func speed_for(driver: Entry, time: float) -> float:
	var halted := phase == Phase.STOPPING or suspended
	if halted or driver.row.pit or driver.row.done:
		return 0. if halted and not driver.row.done else INF
	var normal := reference[int(driver.station)]
	if vsc:
		# A common time-distance profile reduces everyone at the same
		# corners. Lifting is always possible. Never force the throttle.
		var t := time - sector_time(driver)
		if is_inf(driver.delta_at):
			driver.delta_at = t
		driver.delta = t - driver.delta_at
		return normal * .66
	if local(driver.station):
		return minf(45., normal * .77)
	if convoy:
		return minf(57., normal * .88)
	if phase == Phase.RESTART or driver.release_line > 0.:
		return normal * .94
	return INF


static func following(velocity: float, gap: float, buffer: float) -> float:
	# Begin slowing before a slower car or a compressed train arrives.
	var free := gap - buffer
	if free < 0.:
		return maxf(0., velocity + free * 1.6)
	return sqrt(velocity * velocity + 16. * free)


func queue(driver: Entry, field: Array[Entry], time: float):
	var nearest := 260.
	var ahead: Entry
	var protect := 0
	var watched := driver.guard_number
	driver.guard_number = 0
	for other in field:
		if other == driver or other.row.pit or other.row.done:
			continue
		var gap := wrapf(other.station - driver.station, -course.length * .5, course.length * .5)
		if gap < -7. or gap > nearest:
			continue
		var disabled := other.speed < 3. and time - since > 3.
		if disabled:
			continue
		if other.pit_start - other.row.progress < 160.:
			# A car peeling off is legal to pass. While it still occupies
			# our lane, keep braking room up to the physical fork.
			if gap > 0. and absf(driver.lane - other.lane) < 2.65:
				var cap := following(maxf(0., other.speed), gap, 10. + .13 * driver.speed)
				driver.race_limit = minf(driver.race_limit, cap)
			continue
		if gap < -1. and other.number == watched and time - since > 3.:
			var record := driver.row.ruling
			if other.protected and time >= record.excused_until:
				record.penalise(
					"Passed " + other.row.code + " under caution", 5, driver.row.laps + 1, time
				)
			continue
		if gap > .01:
			nearest = gap
			ahead = other
		elif watched == other.number:
			protect = watched
	if ahead:
		var spacing := 10. + .13 * driver.speed
		driver.race_limit = minf(
			driver.race_limit, following(maxf(0., ahead.speed), nearest, spacing)
		)
		if not protect and (nearest > 4. or ahead.number == watched):
			protect = ahead.number
	driver.guard_number = protect


func protect_escort(driver: Entry):
	# Keep the gap when the player or a rival follows the escort into
	# pit lane, and on the short run-out after taking the flag under SC.
	if not driver.on_track:
		return
	var gap := escort.separation(driver)
	if gap >= 0. and gap < 260.:
		var safe := following(escort.speed, gap, 15. + .16 * driver.speed)
		driver.race_limit = minf(driver.race_limit, safe)
	elif gap < 0. and gap > -170.:
		var safe := following(maxf(0., driver.speed), -gap, 12.)
		escort.limit = minf(escort.limit, safe)


func lapping(human: Entry, field: Array[Entry]) -> String:
	if human.row.done or human.row.pit or phase != Phase.GREEN or human.protected:
		return ""
	var behind := 78.
	var code := ""
	for driver in field:
		var delta := driver.row.progress - human.row.progress
		if driver.row.pit or driver.row.done or delta < course.length - behind:
			continue
		var gap := fposmod(-delta, course.length)
		if gap < behind:
			code = driver.row.code
			behind = gap
	return code


func plan(field: Array[Entry], time: float, flag: bool):
	# Re-evaluate at the same 20 Hz as rival decisions. No constraint
	# survives a restart, a completed crossing or an exit from the zone.
	if phase == Phase.GREEN and not neutralised:
		return
	var active := escort.visible and not escort.parked
	neutralised = phase != Phase.GREEN or active
	escort.limit = INF
	for driver in field:
		if driver.release_line <= driver.row.progress or driver.row.pit or flag:
			driver.release_line = 0.
		neutralised = neutralised or driver.release_line > 0.
		driver.race_limit = speed_for(driver, time)
		if not vsc or driver.row.pit:
			driver.delta_at = INF
		var before := driver.protected
		driver.protected = (
			not is_inf(driver.race_limit) and not driver.row.pit and not driver.row.done
		)
		if not driver.protected:
			driver.guard_number = 0
			if before and driver.human:
				local_clear = time + 3.
	for driver in field:
		if driver.protected and driver.race_limit > 0.:
			queue(driver, field, time)
		if active:
			protect_escort(driver)
