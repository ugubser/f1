extends RefCounted
## Front door to Drive. Hit targets share the same IDs as the keyboard
## and wheel focus order, including in the driver chooser.
const Menu = preload("res://drive/start_menu.gd")
const Roster = preload("res://drive/racing/roster.gd")
const Catalog = preload("res://drive/catalog.gd")
const RaceHUD = preload("res://drive/racing/hud.gd")
const GarageStats = preload("res://drive/garage_stats.gd")
const CarSpec = Menu.SingleRace.CarSpec
const DISTANCE := [
	"Race to the flag. No scheduled stop.",
	"Try a pit stop or take the chequered flag on your starting set.",
	"Accelerated tyre wear brings race strategy into a short session.",
	"Normal tyre wear. Lapped cars finish after the leader takes the flag."
]
const SURFACE := Color("192538")
const PLATE := Color("101a29f5")
const BACK := Color("070f1bed")
const SECONDARY := Color("253349")
const BORDER := Color("344458")
const BLUE := Color("8ab7f8")
const WIDTH := 1176.


static func draw(ui, menu: Menu):
	var at: Vector2 = (ui.size - Vector2(WIDTH, 720)) * .5
	ui.draw_rect(Rect2(Vector2.ZERO, ui.size), BACK)
	header(ui, at, menu)
	match menu.page:
		"home":
			home(ui, at + Vector2(0, 83), menu)
			car(ui, at + Vector2(485, 83), menu)
		"single":
			setup(ui, at + Vector2(0, 83), menu)
			car(ui, at + Vector2(485, 83), menu)
		"picker":
			picker(ui, at, menu)
		"settings":
			settings(ui, at + Vector2(0, 83), menu)
		"confirm":
			confirm(ui, at, menu)
	footer(ui, at)


static func footer(ui, at: Vector2):
	var c = ui.view.controls
	var hint := "↑ ↓   Move      ← →   Change      Enter   Select      Esc   Back"
	if (
		c.wheel
		and c.auxiliary("pause_button") >= 0
		and c.auxiliary("up_button") >= 0
		and c.auxiliary("down_button") >= 0
	):
		hint = "Paddles   Move      B%d   Select" % c.auxiliary("pause_button")
		if c.auxiliary("camera_button") >= 0:
			hint += "      B%d   Back" % c.auxiliary("camera_button")
	ui.draw_rect(Rect2(at + Vector2(0, 664), Vector2(WIDTH, 1)), BORDER)
	ui.label(at + Vector2(1, 699), hint, 15, ui.MUTED)
	var device: String = c.name
	if c.waiting_for_wheel:
		device = "Waiting for wheel"
	elif c.wheel and not c.ready():
		device = "Wheel calibration required"
	right(ui, at + Vector2(660, 699), device, 516, 15, ui.MUTED)


static func right(ui, at: Vector2, text: String, width: int, height: int, tint: Color):
	ui.draw_string(ui.bold, at, text, HORIZONTAL_ALIGNMENT_RIGHT, width, height, tint)


static func header(ui, at: Vector2, menu: Menu):
	for i in 3:
		var p := at + Vector2(1 + i * 14, 14)
		ui.draw_colored_polygon(
			[p + Vector2(0, 29), p + Vector2(13, 0), p + Vector2(24, 0), p + Vector2(11, 29)],
			ui.RED if i < 2 else ui.PAPER
		)
	ui.label(at + Vector2(73, 42), "DRIVE", 34, ui.PAPER, true)
	var title := "Start"
	if menu.page == "single":
		title = "Single Race"
	elif menu.page == "picker":
		title = "Single Race     /     " + Menu.TITLES[menu.field]
	elif menu.page == "confirm":
		title = "Leave session"
	elif menu.page == "settings":
		title = "Settings"
	elif menu.page == "weekend":
		title = (
			("Campaign     /     " if menu.weekend.season else "Single Race     /     ")
			+ "Race weekend"
		)
	elif menu.page == "campaign":
		var campaign := menu.campaign
		var page: String = campaign.PAGES.get(campaign.screen, "")
		if campaign.screen == "picker":
			page = Menu.TITLES[campaign.field]
		title = "Campaign     /     " + page
	ui.label(at + Vector2(209, 39), "/     " + title, 21, ui.MUTED, true)
	var version: String = ProjectSettings.get_setting("application/config/version")
	right(ui, at + Vector2(882, 36), "F1 REPLAY     /     " + version, 294, 15, ui.MUTED)


