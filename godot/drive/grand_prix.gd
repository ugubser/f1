extends RefCounted
## The field is frozen on the grid until the five red lights
## go out. No part of a countdown, pause or network wait consumes a lap.
const Car = preload("res://drive/car.gd")
const Standings = preload("res://drive/standings.gd")
const RaceClock = preload("res://drive/race_clock.gd")
const Opponents = preload("res://drive/opponents.gd")
const Signals = preload("res://drive/start_lights.gd")
const LIGHTS := 5.4

var board: Standings
var opponents: Opponents
var feed: RaceClock
var signals: Signals
var ready := false
var grid_loaded := false
var countdown := LIGHTS
var show_recorded := false
var distance := 1
var finished: bool:
	get:
		return board.player.done


func _init(replay, track):
	board = Standings.new(track)
	opponents = Opponents.new(replay, track, board)
	feed = RaceClock.new(replay.api, board)
	feed.open()


func close():
	feed.drain()
	clear_grid()


func clear_grid():
	if signals:
		signals.free()
		signals = null
	grid_loaded = false
	opponents.clear()


func restart():
	ready = false
	countdown = LIGHTS
	show_recorded = false
	clear_grid()
	board.player.done = false
	feed.interruption = ""
	if feed.phase == RaceClock.Phase.DRAINED or feed.error:
		feed.open()
	else:
		feed.hold(0.)


func configure(laps: int):
	if laps in board.distances:
		distance = laps


func prepare(car: Car, camera: Camera3D) -> bool:
	if finished:
		return false
	ready = feed.prepare(car.running_time) if grid_loaded else feed.prepare(0.)
	if not ready:
		return false
	if grid_loaded:
		if board.distance != distance:
			board.setup(feed.api.motion.cars, distance)
			opponents.draw_field(car, camera)
		return false
	if not opponents.load_grid():
		feed.error = "Cannot verify all %d cars on the grid." % board.course.targets.size()
		ready = false
		return false
	grid_loaded = true
	signals = Signals.new(opponents.track)
	opponents.replay.add_child(signals)
	board.setup(feed.api.motion.cars, distance)
	car.grid_start(opponents.grid, opponents.station)
	opponents.draw_field(car, camera)
	return true


func hold(car: Car):
	if finished:
		return
	ready = false
	feed.hold(car.running_time if grid_loaded else 0.)


func start():
	feed.interruption = ""
	if countdown <= 0.:
		feed.begin()


func waiting() -> bool:
	return countdown > 0. or feed.phase == RaceClock.Phase.STARTING


func allowance(delta: float, car: Car) -> float:
	if countdown > 0.:
		if not feed.api.loaded or feed.api.generation != feed.generation:
			return feed.interrupt("Recording interrupted during the start.")
		countdown = maxf(0., countdown - minf(delta, .125))
		signals.display(clampi(1 + floori((LIGHTS - countdown - .35) / .89), 0, 5))
		if countdown == 0.:
			feed.begin()
		return 0.
	var available := feed.allowance(car.running_time, car.remainder, delta)
	if signals.lit and feed.phase == RaceClock.Phase.PLAYING:
		signals.display(0)
	return available


func update(car: Car, camera: Camera3D, previous_lap: int):
	opponents.draw_field(car, camera)
	if car.lap.number > previous_lap:
		var finish_ms := roundi((car.running_time - car.lap.elapsed) * 1000.)
		board.crossing(previous_lap, finish_ms, car.lap.last_valid)
	if finished or car.running_time * 1000. >= board.last_ms:
		feed.drain()
