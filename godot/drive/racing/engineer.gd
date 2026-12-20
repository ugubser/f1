extends AudioStreamPlayer
## A short radio chime accompanies changes that need the driver's attention.
## Text stays readable with sound muted, and pause never replays a stale cue.
const Sound = preload("res://drive/road_sound.gd")
const Race = preload("res://drive/racing/race.gd")
const PHASE = Race.Director.Phase
var line := ""
var expires := -1.
var last_flag := -1
var last_lap := -1
var reminded := false
var low := false
var hot := false
var messages := 0


func _ready():
	volume_db = -13.
	var sound := PackedByteArray()
	# Two 140 ms notes at two bytes per mono sample.
	sound.resize(2 * int(Sound.RATE * .28))
	for i in sound.size() / 2:
		var t := float(i) / Sound.RATE
		var x := fmod(t, .14)
		var envelope := smoothstep(0., .009, x) * (1. - smoothstep(.051, .109, x))
		var wave := sin(TAU * (930. if t < .14 else 1240.) * x)
		sound.encode_s16(2 * i, roundi(14800. * envelope * wave))
	stream = Sound.sample(sound, false)


func reset():
	line = ""
	expires = -1.
	last_flag = -1
	last_lap = -1
	reminded = false
	low = false
	hot = false
	messages = 0


func update(sim: Race, muted: bool):
	var d := sim.control
	var ruling := sim.player.row.ruling
	var lap := sim.car.lap.number
	var tyre := sim.player.stint
	var changed := last_flag != d.count and d.count > 0
	last_flag = d.count
	var request := ""
	if lap != last_lap:
		reminded = false
	if messages != ruling.log.size():
		messages = ruling.log.size()
		if sim.time <= ruling.message_until:
			request = ruling.message
	elif not sim.pit.locked and not sim.pit.flag and sim.time >= expires:
		var same := sim.pit.next_tyre == tyre.compound
		if ruling.need_change and lap == sim.board.distance - 1 and last_lap != lap:
			request = "Last chance to box  ·  Use a different compound"
		elif ruling.need_change and sim.pit.requested == lap and same and not reminded:
			request = "Select a different compound before pit entry"
			reminded = true
		elif ruling.need_change and lap == sim.board.distance - 2 and last_lap != lap:
			request = "Two compounds required  ·  Plan your stop"
		elif tyre.state() == "HOT" and not hot:
			request = "Tyres hot  ·  Ease the steering and throttle"
			hot = true
		elif tyre.remaining <= 22 and not low and sim.pit.available_lap():
			request = (
				"Tyres fading  ·  Box soon"
				if not sim.pit.requested
				else "Tyres fading  ·  Allow more braking room"
			)
			low = true
	last_lap = lap
	if tyre.remaining >= 45:
		low = false
	if tyre.temperature < tyre.hot - 4.:
		hot = false
	if request:
		line = request
		expires = sim.time + 5.
	if not muted and (changed or not request.is_empty()):
		pitch_scale = 1.17 if d.phase == PHASE.GREEN and changed else .94
		play()