static func item(ui, key: String, rect: Rect2, active: bool, primary := false):
	ui.box(rect, Color("bc253d") if primary else (SECONDARY if active else SURFACE), 10)
	if active:
		ui.draw_rect(Rect2(rect.position + Vector2(0, 9), Vector2(4, rect.size.y - 18)), ui.GREEN)
	ui.button("start/" + key, rect)


static func button(ui, at: Vector2, size: Vector2, key: String, text: String, primary := false):
	var rect := Rect2(at, size)
	item(ui, key, rect, ui.view.menu.focus == key, primary)
	ui.caption(rect, text, 16)


static func home(ui, at: Vector2, menu: Menu):
	ui.label(at + Vector2(0, 29), "Choose a mode", 27, ui.PAPER, true)
	if menu.editing:
		button(ui, at + Vector2(272, 0), Vector2(179, 42), "back", "Return to session")
	var single := at + Vector2(0, 62)
	item(ui, "single", Rect2(single, Vector2(451, 101)), menu.focus == "single", true)
	ui.label(single + Vector2(23, 42), "Single Race", 27, ui.PAPER, true)
	ui.label(single + Vector2(23, 74), "Choose a grid start or a race weekend", 16, ui.PAPER)
	ui.label(single + Vector2(405, 63), "›", 37, ui.PAPER, true)
	var next := at + Vector2(0, 173)
	item(ui, "campaign", Rect2(next, Vector2(451, 84)), menu.focus == "campaign")
	var store = ui.view.campaigns
	var latest: int = store.latest()
	var description := "24 rounds for the driver and constructor titles"
	var tag := "2024"
	if latest >= 0:
		var season = store.slots[latest]
		tag = "%s    /    %d of %d" % [season.info.code, season.next, season.calendar.events.size()]
		description = (
			"Season complete   ·   View standings"
			if season.finished
			else (
				"Next    /    "
				+ season.calendar.circuit(season.next)
				+ ("    ·    " + season.current.stage if season.current else "")
			)
		)
	ui.label(next + Vector2(23, 35), "Campaign", 23, ui.PAPER, true)
	ui.label(next + Vector2(23, 62), description, 15, ui.MUTED)
	right(ui, next + Vector2(244, 34), tag, 152, 14, BLUE)
	ui.label(next + Vector2(409, 53), "›", 27, ui.PAPER, true)
	var rows := [
		["solo", "Practice", "Free laps and individual corners"],
		["trial", "Time Trial", "Beat a personal best or a recorded lap"],
		["gp", "Historical Challenge", "Race the recorded field without contact"]
	]
	for i in rows.size():
		var row: Array = rows[i]
		var p := at + Vector2(0, 270 + i * 75)
		item(ui, row[0], Rect2(p, Vector2(451, 66)), menu.focus == row[0])
		ui.label(p + Vector2(22, 28), row[1], 18, ui.PAPER, true)
		ui.label(p + Vector2(22, 51), row[2], 14, ui.MUTED)
		ui.label(p + Vector2(411, 41), "›", 22, ui.MUTED, true)
	var tools := [["race", "Replay"], ["tour", "Tour"], ["settings", "Settings"]]
	for i in tools.size():
		button(ui, at + Vector2(154 * i, 505), Vector2(143, 50), tools[i][0], tools[i][1])


