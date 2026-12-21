extends RefCounted
## Fixtures follow the circuit, never a selected driver. The isolated A/B
## viewer can also cut between its two environments at identical exposure.
const Venues = preload("res://venues.gd")
const Roadside = preload("res://visuals/roadside.gd")
var view
var scene: Node3D
var sun_basis: Basis
var energy: float
var original: Environment
var treatment: Environment
var circuit: int


static func install(host):
	var venue: int = host.race.circuit
	if venue in [Venues.MONZA, Venues.MONACO, Venues.SINGAPORE]:
		var dressing := Roadside.new(host)
		dressing.name = "Roadside"
		host.city.add_child(dressing)
		new(host, dressing).enable(true)
	else:
		balance(host.env, host.venue.night)
		trees(host, true)


static func balance(env: Environment, night: bool):
	# Preserve each venue's sky, sun direction, weather and twilight clock.
	# Soften distant lights and keep nearby geometry grounded in open shade.
	env.fog_sun_scatter = .028 if night else .096
	env.ssao_detail = .63
	env.ssao_horizon = .075
	if night:
		env.glow_intensity = .74
		env.glow_hdr_threshold = 1.
	else:
		env.ambient_light_color = env.ambient_light_color.lerp(Color("cfdef1"), .14)
		env.ssao_light_affect = .48


static func trees(host, enabled: bool):
	for leaf in host.scenery.leaves:
		leaf.set_shader_parameter("detailed", enabled)
		leaf.set_shader_parameter("floodlit", host.venue.night)


func _init(host, root: Node3D):
	view = host
	scene = root
	circuit = view.race.circuit
	sun_basis = view.sun.basis
	energy = view.sun.light_energy
	original = host.env
	treatment = original.duplicate()
	balance(treatment, view.venue.night)
	if circuit == Venues.MONACO:
		gallery()
	elif circuit == Venues.SINGAPORE:
		lamps()


func lamp(station: int, offset: float, height: float, rgb: Color, power: float, radius: float):
	var light := OmniLight3D.new()
	light.position = scene.at(station, offset, height)
	light.light_color = rgb
	light.light_energy = power
	light.omni_range = radius
	light.omni_attenuation = .79
	light.light_specular = 1.4
	light.distance_fade_enabled = true
	light.distance_fade_begin = 84.
	light.distance_fade_length = 24.
	scene.add_child(light)


func lamps():
	# A colder, offset bank breaks up the warm pools at the river. Follow
	# the individual arches rather than lighting the entire deck equally.
	for i in range(2789, 2860, 12):
		lamp(i, -3.38, 5.14, Color("d8edff"), 2.24, 10.3)
	for i in range(4680, 4860, 24):
		lamp(i, -6.82, 4.12, Color("8ec6ff"), 2.8, 13.)
	treatment.glow_intensity = .86
	treatment.glow_hdr_threshold = .94


func gallery():
	treatment.ambient_light_energy = .68
	treatment.glow_enabled = true
	treatment.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	treatment.glow_intensity = .63
	treatment.glow_hdr_threshold = 1.18
	for i in range(1530, 1816, 12):
		lamp(i, 3.63, 5.46, Color("ffdca3"), .78, 9.9)
		lamp(i, -3.63, 5.46, Color("ffe2b7"), .91, 10.7)
	if not view.forward_plus:
		return
	# Keep scattering local to the portal. Temporal reprojection would
	# carry a previous shot's light into a seek or a before/after cut.
	treatment.volumetric_fog_density = 0.
	treatment.volumetric_fog_length = 84.
	treatment.volumetric_fog_temporal_reprojection_enabled = false
	var portal := FogVolume.new()
	portal.size = Vector3(21., 9., 14.)
	portal.transform = view.race.road.at_station(1825)
	portal.rotate_object_local(Vector3.UP, PI * .5)
	portal.position.y += 4.9
	var scatter := FogMaterial.new()
	scatter.density = .016
	scatter.albedo = Color("fff0cf")
	scatter.edge_fade = .41
	scatter.emission = Color(.54, .48, .40)
	portal.material = scatter
	scene.add_child(portal)


func enable(active: bool):
	trees(view, active)
	view.env = treatment if active else original
	view.world.environment = view.env
	view.sun.basis = sun_basis
	view.sun.light_energy = energy
	if active and circuit == Venues.MONACO:
		view.sun.light_energy = 2.15
		view.sun.look_at(Vector3(.839, -.545, 0.))
	if view.review:
		view.apply_quality()


func present(s: float):
	if circuit == Venues.MONACO:
		treatment.volumetric_fog_enabled = (
			view.forward_plus and view.profile >= 2 and s > 1580. and s < 1880.
		)
