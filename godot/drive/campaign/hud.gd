extends "res://drive/start_hud.gd"
## Season views share the Start screen's controls, garage and focus order.
const Campaign = preload("res://drive/campaign/menu.gd")
const Championship = Campaign.Championship
const Calendar = Campaign.Calendar
const Standings = Championship.Standings
const PURPLE := Color("d5afff")
const HIGHLIGHT := Color("19363e")
const MIXED_NOTE := "17 dry rounds, four with showers and three with rain."


static func draw_campaign(ui, menu: Menu):
	var at: Vector2 = (ui.size - Vector2(WIDTH, 720)) * .5
	ui.draw_rect(Rect2(Vector2.ZERO, ui.size), BACK)
	header(ui, at, menu)
	var c := menu.campaign
	var p := at + Vector2(0, 83)
	match c.screen:
		"new":
			new_season(ui, p, menu, c)
			car(ui, p + Vector2(485, 0), menu)
		"picker":
			options(ui, p, menu, c)
		"slots":
			slots(ui, p, menu, c)
		"hub":
			overview(ui, p, menu, c)
		"scoring":
			scoring(ui, p, c.season)
		"teams", "drivers":
			tables(ui, p, c)
		"race":
			history(ui, p, c)
		"replace", "leave":
			confirmation(ui, p, c)
	footer(ui, at)


static func new_season(ui, p: Vector2, menu: Menu, c: Campaign):
	ui.label(p + Vector2(0, 31), "2024 season", 28, ui.PAPER, true)
	button(ui, p + Vector2(340, 0), Vector2(111, 42), "back", "‹  Saves")
	ui.label(
		p + Vector2(1, 69),
		"24 rounds    /    Bahrain to Abu Dhabi    /    Slot %d" % (c.slot + 1),
		16,
		BLUE,
		true
	)
	for i in c.FIELDS.size():
		var key: String = c.FIELDS[i]
		var pos := p + Vector2(0, 80 + 49 * i)
		field_row(ui, pos, key, c.label(menu, key, c.value(key)), ui.PAPER)
	var note := "Keep this seat for every round. Other seats follow"
	var detail := "the starting line-up at each race."
	if c.draft.player in Calendar.SHARED:
		var other: Dictionary = c.store.calendar.drivers[Calendar.SHARED[c.draft.player]]
		note = "You keep this seat for the season, including races"
		detail = "where %s started for the team." % other.name
	if menu.focus == "weather" and c.draft.weather == Championship.MIXED:
		note = "Showers at four circuits and rain at three."
		detail = "The calendar shows the forecast for each race."
	if menu.focus == "weekends" or (menu.focus == "create" and c.draft.weekends):
		note = (
			"Drive practice, qualifying and all six Sprints."
			if c.draft.weekends
			else "Start on each event’s 2024 grid."
		)
		detail = (
			"You can skip sessions between races."
			if c.draft.weekends
			else "Choose Race weekends to set your own grid."
		)
	if menu.focus == "performance":
		note = "Compare team cars at the Bahrain season opener."
		detail = "This setting stays fixed across all 24 rounds."
	ui.label(p + Vector2(2, 443), note, 15, ui.MUTED)
	ui.label(p + Vector2(2, 464), detail, 15, ui.MUTED)
	var replacing := c.store.slots[c.slot] != null
	button(
		ui,
		p + Vector2(0, 478),
		Vector2(451, 48),
		"create",
		"Review replacement" if replacing else "Create season",
		true
	)
	if c.message:
		ui.label(p + Vector2(1, 548), c.message, 14, ui.AMBER)
	else:
		ui.label(
			p + Vector2(1, 548),
			"Race settings stay fixed. Choose tyres on each grid.",
			15,
			ui.MUTED
		)