static func settings(ui, at: Vector2, menu: Menu):
	var drive = ui.view
	ui.label(at + Vector2(0, 29), "Display, sound and driving aids", 27, ui.PAPER, true)
	button(ui, at + Vector2(1063, 0), Vector2(113, 41), "back", "‹  Back")
	var y := 65
	for key in menu.settings:
		var p := at + Vector2(0, y)
		var field: Array = menu.settings[key]
		var options: Array = field[2]
		var active: bool = menu.focus == key
		var locked: bool = key not in menu.actions
		var size := Vector2(1176, 61)
		ui.box(Rect2(p, size), SECONDARY if active else SURFACE, 10)
		if active:
			ui.draw_rect(Rect2(p + Vector2(0, 10), Vector2(4, 41)), ui.GREEN)
		ui.label(p + Vector2(24, 37), field[0], 18, ui.MUTED if locked else ui.PAPER, true)
		if not locked:
			ui.button("start/" + key, Rect2(p, Vector2(298, size.y)))
		var width := 864. / options.size()
		for j in options.size():
			var opt: int = options[j]
			var rect := Rect2(p + Vector2(298 + j * width, 9), Vector2(width - 8, 43))
			var chosen := menu.preference(drive, key) == opt
			ui.box(rect, Color("16473e") if chosen else PLATE, 7)
			ui.caption(rect, field[1][opt], 16, ui.GREEN if chosen else ui.MUTED)
			if not locked:
				ui.button("start/setting/%s/%d" % [key, opt], rect)
		y += 70
	var hint := "Choose your device, calibrate inputs and adjust the cockpit on the setup screen."
	if drive.aids_locked:
		hint = "Driving aids and gears are locked for this timed run."
	for i in Menu.Aids.OPTIONS.size():
		var key: String = Menu.Aids.OPTIONS[i][1]
		if menu.focus == key:
			hint = Menu.Aids.EXPLAIN[i][menu.preference(drive, key)]
	if "controls" in menu.actions:
		button(
			ui,
			at + Vector2(0, 500),
			Vector2(341, 55),
			"controls",
			"Controls, cameras and calibration   ›"
		)
		ui.label(at + Vector2(371, 534), hint, 16, ui.MUTED)
	else:
		ui.label(
			at + Vector2(0, 534),
			"Controller setup is available on the grid. Your results are still open.",
			16,
			ui.MUTED
		)


static func field_row(ui, point: Vector2, key: String, value: String, ink: Color, arrows := true):
	var active: bool = ui.view.menu.focus == key
	ui.box(Rect2(point, Vector2(451, 45)), SECONDARY if active else SURFACE, 8)
	if active:
		ui.draw_rect(Rect2(point + Vector2(0, 9), Vector2(4, 27)), ui.GREEN)
	ui.label(point + Vector2(16, 28), Menu.TITLES[key], 15, ui.MUTED)
	ui.caption(Rect2(point + Vector2(159, 0), Vector2(242, 45)), value, 17, ink)
	if arrows:
		ui.button("start/" + key, Rect2(point, Vector2(124, 45)))
		ui.button("start/value/" + key, Rect2(point + Vector2(165, 0), Vector2(235, 45)))
		for j in 2:
			var rect := Rect2(
				point + Vector2(124 if j == 0 else 400, 0), Vector2(41 if j == 0 else 51, 45)
			)
			ui.caption(rect, "‹" if not j else "›", 23, ui.MUTED)
			ui.button("start/" + ("inc/" if j else "dec/") + key, rect)
	else:
		ui.button("start/" + key, Rect2(point, Vector2(451, 45)))


