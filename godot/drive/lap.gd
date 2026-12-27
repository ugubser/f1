extends RefCounted
## The stripe is station zero. Monaco starts just before the stripe and
## Monza starts beyond it. A standing lap always needs all of its gates.
var gates: Array
var sectors: Array
var opening := false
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


func _init(checkpoints: Array, splits_at: Array):
	gates = checkpoints
	sectors = splits_at


func start_grid(before_stripe := false):
	opening = before_stripe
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
		if opening:
			opening = false
			return
		# Race distance includes a recovered lap once every gate was driven.
		# Rocking over the stripe or resetting must never add a race lap.
		if standing and next != gates.size():
			invalidate()
			return
		# Apportion a fractional tick to each side of the stripe.
		var remainder := dt * current / step
		if number:
			last_valid = valid and next == gates.size()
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
	elif number and next < gates.size() and previous < gates[next] and current >= gates[next]:
		if gates[next] in sectors:
			var crossing: float = elapsed - dt * (current - gates[next]) / step
			splits.append(roundi(crossing * 1000.))
			sector += 1
		next += 1
