extends RefCounted
## One set of actions for clicks, keys and mapped wheel buttons. A draft can
## be edited or discarded without abandoning a paused race or loading a city.
const SingleRace = preload("res://drive/single_race.gd")
const Course = preload("res://drive/racing/course.gd")
const Ruling = preload("res://drive/racing/ruling.gd")
const Weather = preload("res://drive/racing/weather.gd")
const Controls = preload("res://drive/controls.gd")
const Garage = preload("res://drive/garage.gd")
const Aids = preload("res://drive/aids_hud.gd")
const HOME := ["single", "campaign", "solo", "trial", "gp", "race", "tour", "settings"]
const CIRCUIT_ROWS := 6
const FIELDS := ["year", "circuit", "driver", "distance", "pace", "rules", "weather", "performance"]
const TITLES := {
	"year": "Season",
	"circuit": "Circuit",
	"driver": "Driver",
	"distance": "Distance",
	"pace": "Rival pace",
	"rules": "Race rules",
	"weather": "Weather",
	"performance": "Performance",
	"weekends": "Format"
}
const WHEEL := {
	"down_button": "previous",
	"up_button": "next",
	"pause_button": "select",
	"camera_button": "back"
}
var page := ""
var weekend := preload("res://drive/weekend/menu.gd").new()
var campaign := preload("res://drive/campaign/menu.gd").new()
var opened: bool:
	get:
		return not page.is_empty()
var draft: SingleRace
var focus := ""
var field := ""
var pending := ""
var editing := false
var settings := {}
var actions := []
var held: Array[int] = []
var garage: Garage
var routes := {}


func open(drive, single := false, choice: SingleRace = null):
	if not drive.paused or drive.controls.wizard or drive.views.editing or drive.choosing:
		return
	if drive.force_tests and drive.force_tests.opened:
		return
	if drive.dashboard.base.pending or drive.dashboard.locked or drive.dashboard.stopping:
		return
	if drive.interactive:
		drive.interactive.buttons.release()
	drive.views.release()
	drive.pending_circuit = 0
	drive.wheel_buttons.close()
	draft = choice if choice else drive.race_choices(not single)
	editing = drive.started and not drive.finished
	if single:
		configure("driver" if not draft.number else "grid")
	else:
		home()
		if drive.championship and not editing:
			focus = "campaign"
	if DisplayServer.get_name() != "headless" and not garage:
		garage = Garage.new()
		drive.add_child(garage)
		garage.setup(drive.track.road)
	preview()
	redraw(drive)


func preview():
	if garage:
		var tyre: String = draft.starting if draft.starting else Weather.START[draft.weather]
		garage.show_car(draft.roster, draft.number, tyre)
	cache_route(draft.roster.id)


func cache_route(id: int):
	# Retain only the small outline, never the full survey or 3D scene.
	if routes.has(id):
		return
	var points: Array = SingleRace.Catalog.Venues.survey(id).path
	var route := PackedVector2Array()
	var bounds := Rect2()
	for i in range(0, points.size(), 9):
		var p := Vector2(points[i][0], points[i][2])
		bounds = bounds.expand(p) if i else Rect2(p, Vector2.ZERO)
		route.append(p)
	route.append(route[0])
	var scale := minf(164. / bounds.size.x, 85. / bounds.size.y)
	for i in route.size():
		route[i] = (route[i] - bounds.get_center()) * scale
	routes[id] = route


func close(drive):
	if garage:
		garage.queue_free()
		garage = null
	page = ""
	weekend.preview = null
	draft = null
	pending = ""
	held.clear()
	redraw(drive)


func redraw(drive):
	drive.panel.hover = ""
	drive.panel.buttons.clear()
	drive.panel.queue_redraw()


func home():
	page = "home"
	actions = HOME.duplicate()
	if editing:
		actions.push_front("back")
	focus = actions[0]


