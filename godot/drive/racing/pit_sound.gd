extends AudioStreamPlayer
## Short original pneumatic bursts and a two-note release cue. Trigger on
## simulated time crossings only, including when unmuting during a visit.
const Pit = preload("res://drive/racing/player_pit.gd")
const RoadSound = preload("res://drive/road_sound.gd")
const RATE := RoadSound.RATE
var socket: AudioStreamWAV
var release: AudioStreamWAV


func _ready():
	var burst := PackedByteArray()
	var signal_data := PackedByteArray()
	var rng := RandomNumberGenerator.new()
	rng.seed = 1649
	burst.resize(RATE)
	signal_data.resize(RATE)
	var filtered := 0.
	var phase := 0.
	for i in RATE / 2:
		var t := float(i) / RATE
		var pressure := smoothstep(.0, .02, t) * (1. - smoothstep(.19, .45, t))
		phase += TAU * (560. + 770. * pressure) / RATE
		var chatter := exp(-7. * fmod(36. * t, 1.))
		var noise := rng.randf_range(-1., 1.)
		filtered += .46 * (noise - filtered)
		var air := .12 * sin(phase) + (.36 + chatter) * (noise - filtered)
		var hammer := .31 * sin(TAU * 145. * t) * chatter
		burst.encode_s16(i * 2, roundi(17300. * pressure * (air + hammer)))
		var beat := fmod(t, .25)
		var tone := sin(TAU * (660. if t < .25 else 880.) * beat)
		var fade := smoothstep(.0, .012, beat) * (1. - smoothstep(.055, .19, beat))
		signal_data.encode_s16(i * 2, roundi(19800. * tone * fade))
	socket = RoadSound.sample(burst, false)
	release = RoadSound.sample(signal_data, false)


func cue(pit: Pit, before: float):
	if not pit.in_lane or not pit.visit or pit.visit.box_time <= 0.:
		return
	var now := pit.car.running_time
	var go := pit.visit.release_time
	if before < go and go <= now:
		stream = release
		pitch_scale = 1.
		volume_db = -14.
		play()
		return
	for delay in [.12, 1.84]:
		var start: float = pit.visit.work_time + delay
		if before < start and start <= now:
			stream = socket
			pitch_scale = 1.14 if delay > 1. else .96
			volume_db = -4.
			play()