static func options(ui, p: Vector2, menu: Menu, c: Campaign):
	if c.field == "performance":
		performance_picker(ui, p, menu)
		return
	var drivers := c.field == "driver"
	var origin := p + Vector2(0 if drivers else 237, 0)
	var w := 1176 if drivers else 702
	var title: String = (
		"2024 drivers    /    25 seats    /    10 teams" if drivers else Menu.TITLES[c.field]
	)
	ui.label(origin + Vector2(0, 29), title, 26, ui.PAPER, true)
	button(ui, origin + Vector2(w - 110, -2), Vector2(110, 42), "back", "‹  Back")
	var values := c.choices(menu, c.field)
	var n := ceili(values.size() / 2.) if drivers else values.size()
	var h := minf(42. if drivers else 99., 510. / n)
	for i in values.size():
		var number: int = values[i]
		var point := origin + Vector2((i / n) * 598, 57 + (i % n) * h)
		var key := "pick/%d" % number
		var size := Vector2(578 if drivers else w, h - (4 if drivers else 7))
		item(ui, key, Rect2(point, size), menu.focus == key)
		var name := c.label(menu, c.field, number)
		if drivers:
			var info: Dictionary = c.store.calendar.drivers[number]
			var color := Color(info.color).lightened(.18)
			ui.draw_rect(Rect2(point + Vector2(17, 8), Vector2(4, 22)), color)
			ui.label(point + Vector2(38, 25), "#%d" % number, 15, color, true)
			ui.label(point + Vector2(102, 25), name, 16, ui.PAPER, true)
			ui.label(point + Vector2(338, 25), info.team, 15, ui.MUTED)
		else:
			var detail: String
			match c.field:
				"weekends":
					detail = (
						"Practice, qualifying, six Sprints and 24 Grands Prix."
						if number
						else "24 races on their 2024 grids with optional warm-ups."
					)
				"distance":
					detail = DISTANCE[number]
				"pace":
					detail = RaceHUD.PACE[number]
				"rules":
					detail = RaceHUD.RULES[number]
				"weather":
					detail = (
						MIXED_NOTE if number == Championship.MIXED else Menu.Weather.HINTS[number]
					)
			ui.label(point + Vector2(23, 33), name, 21, ui.PAPER, true)
			ui.label(point + Vector2(23, 61), detail, 16, ui.MUTED)
		if c.value(c.field) == number:
			right(ui, point + Vector2(size.x - 59, 25 if drivers else 34), "✓", 39, 18, ui.GREEN)


static func settings_text(s: Championship) -> String:
	var length: String = ["1 lap", "3 laps", "10 laps", "Full distance"][s.distance]
	var weather: String = (
		"Mixed" if s.weather == Championship.MIXED else Menu.Weather.NAMES[s.weather]
	)
	var tags: Array = [length, Menu.Course.LEVELS[s.pace], Menu.Ruling.LEVELS[s.rules], weather]
	if s.weekends:
		tags.push_front("Weekends")
	return "  ·  ".join(tags)


