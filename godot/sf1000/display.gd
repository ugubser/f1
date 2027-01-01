extends RefCounted
## Drive -> SF1000, using the F1 2020 little-endian UDP format.
## Game state is sampled on the main thread. The network thread sees only
## immutable byte arrays. It never waits for a reply or calls into the game.
# Header and player slot zero in each packet. Remaining car slots and
# fields that Drive does not model stay zero. Offsets follow the F1 2020
# specification linked in the companion README.
const H := 24
const PORT := 20777
const INTERVAL := 50000  # microseconds, 20 Hz
const RUBBER := {"SOFT": 16, "MEDIUM": 17, "HARD": 18, "INTERMEDIATE": 7, "WET": 8}
# The F1 2020 packet has no Miami or Las Vegas ID. The catalog
# returns the signed -1 byte for any circuit outside that protocol.
const Catalog = preload("res://drive/catalog.gd")
# F1 2020 team slots. Rebranded outfits use their predecessor's slot.
const TEAMS := {
	"Mercedes": 0,
	"Ferrari": 1,
	"Red Bull Racing": 2,
	"Williams": 3,
	"Aston Martin": 4,
	"Alpine": 5,
	"RB": 6,
	"Haas F1 Team": 7,
	"McLaren": 8,
	"Kick Sauber": 9
}
var worker := Thread.new()
var wake := Semaphore.new()
var gate := Mutex.new()
var latest: Array = []
var exiting := false
var frame := 0
var uid := 0
var lap_id := 0
var timestamp := 0.
var due := 0
var refresh := true
var best := 0.
var best_lap := 0
var best_splits := PackedInt32Array()
var last_lap := 0
var _result := 0  # -1 = local send error, 0 = idle, 1 = submitted to UDP


func result() -> int:
	gate.lock()
	var state := _result
	gate.unlock()
	return state


static func local_address(ip: String) -> bool:
	if not ip.is_valid_ip_address():
		return false
	var fields := ip.split(".")
	if fields.size() != 4:
		return false
	for field in fields:
		if field != str(int(field)):
			return false
	if fields[3] in ["0", "255"]:
		return false
	return (
		fields[0] == "10"
		or ip.begins_with("192.168.")
		or (fields[0] == "172" and int(fields[1]) >= 16 and int(fields[1]) <= 31)
	)


func open(ip: String, port := PORT) -> bool:
	# Only the offline tests use an ephemeral port on loopback.
	if worker.is_started() or exiting:
		return false
	if ip != "127.0.0.1" and (port != PORT or not local_address(ip)):
		return false
	return worker.start(output.bind(ip, port)) == OK


func output(ip: String, port: int):
	var udp := PacketPeerUDP.new()
	var failed := false
	while true:
		wake.wait()
		gate.lock()
		var batch := latest
		latest = []
		var done := exiting
		gate.unlock()
		if done:
			break
		if batch.is_empty():
			continue
		var success := udp.set_dest_address(ip, port) == OK
		for data in batch:
			if not success or udp.put_packet(data) != OK:
				success = false
				udp.close()
				break
		gate.lock()
		_result = 1 if success else -1
		gate.unlock()
		if not success and not failed:
			print("SF1000 send failed. Check Local Network access and Wi-Fi. Driving continues.")
		elif success and failed:
			print("SF1000 output resumed.")
		failed = not success
	udp.close()


func stop():
	if not worker.is_started():
		return
	gate.lock()
	exiting = true
	latest = []
	gate.unlock()
	wake.post()
	worker.wait_to_finish()


func hold():
	if refresh:
		return
	refresh = true
	gate.lock()
	latest = []
	gate.unlock()


func update(d, now: int):
	if not worker.is_started() or d == null or d.paused or not d.focused or d.controls.disconnected:
		hold()
		return
	track_lap(d)
	if refresh:
		due = now
	if now < due:
		return
	# Skip missed frames, never catch up in bursts.
	due += INTERVAL
	if due <= now:
		due = now + INTERVAL
	var batch := packets(d)
	frame += 1
	refresh = false
	gate.lock()
	var idle := latest.is_empty()
	latest = batch
	gate.unlock()
	if idle:
		wake.post()