static func setup(ui, at: Vector2, menu: Menu):
	ui.label(at + Vector2(0, 30), "Race setup", 27, ui.PAPER, true)
	button(ui, at + Vector2(351, 0), Vector2(100, 42), "back", "‹  Back")
	for i in Menu.FIELDS.size():
		var key: String = Menu.FIELDS[i]
		var point := at + Vector2(0, 52 + 49 * i)
		var ink: Color = ui.AMBER if key == "driver" and not menu.draft.number else ui.PAPER
		field_row(
			ui, point, key, menu.label(key, menu.value(key)), ink, menu.choices(key).size() > 1
		)
	var ready := menu.draft.number != 0
	if ready:
		button(ui, at + Vector2(0, 462), Vector2(145, 61), "grid", "Go to grid    ›", true)
		button(ui, at + Vector2(155, 462), Vector2(169, 61), "weekend", "Race weekend")
		button(ui, at + Vector2(334, 462), Vector2(117, 61), "warmup", "Warm-up")
	else:
		button(ui, at + Vector2(0, 462), Vector2(451, 61), "choose", "Choose driver     ›", true)
	ui.label(at + Vector2(1, 554), "OFFLINE     /     CONTACT ON", 13, ui.GREEN, true)
	right(
		ui,
		at + Vector2(226, 554),
		"%d opponents" % (menu.draft.roster.grid.size() - 1),
		225,
		14,
		ui.MUTED
	)


static func car(ui, at: Vector2, menu: Menu):
	var plan := menu.draft
	var roster := plan.roster
	var number := plan.number
	var driver: Dictionary = roster.drivers.get(number, {})
	var accent := Color(driver.color).lightened(.13) if number else BLUE
	var name := roster.driver_name(number) if number else "Choose your driver"
	var team := roster.team(number) if number else "No seat selected"
	var backdrop := Rect2(at, Vector2(691, 555))
	ui.box(backdrop, PLATE, 16)
	ui.draw_rect(Rect2(at + Vector2(28, 28), Vector2(5, 65)), accent)
	ui.label(at + Vector2(50, 47), team.to_upper(), 16, ui.MUTED, true)
	ui.label(at + Vector2(48, 91), name, 35, ui.PAPER, true)
	if number:
		right(ui, at + Vector2(439, 97), str(number), 219, 88, accent)
		var band := at + Vector2(0, 251)
		for j in 13:
			var x := band + Vector2(64 + j * 45, 0)
			ui.draw_line(x + Vector2(-45, 81), x + Vector2(45, -93), Color(accent, .068), 22., true)
		if menu.garage:
			ui.draw_texture_rect(
				menu.garage.get_texture(), Rect2(at + Vector2(3, 78), Vector2(685, 316)), false
			)
		if menu.page in ["single", "campaign"]:
			GarageStats.summary(ui, at, plan)
	else:
		var missing: String = Roster.NAMES[plan.code]
		ui.label(at + Vector2(44, 239), missing + " is absent from this grid.", 22, ui.AMBER, true)
		ui.label(
			at + Vector2(44, 274),
			"Choose another driver or return to the previous circuit.",
			17,
			ui.MUTED
		)
	ui.draw_rect(Rect2(at + Vector2(28, 416), Vector2(635, 1)), BORDER)
	var origin := at + Vector2(115, 485)
	outline(ui, origin, menu.routes[roster.id], accent)
	var nameplate := at + Vector2(230, 0)
	ui.label(nameplate + Vector2(0, 459), Catalog.entries[roster.id].label, 22, ui.PAPER, true)
	ui.label(
		nameplate + Vector2(0, 486),
		"%d   ·   %d laps full distance" % [roster.year, plan.full],
		15,
		ui.MUTED
	)
	if number:
		ui.label(nameplate + Vector2(0, 520), roster.teammate_label(number), 16, ui.PAPER, true)
		var box := Rect2(at + Vector2(552, 442), Vector2(113, 52))
		ui.box(box, SURFACE, 9)
		ui.caption(box, Roster.start_label(driver), 19, ui.GREEN)


static func outline(ui, at: Vector2, path: PackedVector2Array, tint: Color):
	ui.draw_set_transform(at)
	ui.draw_polyline(path, ui.PAPER, 2.6, true)
	ui.draw_circle(path[0], 4.5, tint, true, -1, true)
	ui.draw_set_transform(Vector2.ZERO)