static func slots(ui, p: Vector2, menu: Menu, c: Campaign):
	ui.label(p + Vector2(0, 29), "2024 championships", 27, ui.PAPER, true)
	button(ui, p + Vector2(1064, 0), Vector2(112, 42), "back", "‹  Start")
	for i in c.Saves.COUNT:
		var s := c.store.slots[i]
		var key := "slot/%d" % i
		var pos := p + Vector2(0, 65 + i * 149)
		var rect := Rect2(pos, Vector2(998 if "replace/%d" % i in menu.actions else WIDTH, 137))
		var notice := c.store.notices[i]
		if key in menu.actions:
			item(ui, key, rect, menu.focus == key)
		else:
			ui.box(rect, PLATE, 10)
		ui.label(pos + Vector2(23, 37), "SLOT  %02d" % (i + 1), 14, ui.MUTED, true)
		if not s:
			ui.label(
				pos + Vector2(132, 76),
				notice if notice else "+   Start a new season",
				21,
				ui.AMBER if notice else ui.PAPER,
				true
			)
			continue
		var info := s.info
		var ink := Color(info.color).lightened(.15)
		ui.draw_rect(Rect2(pos + Vector2(111, 23), Vector2(4, 90)), ink)
		ui.label(pos + Vector2(23, 93), "#%d" % s.player, 23, ink, true)
		ui.label(pos + Vector2(137, 39), info.name, 23, ui.PAPER, true)
		ui.label(
			pos + Vector2(137, 70),
			info.team + "    /    " + CarSpec.NAMES[s.performance],
			17,
			ink,
			true
		)
		ui.label(pos + Vector2(137, 106), settings_text(s), 15, ui.MUTED)
		var status := (
			"Season complete" if s.finished else "Next    /    " + s.calendar.circuit(s.next)
		)
		if s.current:
			status = "%s    /    %s" % [s.calendar.circuit(s.next), s.current.stage]
		ui.label(pos + Vector2(565, 39), status, 20, ui.PAPER, true)
		var place: String = (
			"Ready to race"
			if not s.scored
			else (
				"P%d    ·    %s"
				% [
					s.table.drivers[s.player].rank,
					RaceHUD.points_text(s.table.drivers[s.player].points)
				]
			)
		)
		ui.label(pos + Vector2(565, 70), place, 16, ui.GREEN, true)
		if notice:
			ui.label(pos + Vector2(565, 106), notice, 14, ui.AMBER)
		else:
			progress(ui, pos + Vector2(565, 96), s)
			ui.label(
				pos + Vector2(793, 105),
				"%d / %d" % [s.next, s.calendar.sessions.size()],
				14,
				ui.MUTED
			)
		right(
			ui,
			pos + Vector2(813, 41),
			"View   ›" if s.finished else "Continue   ›",
			161,
			18,
			ui.PAPER
		)
		var replace := "replace/%d" % i
		if replace in menu.actions:
			button(ui, pos + Vector2(1013, 44), Vector2(163, 49), replace, "Replace…")
	(
		ui
		. label(
			p + Vector2(1, 550),
			(
				c.message
				if c.message
				else "Results save automatically. Leave mid-session to restart from the last saved lap or grid."
			),
			16,
			ui.AMBER if c.message else ui.MUTED
		)
	)


static func progress(ui, p: Vector2, s: Championship):
	var step := 216. / s.calendar.sessions.size()
	for j in s.calendar.sessions.size():
		var ink: Color = ui.GREEN if j < s.next else (BLUE if j == s.next else BORDER)
		ui.box(Rect2(p + Vector2(j * step, 0), Vector2(step - 2, 6)), ink, 2)


static func confirmation(ui, p: Vector2, c: Campaign):
	var point := p + Vector2(204, 128)
	ui.box(Rect2(point, Vector2(768, 281)), PLATE, 16)
	var title := "Leave this session?"
	var note := "The current run will end. Finished championship rounds stay saved."
	var details := "The new round will open on its setup screen."
	var action := "leave"
	var text := "Leave and continue"
	if c.screen == "replace":
		var old := c.store.slots[c.slot]
		title = "Replace season in slot %d?" % (c.slot + 1)
		note = (
			"%s    ·    %s    ·    %d of %d races complete"
			% [old.info.name, old.info.team, old.next, old.calendar.sessions.size()]
		)
		details = "Its results will be replaced by a new season with %s." % c.draft.info.name
		action = "overwrite"
		text = "Replace season"
	ui.label(point + Vector2(35, 57), title, 30, ui.PAPER, true)
	ui.label(point + Vector2(36, 105), note, 18, ui.PAPER)
	ui.label(point + Vector2(36, 140), details, 17, ui.MUTED)
	button(ui, point + Vector2(36, 183), Vector2(336, 60), "back", "Cancel")
	button(
		ui, point + Vector2(395, 183), Vector2(336, 60), action, text, ui.view.menu.focus == action
	)


