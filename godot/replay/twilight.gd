extends RefCounted
## Light over Yas Marina follows the same UTC instant as the cars, including seeks.
## A tour has no replay time. Hold it at the floodlit qualifying look.
const SITE := Vector2(54.605463, 24.46997)
const MONTHS := [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
const DARK := Vector3(-.8660254, -.258819, .427)
var sky: ShaderMaterial
var env: Environment
var sun: DirectionalLight3D
var surfaces: Array[ShaderMaterial]
var arrays: Array[OmniLight3D] = []
var intensity := PackedFloat32Array()
var last_second := -2
var daylight := -1.0


func _init(
	environment: Environment, key: DirectionalLight3D, panels: Array[ShaderMaterial], lamps: Node
):
	env = environment
	sun = key
	surfaces = panels
	sky = ShaderMaterial.new()
	sky.shader = preload("res://art/abudhabi/sky.gdshader")
	env.sky.sky_material = sky
	for light in lamps.get_children():
		# Keep the tunnel strips fully lit even before sundown.
		if light is OmniLight3D and light.omni_range > 10.:
			arrays.append(light)
			intensity.append(light.light_energy)
	present(-1.)


static func direction(utc: int) -> Vector3:
	# NOAA fractional-year approximation in the survey's east / up / south axes.
	var date := Time.get_datetime_dict_from_unix_time(utc)
	var year: int = date.year
	var leap := year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
	var day: int = MONTHS[date.month - 1] + date.day - 1
	if leap and date.month > 2:
		day += 1
	var minute := (utc % 86400) / 60.
	var g := TAU * (day + minute / 1440. - .5) / (366. if leap else 365.)
	var eq := (
		229.18
		* (
			.000075
			+ .001868 * cos(g)
			- .032077 * sin(g)
			- .014615 * cos(2. * g)
			- .040849 * sin(2. * g)
		)
	)
	var dec := (
		.006918
		- .399912 * cos(g)
		+ .070257 * sin(g)
		- .006758 * cos(2. * g)
		+ .000907 * sin(2. * g)
		- .002697 * cos(3. * g)
		+ .00148 * sin(3. * g)
	)
	var angle := deg_to_rad((minute + eq) * .25 + SITE.x - 180.)
	var lat := deg_to_rad(SITE.y)
	var m := cos(dec) * cos(angle)
	return Vector3(
		-cos(dec) * sin(angle),
		cos(lat) * m + sin(lat) * sin(dec),
		sin(lat) * m - cos(lat) * sin(dec)
	)


func present(utc_ms: float):
	var second := floori(utc_ms * .001) if utc_ms >= 0. else -1
	if second == last_second:
		return
	last_second = second
	var aim := direction(second) if second >= 0 else DARK.normalized()
	var elevation := rad_to_deg(asin(clampf(aim.y, -1., 1.)))
	var phase := smoothstep(-9.25, 5.8, elevation)
	if daylight == 0. and phase == 0.:
		return
	if phase == 0.:
		aim = DARK.normalized()
	daylight = phase
	var daylight_color := smoothstep(-2.4, 12., elevation)
	var glow := 1. - smoothstep(.5, 10., absf(elevation - .65))
	var direct := smoothstep(-.75, 4.8, elevation)
	sky.set_shader_parameter("sun_direction", aim)
	sky.set_shader_parameter("day", daylight_color)
	sky.set_shader_parameter("twilight", glow)
	sun.look_at(-Vector3(aim.x, maxf(.074, aim.y), aim.z).normalized())
	sun.light_color = Color("bbcfff").lerp(
		Color("ffae70").lerp(Color("fff5db"), daylight_color), phase
	)
	sun.light_energy = .112 + direct * (1.69 + daylight_color * .55)
	env.ambient_light_color = Color("bbc7ee").lerp(Color("f6e3da"), phase)
	env.ambient_light_energy = .182 + .34 * phase + .1 * daylight_color
	env.fog_light_color = Color("474a6a").lerp(Color("ffbaa2"), glow).lerp(
		Color("ccd9eb"), daylight_color
	)
	env.fog_density = .00018 + glow * .00011
	env.tonemap_exposure = 1.18 - .22 * phase
	env.glow_intensity = .61 - .31 * phase
	for panel in surfaces:
		panel.set_shader_parameter("day", phase)
		panel.set_shader_parameter("sun_direction", aim)
	for i in arrays.size():
		arrays[i].light_energy = intensity[i] * (1. - .69 * phase)
