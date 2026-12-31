extends Node3D
## Owned by one Interactive event. Use private resources so the dry tour,
## recorded race, driver views and other venues keep their own lighting.
const Venues = preload("res://venues.gd")
const Surface = preload("res://visuals/surface.gd")
const Race = preload("res://drive/racing/race.gd")
const Weather = preload("res://drive/racing/weather.gd")
const Grid = preload("res://drive/racing/water_grid.gd")
const WetField = preload("res://drive/racing/wet_field.gd")
const RainSound = preload("res://drive/racing/rain_sound.gd")
const RAIN = preload("res://art/trackside/downpour.gdshader")
const BEADS = preload("res://art/trackside/rain_lens.gdshader")
const COUNT := 7800
var host
var weather: Weather
var night := false
var saved: Environment
var sun_color: Color
var sun_energy: float
var sky: ShaderMaterial
var cover := -1.
var storm := -1.
var road: ShaderMaterial
var asphalt := {}
var depth: ImageTexture
var revision := -1
var field: WetField
var rain: MultiMeshInstance3D
var rainfall := 0.
var lens: ColorRect
var sound: RainSound
var elapsed := 0.
var lens_time := 0.


func setup(drive, conditions: Weather, models: Dictionary):
	prepare(drive.parent_view, conditions)
	if weather.wet:
		var cars := models.duplicate()
		cars[drive.interactive.sim.player.number] = drive.model
		field = WetField.new(drive.track.vehicle.axles, cars)
		sound = RainSound.new()
		add_child(sound)


## The offline visual review borrows the same rain volume, road and lens
## without opening an Interactive event, creating opponents or playing audio.
func prepare(viewer, conditions: Weather):
	name = "Weather"
	weather = conditions
	host = viewer
	saved = host.env
	sun_energy = host.sun.light_energy
	sun_color = host.sun.light_color
	var env := saved.duplicate() as Environment
	env.sky = saved.sky.duplicate()
	sky = saved.sky.sky_material.duplicate()
	night = host.venue.night
	if not night:
		sky.set_shader_parameter("rain_sky", load("res://art/trackside/overcast_soil_2k.hdr"))
	env.sky.sky_material = sky
	host.env = env
	host.world.environment = env
	if not weather.wet:
		return
	var batch := "Boulevard" if night else "Surfaces"
	for mesh in host.city.get_children():
		if mesh.name.begins_with(batch):
			asphalt[mesh] = mesh.material_override
			if not road:
				road = mesh.material_override.duplicate()
				if night:
					preload("res://visuals/street_lights.gd").apply(
						road, host.race.road, host.race.circuit
					)
					host.scenery.materials.append(road)
				else:
					road.set_shader_parameter("overcast", sky.get_shader_parameter("rain_sky"))
					var id: int = host.race.circuit
					if id in Surface.DAYLIGHT_PROBES:
						road.set_shader_parameter(
							"daylight_skyline", load(Venues.directory(id) + "skyline.png")
						)
			mesh.material_override = road
	rain = volume()
	add_child(rain)
	lens = ColorRect.new()
	lens.name = "Lens"
	lens.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lens.material = ShaderMaterial.new()
	lens.material.shader = BEADS
	lens.z_index = -1
	add_child(lens)
	lens.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


static func volume() -> MultiMeshInstance3D:
	var drops := MultiMesh.new()
	drops.transform_format = MultiMesh.TRANSFORM_3D
	drops.use_custom_data = true
	drops.mesh = QuadMesh.new()
	drops.instance_count = COUNT
	drops.custom_aabb = AABB(Vector3(-20, -9, -20), Vector3(40, 18, 40))
	var rng := RandomNumberGenerator.new()
	rng.seed = 1949
	for i in COUNT:
		drops.set_instance_transform(i, Transform3D.IDENTITY)
		drops.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), rng.randf(), rng.randf()))
	var node := MultiMeshInstance3D.new()
	node.name = "Rain"
	node.multimesh = drops
	node.material_override = ShaderMaterial.new()
	node.material_override.shader = RAIN
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


