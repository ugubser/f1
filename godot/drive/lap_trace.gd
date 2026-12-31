extends RefCounted
## A private, local flying lap in monotonic milliseconds. The API never
## receives player telemetry. Store at most twenty minutes at 30 Hz.
const MAX_MS := 1200000
const MAX_BYTES := 1024 * 1024
var times := PackedInt32Array()
var stations := PackedFloat32Array()
var poses := PackedVector3Array()
var splits := PackedInt32Array()
var duration: int:
	get:
		return splits[-1] if splits.size() == 3 else 0


func record(car):
	var lap = car.lap
	if not lap.number or not splits.is_empty():
		return
	var finish: bool = lap.number > 1
	var ms := roundi(1000. * (lap.last_time if finish else lap.elapsed))
	if ms > MAX_MS:
		return
	if not finish and not times.is_empty() and ms - times[-1] < 32:
		return
	if finish:
		splits = lap.last_splits.duplicate()
		if not times.is_empty() and ms == times[-1]:
			times.resize(times.size() - 1)
			stations.resize(stations.size() - 1)
			poses.resize(poses.size() - 1)
	var s: float = car.track.length if finish else car.station
	if times.is_empty():
		ms = 0
		s = 0.
	times.append(ms)
	stations.append(maxf(s, stations[-1]) if not stations.is_empty() else s)
	poses.append(Vector3(car.position.x, car.position.y, car.heading))


func pose_at(ms: float) -> Vector4:
	if times.size() < 2 or ms < 0. or ms > times[-1]:
		return Vector4.ZERO
	var i := clampi(times.bsearch(ceili(ms)), 1, times.size() - 1)
	var w := inverse_lerp(times[i - 1], times[i], ms)
	var a := poses[i - 1]
	var b := poses[i]
	return Vector4(
		lerpf(a.x, b.x, w),
		lerpf(a.y, b.y, w),
		lerp_angle(a.z, b.z, w),
		lerpf(stations[i - 1], stations[i], w)
	)


func time_at(s: float, max_gap_ms := INF) -> float:
	if stations.size() < 2 or s < stations[0] or s > stations[-1]:
		return -1.
	var i := clampi(stations.bsearch(s), 1, stations.size() - 1)
	if times[i] - times[i - 1] > max_gap_ms:
		return -1.
	if stations[i] == stations[i - 1]:
		return times[i]
	var w := inverse_lerp(stations[i - 1], stations[i], s)
	return lerpf(times[i - 1], times[i], w)


## At racing speed two cars can be closer than the 30 Hz recording
## interval. Interpolate up to the current observation only. Never add a
## future sample, extend the saved trace or span a source gap.
func passage_at(s: float, current: float, ms: float, max_gap_ms: float) -> float:
	if stations.is_empty() or s <= stations[-1]:
		return time_at(s, max_gap_ms)
	if s > current or ms < times[-1] or ms - times[-1] > max_gap_ms:
		return -1.
	return lerpf(times[-1], ms, inverse_lerp(stations[-1], current, s))


func valid(length: int) -> bool:
	if (
		duration < 45000
		or duration > MAX_MS
		or splits[0] <= 0
		or splits[0] >= splits[1]
		or splits[1] >= duration
	):
		return false
	var count := times.size()
	if count < 2 or count != stations.size() or count != poses.size():
		return false
	if times[0] != 0 or times[-1] != duration or stations[0] != 0. or stations[-1] != length:
		return false
	for i in count:
		if not poses[i].is_finite() or not is_finite(stations[i]):
			return false
		if (
			i
			and (
				times[i] <= times[i - 1]
				or times[i] - times[i - 1] > 45
				or stations[i] < stations[i - 1]
			)
		):
			return false
	return true


func read_best(path: String, key: String, length: int) -> bool:
	if not path or not FileAccess.file_exists(path):
		return false
	var file := FileAccess.open(path, FileAccess.READ)
	if not file or file.get_length() > MAX_BYTES or file.get_length() < 32:
		return false
	var data = file.get_var(false)
	if not data is Dictionary or data.get("key") != key:
		return false
	if not (
		data.get("times") is PackedInt32Array
		and data.get("stations") is PackedFloat32Array
		and data.get("poses") is PackedVector3Array
		and data.get("splits") is PackedInt32Array
	):
		return false
	times = data.times
	stations = data.stations
	poses = data.poses
	splits = data.splits
	if valid(length):
		return true
	times.clear()
	stations.clear()
	poses.clear()
	splits.clear()
	return false


func save_best(path: String, key: String) -> bool:
	if not path:
		return true
	var temp := path + ".tmp"
	var file := FileAccess.open(temp, FileAccess.WRITE)
	if not file:
		return false
	file.store_var(
		{"key": key, "times": times, "stations": stations, "poses": poses, "splits": splits}
	)
	file.flush()
	var ok := file.get_error() == OK
	file.close()
	return (
		ok
		and (
			DirAccess.rename_absolute(
				ProjectSettings.globalize_path(temp), ProjectSettings.globalize_path(path)
			)
			== OK
		)
	)
