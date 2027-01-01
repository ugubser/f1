extends RefCounted
## A playable meeting. Rebuild the session order from a checked sequence
## of player actions, never from saved ranks, targets, grids or points.
const Timing = preload("res://drive/weekend/timing.gd")
const Grid = preload("res://drive/weekend/grid.gd")
const Finish = preload("res://drive/campaign/finish.gd")
const Standings = Finish.Standings
const Roster = Finish.Roster
const NORMAL := ["FP1", "FP2", "FP3", "Q1", "Q2", "Q3", "GP"]
const SHORT := ["FP1", "SQ1", "SQ2", "SQ3", "Sprint", "Q1", "Q2", "Q3", "GP"]
const MAX_RUNS := 60
const MAX_MS := 1200000
enum Cause { VALID, LIMITS, IMPACT, OFF_TRACK, EXPIRED, ABANDONED }
const CAUSES := ["", "Track limits", "Barrier impact", "Off track", "Time expired", "Run abandoned"]
var field: Roster
var player: int
var distance: int
var pace: int
var performance: int
var rules: int
var weather: int
var clock: Timing
var schedule: Array
var step := 0
var log := []
var reports := {}
var grids := {}
var sprint := {}
var race := {}
var round_grid: Roster
var stage: String:
	get:
		return schedule[step] if step < schedule.size() else ""
var timed: bool:
	get:
		return Timing.MINUTES.has(stage)
var practice: bool:
	get:
		return stage.begins_with("FP")
var current: Dictionary:
	get:
		return reports.get(stage, {})
var remaining: int:
	get:
		return maxi(0, int(Timing.MINUTES[stage]) * 60000 - current.spent) if timed else 0
var can_run: bool:
	get:
		return timed and remaining > 0 and current.runs < MAX_RUNS
var grand_laps: int:
	get:
		return [1, 3, 10, field.full_laps][distance]
var sprint_laps: int:
	get:
		return [1, 1, 3, int(clock.source.laps)][distance] if clock.source.has("laps") else 0


func _init(
	roster: Roster,
	driver: int,
	length: int,
	level: int,
	policy: int,
	sky: int,
	mode := Timing.CarSpec.Mode.TEAMS
):
	field = roster
	player = driver
	distance = length
	pace = level
	rules = policy
	weather = sky
	performance = mode
	clock = Timing.new(field, driver, level, mode)
	schedule = SHORT if clock.source.has("sprint") else NORMAL
	prepare()


static func title(key: String) -> String:
	if key == "GP":
		return "Grand Prix"
	if key.begins_with("FP"):
		return "Practice " + key.right(1)
	if key.begins_with("SQ"):
		return "Sprint Qualifying " + key.right(1)
	if key.begins_with("Q"):
		return "Qualifying " + key.right(1)
	return key if key else "Weekend complete"


func prepare():
	round_grid = null
	if not timed:
		return
	var entries: Array = field.drivers.keys()
	if not practice and not stage.ends_with("1"):
		var prev: Dictionary = reports[schedule[step - 1]]
		entries = prev.order.slice(0, prev.cut)
	var marks := clock.targets(stage, entries)
	if entries.has(player):
		marks[player] = 0
	var sheet := {
		"participants": entries,
		"marks": marks,
		"cut": Timing.cutoff(stage),
		"spent": 0,
		"runs": 0,
		"valid": 0,
		"best": [],
		"sectors": [0, 0, 0],
		"best_run": 0,
		"at": 0,
		"attempted": false,
		"attempts": [],
		"cause": 0,
		"event": false,
		"auto": not entries.has(player)
	}
	reports[stage] = sheet
	rank_session()


func rank_session():
	var board := current
	board.order = Timing.order(board.participants, board.marks, player, board.at, board.attempted)
	board.position = board.order.find(player) + 1
	var opposition: Array = board.order.duplicate()
	opposition.erase(player)
	var target: int = opposition[maxi(board.cut - 1, 0)]
	board.target = board.marks[target]


func grid_for_race() -> Roster:
	if not stage in ["Sprint", "GP"]:
		return null
	if not round_grid:
		round_grid = Grid.assemble(
			field, grids[stage].order, sprint_laps if stage == "Sprint" else 0
		)
	return round_grid


func form_grid(event: bool):
	var is_sprint := stage == "SQ3"
	var data := clock.session(stage)
	var key := "Sprint" if is_sprint else "GP"
	var prefix := "SQ" if is_sprint else "Q"
	var qualifying: Array = reports[prefix + "3"].order.duplicate()
	qualifying.append_array(reports[prefix + "2"].order.slice(10))
	qualifying.append_array(reports[prefix + "1"].order.slice(15))
	var rulings := Grid.decisions(int(data.session), clock.seats)
	var first: Dictionary = reports[prefix + "1"]
	var unclassified := []
	var fastest: int = first.marks[first.order[0]]
	for n in first.order.slice(15):
		if not first.marks[n] or first.marks[n] * 100 > fastest * 107:
			unclassified.append(n)
	var practice_order: Array = reports["FP1" if clock.source.has("sprint") else "FP3"].order
	var order := Grid.allocate(qualifying, rulings, unclassified, practice_order)
	if event:
		qualifying = clock.convert(data.order)
		order = clock.convert(data.grid)
	grids[key] = {
		"order": order,
		"qualifying": qualifying,
		"rules": rulings,
		"unclassified": unclassified,
		"event": event
	}


