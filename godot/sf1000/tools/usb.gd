extends "display.gd"
## Keep Drive sampling and pacing identical to Wi-Fi, but send one small
## snapshot over the child process pipe. No wheel I/O on the game thread.

var child: Dictionary
var failed := false


func start(executable: String) -> bool:
	if worker.is_started() or exiting:
		return false
	child = OS.execute_with_pipe(executable, ["--live"])
	if child.is_empty():
		return false
	if worker.start(write_samples) != OK:
		child.stdio.close()
		return false
	return true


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
		push_warning("SF1000 USB helper exited. Check Advanced Mode and restart Drive.")
		stop()


func packets(d) -> Array:
	var car = d.car
	var p := "DRV1".to_ascii_buffer()
	p.resize(28)
	p[4] = 48 + car.gear if car.gear > 0 else (82 if car.gear < 0 else 78)
	p[5] = clampi(roundi((car.rpm - 6300.) * 15. / 5460.), 0, 15)
	# Classic fields 70, 71, 72 select yellow, red and blue respectively.
	p[6] = {3: 1, 4: 2, 2: 3}.get(flag(d), 0) if d.interactive else 0
	p.encode_u16(8, roundi(car.speed * 36.))
	p.encode_u16(10, roundi(car.rpm))
	p.encode_u16(12, clampi(roundi(car.rpm * 1000. / 12300.), 0, 1000))
	p.encode_u16(14, maxi(0, car.lap.number))
	if d.event_race:
		p.encode_u16(16, maxi(0, d.event_race.board.position))
	p.encode_u32(20, roundi(car.lap.elapsed * 1000.))
	p.encode_u32(24, roundi(best * 1000.))
	return [p]
