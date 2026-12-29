extends "live.gd"
## Explicit diagnostic launch only. The usual paused game never sends forces.
const Check = preload("check_force.gd")
var banner: Label
var since := -1
var with_display := false
var held := true
var tick := -1
var sent := -1
var last_usb := -1
var sequence := 0


func start():
	super()
	if not force or "--firm" in OS.get_cmdline_user_args():
		return
	var layer := CanvasLayer.new()
	layer.layer = 100
	root.add_child(layer)
	banner = Label.new()
	banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	banner.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner.add_theme_font_size_override("font_size", 17)
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color("#102234")
	bg.content_margin_top = 6
	bg.content_margin_bottom = 6
	banner.add_theme_stylebox_override("normal", bg)
	layer.add_child(banner)


func cancel():
	if since >= 0:
		if not force.failed:
			force.send_strengths(Vector2i.ZERO)
		print("Paused kerb check released after ", Time.get_ticks_msec() - since, " ms")
	since = -1


func sample():
	var d = viewer.drive if is_instance_valid(viewer) else null
	if not banner:
		super()
		return
	var now := Time.get_ticks_msec()
	var gap := now - tick
	tick = now
	var a := Input.is_physical_key_pressed(KEY_F8)
	var b := Input.is_physical_key_pressed(KEY_F9)
	banner.visible = d != null and d.paused
	if not banner.visible or not d.focused or not root.has_focus():
		cancel()
		held = true
		super()
		return
	super()
	var c = d.controls
	var ok: bool = c.device >= 0 and c.wheel and c.ready() and not force.failed
	if ok:
		var info := Input.get_joy_info(c.device)
		ok = int(info.get("vendor_id", 0)) == 0x044f and int(info.get("product_id", 0)) == 0xb696
	var offset := INF
	if ok:
		offset = Input.get_joy_axis(c.device, c.binding.steering) - c.binding.centre
	var display = d.dashboard.output if d.dashboard.usb else null
	var available: bool = display != null and not display.failed
	var pressed := a != b and (not b or available) and (since < 0 or b == with_display)
	var next := Check.hold_start(since, now, gap, ok, pressed, held, offset, Check.BUMP_HOLD_MS)
	held = a or b
	if next < 0:
		cancel()
		banner.modulate = Color.WHITE
		if not ok:
			banner.text = "Kerb test unavailable   /   Check the wheel and calibration"
		elif held or absf(offset) > .10:
			banner.text = "Release both keys and centre the wheel to reset"
		else:
			banner.text = "Hold F8 for kerb test     |     Hold F9 for kerb + USB     |     Release to stop (2 s max)"
		return
	if since < 0:
		since = next
		with_display = b
		print("Paused kerb check started. Dashboard=", b)
	var elapsed := now - since
	if now - sent >= 16:
		force.send_strengths(Vector2i.ZERO, Check.bench_wave(elapsed))
		sent = now
	if with_display and now - last_usb >= 50:
		var p: PackedByteArray = display.packets(d)[0]
		p[7] = sequence % 4
		display.send_one(p)
		sequence += 1
		last_usb = now
	banner.modulate = Color("#82ffd0")
	banner.text = "Kerb request %s   /   %.1f s left   /   Release to stop" % [
		"with USB" if with_display else "without USB", (Check.BUMP_HOLD_MS - elapsed) / 1000.]


func _finalize():
	cancel()
	super()