static func overview(ui, p: Vector2, menu: Menu, c: Campaign):
	var s := c.season
	var info := s.info
	var color := Color(info.color).lightened(.16)
	ui.label(p + Vector2(0, 30), "2024 season", 27, ui.PAPER, true)
	button(ui, p + Vector2(348, 0), Vector2(118, 42), "back", "‹  Saves")
	ui.box(Rect2(p + Vector2(0, 59), Vector2(466, 137)), PLATE, 14)
	ui.draw_rect(Rect2(p + Vector2(21, 79), Vector2(4, 61)), color)
	ui.label(
		p + Vector2(40, 97),
		info.team.to_upper() + "    /    " + CarSpec.NAMES[s.performance].to_upper(),
		15,
		color,
		true
	)
	ui.label(p + Vector2(38, 139), info.name, 26, ui.PAPER, true)
	right(ui, p + Vector2(342, 135), str(s.player), 99, 51, color)
	ui.label(p + Vector2(40, 174), settings_text(s), 15, ui.MUTED)
	for i in 2:
		var order := s.table.driver_order if not i else s.table.team_order
		var row: Standings.Standing = (
			s.table.drivers[s.player] if not i else s.table.teams[s.info.team]
		)
		var key := "teams" if i else "drivers"
		var pos := p + Vector2(0, 210 + i * 116)
		item(ui, key, Rect2(pos, Vector2(466, 103)), menu.focus == key)
		ui.label(pos + Vector2(21, 31), "CONSTRUCTORS" if i else "DRIVERS", 14, ui.MUTED, true)
		var place := "P%d" % row.rank if s.scored else "—"
		ui.label(pos + Vector2(19, 80), place, 32, ui.PAPER, true)
		var points := RaceHUD.points_text(row.points)
		ui.label(pos + Vector2(115, 78), points, 25, ui.GREEN, true)
		var gap: int = order[0].points - row.points
		var leader := "Full standings"
		if s.scored:
			leader = (
				"%d off lead" % gap if gap else ("Level on points" if row.rank != 1 else "Leading")
			)
			if s.finished and row.rank == 1:
				leader = "Champion" if Standings.leaders(order).size() == 1 else "Joint champion"
		right(ui, pos + Vector2(233, 75), leader, 174, 16, ui.PAPER)
		ui.label(pos + Vector2(426, 63), "›", 29, ui.MUTED, true)
	if s.finished:
		ui.label(p + Vector2(0, 472), "2024  /  CHAMPIONS", 15, ui.AMBER, true)
		ui.label(p + Vector2(0, 510), winners(s.table.driver_order), 23, ui.PAPER, true)
		ui.label(p + Vector2(0, 544), winners(s.table.team_order), 20, ui.MUTED, true)
	else:
		var lineup := s.calendar.lineup(s.next, s.player)
		var stage := Roster.start_label(lineup.drivers[s.player])
		var length := laps(s, s.next)
		var sky: String = Menu.Weather.NAMES[s.sky(s.next)]
		if s.current:
			var w := s.current
			stage = w.stage
			if w.timed:
				length = "%d min" % w.Timing.MINUTES[stage]
				sky = "Dry"
			elif stage == "Sprint":
				length = "1 lap" if w.sprint_laps == 1 else "%d laps" % w.sprint_laps
		var title := "ROUND %02d    /    %s" % [s.next + 1, s.calendar.circuit(s.next).to_upper()]
		ui.label(p + Vector2(0, 469), title, 15, BLUE, true)
		outline(ui, p + Vector2(374, 500), menu.routes[lineup.id], color)
		ui.label(
			p + Vector2(0, 505),
			"%s    ·    %s    ·    %s" % [stage, length, sky],
			18,
			ui.PAPER,
			true
		)
		ui.label(p + Vector2(0, 537), lineup.teammate_label(s.player), 15, ui.MUTED)
	var point := p + Vector2(501, 0)
	ui.label(point + Vector2(0, 30), "Calendar", 25, ui.PAPER, true)
	if c.pages > 1:
		button(ui, point + Vector2(136, 0), Vector2(39, 40), "earlier", "‹")
		ui.caption(
			Rect2(point + Vector2(175, 0), Vector2(62, 40)),
			"%d / %d" % [1 + c.offset / Campaign.PER_PAGE, c.pages],
			15,
			BLUE
		)
		button(ui, point + Vector2(237, 0), Vector2(39, 40), "later", "›")
	progress(ui, point + Vector2(290, 17), s)
	right(
		ui,
		point + Vector2(506, 28),
		"%d / %d  complete" % [s.next, s.calendar.sessions.size()],
		169,
		16,
		ui.MUTED
	)
	for i in range(c.offset, c.end):
		var pos := point + Vector2(0, 59 + 70 * (i - c.offset))
		var rect := Rect2(pos, Vector2(675, 62))
		var key := "race/%d" % i
		var past := i < s.next
		var now := i == s.next
		if past:
			item(ui, key, rect, menu.focus == key)
		else:
			ui.box(rect, HIGHLIGHT if now else PLATE, 10)
			if now:
				ui.draw_rect(Rect2(pos + Vector2(0, 9), Vector2(4, 44)), ui.GREEN)
		var ink: Color = ui.GREEN if now else ui.MUTED
		ui.label(pos + Vector2(18, 38), "%02d" % (i + 1), 17, ink, true)
		ui.label(pos + Vector2(65, 38), s.calendar.circuit(i), 19, ui.PAPER, true)
		ui.label(pos + Vector2(218, 38), s.calendar.date(i), 15, ink)
		if past:
			var race: Dictionary = s.results[i]
			var you: Dictionary = race.player
			var who := (
				"Winner    " + str(s.calendar.drivers[race.winner.number].code)
				if race.winner
				else "No winner"
			)
			var score: int = you.points
			if s.weekends and s.meetings[i].sprint:
				score += s.meetings[i].sprint.player.points
				who = "Sprint + GP"
			ui.label(pos + Vector2(316, 38), who, 15, ui.MUTED)
			ui.label(pos + Vector2(466, 38), place_text(you), 18, ui.PAPER, true)
			right(
				ui,
				pos + Vector2(519, 38),
				"+" + RaceHUD.points_text(score),
				99,
				16,
				PURPLE if you.bonus else ui.GREEN
			)
			ui.label(pos + Vector2(642, 39), "›", 24, ui.PAPER, true)
		else:
			ui.label(pos + Vector2(316, 38), Menu.Weather.NAMES[s.sky(i)], 15, ink)
			ui.label(pos + Vector2(434, 38), laps(s, i), 15, ink)
			var start := Roster.start_label(s.calendar.lineup(i, s.player).drivers[s.player])
			if s.weekends:
				start = (
					s.current.stage
					if now
					else ("Sprint + GP" if s.calendar.has_sprint(i) else "Weekend")
				)
			right(ui, pos + Vector2(524, 38), ("Next   /   " if now else "") + start, 125, 15, ink)
	if s.finished:
		ui.label(
			point + Vector2(1, 525),
			"Season complete. Select a race to review its classification.",
			17,
			ui.GREEN,
			true
		)
	else:
		var returning := c.active(ui.view)
		var title := (
			"Return to race"
			if returning and not ui.view.warmup
			else "Race    /    " + s.calendar.circuit(s.next)
		)
		if s.current:
			title = (
				"Weekend    /    %s    /    %s"
				% [s.calendar.circuit(s.next), s.current.title(s.current.stage)]
			)
		var practice := "warmup" in menu.actions
		button(
			ui, point + Vector2(0, 495), Vector2(435 if practice else 675, 60), "grid", title, true
		)
		if practice:
			var warm := "Return to warm-up" if returning and ui.view.warmup else "Warm-up"
			button(ui, point + Vector2(450, 495), Vector2(225, 60), "warmup", warm)