func preferences(drive):
	page = "settings"
	# Reuse the setup panel's labels, order and timed-run locks. Changes
	# apply immediately to the active controller, even from the Start menu.
	var profiles: Array = drive.parent_view.PROFILES
	settings = {
		"quality": ["Graphics", profiles, range(profiles.size())],
		"sound": ["Sound", ["On", "Off"], [0, 1]]
	}
	for row in Aids.OPTIONS:
		settings[row[1]] = [row[0], row[2], row[3]]
	settings.transmission = ["Gearbox", Controls.Gearbox.NAMES, [0, 1, 2]]
	actions = ["quality", "sound"] if drive.aids_locked else settings.keys()
	if not drive.finished:
		actions.push_front("controls")
	actions.append("back")
	focus = actions[0]


func preference(drive, key: String) -> int:
	match key:
		"quality":
			return drive.parent_view.profile
		"sound":
			return int(drive.sound.muted)
	return drive.controls.get(key)


func adjust(drive, key: String, step: int, item := -1):
	if key not in actions or not settings.has(key):
		return
	var order: Array = settings[key][2]
	var current := preference(drive, key)
	if item == -1:
		item = order[posmod(order.find(current) + step, order.size())]
	if item not in order:
		return
	focus = key
	if item == current:
		return
	match key:
		"quality":
			drive.parent_view.set_quality(item)
		"sound":
			drive.toggle_sound()
		_:
			drive.setup_option("%s/%d" % [key, item])


func configure(selected: String):
	page = "single"
	field = ""
	actions = FIELDS.duplicate()
	if draft.number:
		actions.append_array(["grid", "weekend", "warmup"])
	actions.append("back")
	focus = selected if selected in actions else "driver"


func choices(key: String) -> Array:
	match key:
		"year":
			return draft.years()
		"circuit":
			return draft.events(draft.roster.year)
		"driver":
			return draft.roster.drivers.keys()
		"distance":
			return range(4)
		"pace":
			return range(Course.LEVELS.size())
		"rules":
			return range(Ruling.LEVELS.size())
		"weather":
			return range(Weather.NAMES.size())
		"performance":
			return SingleRace.CarSpec.CHOICES
	return []


func value(key: String) -> int:
	match key:
		"year":
			return draft.roster.year
		"circuit":
			return draft.roster.id
		"driver":
			return draft.number
	return draft.get(key)


func label(key: String, item: int) -> String:
	match key:
		"year":
			return str(item)
		"circuit":
			return SingleRace.Catalog.entries[item].label
		"driver":
			if not item:
				return "Choose a driver"
			return draft.roster.driver_name(item)
		"distance":
			return ["1 lap", "3 laps", "10 laps", "Full  ·  %d laps" % draft.full][item]
		"pace":
			return Course.LEVELS[item]
		"rules":
			return Ruling.LEVELS[item]
		"weather":
			return Weather.NAMES[item]
		"performance":
			return SingleRace.CarSpec.NAMES[item]
	return ""


func picker(key: String):
	field = key
	page = "picker"
	if key == "circuit":
		for id in choices("circuit"):
			draft.lineup(id)
			cache_route(id)
	actions = choices(key).map(func(item): return "pick/%d" % item)
	focus = "pick/%d" % value(key)
	if focus not in actions:
		focus = actions[0]
	actions.append("back")


func assign(key: String, item: int):
	if item not in choices(key):
		return
	match key:
		"year":
			if item != draft.roster.year:
				draft.select_event(draft.events(item)[0])
		"circuit":
			draft.select_event(item)
		"driver":
			draft.select_driver(item)
		"weather":
			draft.select_weather(item)
		"distance":
			if draft.distance != item:
				draft.stop = 0
			draft.distance = item
		_:
			draft.set(key, item)
	configure(key)
	preview()


func cycle(key: String, step: int):
	var options := choices(key)
	var i := options.find(value(key))
	if i < 0:
		i = -1 if step > 0 else 0
	assign(key, options[posmod(i + step, options.size())])


func move(step: int):
	focus = actions[posmod(actions.find(focus) + step, actions.size())]


func back(drive):
	match page:
		"confirm":
			if pending in ["grid", "warmup"]:
				configure(pending)
			else:
				home()
			pending = ""
		"picker":
			configure(field)
		"single":
			if drive.championship:
				draft = drive.race_choices(true)
				preview()
			home()
		"settings":
			home()
			focus = "settings"
		_:
			close(drive)


