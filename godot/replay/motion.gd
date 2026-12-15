extends RefCounted
## Presentation of one API view. Only a new anchor may change playback.
var state := {}
var cars := {}
var points := {}
var telemetry := {}
var coverage := -1.0
var anchor_ms := 0.0
var offset_ms := 0.0
var best_rtt := INF
var buffering := true
var window_version := 0
var live_anchor := -1.0
var live_received := 0.0


func reset():
	state.clear()
	cars.clear()
	clear_window()
	best_rtt = INF


func clear_window():
	points.clear()
	telemetry.clear()
	coverage = -1
	live_anchor = -1
	buffering = true


func pong(sent: float, received: float, server: float):
	var rtt := received - sent
	if rtt >= 0 and rtt < best_rtt:
		best_rtt = rtt
		offset_ms = server - (sent + received) / 2


func snapshot(data: Dictionary, now: float) -> bool:
	if data.source not in ["history", "live"]:
		return false
	if not state.is_empty() and data.sequence <= state.sequence:
		return true
	var changed: bool = data.motionEpoch != state.get("motionEpoch") or state.playback.time == null
	if changed:
		clear_window()
		anchor_ms = data.serverTime
		if best_rtt == INF:
			offset_ms = anchor_ms - now
	else:
		# The same epoch can be returned by a selection PATCH while playing.
		data.playback = state.playback
	if not data.has("geometry") and data.get("geometryRevision") == state.get("geometryRevision"):
		data.geometry = state.get("geometry")
	state = data
	cars.clear()
	for car in data.cars:
		cars[int(car.driverNumber)] = car
	return true


func delta(message: Dictionary) -> bool:
	if state.is_empty():
		return false
	if message.viewSequence <= state.sequence:
		return true
	if message.epoch != state.motionEpoch:
		return false
	if message.changes.has("playback"):
		anchor_ms = message.serverTime
	state.merge(message.changes, true)
	state.sequence = message.viewSequence
	state.serverTime = message.serverTime
	state.revision = message.revision
	for n in message.cars.remove:
		cars.erase(int(n))
	for patch in message.cars.upsert:
		var n := int(patch.driverNumber)
		if not cars.has(n):
			cars[n] = {}
		cars[n].merge(patch, true)
	return true


func time_ms(now: float) -> float:
	if state.get("source") == "live":
		if live_anchor < 0 or state.status != "streaming":
			return -1
		var live_target := live_anchor + maxf(0, now - live_received)
		buffering = live_target > coverage
		return minf(live_target, coverage)
	if state.is_empty() or state.playback.time == null:
		return -1
	var p: Dictionary = state.playback
	var target: float = p.time
	if p.playing:
		target += maxf(0, now + offset_ms - anchor_ms) * p.speed
	target = clampf(target, p.start, p.end)
	buffering = target > coverage
	return minf(target, coverage)


func coordinates(packet: Dictionary, now: float) -> bool:
	if state.is_empty() or packet.epoch != state.motionEpoch:
		return true
	if packet.replace:
		clear_window()
	window_version += 1
	if state.source == "live":
		if state.status != "streaming" or packet.latest == null:
			return true
		coverage = maxf(coverage, packet.latest)
		if live_anchor < 0:
			live_anchor = coverage - state.rendering.liveBufferMs
			live_received = now
	elif packet.until != null:
		coverage = packet.until
	else:
		return true
	var cutoff := time_ms(now) - float(state.rendering.maxGapMs)
	for car in packet.cars:
		var number := int(car.driverNumber)
		var hints: Array = car.get("lateralMm", [])
		if (
			car.has("lateralMm")
			and (state.source != "history" or hints.size() != car.points.size())
		):
			return false
		var rows: Array = car.points
		for i in rows.size():
			var row: Array = rows[i]
			if row.size() != 4:
				return false
			var mm: float = 0 if hints.is_empty() else hints[i]
			if absf(mm) > 5000 or mm != round(mm):
				return false
			row.append(mm / 1000.0)
		if not merge_rows(points, number, rows, cutoff):
			return false
		if car.has("telemetry") and not merge_rows(telemetry, number, car.telemetry, cutoff):
			return false
	return true


# The first row of a refill may replace the last point of the previous window.
func merge_rows(bank: Dictionary, number: int, rows: Array, cutoff: float) -> bool:
	var history: Array = bank.get(number, [])
	for row in rows:
		if history.is_empty() or row[0] > history.back()[0]:
			history.append(row)
		else:
			var index := preceding(history, row[0])
			if index >= 0 and history[index][0] == row[0]:
				history[index] = row
			else:
				history.insert(index + 1, row)
	var past := preceding(history, cutoff)
	if past > 0:
		history = history.slice(past)
	if history.size() > 5000:
		return false
	bank[number] = history
	return true


func preceding(rows: Array, t: float) -> int:
	var lo := 0
	var hi := rows.size()
	while lo < hi:
		var mid := (lo + hi) >> 1
		if rows[mid][0] <= t:
			lo = mid + 1
		else:
			hi = mid
	return lo - 1


func instruments(number: int, t: float) -> Array:
	var rows: Array = telemetry.get(number, [])
	var i := preceding(rows, t)
	if i < 0 or t - rows[i][0] > state.rendering.maxGapMs:
		return []
	return rows[i]


func sample(number: int, t: float, now := Time.get_ticks_msec()) -> Dictionary:
	var rows: Array = points.get(number, [])
	var i := preceding(rows, t)
	if i < 0:
		return {}
	var a: Array = rows[i]
	var gap: float = state.rendering.maxGapMs
	var age: float = t - a[0]
	var live_age := 0.0
	if state.source == "live":
		if state.status != "streaming" or cars.get(number, {}).get("location") == null:
			return {}
		live_age = now + offset_ms - state.playback.delayMs - rows.back()[0]
	if age > gap or live_age > gap:
		return {}
	var b: Array = rows[i + 1] if i + 1 < rows.size() else a
	var blend: bool = b[0] > a[0] and b[0] - a[0] <= gap
	var f: float = age / (b[0] - a[0]) if blend else 0.0
	# Course disambiguates the two decks at Suzuka. Only use a contiguous
	# recorded segment. At a buffer end, use the last valid approach.
	var course := Vector2.ZERO
	if blend:
		course = Vector2(b[1] - a[1], b[2] - a[2])
	elif i > 0 and a[0] - rows[i - 1][0] <= gap:
		course = Vector2(a[1] - rows[i - 1][1], a[2] - rows[i - 1][2])
	return {
		"xy": Vector2(lerpf(a[1], b[1], f), lerpf(a[2], b[2], f)),
		"recorded_xy": Vector2(a[1], a[2]),
		"recorded_lateral": a[4],
		"course": course,
		"segment_ms": b[0] - a[0] if blend else 0.,
		"lateral": lerpf(a[4], b[4], f),
		"stale":
		(
			(not blend and age > state.rendering.staleAfterMs)
			or live_age > state.rendering.staleAfterMs
		)
	}
