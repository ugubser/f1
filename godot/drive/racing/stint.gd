extends RefCounted
## One set of dry tyres in the offline race. Wear, temperatures and grip
## are game estimates. Recorded tyre labels and timing never use this model.
const COMPOUNDS := ["SOFT", "MEDIUM", "HARD"]
const COLORS := {"SOFT": Color("ff394b"), "MEDIUM": Color("ffdc20"), "HARD": Color.WHITE}
const LIFE := {"SOFT": 18., "MEDIUM": 29., "HARD": 43.}
const NEW_GRIP := {"SOFT": 1.026, "MEDIUM": 1., "HARD": .986}
const WARM := {"SOFT": 77., "MEDIUM": 81., "HARD": 85.}
const HOT := {"SOFT": 103., "MEDIUM": 108., "HARD": 113.}
const SHORT := 10
const FULL := 53
const ACCELERATED := float(FULL) / SHORT
const DISTANCES := [1, 3, SHORT, FULL]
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
var remaining: int:
	get:
		return clampi(ceili(100. * (1. - wear)), 0, 100)


func _init(length: float, laps: int, initial: String):
	lap_length = length
	wear_rate = ACCELERATED if laps == SHORT else 1.
	fit(initial, true)


func fit(rubber: String, grid := false):
	assert(rubber in COMPOUNDS)
	compound = rubber
	nominal_life = LIFE[compound] * lap_length
	warm = WARM[compound]
	hot = HOT[compound]
	peak_grip = NEW_GRIP[compound]
	distance = 0.
	wear = 0.
	temperature = 94. if grid else 70.
	update_grip()


func update_grip():
	# The first part of the stint has a broad grip plateau. The final
	# third loses time quickly, with enough grip left to limp to the pits.
	var used := .046 * smoothstep(.12, .8, wear) + .245 * smoothstep(.62, 1., wear)
	var cold := .14 * (1. - smoothstep(warm - 38., warm, temperature))
	var heat := .15 * smoothstep(hot, hot + 24., temperature)
	grip = peak_grip * (1. - used) * (1. - cold - heat)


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
	var tau := 11. if target > temperature else lerpf(41., 24., moving)
	temperature += (target - temperature) * (1. - exp(-dt / tau))
	var stress := .84 + .62 * load + 1.9 * scrub + .5 * smoothstep(hot, hot + 16., temperature)
	distance += metres
	wear = minf(1., wear + metres * stress * wear_rate / nominal_life)
	update_grip()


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