static func laps(s: Championship, i: int) -> String:
	return "1 lap" if s.laps(i) == 1 else "%d laps" % s.laps(i)


static func winners(order: Array) -> String:
	var leaders := Standings.leaders(order)
	if leaders.size() == 1:
		return leaders[0].name
	return "%d joint champions" % leaders.size()


static func place_text(row: Dictionary) -> String:
	return "DSQ" if row.dsq else "P%d" % row.place


static func tables(ui, p: Vector2, c: Campaign):
	var s := c.season
	var teams := c.screen == "teams"
	var order := s.table.team_order if teams else s.table.driver_order
	var label := "2024    /    %d of %d rounds" % [s.next, s.calendar.sessions.size()]
	if s.current and s.current.sprint:
		label = "2024    /    After the %s Sprint" % s.calendar.circuit(s.next)
	if s.finished:
		label = (
			"2024    /    "
			+ ("Constructors" if teams else "Drivers")
			+ "    /    "
			+ winners(order)
		)
	ui.label(p + Vector2(0, 30), label, 24, ui.PAPER, true)
	button(ui, p + Vector2(608, 0), Vector2(195, 42), "scoring", "How points work")
	button(
		ui,
		p + Vector2(817, 0),
		Vector2(189, 42),
		"drivers" if teams else "teams",
		"Drivers" if teams else "Constructors"
	)
	button(ui, p + Vector2(1020, 0), Vector2(156, 42), "back", "‹  Overview")
	var top: int = order[0].points
	var rows := ceili(order.size() / 2.) if not teams else order.size()
	var h := floorf(468. / rows)
	var size := Vector2(1176 if teams else 578, h - 4)
	for i in order.size():
		var row: Standings.Standing = order[i]
		var col := p + Vector2(598 * (i / rows), 0)
		var pos := col + Vector2(0, 90 + (i % rows) * h)
		var you: bool = row.key == (s.info.team if teams else s.player)
		var ink: Color = ui.GREEN if you else ui.PAPER
		var color := row.color.lightened(.2)
		var offset := 598 if teams else 0
		if i % rows == 0:
			ui.label(col + Vector2(13, 77), "POS", 13, ui.MUTED, true)
			ui.label(col + Vector2(68, 77), "TEAM" if teams else "DRIVER", 13, ui.MUTED, true)
			if teams:
				ui.label(col + Vector2(275, 77), "DRIVERS", 13, ui.MUTED, true)
			for field in [
				[241, 59, "WINS"], [305, 79, "PODIUMS"], [390, 86, "GAP"], [484, 79, "POINTS"]
			]:
				right(ui, col + Vector2(offset + field[0], 77), field[2], field[1], 13, ui.MUTED)
		ui.box(Rect2(pos, size), HIGHLIGHT if you else (SURFACE if i % 2 == 0 else PLATE), 6)
		var y := floori(size.y * .5) + 6
		right(ui, pos + Vector2(0, y), "—" if not s.scored else str(row.rank), 39, 16, ink)
		ui.draw_rect(Rect2(pos + Vector2(53, 7), Vector2(4, size.y - 14)), color)
		ui.label(pos + Vector2(69, y), row.name, 17 if teams else 15, ink, true)
		if teams:
			ui.label(pos + Vector2(275, y), "   /   ".join(row.members), 16, ui.MUTED)
			ui.box(Rect2(pos + Vector2(501, y - 10), Vector2(310, 7)), BORDER, 3)
			if row.points:
				ui.box(
					Rect2(
						pos + Vector2(501, y - 10), Vector2(maxf(4., row.points * 310. / top), 7)
					),
					color,
					3
				)
		var stats := pos + Vector2(offset, y)
		right(ui, stats + Vector2(242, 0), str(row.wins), 58, 15, ui.MUTED)
		right(ui, stats + Vector2(306, 0), str(row.podiums), 78, 15, ui.MUTED)
		right(
			ui,
			stats + Vector2(390, 0),
			"—" if row.rank == 1 else str(row.points - top),
			86,
			15,
			ui.MUTED
		)
		right(ui, stats + Vector2(484, 0), str(row.points), 79, 17, ink)
	(
		ui
		. label(
			p + Vector2(0, 571),
			"Grand Prix wins, then seconds, thirds and so on break ties on points. Identical records share a rank.",
			14,
			ui.MUTED
		)
	)


