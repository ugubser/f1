extends RefCounted
## One driving instruction at a time, including in the minimal HUD.
const Event = preload("res://drive/racing/event.gd")
const Director = preload("res://drive/racing/director.gd")
const PHASE = Director.Phase
const Ruling = preload("res://drive/racing/ruling.gd")
const Monza = preload("res://drive/monza.gd")
const BLUE := Color("69c5ff")


static func record(ui, event: Event, at: Vector2):
	var rule := event.board.player.ruling
	var left: String = Ruling.LEVELS[rule.level]
	var ok := not rule.need_change
	if rule.used_rain_tyres:
		left = "Rain tyres used"
	elif rule.compulsory:
		left = "Compounds  %d / 2" % mini(2, rule.compounds.size())
	var text := "Clear"
	var notices := rule.warnings + rule.cautions
	if rule.outstanding:
		text = "+%d s" % rule.outstanding
	elif notices:
		text = "Warn  %d" % notices if rule.cautions else "Limits  %d" % notices
	elif rule.served:
		text = "%d s served" % rule.served
	ui.draw_rect(Rect2(at + Vector2(16, 0), Vector2(230, 1)), ui.RAIL)
	ui.label(at + Vector2(16, 23), left, 14, ui.PAPER if ok else ui.AMBER, true)
	ui.draw_string(
		ui.bold,
		at + Vector2(152, 23),
		text,
		HORIZONTAL_ALIGNMENT_RIGHT,
		94,
		14,
		ui.AMBER if rule.outstanding or notices else ui.GREEN
	)


static func stopping(event: Event) -> bool:
	return event.sim.control.phase in [PHASE.STOPPING, PHASE.RED]


static func active(event: Event) -> bool:
	var sim := event.sim
	var d := sim.control
	return (
		d.phase != PHASE.GREEN
		or sim.player.protected
		or not d.blue.is_empty()
		or sim.time < maxf(d.green_until, d.local_clear)
	)


static func flag(ui, event: Event):
	if not active(event):
		return
	var sim := event.sim
	var d := sim.control
	var driver := sim.player
	var tint: Color = ui.AMBER
	var title: String = Director.TITLES[d.phase]
	var instruction := "No passing    ·    Automatic speed limit"
	match d.phase:
		PHASE.YELLOW:
			if d.water_caution:
				instruction = "Standing water    ·    Safety car expected"
			elif not d.local(driver.station):
				if sim.time < d.local_clear:
					tint = ui.GREEN
					title = "CLEAR OF YELLOW"
					instruction = "Resume racing"
				else:
					var ahead := fposmod(d.site - driver.station, sim.course.length)
					instruction = "Incident in %d m    ·    Watch for yellow panels" % ceili(ahead)
		PHASE.VSC:
			var delta := driver.delta if absf(driver.delta) >= .05 else 0.
			instruction = "No passing    ·    Auto pace    ·    Δ %+.1f s" % delta
		PHASE.ENDING:
			var left := ceili(Director.ENDING_SECONDS - (sim.time - d.since))
			instruction = "Hold position    ·    Green in %d s" % left
		PHASE.SAFETY:
			instruction = "Follow the queue    ·    No passing"
			if d.water_caution:
				instruction = "Standing water    ·    Follow the queue"
		PHASE.IN_LAP:
			instruction = "Lights out    ·    Hold position until the line"
		PHASE.STOPPING:
			tint = ui.RED
			instruction = "Automatic stop    ·    Hold position"
			if d.storm_hold:
				instruction = "Poor visibility    ·    Automatic stop"
		PHASE.RED:
			tint = ui.RED
			if d.storm_hold:
				title = "SUSPENDED   /   HEAVY RAIN"
			instruction = "Clock stopped    ·    Rolling start in %d s" % ceili(d.hold_ticks / 120.)
		PHASE.RESTART, PHASE.GREEN:
			if d.phase == PHASE.RESTART or driver.release_line > 0.:
				title = Director.TITLES[PHASE.RESTART]
				instruction = "No passing until the start / finish line"
			elif sim.time < maxf(d.green_until, d.local_clear):
				tint = ui.GREEN
				instruction = "Resume racing"
			else:
				title = "BLUE FLAG"
				tint = BLUE
				instruction = "Let %s through when safe" % d.blue
	# Service and release instructions own the centre in the pit lane.
	if sim.pit.locked and not stopping(event):
		var mini_flag := Rect2(ui.size.x - 290., 226. if not ui.view.clean else 26., 262., 34.)
		ui.box(mini_flag, ui.DARK, 8)
		ui.caption(mini_flag, title, 15, tint)
		return
	var at := Vector2(ui.size.x * .5 - 209., 26.)
	ui.box(Rect2(at, Vector2(418, 78)), ui.DARK, 12)
	ui.draw_rect(Rect2(at + Vector2(16, 13), Vector2(5, 52)), tint)
	ui.draw_rect(Rect2(at + Vector2(397, 13), Vector2(5, 52)), tint)
	ui.caption(Rect2(at + Vector2(24, 7), Vector2(370, 34)), title, 21, tint)
	ui.caption(Rect2(at + Vector2(24, 40), Vector2(370, 27)), instruction, 15)


static func engineer(ui, event: Event):
	var call := event.engineer
	if event.sim.time >= call.expires or stopping(event):
		return
	var at := Vector2(ui.size.x * .5 - 215., ui.size.y - 104.)
	ui.box(Rect2(at, Vector2(430, 68)), ui.DARK, 11)
	ui.label(at + Vector2(18, 25), "RACE ENGINEER", 13, ui.GREEN, true)
	ui.label(at + Vector2(18, 49), call.line, 15, ui.PAPER, true)


static func signals(ui, event: Event):
	var d := event.sim.control
	if d.phase == PHASE.YELLOW:
		var path := PackedVector2Array()
		for i in range(-430, 121, 10):
			path.append(
				ui.map_point(d.course.track.points[posmod(int(d.site) + i, d.course.length)])
			)
		ui.draw_polyline(path, ui.AMBER, 6., true)
	if d.escort.visible and not d.escort.parked:
		var p: Vector2 = ui.map_point(Monza.flat(event.escort.position))
		ui.draw_rect(Rect2(p - Vector2(6, 6), Vector2(12, 12)), ui.INK)
		ui.draw_rect(Rect2(p - Vector2(4, 4), Vector2(8, 8)), ui.AMBER)