func settle(event := false):
	# When eliminated, let only the remaining cars dispute the later rows.
	while timed:
		if event:
			var board := current
			board.event = true
			# Retain who advanced, including a later disqualification
			# with no published time. Sort by this segment within each
			# group. The shortcut has no simulated laps or targets.
			var source := clock.convert(clock.session(stage).order)
			board.participants = source.slice(0, board.participants.size())
			for n in board.participants:
				board.marks[n] = clock.recorded_ms(stage, n)
			var cut: int = board.cut
			board.order = Timing.order(board.participants.slice(0, cut), board.marks, 0, 0)
			board.order.append_array(Timing.order(board.participants.slice(cut), board.marks, 0, 0))
			board.position = board.order.find(player) + 1
			board.target = 0
		if not practice and stage.ends_with("3"):
			form_grid(event)
		step += 1
		prepare()
		if not event and (not timed or not current.auto):
			break


static func durations(splits: Array) -> Array:
	return [splits[0], splits[1] - splits[0], splits[2] - splits[1]]


func record_lap(attempt: Dictionary) -> bool:
	if not can_run or not Finish.integer(attempt.get("elapsed"), 1, remaining + MAX_MS + 125):
		return false
	if (
		not Finish.integer(attempt.get("cause"), 0, CAUSES.size() - 1)
		or not attempt.get("splits") is Array
	):
		return false
	var elapsed := int(attempt.elapsed)
	var cause := int(attempt.cause)
	if not attempt.get("flying") is bool:
		return false
	var splits: Array = attempt.splits.duplicate()
	if cause:
		if splits:
			return false
	else:
		if not attempt.flying or splits.size() != 3:
			return false
		var last := 0
		for i in 3:
			if not Finish.integer(splits[i], last + 1, mini(MAX_MS, elapsed)):
				return false
			last = int(splits[i])
			splits[i] = last
		if elapsed - last >= remaining:
			return false
	var board := current
	board.runs += 1
	board.spent += elapsed
	board.attempted = board.attempted or attempt.flying
	board.cause = cause
	board.attempts.append(
		{"splits": splits, "elapsed": elapsed, "cause": cause, "flying": attempt.flying}
	)
	if not cause:
		board.valid += 1
		var sectors := durations(splits)
		for i in 3:
			if not board.sectors[i] or sectors[i] < board.sectors[i]:
				board.sectors[i] = sectors[i]
		if not board.best or splits[2] < board.best[2]:
			board.best = splits
			board.best_run = board.runs
			board.marks[player] = splits[2]
			board.at = board.spent
	rank_session()
	return true


func accept(action: Dictionary) -> bool:
	if (
		not stage
		or not action.get("stage") is String
		or action.stage != stage
		or not action.get("kind") is String
	):
		return false
	var fact := {"stage": stage, "kind": action.kind}
	match action.kind:
		"run":
			if not record_lap(action):
				return false
			fact.merge(current.attempts.back())
		"end":
			if not timed:
				return false
			settle()
		"skip":
			if not practice:
				return false
			while practice:
				settle()
		"grid":
			if stage not in ["SQ1", "Q1"] or current.runs:
				return false
			settle(true)
		"sprint":
			if stage != "Sprint" or not action.get("finish") is Dictionary:
				return false
			var final: Dictionary = action.finish.duplicate(true)
			if (
				not Finish.equal_id(final.get("session"), int(clock.source.sprint))
				or not final.get("rows") is Array
			):
				return false
			if not Finish.valid_rows(final.rows, field, sprint_laps):
				return false
			for row in final.rows:
				if row.dsq:
					return false
			sprint = Standings.classify(final.rows, int(clock.source.sprint), player, true)
			fact.finish = Finish.facts(sprint)
			step += 1
			prepare()
		_:
			return false
	log.append(fact)
	return true


func restore(actions) -> bool:
	if not actions is Array or actions.size() > schedule.size() * (MAX_RUNS + 1):
		return false
	for action in actions:
		if not action is Dictionary or not accept(action):
			return false
	return true


func finish_race(result: Dictionary):
	race = result
	step += 1
	round_grid = null


func matches(sim: Finish.Race) -> bool:
	if stage not in ["Sprint", "GP"] or sim.sprint != (stage == "Sprint"):
		return false
	var laps := sprint_laps if sim.sprint else grand_laps
	if sim.course.track.id != field.id or sim.player.number != player or sim.board.distance != laps:
		return false
	if (
		sim.course.level != pace
		or sim.rules != rules
		or sim.preset != weather
		or sim.performance != performance
	):
		return false
	var order: Array = grids[stage].order
	if sim.cars.size() != order.size():
		return false
	for i in order.size():
		if sim.cars[i].number != order[i]:
			return false
	return true


func sprint_action(sim: Finish.Race) -> Dictionary:
	if not sim.sprint or not matches(sim):
		return {}
	var final := Finish.record(sim, int(clock.source.sprint))
	return {"stage": stage, "kind": "sprint", "finish": final} if final else {}


func complete_single(sim: Finish.Race) -> bool:
	if not matches(sim):
		return false
	if sim.sprint:
		return accept(sprint_action(sim))
	var result := Finish.record(sim, field.id)
	if not result or not Finish.valid_rows(result.rows, field, grand_laps):
		return false
	finish_race(Standings.classify(result.rows, field.id, player))
	return true