func atmosphere():
	# Sky changes invalidate the radiance map. Quantise these two values
	# while keeping visibility and sunlight continuous.
	var next := snappedf(weather.cloud, 1. / 32.)
	var dark := snappedf(weather.rain, 1. / 32.)
	if next != cover:
		cover = next
		sky.set_shader_parameter("cloud_cover", cover)
	if dark != storm:
		storm = dark
		sky.set_shader_parameter("storm", storm)
	var cloud := weather.cloud
	var fog := weather.fog
	var env: Environment = host.env
	if night:
		# Keep the floodlights white as the cloud ceiling lowers. The
		# moon and distant towers disappear before the nearby banks do.
		host.sun.light_energy = sun_energy * (1. - .72 * cloud)
		env.ambient_light_energy = saved.ambient_light_energy * (1. - .23 * cloud)
		env.fog_density = saved.fog_density + fog * (.009 if not weather.wet else .0052)
		env.fog_light_color = saved.fog_light_color.lerp(Color("697d95"), cloud)
		env.fog_light_energy = saved.fog_light_energy * (1. - .32 * weather.rain)
		env.fog_sky_affect = .34 * fog
		return
	host.sun.light_energy = lerpf(sun_energy, .43 - .29 * weather.rain, cloud)
	host.sun.light_color = sun_color.lerp(Color("d9e6fc"), cloud)
	env.ambient_light_color = saved.ambient_light_color.lerp(Color("cad6e5"), cloud)
	env.ambient_light_energy = lerpf(saved.ambient_light_energy, .9 - .23 * weather.rain, cloud)
	env.fog_density = saved.fog_density + fog * (.012 if not weather.wet else .0067)
	env.fog_light_color = saved.fog_light_color.lerp(Color("b7bfc7"), cloud)
	env.fog_light_energy = saved.fog_light_energy * (1. - .39 * weather.rain)
	env.fog_sky_affect = .48 * fog


func pavement():
	if not road:
		return
	var water := weather.surface
	if revision != water.revision:
		# Use half floats for filtered sampling on Metal. Publish the latest
		# sweeps together, at most once per 20 Hz water update.
		var image := Image.create_from_data(
			Grid.BANDS, Grid.ROWS, false, Image.FORMAT_RF, water.water.to_byte_array()
		)
		image.convert(Image.FORMAT_RH)
		if not depth:
			depth = ImageTexture.create_from_image(image)
			road.set_shader_parameter("track_water", depth)
			var uv := Vector4(
				1. - 1. / Grid.BANDS, .5 / Grid.BANDS, 1. / water.length, .5 / Grid.ROWS
			)
			road.set_shader_parameter("water_uv", uv)
		else:
			depth.update(image)
		revision = water.revision
	road.set_shader_parameter("water_time", elapsed)
	road.set_shader_parameter("rainfall", weather.rain)


func present(drive, sim: Race):
	atmosphere()
	if not field:
		return
	pavement()
	field.present(sim, elapsed)
	precipitation(drive.model.transform, drive.car.speed, sim.car.station)


func precipitation(body: Transform3D, speed: float, station := 0.):
	rainfall = weather.rain_at(station)
	rain.visible = rainfall > .01
	if rain.visible:
		rain.position = body.origin + Vector3.UP * 2.
		var velocity := body.basis.x * speed
		rain.material_override.set_shader_parameter("velocity", velocity)
		rain.material_override.set_shader_parameter("seconds", elapsed)
		rain.material_override.set_shader_parameter("amount", rainfall)


func optics(drive):
	droplets(drive.started and drive.onboard and not drive.views.rear, drive.car.speed)


func droplets(onboard: bool, speed: float):
	if not lens:
		return
	lens.visible = rain.visible and onboard
	if lens.visible:
		lens.material.set_shader_parameter("clock", lens_time)
		lens.material.set_shader_parameter("amount", rainfall)
		lens.material.set_shader_parameter("wind", smoothstep(6., 70., speed))


func advance(delta: float, sim: Race, muted: bool):
	# Falling rain keeps moving under red even though the racing clock
	# stops. A user pause stops both clocks.
	if not sound:
		return
	elapsed += delta
	lens_time += delta * (1. + sim.car.speed * .015)
	if not muted:
		sound.mix_water(sim)


func close():
	if field:
		field.close()
	if sound:
		sound.silence()
	if night and road:
		host.scenery.materials.erase(road)
	for mesh in asphalt:
		mesh.material_override = asphalt[mesh]
	host.sun.light_energy = sun_energy
	host.sun.light_color = sun_color
	host.env = saved
	host.world.environment = saved
	host.apply_quality()
