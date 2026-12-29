extends RefCounted
## Thin surface film (0 = dry, 1 = flooded). Each row crosses the surveyed
## road from left edge to right. The road shader samples this exact grid.
const ROWS := 256
const BANDS := 15
const CENTRE := (BANDS - 1) / 2
var length: float
var widths: PackedFloat32Array
var edges := PackedVector2Array()
var water := PackedFloat32Array()
var collection := PackedFloat32Array()
var mean := 0.
var peak := 0.
var revision := 0


func _init(half_widths: PackedFloat32Array, first_rain: float, tunnel := Vector2i.ZERO):
	widths = half_widths
	length = widths.size()
	water.resize(BANDS * ROWS)
	collection.resize(water.size())
	# A shallow crown drains faster than the shoulders. Low points and
	# channels vary around the circuit. This is a game drainage model.
	for row in ROWS:
		# No water collects under the roof. Include the bounding texels so
		# bilinear sampling is dry from portal to portal, on both CPU and GPU.
		var s := row * length / ROWS
		if tunnel.y > tunnel.x and s >= tunnel.x - length / ROWS and s <= tunnel.y + length / ROWS:
			continue
		var angle := TAU * row / ROWS
		var basin := .065 * sin(13. * angle) + .048 * sin(35. * angle)
		for band in BANDS:
			var crossfall := float(band - CENTRE) / CENTRE
			var index := row * BANDS + band
			var pool := pow(maxf(0., cos(21. * angle + 4. * crossfall)), 6.)
			collection[index] = .96 + .19 * crossfall * crossfall + basin + .19 * pool
			water[index] = minf(1., first_rain * collection[index])
	measure()


func measure():
	var sum := 0.
	peak = 0.
	for row in ROWS:
		var middle := row * BANDS + CENTRE
		sum += water[middle - 1] + water[middle] + water[middle + 1]
		peak = maxf(peak, maxf(water[middle - 2], water[middle + 2]))
	mean = sum / (3 * ROWS)
	revision += 1


func fall(rain: float, dt: float):
	# Refill hollows quickly during a downpour. Retain standing water
	# when the rain eases. Passing cars clear a narrower line first.
	var fill := 1. - exp(-dt / 12.)
	var drain := 1. - exp(-dt / lerpf(108., 44., smoothstep(.02, .42, rain)))
	for i in water.size():
		var target := minf(1., rain * collection[i])
		var current := water[i]
		water[i] = lerpf(current, target, fill if target > current else drain)
	measure()


func column(station: float, lane: float) -> float:
	if not edges.is_empty():
		# Match the full-width UVs of the Blender road, including the
		# asymmetric deck through the Sheares complex and on the grid.
		var edge := edges[int(station)]
		return (BANDS - 1) * clampf((edge.x + lane) / (edge.x + edge.y), 0., 1.)
	return CENTRE * (1. + clampf(lane / widths[int(station)], -1., 1.))


func sample(station: float, lane: float) -> float:
	# Bilinear at station zero too, with the same texel centres as the GPU.
	var y := station * ROWS / length
	var i := int(y)
	var x := column(station, lane)
	var j := mini(int(x), BANDS - 2)
	var a := i * BANDS + j
	var b := ((i + 1) % ROWS) * BANDS + j
	return lerpf(lerpf(water[a], water[a + 1], x - j), lerpf(water[b], water[b + 1], x - j), y - i)


func sweep(station: float, lane: float, travel: float):
	# Weight the swept footprint by distance. No drying from a stationary
	# car. The two tyre paths overlap through the middle of a busy lane.
	if travel <= 0.:
		return
	revision += 1
	var y := station * ROWS / length
	var row := int(y)
	var x := column(station, lane)
	var count := minf(.25, .096 * travel * ROWS / length)
	var start := maxi(0, int(x) - 1)
	for band in range(start, mini(BANDS, int(x) + 3)):
		var weight := count * (1. - smoothstep(.78, 1.88, absf(band - x)))
		var a := row * BANDS + band
		var b := ((row + 1) % ROWS) * BANDS + band
		water[a] *= 1. - weight * (1. - (y - row))
		water[b] *= 1. - weight * (y - row)
