extends SceneTree
## Offline Drive integration checks. No child process, USB or network.
var failures := 0


func _initialize():
	exercise.call_deferred()


func expect(ok: bool, label: String):
	if not ok:
		failures += 1
		push_error(label)


func exercise():
	var viewer = load("res://main.tscn").instantiate()
	root.add_child(viewer)
	viewer.set_process(false)
	var d = viewer.drive
	d.controls.file = ""
	d.controls.select(-1)
	var usb = load("res://sf1000/tools/usb.gd").new()
	d.resume()
	for i in 150:
		d.advance(1. / 60., Vector3(0, 1, 0), false)
	var p: PackedByteArray = usb.packets(d)[0]
	expect(p.size() == 28 and p.slice(0, 4).get_string_from_ascii() == "DRV1", "header")
	expect(p[4] == 48 + d.car.gear and d.car.gear > 1, "automatic shift")
	expect(p.decode_u16(8) == roundi(d.car.speed * 36.), "tenths of km/h")
	expect(p.decode_u16(10) == roundi(d.car.rpm) and p[5] in range(1, 16), "RPM and LEDs")
	expect(p[6] == 0 and p.decode_u16(16) == 0, "solo flags and position")
	expect(p.decode_u32(24) == 0, "no personal best yet")
	var wifi = load("res://sf1000/tools/display.gd").new()
	expect(wifi.packets(d).size() == 5, "Wi-Fi batch preserved")
	d.pause()
	d.change_mode("interactive")
	d.resume()
	for i in 430:
		d.update(1. / 60.)
	for i in 90:
		d.advance(1. / 60., Vector3(0, 1, 0), false)
	expect(not d.paused and d.interactive != null, "Interactive driving")
	usb.best = 87.123
	p = usb.packets(d)[0]
	expect(p.decode_u16(16) == d.event_race.board.position, "position")
	expect(p.decode_u16(14) == d.car.lap.number, "lap")
	expect(p.decode_u32(20) == roundi(d.car.lap.elapsed * 1000.), "elapsed time")
	expect(p.decode_u32(24) == 87123, "personal best")
	var ctrl = d.interactive.sim.control
	ctrl.blue = "test"
	ctrl.phase = ctrl.Phase.GREEN
	expect(usb.packets(d)[0][6] == 3, "blue")
	ctrl.phase = ctrl.Phase.YELLOW
	ctrl.site = d.car.station
	expect(usb.packets(d)[0][6] == 1, "local yellow takes priority over blue")
	ctrl.phase = ctrl.Phase.RED
	expect(usb.packets(d)[0][6] == 2, "red")
	ctrl.blue = ""
	ctrl.phase = ctrl.Phase.GREEN
	expect(usb.packets(d)[0][6] == 0, "green clears flags")
	expect(not viewer.race.api.active, "offline")
	print("Drive USB checks: ", failures, " failures")
	quit(int(failures > 0))