static func history(ui, p: Vector2, c: Campaign):
	var s := c.season
	var index := c.round_index
	var race: Dictionary = s.results[index]
	var field := s.calendar.lineup(index, s.player)
	var title := (
		"R%02d    /    %s    /    %s" % [index + 1, s.calendar.circuit(index), laps(s, index)]
	)
	ui.label(p + Vector2(0, 30), title, 25, ui.PAPER, true)
	if s.next > 1:
		var prev := "race/%d" % posmod(index - 1, s.next)
		button(
			ui,
			p + Vector2(676, 0),
			Vector2(154, 42),
			prev,
			"‹  Previous" if s.next > 2 else "Other race"
		)
	if s.next > 2:
		button(
			ui,
			p + Vector2(842, 0),
			Vector2(142, 42),
			"race/%d" % posmod(index + 1, s.next),
			"Next  ›"
		)
	button(ui, p + Vector2(998, 0), Vector2(178, 42), "back", "‹  Overview")
	classification(ui, p, race, field, Menu.Weather.NAMES[s.sky(index)])


static func classification(
	ui, p: Vector2, race: Dictionary, field: Roster, weather: String, sprint := false
):
	for i in race.rows.size():
		var row: Dictionary = race.rows[i]
		var col := p + Vector2(598 * (i / 10), 0)
		var pos := col + Vector2(0, 93 + 41 * (i % 10))
		var you: bool = row.number == race.player.number
		var ink: Color = ui.GREEN if you else ui.PAPER
		if not i % 10:
			for item in [
				[12, "POS"],
				[67, "CAR"],
				[142, "GRID"],
				[211, "LAPS"],
				[281, "TIME"],
				[399, "PITS"],
				[460, "PEN"],
				[528, "PTS"]
			]:
				ui.label(col + Vector2(item[0], 79), item[1], 13, ui.MUTED, true)
		ui.box(
			Rect2(pos, Vector2(578, 37)),
			HIGHLIGHT if you else (SURFACE if i % 2 == 0 else PLATE),
			6
		)
		var spec: Dictionary = field.drivers[row.number]
		ui.draw_rect(Rect2(pos + Vector2(53, 7), Vector2(4, 23)), Color(spec.color).lightened(.18))
		var line := pos + Vector2(0, 24)
		ui.label(line + Vector2(12, 0), place_text(row), 14, ui.AMBER if row.dsq else ink, true)
		ui.label(line + Vector2(67, 0), spec.code, 16, PURPLE if row == race.fastest else ink, true)
		ui.label(
			line + Vector2(142, 0),
			"Pit" if spec.box.has("pitIndex") else str(int(spec.slot)),
			15,
			ui.MUTED
		)
		ui.label(line + Vector2(211, 0), str(row.laps), 15, ui.MUTED)
		ui.label(line + Vector2(281, 0), ui.clock(row.time * .001 + row.added), 14, ink)
		ui.label(line + Vector2(407, 0), str(row.stops), 15, ui.MUTED)
		var penalties: int = row.added + row.served
		ui.label(
			line + Vector2(460, 0),
			"%ds" % penalties if penalties else "—",
			14,
			ui.AMBER if penalties else ui.MUTED
		)
		right(ui, line + Vector2(504, 0), str(row.points), 55, 16, PURPLE if row.bonus else ink)
	var best: Dictionary = race.fastest
	var subtitle := "No valid fastest lap"
	if best:
		var bonus := "1 bonus point" if best.bonus else "Outside top ten    ·    No bonus"
		if sprint:
			bonus = "Sprint    ·    No bonus"
		subtitle = (
			"Fastest lap    /    %s    ·    %s    ·    Lap %d    ·    %s"
			% [field.driver_name(best.number), ui.clock(best.best * .001), best.lap, bonus]
		)
	ui.label(p + Vector2(1, 534), subtitle, 17, PURPLE, true)
	(
		ui
		. label(
			p + Vector2(1, 566),
			"Times include outstanding penalties. PEN shows seconds served and added. DSQ scores no points.",
			15,
			ui.MUTED
		)
	)
	right(ui, p + Vector2(921, 534), weather, 254, 16, ui.PAPER)


