extends Node
## Transport for the offline A/B study. Only this node owns its clock.
const Takes = preload("res://benchmark/takes.gd")
const Finish = preload("res://benchmark/finish.gd")
const Conditions = preload("res://drive/racing/weather.gd")
const Weather = preload("res://drive/racing/weather_view.gd")
const Monza = preload("res://drive/monza.gd")
const UI = preload("res://benchmark/transport.gd")
const FRAME := .02
var viewer
var ui := UI.new()
var car: MeshInstance3D
var camera: Camera3D
var shot: Takes
var finish: Finish
var rain: Weather
var index := 0
var angle := 0
var time := 0.
var playing := true
var proposed := true
var number := 4
var quality := 3


func setup(host):
	name = "VisualReview"
	viewer = host
	camera = viewer.tour_camera
	viewer.profile = quality
	viewer.apply_quality()
	add_child(ui)
	ui.setup(self)
	get_viewport().size_changed.connect(refresh)
	select(0)


func select(n: int):
	# The first pair shares its clock, even across a weather switch.
	var match_rain := shot != null and index < 2 and n < 2 and n != index
	if finish:
		finish.remove()
	if rain:
		rain.close()
		rain.free()
		rain = null
	index = n
	shot = Takes.new(n)
	var venue: int = shot.spec.venue
	if venue != viewer.race.circuit:
		viewer.load_city(venue, {}, 2024)
	number = 16 if venue == Takes.MONACO else 4
	var team := "Ferrari" if number == 16 else "McLaren"
	viewer.race.build_models({number: {"teamName": team}}, 2024, false)
	car = viewer.race.models[number]
	car.show()
	if shot.spec.wet:
		var widths := Monza.new(viewer.race.road).widths
		var conditions := Conditions.new(Conditions.Mode.RAIN, 10, widths)
		rain = Weather.new()
		add_child(rain)
		rain.prepare(viewer, conditions)
		rain.field = Weather.WetField.new(viewer.race.vehicle.axles, {number: car})
		rain.field.tread(car, 1.)
		rain.atmosphere()
		rain.pavement()
	finish = Finish.new(viewer, car, rain)
	finish.enable(proposed)
	seek(time if match_rain else (shot.start if playing else shot.spec.still))


func refresh():
	if shot:
		seek(time)


func seek(t: float):
	time = clampf(t, shot.start, shot.end)
	var field = viewer.race
	var road = field.road
	var s := shot.station(time)
	var i := floori(s)
	car.transform = shot.pose(road, s)
	var sample = field.projections[car]
	sample.station = i
	sample.neighbor = i + 1
	sample.weight = s - float(i)
	field.vehicle.present(car, road, Color("26c779" if rain else "ed2525"), false)
	var speed := shot.speed(time)
	shot.frame(camera, car.transform, angle, time, get_window().size.aspect())
	viewer.scenery.present(time)
	viewer.scenery.expose(camera)
	if rain:
		# The same sampled water film, bead travel and wheel phase survive
		# repeated seeks. No frame-rate dependence or accumulated traffic.
		rain.elapsed = time
		rain.lens_time = time + .015 * s
		rain.precipitation(car.transform, speed)
		rain.droplets(angle != 2, speed)
		rain.pavement()
		var amount := rain.weather.surface.sample(s, 0.)
		var bend: float = field.vehicle.curvature(road, i)
		rain.field.show_water(number, speed, bend, amount, rain.weather.rain, time)
	finish.present(time, s, speed)
	ui.queue_redraw()


func compare(value: bool):
	proposed = value
	finish.enable(value)
	refresh()


func change_view(n: int):
	angle = n
	refresh()


func _process(delta: float):
	if playing:
		var next := time + delta
		if next >= shot.end:
			next = shot.start + fposmod(next - shot.start, shot.end - shot.start)
		seek(next)


func act(action: String):
	match action:
		"play":
			playing = not playing
		"previous", "next":
			var move := 1 if action == "next" else -1
			select(posmod(index + move, Takes.TAKES.size()))
		"before", "after", "toggle":
			compare(not proposed if action == "toggle" else action == "after")
		"camera":
			change_view((angle + 1) % Takes.VIEWS.size())
		"still":
			playing = false
			seek(shot.spec.still)
		"quality":
			quality = 2 if quality == 3 else 3
			viewer.profile = quality
			viewer.apply_quality()
		"fullscreen":
			viewer.act("fullscreen")
		"hide":
			ui.visible = not ui.visible
		"quit":
			get_tree().quit()
		_:
			if action.begins_with("shot/"):
				select(int(action.get_slice("/", 1)))
	ui.queue_redraw()


func _unhandled_key_input(event: InputEvent):
	if not event is InputEventKey or not event.pressed:
		return
	var key: Key = event.keycode
	if key in [KEY_RIGHT, KEY_LEFT]:
		playing = false
		var step := .5 if event.shift_pressed else FRAME
		seek(time + (step if key == KEY_RIGHT else -step))
	elif event.echo:
		return
	elif key >= KEY_1 and key < KEY_1 + Takes.TAKES.size():
		select(key - KEY_1)
	else:
		var actions := {
			KEY_SPACE: "play",
			KEY_TAB: "toggle",
			KEY_A: "before",
			KEY_B: "after",
			KEY_C: "camera",
			KEY_F: "still",
			KEY_H: "hide",
			KEY_G: "quality",
			KEY_F11: "fullscreen",
			KEY_ESCAPE: "quit",
			KEY_BRACKETLEFT: "previous",
			KEY_BRACKETRIGHT: "next"
		}
		if not actions.has(key):
			return
		act(actions[key])
	get_viewport().set_input_as_handled()