func track_lap(d):
	var lap = d.car.lap
	if lap_id != lap.get_instance_id():
		lap_id = lap.get_instance_id()
		uid = Time.get_ticks_usec() + int(Time.get_unix_time_from_system()) * 1000000
		frame = 0
		last_lap = 0
		best = 0.
		best_lap = 0
		best_splits.clear()
		# A weekend creates a fresh car clock for each flying attempt.
		# Keep the previous best and its real splits within this phase only.
		if "timing" in d and d.timing and d.timing.personal:
			best_splits = PackedInt32Array(d.timing.personal)
			best = best_splits[2] * .001
			best_lap = d.timing.best_run
		refresh = true
	timestamp = d.car.running_time
	if lap.number != last_lap:
		if lap.last_valid and lap.last_time > 0. and (best == 0. or lap.last_time < best):
			best = lap.last_time
			best_lap = d.timing.ordinal if "timing" in d and d.timing else lap.number - 1
			best_splits = lap.last_splits.duplicate()
		last_lap = lap.number


func packets(d) -> Array:
	var batch: Array = []
	if refresh or frame % 10 == 0:
		batch.append(session(d))
	if refresh or frame % 100 == 0:
		batch.append(participant(d))
	batch.append(laps(d))
	batch.append(status(d))
	batch.append(telemetry(d))
	return batch


func packet(kind: int, size: int) -> PackedByteArray:
	var p := PackedByteArray()
	p.resize(size)
	p.encode_u16(0, 2020)
	p[2] = 1
	p[3] = 16
	p[4] = 1
	p[5] = kind
	p.encode_u64(6, uid)
	p.encode_float(14, timestamp)
	p.encode_u32(18, frame)
	p[23] = 255
	return p


func session(d) -> PackedByteArray:
	var p := packet(1, 251)
	if d.interactive:
		var sim = d.interactive.sim
		var sky = sim.weather
		if sky:
			p[H] = {"Heavy rain": 4, "Rain": 4, "Drizzle": 3, "Overcast": 2}.get(sky.status(), 0)
		p[H + 124] = 2 if sim.control.vsc else (1 if sim.control.convoy else 0)
	p[H + 3] = d.event_race.board.distance if d.event_race else 0
	p.encode_u16(H + 4, d.track.length)
	p[H + 6] = 10 if d.event_race else (12 if d.trial else 1)
	# The 2020 protocol predates Sprints. Use Q1–Q3 for both
	# qualifying sequences, and a race packet for both grid starts.
	if "timing" in d and d.timing:
		var stage: String = d.timing.stage
		p[H + 6] = int(stage.right(1)) + (0 if stage.begins_with("FP") else 4)
		p.encode_u16(H + 9, ceili(d.timing.left(d.car) * .001))
		p.encode_u16(H + 11, d.timing.Timing.MINUTES[stage] * 60)
	p[H + 7] = Catalog.track_id_2020(d.track.id)
	p[H + 13] = d.track.pit_kmh
	return p


func participant(d) -> PackedByteArray:
	var p := packet(4, 1213)
	p[H] = 1
	p[H + 2] = 255
	# The older standalone companion only knows the original Ferrari.
	var number: int = d.number if "number" in d else 16
	var roster = d.track.roster if "roster" in d.track else null
	p[H + 3] = TEAMS.get(roster.team(number), 255) if roster else 1
	p[H + 4] = number
	var name: PackedByteArray = (roster.driver_name(number) if roster else "Drive").to_utf8_buffer()
	for i in mini(47, name.size()):
		p[H + 6 + i] = name[i]
	return p


# Drive stores cumulative split times. F1 uses individual sector durations.
func write_splits(p: PackedByteArray, at: int, times: PackedInt32Array):
	var previous := 0
	for i in times.size():
		var ms := times[i] - previous
		if ms >= 0 and ms <= 65535:
			p.encode_u16(at + 2 * i, ms)
		previous = times[i]