static func scoring(ui, p: Vector2, s: Championship):
	ui.label(p + Vector2(0, 32), "2024 Grand Prix points", 28, ui.PAPER, true)
	button(ui, p + Vector2(999, 0), Vector2(177, 42), "back", "‹  Standings")
	var last: Dictionary = s.results.back() if s.next else {}
	var place: int = last.player.place if last else 0
	for i in Standings.POINTS.size():
		var pos := p + Vector2(119 * i, 71)
		var highlight := place == i + 1
		ui.box(Rect2(pos, Vector2(105, 105)), HIGHLIGHT if highlight else SURFACE, 11)
		ui.caption(Rect2(pos + Vector2(0, 8), Vector2(105, 33)), "P%d" % (i + 1), 16, ui.MUTED)
		ui.caption(
			Rect2(pos + Vector2(0, 39), Vector2(105, 52)),
			str(Standings.POINTS[i]),
			31,
			ui.GREEN if highlight else ui.PAPER
		)
	var items := [
		[
			"Final classification",
			"Every round pays full points, even a one-lap race. Time penalties count before points are awarded. A disqualification scores zero."
		],
		[
			"Fastest lap    /    +1",
			"The fastest valid lap earns one extra point for the driver and their team if the driver finishes in the top ten. Otherwise the point goes unawarded."
		],
		[
			"Constructors",
			"Each team keeps the points its cars earn. A driver who switches teams keeps their personal score across both cars."
		],
		[
			"Equal points",
			"We compare wins first, then second places, third places and so on. Identical records share a rank or the title."
		]
	]
	if s.weekends:
		items[0] = [
			"Sprint    /    Top eight",
			"8, 7, 6, 5, 4, 3, 2 and 1 points count towards both championships. No fastest-lap bonus. The Grand Prix has a separate grid."
		]
		items[1][0] = "Grand Prix fastest lap    /    +1"
		items[3][1] = "Only Grand Prix finishes count for wins and podiums. Wins, seconds, thirds and so on break ties. Identical records share a rank."
	for i in items.size():
		var pos := p + Vector2((i % 2) * 597, 199 + 145 * (i / 2))
		ui.label(pos + Vector2(0, 27), items[i][0], 20, PURPLE if i == 1 else BLUE, true)
		ui.draw_multiline_string(
			ui.font,
			pos + Vector2(0, 58),
			items[i][1],
			HORIZONTAL_ALIGNMENT_LEFT,
			550,
			17,
			-1,
			ui.MUTED
		)
	var note := "Select a completed round on the calendar to review the points for each car."
	var index := s.next - 1
	var stage := " GP" if s.weekends else ""
	if s.current and s.current.sprint:
		last = s.current.sprint
		index = s.next
		stage = " Sprint"
	if last:
		var mate := s.calendar.lineup(index, s.player).teammate(s.player)
		var teammate := 0
		var addition := ""
		if mate:
			for row in last.rows:
				if row.number == mate.number:
					teammate = row.points
			addition = "      +      %s    ·    %s" % [mate.code, RaceHUD.points_text(teammate)]
		var bonus := " including fastest lap" if last.player.bonus else ""
		note = (
			"%s    /    %s    ·    %s    ·    %s%s%s      =      %s    ·    %s"
			% [
				s.calendar.circuit(index) + stage,
				s.info.code,
				place_text(last.player),
				RaceHUD.points_text(last.player.points),
				bonus,
				addition,
				s.info.team,
				RaceHUD.points_text(last.player.points + teammate)
			]
		)
	var rect := Rect2(p + Vector2(0, 495), Vector2(WIDTH, 60))
	ui.box(rect, PLATE, 10)
	ui.caption(rect, note, 16, ui.GREEN)
