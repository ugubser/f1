extends RefCounted
## Weather for the local Interactive exercise. The front follows the leader's
## race distance, so a change promised for lap four happens in that lap at
## every pace. Accumulation and traffic run on the fixed simulation clock.
enum Mode { DRY, SHOWERS, RAIN, STORM, FOG }
const Water = preload("res://drive/racing/water_grid.gd")
const NAMES := ["Dry", "Showers", "Rain", "Storm", "Fog"]
const START := ["MEDIUM", "MEDIUM", "INTERMEDIATE", "WET", "MEDIUM"]
const CHANGE := ["HARD", "INTERMEDIATE", "INTERMEDIATE", "INTERMEDIATE", "HARD"]
const HINTS := [
	"Clear skies    ·    Dry track throughout",
	"Dry start    ·    Showers, heavy rain, then drying",
	"Steady rain    ·    Start on intermediates",
	"Cloudburst    ·    Red flag risk, then clearing",
	"Morning mist    ·    Reduced visibility on a dry track"
]
var mode: Mode
var laps: int
var length: int
var progress := 0.
var rain := 0.
var fog := 0.
var cloud := 0.
var surface: Water
var tunnel: Vector2i
var interrupted := false
var clearing := 0.
var wet: bool:
	get:
		return surface != null
var enabled: bool:
	get:
		return mode != Mode.DRY


func _init(preset: Mode, distance: int, widths: PackedFloat32Array, roof := Vector2i.ZERO):
	mode = preset
	laps = distance
	length = widths.size()
	tunnel = roof
	conditions()
	if preset in [Mode.SHOWERS, Mode.RAIN, Mode.STORM]:
		surface = Water.new(widths, rain, tunnel)


func rain_at(station: float) -> float:
	if tunnel.x == tunnel.y:
		return rain
	# The camera's rain volume has a radius. Fade it at the portals.
	return rain * smoothstep(0., 16., maxf(tunnel.x - station, station - tunnel.y))


func forecast(fraction: float) -> float:
	var p := clampf(fraction, 0., 1.)
	match mode:
		Mode.SHOWERS:
			var rain_band := .44 * smoothstep(.30, .37, p) + .44 * smoothstep(.50, .565, p)
			return rain_band * (1. - smoothstep(.646, .70, p))
		Mode.RAIN:
			return .42 + .055 * sin(8. * PI * p)
		Mode.STORM:
			var tail := .36 * (1. - smoothstep(.69, .79, p))
			var front := .72 + .28 * smoothstep(.32, .413, p)
			return lerpf(front, tail, maxf(clearing, smoothstep(.43, .51, p)))
	return 0.


func mist(fraction: float) -> float:
	return (.55 + .22 * cos(fraction * TAU * 2.)) * (1. - smoothstep(.62, 1., fraction))


func conditions():
	rain = forecast(progress)
	cloud = maxf(rain, forecast(progress + .085))
	cloud = smoothstep(.01, .55, cloud)
	fog = .12 * cloud + .88 * rain * rain
	if mode == Mode.FOG:
		cloud = .8 - .53 * smoothstep(.42, .97, progress)
		fog = mist(progress)
	elif wet:
		fog = maxf(fog, surface.mean * .26)
		cloud = maxf(cloud, surface.mean * .87)


func update(tick: int, lead: float, field: Array):
	progress = maxf(progress, clampf(lead / (length * laps), 0., 1.))
	conditions()
	if not wet:
		return
	# Weather fronts on the one- and three-lap exercises move faster.
	if tick % 60 == 0 and tick and (rain > 0. or surface.peak > .0001):
		surface.fall(rain, .5 * maxf(1., 10. / laps))
	for driver in field:
		if driver.row.done:
			continue
		var amount := surface.mean
		if not driver.row.pit:
			amount = surface.sample(driver.station, driver.lane)
			if amount > .0001 and driver.speed > 0.:
				surface.sweep(driver.station, driver.lane, driver.speed * .05)
		driver.stint.contact_patch(amount, driver.speed)


func danger() -> int:
	# Dense spray limits visibility before it becomes impossible to
	# evacuate the water. A short shower can pass below either threshold.
	if not wet or interrupted:
		return 0
	if rain >= .96 and surface.mean > .64 and fog > .89:
		return 2
	if rain >= .78 and surface.peak > .78 and mode != Mode.STORM:
		return 1
	return 0


func suspension(fraction: float, field: Array):
	# Compress the passage of the storm into the red-flag countdown.
	# Race time, service and car motion stay frozen until the restart.
	clearing = smoothstep(0., .90, fraction)
	conditions()
	surface.fall(rain, 4.)
	for driver in field:
		if not driver.row.done:
			var film := (
				surface.mean if driver.row.pit else surface.sample(driver.station, driver.lane)
			)
			driver.stint.contact_patch(film, 0.)


func outlook(ahead_laps: float) -> float:
	return forecast(progress + ahead_laps / laps)


static func sky_label(amount: float) -> String:
	if amount >= .73:
		return "Heavy rain"
	if amount >= .28:
		return "Rain"
	if amount > .015:
		return "Drizzle"
	return "Clear"


func status() -> String:
	if mode == Mode.FOG:
		return "Fog" if fog > .32 else ("Mist" if fog > .06 else "Clear")
	if wet and rain <= .015:
		if surface.mean > .04:
			return "Drying"
		if cloud > .16:
			return "Overcast"
	return sky_label(rain)
