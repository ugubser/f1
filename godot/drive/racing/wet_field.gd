extends RefCounted
## Lights and plumes live on the original articulated meshes. One particle
## buffer is shared by the field. No car gains a second physics body.
const Spray = preload("res://art/trackside/tyre_spray.gd")
const Stint = preload("res://drive/racing/stint.gd")
const Race = preload("res://drive/racing/race.gd")
var models: Dictionary
var spray := Spray.new(2024)
var tyres := {}
var lights := {}
var axles: Dictionary


func _init(wheels: Dictionary, cars: Dictionary):
	models = cars
	axles = wheels
	for n in models:
		var model: MeshInstance3D = models[n]
		spray.attach(model, n)
		var light := OmniLight3D.new()
		light.name = "RainLight"
		light.position = Vector3(-2.81, .33, 0.)
		light.light_color = Color("ff2411")
		light.omni_range = 1.56
		light.light_energy = .76
		light.shadow_enabled = false
		light.distance_fade_enabled = true
		light.distance_fade_begin = 31.
		light.distance_fade_length = 13.
		model.add_child(light)
		lights[n] = light


func tread(model: MeshInstance3D, pattern: float):
	for axle in axles[model]:
		for part in axle.pivot.get_children():
			part.material_override.set_shader_parameter("tread", pattern)


func present(sim: Race, elapsed: float):
	for driver in sim.cars:
		var n := driver.number
		var model: MeshInstance3D = models[n]
		if not model.visible:
			continue
		if tyres.get(n) != driver.compound:
			tyres[n] = driver.compound
			tread(model, Stint.pattern(driver.compound))
		var film := driver.stint.water
		var bend := sim.car.curvature if driver.human else driver.bend
		show_water(n, driver.speed, bend, film, sim.weather.rain, elapsed)


func show_water(n: int, speed: float, bend: float, film: float, rain: float, elapsed: float):
	var model: MeshInstance3D = models[n]
	spray.spray(n, speed, bend, sqrt(film) * .87, elapsed)
	var wet := maxf(film, rain)
	var flash := wet > .10 and fposmod(elapsed * 2. + n * .127, 1.) < .57
	lights[n].visible = flash
	model.material_override.set_shader_parameter("rain_light", 1. if flash else 0.)
	model.material_override.set_shader_parameter("body_water", smoothstep(.0, .7, wet))


func close():
	for n in models:
		var model: MeshInstance3D = models[n]
		tread(model, 0.)
		model.material_override.set_shader_parameter("body_water", 0.)
		model.material_override.set_shader_parameter("rain_light", 0.)
		spray.emitters[n].free()
		lights[n].free()
