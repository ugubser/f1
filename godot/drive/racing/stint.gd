extends RefCounted
## One simulated tyre set. Wear, temperatures and grip
## are game estimates. Recorded tyre labels and timing never use this model.
const Tyres = preload("res://drive/tyres.gd")
const SLICKS := ["SOFT", "MEDIUM", "HARD"]
const RAIN := ["INTERMEDIATE", "WET"]
const COMPOUNDS := SLICKS + RAIN
const COLORS := {
	"SOFT": Color("ff394b"),
	"MEDIUM": Color("ffdc20"),
	"HARD": Color.WHITE,
	"INTERMEDIATE": Color("2ada68"),
	"WET": Color("2582ff")
}
const LIFE := {"SOFT": 18., "MEDIUM": 29., "HARD": 43., "INTERMEDIATE": 32., "WET": 38.}
const NEW_GRIP := {"SOFT": 1.026, "MEDIUM": 1., "HARD": .986, "INTERMEDIATE": .90, "WET": .81}
const WARM := {"SOFT": 77., "MEDIUM": 81., "HARD": 85., "INTERMEDIATE": 63., "WET": 54.}
const HOT := {"SOFT": 103., "MEDIUM": 108., "HARD": 113., "INTERMEDIATE": 88., "WET": 78.}
const SHORT := 10
# Baseline tyre lives were tuned for a 53-lap event. Scale by race
# fraction so a 10-lap race still asks for a service at either circuit.
const BASE_LAPS := 53
var life_scale := 1.
var compound: String
var wear := 0.
var temperature := 94.
var grip := 1.
var distance := 0.
var wear_rate := 1.
var lap_length: float
var nominal_life: float
var warm: float
var hot: float
var peak_grip: float
var water := 0.
var aquaplaning := 0.
var drag := 0.
var surface_grip := 1.
var treaded := false
var drainage := 0.
var remaining: int:
	get:
		return clampi(ceili(100. * (1. - wear)), 0, 100)


static func label(rubber: String) -> String:
	return "INTERS" if rubber == "INTERMEDIATE" else rubber


static func pattern(rubber: String) -> float:
	return 2. if rubber == "WET" else (1. if rubber == "INTERMEDIATE" else 0.)


func _init(length: float, laps: int, initial: String, full_laps := BASE_LAPS):
	lap_length = length
	life_scale = full_laps / float(BASE_LAPS)
	wear_rate = float(full_laps) / SHORT if laps == SHORT else 1.
	fit(initial, true)


func fit(rubber: String, grid := false):
	assert(rubber in COMPOUNDS)
	compound = rubber
	nominal_life = LIFE[compound] * lap_length * life_scale
	warm = WARM[compound]
	hot = HOT[compound]
	peak_grip = NEW_GRIP[compound]
	treaded = rubber in RAIN
	drainage = .90 if rubber == "WET" else (.50 if treaded else 0.)
	distance = 0.
	wear = 0.
	temperature = 94. if grid else 70.
	if treaded:
		temperature = warm + 8. if grid else 60.
	contact_patch(water, 0.)


func contact_patch(film: float, speed: float):
	water = film
	# Grooves carry water away. A worn set loses this capacity sooner.
	# Above the onset speed a thicker wedge unloads both axles smoothly.
	var onset := .20
	if compound == "WET":
		onset = .77
	elif treaded:
		onset = .47
	var pool := smoothstep(onset * (1. - .22 * wear), 1., water)
	aquaplaning = pool * Tyres.wedge(speed, drainage)
	var loss := .53 * smoothstep(.015, .58, water)
	if compound == "WET":
		loss = .18 * (1. - smoothstep(.05, .50, water)) + .11 * pool
	elif treaded:
		loss = .065 * (1. - smoothstep(.02, .22, water)) + .26 * smoothstep(.38, .92, water)
	surface_grip = (1. - loss) * (1. - Tyres.WEDGE_LOSS * aquaplaning)
	drag = speed * speed * water * (.00038 - .00016 * drainage)
	update_grip()


func apply_patch(tyres: Tyres):
	tyres.condition = grip
	tyres.water_drag = drag
	tyres.aquaplaning = aquaplaning
	tyres.drainage = drainage


func update_grip():
	# The first part of the stint has a broad grip plateau. The final
	# third loses time quickly, with enough grip left to limp to the pits.
	var used := .046 * smoothstep(.12, .8, wear) + .245 * smoothstep(.62, 1., wear)
	var cold := .14 * (1. - smoothstep(warm - 38., warm, temperature))
	var heat := .15 * smoothstep(hot, hot + 24., temperature)
	grip = peak_grip * (1. - used) * (1. - cold - heat) * surface_grip


func observe(dt: float, metres: float, speed: float, tyres: Tyres):
	var slip := tyres.understeer + absf(tyres.rear_slip) * 4.
	advance(dt, metres, speed, tyres.use_long, tyres.use_lat, slip)


func advance(
	dt: float, metres: float, speed: float, longitudinal: float, lateral: float, slip: float
):
	# Heat changes with time. Only the wear per metre is scaled for the
	# short strategy race. There is no wear when stationary in the box.
	var rolling := smoothstep(0., 4., speed)
	var load := minf(1.35, longitudinal * longitudinal + lateral * lateral) * rolling
	var scrub := clampf(slip, 0., 1.) * rolling
	var moving := smoothstep(1., 42., speed)
	var target := 32. + 51. * moving + 42. * load + 54. * scrub
	if water > 0. or treaded:
		target -= water * (7. + 32. * moving)
		if treaded:
			target += 23. * moving * (1. - smoothstep(.02, .44, water))
	var tau := 11. if target > temperature else lerpf(41., 24., moving)
	temperature += (target - temperature) * (1. - exp(-dt / tau))
	var stress := .84 + .62 * load + 1.9 * scrub + .5 * smoothstep(hot, hot + 16., temperature)
	if treaded:
		stress *= 1. + 1.7 * (1. - smoothstep(.01, .44 if compound == "WET" else .2, water))
	distance += metres
	wear = minf(1., wear + metres * stress * wear_rate / nominal_life)
	update_grip()


func rate_label() -> String:
	return "%.1f× wear" % wear_rate if wear_rate != 1. else "1× wear"


func estimate_laps() -> float:
	# Use the driver's observed use per metre after a representative sample.
	var per_lap := wear_rate * lap_length / nominal_life
	if distance > .6 * lap_length:
		per_lap = wear * lap_length / distance
	return (1. - wear) / maxf(.001, per_lap)


func state() -> String:
	if wear >= .9:
		return "WORN"
	if temperature >= hot + 1.:
		return "HOT"
	if temperature < warm - 1.:
		return "COLD"
	if wear >= .7:
		return "FADING"
	return "READY"
