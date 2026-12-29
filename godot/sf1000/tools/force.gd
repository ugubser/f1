extends "res://sf1000/usb.gd"
## An independent latest-only pipe. No raw force direction or device commands.
const Surface = preload("res://drive/surface.gd")
var active := false
var bump_requests := 0
var peak_bump := 0
var previous := 0
var strength := 0.0
var damping := 0.0
var requests := 0
var peak_force := Vector2i.ZERO
var seen_moving := false
var contact_until := 0
var contact := Vector2i.ZERO
var on_kerb := false


# The tyre model already samples the ground under each wheel. The roughest
# contact wins, even when the other tyres are still within the white lines.
# Return magnitude in driver units and one full cycle length in milliseconds.
static func surface_bump(kind: int, speed: float) -> Vector2i:
	if kind == Surface.Kind.ROAD or speed <= 2. or not is_finite(speed):
		return Vector2i.ZERO
	var magnitude: int
	var period: int
	match kind:
		Surface.Kind.KERB:
			magnitude = 800
			period = 70
		Surface.Kind.APRON:
			magnitude = 260
			period = 60
		Surface.Kind.GRASS:
			magnitude = 520
			period = 80
		Surface.Kind.GRAVEL:
			magnitude = 720
			period = 56
		_:
			return Vector2i.ZERO
	# Keep the same period as the bench test when clipping a kerb.
	var kerb := kind == Surface.Kind.KERB
	var amount := roundi(magnitude * smoothstep(2., 10. if kerb else 16., speed))
	if not amount:
		return Vector2i.ZERO
	var faster := 0 if kerb else roundi(10. * smoothstep(16., 52., speed))
	return Vector2i(amount, maxi(50, period - faster))


# Keep the initial kerb hit perceptible even if only one wheel clips the
# edge for a frame. A stop, stall, lost focus or pause cancels it immediately.
func road_feedback(kind: int, speed: float, now: int) -> Vector2i:
	if speed <= 2. or not is_finite(speed):
		clear_contact()
		return Vector2i.ZERO
	var wave := surface_bump(kind, speed)
	if kind == Surface.Kind.KERB and not on_kerb:
		contact = wave
		contact_until = now + 360000
		print("FFB kerb at ", roundi(speed * 3.6), " km/h, request ", wave.x)
	on_kerb = kind == Surface.Kind.KERB
	if now < contact_until and contact.x > wave.x:
		return contact
	return wave


func clear_contact():
	contact_until = 0
	contact = Vector2i.ZERO
	on_kerb = false


func coefficients(car, dt: float) -> Vector2i:
	var tyres = car.tyres
	var moving := smoothstep(0.5, 12., car.speed)
	var grip := clampf(tyres.grip * tyres.condition, 0., 1.)
	var load := clampf(absf(tyres.use_lat), 0., 1.)
	var slip := clampf(tyres.understeer + absf(tyres.rear_slip) * 3., 0., .85)
	var align := moving * grip * (1. - slip) * (420. + 360. * load)
	var drag := moving * (80. + 80. * (1. - grip) + (40. if tyres.on_kerb else 0.))
	strength = move_toward(strength, align, 1400. * dt)
	damping = move_toward(damping, drag, 600. * dt)
	return Vector2i(roundi(strength), roundi(damping))


func update(d, now: int):
	if failed or not worker.is_started():
		return
	var enabled: bool = (
		d != null and d.focused and not d.paused and not d.car.stopped and not d.car.crashed
		and d.controls.device >= 0 and d.controls.wheel and d.controls.ready() and d.car.speed > .5
	)
	if enabled:
		var info := Input.get_joy_info(d.controls.device)
		enabled = int(info.get("vendor_id", 0)) == 0x044f and int(info.get("product_id", 0)) in [0xb692, 0xb696]
	if d != null and d.car.speed > .5 and not seen_moving:
		seen_moving = true
		print("FFB at first movement: wheel=", d.controls.wheel, " ready=", d.controls.ready(),
			" focused=", d.focused, " enabled=", enabled)
	if not enabled and not active:
		return
	var bump := Vector2i.ZERO
	if enabled and active and now - previous < 80000:
		# Observe contact even when this frame is too early for a pipe write.
		bump = road_feedback(d.car.tyres.kind, d.car.speed, now)
	if enabled and now - previous < 16000:
		return
	var values := Vector2i.ZERO
	if not enabled or now - previous >= 80000:
		clear_contact()
		strength = 0.
		damping = 0.
	elif active:
		values = coefficients(d.car, (now - previous) / 1000000.)
	previous = now
	active = enabled
	send_strengths(values, bump)


func send_strengths(values: Vector2i, bump := Vector2i.ZERO):
	if bump.x:
		bump_requests += 1
		peak_bump = maxi(peak_bump, bump.x)
		if bump_requests == 1:
			print("FFB sending surface vibration.")
	if values != Vector2i.ZERO:
		requests += 1
		peak_force = peak_force.max(values)
		if requests == 1:
			print("FFB sending spring and damper requests.")
	var packet := "FFB2".to_ascii_buffer()
	packet.resize(12)
	packet.encode_u16(4, values.x)
	packet.encode_u16(6, values.y)
	packet.encode_u16(8, bump.x)
	packet.encode_u16(10, bump.y)
	send_one(packet)


func stop():
	if worker.is_started():
		print("FFB surface requests=", bump_requests, " peak bump=", peak_bump)
		print("FFB nonzero requests=", requests, " peak spring=", peak_force.x, " damper=", peak_force.y)
	super()