static func circuits(ui, origin: Vector2, menu: Menu, options: Array):
	# Read down each column in calendar order, just like the paddles.
	var code := menu.draft.code
	for i in options.size():
		var id: int = options[i]
		var grid := menu.draft.lineup(id)
		var number := grid.number_for(code)
		var key := "pick/%d" % id
		var p := origin + Vector2((i / Menu.CIRCUIT_ROWS) * 297, 54 + i % Menu.CIRCUIT_ROWS * 88)
		item(ui, key, Rect2(p, Vector2(285, 80)), menu.focus == key)
		var tint: Color = Color(grid.drivers[number].color).lightened(.25) if number else ui.AMBER
		ui.label(p + Vector2(12, 19), "%02d" % (i + 1), 12, ui.MUTED, true)
		ui.draw_set_transform(p + Vector2(52, 46), 0., Vector2(.47, .47))
		var path: PackedVector2Array = menu.routes[id]
		ui.draw_polyline(path, ui.PAPER, 4., true)
		ui.draw_circle(path[0], 6., tint, true, -1, true)
		ui.draw_set_transform(Vector2.ZERO)
		var info := p + Vector2(104, 0)
		ui.label(info + Vector2(0, 24), Catalog.entries[id].label, 17, ui.PAPER, true)
		var time := "Night" if Catalog.Venues.RACES[id].night else "Day"
		var detail := "%d turns · %d laps · %s" % [grid.corners, grid.full_laps, time]
		ui.label(info + Vector2(0, 45), detail, 13, ui.MUTED)
		var start := "Change driver"
		if number:
			start = "%s   ·   %s" % [code, Roster.start_label(grid.drivers[number])]
		ui.label(info + Vector2(0, 66), start, 14, tint, true)
		if Menu.SingleRace.Championship.Calendar.schedule[id].has("sprint"):
			right(ui, p + Vector2(210, 66), "Sprint", 62, 13, BLUE)
		if menu.draft.roster.id == id:
			right(ui, p + Vector2(244, 24), "✓", 29, 17, ui.GREEN)


static func performance_picker(ui, p: Vector2, menu: Menu):
	var plan := menu.draft
	ui.label(p + Vector2(0, 30), "Car performance", 26, ui.PAPER, true)
	button(ui, p + Vector2(340, 0), Vector2(111, 42), "back", "‹  Back")
	for mode in CarSpec.CHOICES:
		var pos := p + Vector2(0, 62 + 131 * mode)
		var key := "pick/%d" % mode
		item(ui, key, Rect2(pos, Vector2(451, 120)), menu.focus == key)
		var teams: bool = mode == CarSpec.Mode.TEAMS
		ui.label(pos + Vector2(23, 36), CarSpec.NAMES[mode], 22, ui.PAPER, true)
		if plan.performance == mode:
			right(ui, pos + Vector2(260, 34), "✓   Selected", 167, 15, ui.GREEN)
		ui.label(
			pos + Vector2(23, 70),
			(
				"Each team has its own car. Its strengths"
				if teams
				else "All ten teams use the same car settings."
			),
			16,
			ui.PAPER
		)
		ui.label(
			pos + Vector2(23, 95),
			(
				"vary from circuit to circuit."
				if teams
				else "Driver skill and tyre strategy still matter."
			),
			16,
			ui.PAPER
		)
	GarageStats.compare(ui, p, plan)


