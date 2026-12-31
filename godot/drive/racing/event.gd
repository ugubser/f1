extends Node3D
## Offline presentation of the simulated field. Its meshes, signal bridge,
## painted grid and audio are disposed together on leaving Interactive.
const Simulation = preload("res://drive/racing/race.gd")
const SingleRace = preload("res://drive/single_race.gd")
const Course = preload("res://drive/racing/course.gd")
const Signals = preload("res://drive/start_lights.gd")
const Grid = preload("res://replay/starting_grid.gd")
const Stint = preload("res://drive/racing/stint.gd")
const Crew = preload("res://drive/racing/pit_crew.gd")
const Panels = preload("res://drive/racing/marshal_panels.gd")
const WeatherView = preload("res://drive/racing/weather_view.gd")
const LIGHTS := 5.4
const TYRES := Stint.COLORS
var crew: Crew
var buttons := preload("res://drive/racing/pit_controls.gd").new()
var sim: Simulation
var signals: Signals
var paint := Grid.new()
var models := {}
var compounds := {}
var dots := {}
var nearby := {}
var countdown := LIGHTS
var alert_left := false
var alert_right := false
var hit := AudioStreamPlayer.new()
var tools := preload("res://drive/racing/pit_sound.gd").new()
var engineer := preload("res://drive/racing/engineer.gd").new()
var escort := preload("res://drive/racing/safety_model.gd").new()
var lights: Panels
var weather_view: WeatherView
enum Report { ORDER, BEST_LAPS, STEWARDS }
var report := Report.ORDER
var decisions: bool:
	get:
		return report == Report.STEWARDS
var page := 0
var board: Simulation.Table:
	get:
		return sim.board
var finished: bool:
	get:
		return board.player.done


func setup(drive, settings: SingleRace = null):
	name = "Interactive"
	sim = Simulation.new(drive.car, drive.number, settings.laps if settings else 1)
	if settings:
		settings.apply(sim)
	var track := sim.course.track
	var mask := (
		JSON.parse_string(FileAccess.get_file_as_string(track.directory + "grid.json"))
		as Dictionary
	)
	paint.apply(
		drive.parent_view.city,
		mask,
		track.road,
		track.vehicle,
		sim.course.boxes,
		track.Venues.RACES[track.id].night
	)
	signals = Signals.new(track)
	add_child(signals)
	lights = Panels.new(track)
	add_child(lights)
	add_child(escort)
	crew = Crew.new(sim.pit, drive.model)
	add_child(crew)
	hit.stream = drive.sound.road.impact
	add_child(hit)
	add_child(tools)
	add_child(engineer)
	for rival in sim.rivals:
		var car := track.make_car(rival.number, rival.spec.chassis)
		car.name = "Rival_%s" % rival.row.code
		models[rival.number] = car
		add_child(car)
	present()


func close():
	clear_weather()
	crew.clear()
	paint.clear()
	var vehicle := sim.course.track.vehicle
	for model in models.values():
		vehicle.axles.erase(model)
		vehicle.projections.erase(model)
	models.clear()
	compounds.clear()
	nearby.clear()
	dots.clear()


func clear_weather():
	if weather_view:
		weather_view.close()
		weather_view.free()
		weather_view = null


func show_weather(drive):
	if weather_view and weather_view.weather != sim.weather:
		clear_weather()
	if sim.weather.enabled:
		if not weather_view:
			weather_view = WeatherView.new()
			add_child(weather_view)
			weather_view.setup(drive, sim.weather, models)
		weather_view.present(drive, sim)


func restart(laps: int):
	report = Report.ORDER
	page = 0
	engineer.reset()
	crew.clear()
	silence()
	countdown = LIGHTS
	signals.display(0)
	sim.restart(laps)
	present()


func waiting() -> bool:
	return countdown > 0.


func silence():
	hit.stop()
	tools.stop()
	engineer.stop()
	if weather_view and weather_view.sound:
		weather_view.sound.silence()


func advance(delta: float, input: Vector3, digital: bool, muted: bool):
	if weather_view:
		weather_view.advance(clampf(delta, 0., .125), sim, muted)
	if waiting():
		countdown = maxf(0., countdown - clampf(delta, 0., .125))
		var lit := clampi(1 + floori((LIGHTS - countdown - .35) / .89), 0, 5)
		signals.display(lit if waiting() else 0)
		return
	var before := sim.contact.count
	var start := sim.car.running_time
	sim.advance(delta, input, digital)
	present()
	engineer.update(sim, muted)
	if not muted:
		tools.cue(sim.pit, start)
	if not muted and sim.contact.count > before and not sim.car.stopped:
		hit.pitch_scale = 1.32
		hit.volume_db = lerpf(-18., -7., clampf(sim.contact.closing_speed / 12., 0., 1.))
		hit.play()


func model_position(number: int) -> Vector3:
	return models[number].position


func present():
	escort.show_car(sim.control.escort, sim.time)
	lights.display(sim.control, sim.time)
	crew.animate(sim.pit)
	dots.clear()
	nearby.clear()
	alert_left = false
	alert_right = false
	var track := sim.course.track
	for rival in sim.rivals:
		var model: MeshInstance3D = models[rival.number]
		model.visible = rival.on_track
		if not model.visible:
			continue
		dots[rival.number] = rival.position
		var delta := rival.position - sim.car.position
		var distance := delta.length_squared()
		if distance < 60. * 60.:
			nearby[rival.number] = rival.speed
			var side := sim.player.axis.cross(delta)
			if absf(sim.player.axis.dot(delta)) < 5.9 and absf(side) < 6.:
				alert_left = alert_left or side < -.4
				alert_right = alert_right or side > .4
		model.transform = rival.pose(track)
		var changed: bool = compounds.get(rival.number, "") != rival.compound
		var rubber: Color = TYRES[rival.compound]
		if changed:
			compounds[rival.number] = rival.compound
			model.material_override.set_shader_parameter("compound", rubber)
		# Each tyre has its own material. Refresh the sidewalls at service
		# even when the player is too far away to see the wheels spin.
		if changed or distance < 240. * 240.:
			track.vehicle.animate_wheels(
				model,
				rival.travel,
				rival.yaw,
				rival.bend,
				rubber,
				false,
				rival.station,
				rival.speed
			)
