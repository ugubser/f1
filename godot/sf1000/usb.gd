extends "display.gd"
## Keep Drive sampling and pacing identical to Wi-Fi, but send one small
## snapshot over the child process pipe. No wheel I/O on the game thread.

var child: Dictionary
var failed := false
var helper_name := "display"
const TEST_STEP_US := 8000000
const TEST_WEAR := [20, 70, 2, 2]
const TEST_TEMP := [80, 105, 93, 105]
const TEST_LENGTH_US := 4 * TEST_STEP_US
var test_start := -1
var test_due := 0
var test_index := 0
var test_elapsed := 0
var test_phase: int:
	get:
		return test_elapsed / TEST_STEP_US
var sent_life_bp := -1
var sent_temp_milli := -1


func sent_tyres() -> String:
	if sent_life_bp < 0:
		return ""
	var reading := "Last USB   %d%% left" % roundi(sent_life_bp * .01)
	if sent_temp_milli >= 0:
		reading += "   ·   %d°C" % roundi(sent_temp_milli * .001)
	return reading


func start(executable: String, arguments := PackedStringArray(["--live"])) -> bool:
	if worker.is_started() or exiting:
		return false
	child = OS.execute_with_pipe(executable, arguments)
	if child.is_empty():
		return false
	if worker.start(write_samples) != OK:
		child.stdio.close()
		return false
	return true


func send_one(packet: PackedByteArray):
	gate.lock()
	var idle := latest.is_empty()
	latest = [packet]
	gate.unlock()
	if idle:
		wake.post()


func write_samples():
	var pipe: FileAccess = child.stdio
	while true:
		wake.wait()
		gate.lock()
		var batch := latest
		latest = []
		var done := exiting
		gate.unlock()
		if done:
			break
		if not batch.is_empty():
			if not pipe.store_buffer(batch[0]):
				break
	pipe.close()


func poll():
	if not failed and not child.is_empty() and not OS.is_process_running(child.pid):
		failed = true
		push_warning("SF1000 %s helper exited. Check wheel mode and driver support." % helper_name)
		stop()


# The racing helper takes over the pipe while this object keeps tracking
# laps, sector comparisons, crossing times and peak speed. The old worker
# has joined before either the encoder or a new pipe can use this session.
func suspend_output():
	stop()
	child.clear()
	worker = Thread.new()
	wake = Semaphore.new()
	exiting = false
	refresh = true


var crossings := {}
var timing_board
var peak := 0.0
var last_clock := -1.0
var sector_lap := 0
var reference := PackedInt32Array()
var previous_reference := PackedInt32Array()


# Sparse timing lines every 25 m. Only use actual consecutive crossings.
func gaps(board, clock: float, length: float) -> Vector2i:
	if timing_board != board or clock < last_clock:
		crossings.clear()
		timing_board = board
	last_clock = clock
	if board == null:
		return Vector2i(-1, -1)
	for row in board.order:
		var progress: float = row.progress
		if row.retired or row.missing or not is_finite(progress) or row.done:
			crossings.erase(row)
			continue
		var h: Dictionary = crossings.get(row, {})
		var before: float = h.get("position", progress)
		var previous: float = h.get("time", clock)
		var span := clock - previous
		if span > 0.25 or progress < before or progress - before > 115. * span + 1.:
			h.clear()
		elif progress > before:
			for line in range(floori(before / 25.) + 1, floori(progress / 25.) + 1):
				h[line] = lerpf(previous, clock, (25. * line - before) / (progress - before))
				h.erase(line - 160)
		h.position = progress
		h.time = clock
		crossings[row] = h
	var result := Vector2i(-1, -1)
	var i: int = board.position - 1
	if i < 0 or i >= board.order.size() or board.order[i] != board.player:
		return result
	if i > 0:
		result.x = interval(board.order[i - 1], board.player, clock, length)
	if i + 1 < board.order.size():
		result.y = interval(board.player, board.order[i + 1], clock, length)
	return result


func interval(front, back, clock: float, length: float) -> int:
	if not crossings.has(front) or not crossings.has(back) or front.progress - back.progress >= length:
		return -1
	var line := floori(back.progress / 25.)
	var a: Dictionary = crossings[front]
	var b: Dictionary = crossings[back]
	if not a.has(line) or not b.has(line) or b[line] < a[line] or clock - b[line] > 3.:
		return -1
	return roundi((b[line] - a[line]) * 1000.)


static func tyres(p: PackedByteArray, compound: int, remaining: int, temperature: float):
	p[60] = compound
	# Keep DRV2 in basis points but use the same whole percent as the HUD.
	p.encode_u16(62, (100 - clampi(remaining, 0, 100)) * 100)
	p.encode_s32(64, roundi(temperature * 1000.))


# Explicit display-only check. Keep the sample separate from the lap,
# previous best and game clock. The native encoder is the same as in a race.
static func test_sample(phase: int, group: int) -> PackedByteArray:
	var p := "DRV2".to_ascii_buffer()
	p.resize(80)
	p[4] = 55 if phase == 1 else 50
	p[7] = group
	p.encode_u16(8, TEST_WEAR[phase] * 10)
	p.encode_s32(44, -1)
	p.encode_s32(48, -1)
	p.encode_s32(52, -2147483648)
	tyres(p, 1 if phase == 1 else 2, 100 - TEST_WEAR[phase], TEST_TEMP[phase])
	return p


