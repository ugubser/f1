extends RefCounted
## Timing uses the chequered stripe (station zero). A standing start begins
## lap one on the grid beyond it. Gates include both sides of each chicane.
# Sector gates are approximate survey stations from clean Monza 2024 splits.
const GATES := [880, 931, 1445, 1899, 2092, 2143, 2503, 2821, 3708, 3891, 3982, 4084, 5171, 5450]
const SECTORS := [1899, 3708]
var number := 0
var elapsed := 0.0
var next := 0
var sector := 1
var valid := false
var completed := 0
var last_time := 0.0
var last_valid := false
var standing := false
var splits := PackedInt32Array()
var last_splits := PackedInt32Array()


func start_grid():
	standing = true
	number = 1
	valid = true


func invalidate():
	valid = false


func advance(previous: float, current: float, length: int, dt: float, forward: bool):
	if number:
		elapsed += dt
	var step := wrapf(current - previous, -length * .5, length * .5)
	# No reset or discontinuous relocation can award a gate.
	if absf(step) > 4.0:
		invalidate()
		return
	if step <= 0. or not forward:
		if current > previous and step < 0.:
			invalidate()
		return
	if current < previous:
		# Race distance includes a recovered lap once every gate was driven.
		# Rocking over the stripe or resetting must never add a race lap.
		if standing and next != GATES.size():
			invalidate()
			return
		# Apportion a fractional tick to each side of the stripe.
		var remainder := dt * current / step
		if number:
			last_valid = valid and next == GATES.size()
			last_time = elapsed - remainder
			last_splits = splits.duplicate()
			last_splits.append(roundi(last_time * 1000.))
			if last_valid:
				completed += 1
		number += 1
		splits.clear()
		elapsed = remainder
		valid = true
		sector = 1
		next = 0
	elif number and next < GATES.size() and previous < GATES[next] and current >= GATES[next]:
		if GATES[next] in SECTORS:
			var crossing: float = elapsed - dt * (current - GATES[next]) / step
			splits.append(roundi(crossing * 1000.))
			sector += 1
		next += 1