func commit(drive, key: String):
	if drive.dashboard.stopping or drive.dashboard.locked or drive.dashboard.base.pending:
		close(drive)
		return
	if editing and page != "confirm":
		pending = key
		page = "confirm"
		actions = ["back", "end"]
		focus = "back"
		return
	var race := draft
	close(drive)
	if key in ["grid", "warmup"]:
		drive.prepare_race(race, key == "warmup")
	elif key in ["solo", "trial", "gp"]:
		drive.change_mode(key, null, true)
	else:
		drive.action(key)


func action(drive, key: String):
	if not opened:
		return
	redraw(drive)
	if page == "weekend":
		weekend.action(self, drive, key)
	elif page == "campaign":
		campaign.action(self, drive, key)
	elif key == "back":
		back(drive)
	elif key == "previous" or key == "next":
		move(1 if key == "next" else -1)
	elif key == "left" or key == "right":
		var step := 1 if key == "right" else -1
		if page == "single" and focus in FIELDS:
			cycle(focus, step)
		elif page == "settings" and settings.has(focus):
			adjust(drive, focus, step)
		elif page == "picker" and field in ["driver", "circuit"] and focus != "back":
			var count := actions.size() - 1
			var rows := CIRCUIT_ROWS if field == "circuit" else ceili(count / 2.)
			var i := actions.find(focus)
			var columns := ceili(float(count) / rows)
			var column := posmod(i / rows + step, columns)
			focus = actions[mini(count - 1, column * rows + i % rows)]
		else:
			move(step)
	elif key == "select":
		action(drive, focus)
	elif page == "settings" and key.begins_with("setting/"):
		adjust(drive, key.get_slice("/", 1), 0, int(key.get_slice("/", 2)))
	elif page == "single" and key.get_slice("/", 0) in ["inc", "dec"]:
		var target := key.get_slice("/", 1)
		if target in FIELDS:
			cycle(target, 1 if key.begins_with("inc/") else -1)
	elif page == "single" and (key == "choose" or key.begins_with("value/")):
		var target := "driver" if key == "choose" else key.get_slice("/", 1)
		if target in FIELDS:
			picker(target)
	elif key in actions:
		match key:
			"single":
				if drive.championship:
					draft = drive.race_choices()
					preview()
				configure("grid")
			"campaign":
				campaign.open(self, drive)
			"weekend":
				weekend.single(self, drive)
			"end":
				commit(drive, pending)
			"settings":
				preferences(drive)
			"controls":
				close(drive)
			_:
				if page == "picker":
					assign(field, int(key.get_slice("/", 1)))
				elif page == "settings":
					adjust(drive, key, 1)
				elif key in FIELDS:
					picker(key)
				else:
					commit(drive, key)


func handle(drive, event: InputEvent) -> bool:
	if not opened:
		return false
	if event is InputEventMouseButton or event is InputEventMouseMotion:
		drive.panel_pointer(event)
	elif event is InputEventKey and event.pressed and not event.echo:
		if not drive.focused:
			return true
		match event.keycode:
			KEY_ESCAPE, KEY_BACKSPACE:
				action(drive, "back")
			KEY_F3:
				close(drive)
			KEY_UP:
				action(drive, "previous")
			KEY_DOWN:
				action(drive, "next")
			KEY_TAB:
				action(drive, "previous" if event.shift_pressed else "next")
			KEY_LEFT:
				action(drive, "left")
			KEY_RIGHT:
				action(drive, "right")
			KEY_ENTER, KEY_KP_ENTER, KEY_SPACE:
				action(drive, "select")
			KEY_F11:
				drive.parent_view.act("fullscreen")
	elif event is InputEventJoypadButton:
		var c: Controls = drive.controls
		if c.keyboard or event.device != c.device or not c.ready() or not drive.focused:
			return true
		if not event.pressed:
			held.erase(event.button_index)
		elif event.button_index not in held:
			for button in WHEEL:
				if c.auxiliary(button) == event.button_index:
					held.append(event.button_index)
					action(drive, WHEEL[button])
					break
	return true