static func picker(ui, at: Vector2, menu: Menu):
	if menu.field == "performance":
		performance_picker(ui, at + Vector2(0, 83), menu)
		return
	var grid := menu.field == "driver"
	var circuit := menu.field == "circuit"
	var roster := menu.draft.roster
	var options := menu.choices(menu.field)
	var x := 0 if grid or circuit else 257
	var origin := at + Vector2(x, 72)
	var width := WIDTH - 2 * x
	var title: String = Menu.TITLES[menu.field]
	if grid:
		title = "Starting order    /    %s  %d" % [Catalog.entries[roster.id].label, roster.year]
	elif circuit:
		title = "%d calendar    /    %s" % [roster.year, Roster.NAMES[menu.draft.code]]
	ui.label(origin + Vector2(0, 28), title, 26, ui.PAPER, true)
	button(ui, origin + Vector2(width - 113, -4), Vector2(113, 41), "back", "‹  Back")
	if circuit:
		circuits(ui, origin, menu, options)
		return
	var rows: int = ceili(options.size() / 2.) if grid else options.size()
	var height := minf(52. if grid else 99., 525. / rows)
	for i in options.size():
		var value: int = options[i]
		var key := "pick/%d" % value
		var p := origin + Vector2((i / rows) * 598, 57 + i % rows * height)
		var size := Vector2(578 if grid else width, height - 6)
		var current := menu.value(menu.field) == value
		var active: bool = menu.focus == key
		item(ui, key, Rect2(p, size), active)
		if grid:
			var row: Dictionary = roster.drivers[value]
			var color := Color(row.color).lightened(.18)
			var slot := "PIT" if row.box.has("pitIndex") else "%02d" % row.slot
			ui.label(p + Vector2(17, 29), slot, 14, ui.AMBER if slot == "PIT" else ui.MUTED, true)
			ui.draw_rect(Rect2(p + Vector2(56, 10), Vector2(4, 26)), color)
			ui.label(p + Vector2(76, 29), "#%d" % value, 16, color, true)
			ui.label(p + Vector2(139, 29), menu.label(menu.field, value), 17, ui.PAPER, true)
			ui.label(p + Vector2(364, 29), roster.team(value), 15, ui.MUTED)
		else:
			var detail: String
			match menu.field:
				"year":
					detail = (
						"%d circuits    ·    %d teams    ·    6 Sprint weekends"
						% [menu.draft.events(value).size(), roster.teams.size()]
					)
				"distance":
					detail = DISTANCE[value]
				"pace":
					detail = RaceHUD.PACE[value]
				"rules":
					detail = RaceHUD.RULES[value]
				"weather":
					detail = Menu.Weather.HINTS[value]
			ui.label(p + Vector2(23, 37), menu.label(menu.field, value), 21, ui.PAPER, true)
			ui.label(p + Vector2(23, 68), detail, 16, ui.MUTED)
		if current:
			right(ui, p + Vector2(size.x - 59, 29 if grid else 39), "✓", 39, 19, ui.GREEN)
	if menu.field == "year" and options.size() == 1:
		var events := menu.draft.events(roster.year)
		for i in events.size():
			var p := origin + Vector2(220 * (i / 8), 196 + 38 * (i % 8))
			ui.label(p, "%02d" % (i + 1), 14, ui.MUTED, true)
			ui.label(p + Vector2(38, 0), Catalog.entries[events[i]].label, 16, ui.PAPER)
		ui.label(
			origin + Vector2(1, 530),
			"Single Race includes the %d grids for these circuits." % roster.year,
			17,
			ui.PAPER
		)
		ui.label(
			origin + Vector2(1, 560),
			"Other seasons are available in Replay and Tour.",
			17,
			ui.MUTED
		)


static func confirm(ui, at: Vector2, menu: Menu):
	var p := at + Vector2(260, 203)
	ui.box(Rect2(p, Vector2(656, 251)), PLATE, 16)
	ui.label(p + Vector2(34, 59), "End the current session?", 30, ui.PAPER, true)
	ui.label(
		p + Vector2(35, 101),
		"Your current run will be lost. Your saved records will stay.",
		17,
		ui.MUTED
	)
	button(ui, p + Vector2(35, 151), Vector2(277, 62), "back", "Keep session")
	button(
		ui, p + Vector2(329, 151), Vector2(289, 62), "end", "End and continue", menu.focus == "end"
	)