func laps(d) -> PackedByteArray:
	var p := packet(2, 1190)
	var car = d.car
	var lap = car.lap
	p.encode_float(H, lap.last_time)
	p.encode_float(H + 4, lap.elapsed)
	write_splits(p, H + 8, lap.splits)
	p.encode_float(H + 12, best)
	p[H + 16] = clampi(best_lap, 0, 255)
	write_splits(p, H + 17, best_splits)
	var local_distance := float(car.station)
	if lap.opening or lap.number == 0:
		local_distance -= d.track.length
	var total := float(maxi(0, lap.number - 1) * d.track.length + local_distance)
	if d.event_race:
		var board = d.event_race.board
		if is_finite(board.player.progress):
			total = board.player.progress
			local_distance = total - maxi(0, lap.number - 1) * d.track.length
		p[H + 44] = board.position
		p[H + 50] = int(d.interactive.sim.player.spec.slot) if d.interactive else board.slot
	if d.interactive:
		var sim = d.interactive.sim
		p[H + 46] = 2 if sim.pit.in_lane else 0
		p[H + 49] = clampi(sim.player.row.ruling.outstanding, 0, 255)
	p.encode_float(H + 32, local_distance)
	p.encode_float(H + 36, total)
	p[H + 45] = clampi(lap.number, 0, 255)
	p[H + 47] = clampi(lap.sector - 1, 0, 2)
	p[H + 48] = int(not lap.valid)
	p[H + 51] = 1 if d.trial else 4
	if "timing" in d and d.timing:
		p[H + 44] = d.timing.position
		p[H + 45] = d.timing.ordinal
		p[H + 51] = 1 if lap.number else 3
	p[H + 52] = 2
	return p


func flag(d) -> int:
	var ctrl = d.interactive.sim.control
	if ctrl.phase in [ctrl.Phase.STOPPING, ctrl.Phase.RED]:
		return 4
	if ctrl.convoy or ctrl.vsc or ctrl.phase == ctrl.Phase.RESTART or ctrl.local(d.car.station):
		return 3
	if not ctrl.blue.is_empty():
		return 2
	return 1


# The older standalone companion has no practice estimate. Recorded GP
# supplies no comparable wear measurement for the player.
static func displayed_set(d):
	if d.interactive:
		return d.interactive.sim.player.stint
	if "practice_set" in d.car and (not "gp" in d or not d.gp):
		return d.car.practice_set
	return null


func status(d) -> PackedByteArray:
	var p := packet(7, 1344)
	p.encode_u16(H + 17, 12300)
	p.encode_u16(H + 19, 4100)
	p[H + 21] = 8
	p[H + 42] = 255
	if d.interactive:
		p[H + 4] = int(d.interactive.sim.pit.limited)
		p[H + 42] = flag(d)
	var stint = displayed_set(d)
	if stint:
		for i in 4:
			p[H + 25 + i] = clampi(roundi(100. * stint.wear), 0, 100)
		p[H + 30] = RUBBER.get(stint.compound, 0)
		p[H + 31] = clampi(floori(stint.distance / d.track.length), 0, 255)
	return p


func telemetry(d) -> PackedByteArray:
	var p := packet(6, 1307)
	var car = d.car
	p.encode_u16(H, roundi(car.speed * 3.6))
	p.encode_float(H + 2, car.throttle)
	p.encode_float(H + 6, car.steer)
	p.encode_float(H + 10, car.brake)
	p[H + 14] = clampi(roundi(d.controls.clutch * 100.), 0, 100)
	p[H + 15] = car.gear
	p.encode_u16(H + 16, roundi(car.rpm))
	if "gearbox" in car:
		p[H + 19] = car.gearbox.lights()
		p[-1] = car.gearbox.suggested()
	else:
		# The standalone 0.48.0 companion also uses this encoder.
		p[H + 19] = clampi(roundi((car.rpm - 6300.) * 100. / 5460.), 0, 100)
	var stint = displayed_set(d)
	if stint:
		# One aggregate set in Drive. No individual wheel or carcass sensors.
		var temp := clampi(roundi(stint.temperature), 0, 255)
		for i in 8:
			p[H + 28 + i] = temp
	# Both multi-function display panels are closed.
	p[-3] = 255
	p[-2] = 255
	return p