func start_test(now: int):
	sent_life_bp = -1
	sent_temp_milli = -1
	test_start = now
	test_due = now
	test_index = 0
	test_elapsed = 0


func test_tick(now: int):
	if now - test_start >= TEST_LENGTH_US or now < test_start:
		stop_test()
	elif now >= test_due:
		test_elapsed = now - test_start
		send_one(test_sample(test_phase, test_index % 4))
		test_index += 1
		test_due = now + INTERVAL


func stop_test():
	if test_start >= 0:
		test_start = -1
		gate.lock()
		latest = []
		gate.unlock()


func packets(d) -> Array:
	# A new stream supersedes the racing helper's final receipt.
	sent_life_bp = -1
	sent_temp_milli = -1
	var car = d.car
	var lap = car.lap
	var p := "DRV2".to_ascii_buffer()
	p.resize(80)
	p.encode_u16(78, lap.get_instance_id() & 0xffff)
	p[4] = 48 + car.gear if car.gear > 0 else (82 if car.gear < 0 else 78)
	p[5] = roundi(car.gearbox.lights() * .15)
	p[6] = {3: 1, 4: 2, 2: 3}.get(flag(d), 0) if d.interactive else 0
	p[7] = frame % 4
	p.encode_u16(8, clampi(roundi(car.speed * 36.), 0, 9990))
	p.encode_u16(10, roundi(car.rpm))
	p.encode_u16(12, clampi(roundi(car.rpm * 1000. / car.gearbox.REDLINE), 0, 1000))
	p.encode_u16(14, maxi(0, lap.number))
	var board = d.event_race.board if d.event_race else null
	var timed := gaps(board, car.running_time, d.track.length)
	if board:
		p.encode_u16(16, maxi(0, board.position))
		p.encode_u16(18, board.order.size())
		p.encode_u16(28, board.distance)
	p.encode_u32(20, roundi(lap.elapsed * 1000.))
	p.encode_u32(24, roundi(best * 1000.))
	if frame == 0:
		peak = 0.
	peak = maxf(peak, car.speed)
	p.encode_u16(30, roundi(peak * 36.))
	p.encode_u32(32, roundi(maxf(0., car.distance)))
	p.encode_u32(36, roundi(maxf(0., car.station)))
	p.encode_u32(40, roundi(lap.last_time * 1000.) if lap.last_valid else 0)
	p.encode_s32(44, timed.x)
	p.encode_s32(48, timed.y)
	p.encode_s32(52, -2147483648)
	if d.trial and not d.trial.online and d.trial.best.duration:
		p.encode_u32(24, d.trial.best.duration)
		if is_finite(d.trial.gap_ms):
			p.encode_s32(52, roundi(d.trial.gap_ms))
	if "timing" in d and d.timing:
		var run = d.timing
		p.encode_u16(14, run.ordinal)
		p.encode_u16(16, run.position)
		p.encode_u16(18, run.entrants)
		# Only update the personal delta at a real timing gate.
		var split: int = lap.splits.size() - 1
		if run.personal and lap.valid and split >= 0 and split < run.personal.size():
			p.encode_s32(52, lap.splits[split] - run.personal[split])
	p.encode_u16(56, clampi(roundi(car.throttle * 10000.), 0, 10000))
	p.encode_u16(58, clampi(roundi(car.brake * 10000.), 0, 10000))
	var tyre = displayed_set(d)
	if tyre:
		var compound := 1 + ["SOFT", "MEDIUM", "HARD", "INTERMEDIATE", "WET"].find(tyre.compound)
		tyres(p, compound, tyre.remaining, tyre.temperature)
	if d.interactive:
		p[61] = int(d.interactive.sim.pit.in_lane)
	if board and board.player.done:
		p[61] |= 2
	if car.assist.braking:
		p[61] |= 4
	p[68] = mini(4, d.track.sectors.size() + 1)
	sector_deltas(p, lap)
	return [p]


func sector_deltas(p: PackedByteArray, lap):
	# The last sector is recorded only when the car crosses the finish line.
	# Compare it to the best that stood before this lap was completed.
	if frame == 0:
		sector_lap = lap.number
		previous_reference.clear()
	if sector_lap != lap.number:
		previous_reference = reference
		sector_lap = lap.number
	reference = best_splits
	var splits: PackedInt32Array = lap.splits
	var target := reference
	if splits.is_empty() and lap.last_valid:
		splits = lap.last_splits
		target = previous_reference
	elif not lap.valid:
		return
	for i in mini(3, mini(splits.size(), target.size())):
		var delta := splits[i] - target[i]
		if i:
			delta -= splits[i - 1] - target[i - 1]
		if absi(delta) > 32767:
			continue
		p[69 + i] = 2 if delta <= 0 else 1
		p.encode_s16(72 + 2 * i, delta)
