extends RefCounted
## A simplified combined-slip model for the two axles. Wheel contact sets
## grip and drag. Requested braking and cornering compete for one ellipse.
const Track = preload("res://drive/track.gd")
const Surface = preload("res://drive/surface.gd")
const CarSpec = preload("res://drive/racing/performance.gd")
var tune := CarSpec.new()
const WEDGE_LOSS := .53
const BRAKE_SLICES := 10
var grip := 1.
# Only Interactive varies set condition. Practice, recorded races and time
# trials keep a neutral multiplier and the same reference physics.
var condition := 1.
var water_drag := 0.
var aquaplaning := 0.
var drainage := 0.
var resistance := 0.
var kind := Surface.Kind.ROAD
var outside := false
var on_kerb := false
var kerb_entries := 0
var yaw_rate := 0.
var rear_slip := 0.
var understeer := 0.
var use_long := 0.
var use_lat := 0.


func sample(track: Track, station: float, position: Vector2, axis: Vector2, lateral: float):
	var was_on_kerb := on_kerb
	kind = Surface.Kind.ROAD
	outside = false
	on_kerb = false
	grip = 1.
	resistance = 0.
	# Most ticks are entirely on asphalt, well clear of the verge.
	if absf(lateral) < track.widths[int(station)] - 2.6:
		return
	var side := Vector2(-axis.y, axis.x)
	var touching := 0
	for hub in Surface.WHEELS:
		var point: Vector2 = position + axis * hub.x + side * hub.y
		var s := track.project(point, station)
		var offset := track.direction(int(s)).cross(point - track.point(s))
		var ground := track.surface.kind(int(s), offset)
		kind = maxi(kind, ground)
		grip -= (1. - Surface.GRIP[ground]) * .25
		resistance += Surface.RESISTANCE[ground] * .25
		on_kerb = on_kerb or ground == Surface.Kind.KERB
		# A tyre touching the painted edge keeps the lap legal.
		touching += int(absf(offset) <= track.surface.edge(int(s), offset) + .15)
	outside = touching == 0
	# A whole contact can fall between two rendered frames.
	if on_kerb and not was_on_kerb:
		kerb_entries += 1


func reset():
	yaw_rate = 0.
	rear_slip = 0.
	understeer = 0.
	use_long = 0.
	use_lat = 0.


func pit_surface():
	reset()
	grip = 1.
	kind = Surface.Kind.ROAD
	resistance = 0.
	outside = false
	on_kerb = false


static func steering_limit(speed_squared: float) -> float:
	return minf(.131, 16.4 / maxf(1., speed_squared) + .0053)


static func wedge(speed: float, tread: float) -> float:
	return smoothstep(40. + tread * 18., 87. + 9. * tread, absf(speed))


static func brake_force(v2: float) -> float:
	return 17.8 + .0037 * v2


static func traction(v2: float) -> float:
	return 18.4 + .0037 * v2


static func cornering(v2: float) -> float:
	return 16.4 + .0053 * v2


func corner_brake(v2: float, curve: float) -> float:
	# The same friction ellipse as forces(). Reserve the requested
	# cornering force, leaving at least 60% of the braking capacity.
	var mu := grip * condition
	var side := minf(.8, absf(curve) * v2 / (cornering(v2) * mu * tune.corner))
	return sqrt(1. - side * side) * traction(v2) * mu / brake_force(v2)


static func drag(v2: float, throttle: float, coupling := 1., aero := 1.) -> float:
	return .33 + .00101 * v2 * aero + (1. - throttle) * 1.15 * coupling


func wet_stopping(speed: float, target: float) -> float:
	# Predict a straight-line stop on this patch. Integrate equal kinetic
	# energy steps. Grip recovers as the water wedge collapses, and less
	# energy is lost to water and air drag at lower speeds.
	var v2 := speed * speed
	var step := (v2 - target * target) / BRAKE_SLICES
	var loaded := condition / (1. - WEDGE_LOSS * aquaplaning)
	var loss := WEDGE_LOSS * aquaplaning / maxf(.0001, wedge(speed, drainage))
	var metres := 0.
	for i in BRAKE_SLICES:
		var q := v2 - (i + .5) * step
		var mu := loaded * (1. - loss * wedge(sqrt(q), drainage))
		var decel := minf(brake_force(q), .985 * traction(q) * mu) * tune.braking
		decel += drag(q, 0., 1., tune.drag) + water_drag * q / v2
		metres += step / (2. * decel)
	return metres


func forces(speed: float, curve: float, drive: float, brake: float, dt: float) -> float:
	var v2 := speed * speed
	# Quadratic downforce increases both budgets. Normalised tyre loads
	# are clamped even on grass and gravel. Braking gets first priority.
	var lateral := cornering(v2) * grip * condition * tune.corner
	var longitudinal := traction(v2) * grip * condition * tune.braking
	var demand := drive - brake_force(v2) * brake * tune.braking
	var lat := curve * v2 / lateral
	var long_request := demand / longitudinal
	var total := sqrt(long_request * long_request + lat * lat)
	var reserve := .24 if brake > 0. else .74
	use_long = clampf(long_request / lerpf(1., maxf(1., total), reserve), -.985, .985)
	var room := sqrt(maxf(0., 1. - use_long * use_long))
	use_lat = clampf(lat, -room, room)
	understeer = maxf(0., absf(lat) - room) if brake > 0. else 0.
	# Front saturation opens the line. Excess demand at the driven rear
	# axle adds a small, damped yaw moment and tyre slip on exit.
	var overload := maxf(0., total - 1.) if demand > 0. else 0.
	var slip := signf(curve) * clampf(overload * .22, 0., .105) * smoothstep(0., .4, absf(lat))
	rear_slip = lerpf(rear_slip, slip, 1. - exp(-dt * 9.))
	var rate := (use_lat * lateral / speed if speed > .1 else curve * speed) + 2.4 * rear_slip
	yaw_rate = lerpf(yaw_rate, rate, 1. - exp(-dt * 28.))
	return use_long * longitudinal - resistance * (1. + .00035 * v2) - water_drag
