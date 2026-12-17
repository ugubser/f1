extends AudioStreamPlayer
## Original short loops for the rolling contact patch. A kerb's two-metre
## paint blocks pass the car at roughly 16 Hz at the reference speed.
const Surface = preload("res://drive/surface.gd")
const RATE := 24000
var kerb: AudioStreamWAV
var stones: AudioStreamWAV
var scrub: AudioStreamWAV
var impact: AudioStreamWAV


func _ready():
	var rumble := PackedByteArray()
	var grit := PackedByteArray()
	var slide := PackedByteArray()
	var hit := PackedByteArray()
	rumble.resize(RATE * 2)
	grit.resize(RATE * 2)
	slide.resize(RATE * 2)
	hit.resize(RATE)
	var rng := RandomNumberGenerator.new()
	rng.seed = 9590
	var low := 0.
	var mid := 0.
	var pulse := 0.
	for i in RATE:
		var t := float(i) / RATE
		var phase := t * TAU
		var noise := rng.randf_range(-1., 1.)
		mid += .45 * (noise - mid)
		low += .095 * (noise - low)
		var fade := minf(1., minf(i, RATE - i) / 120.)
		if noise > .98:
			pulse = 1.
		pulse *= .974
		var shake := sin(80. * phase) + .42 * sin(176. * phase) + 2. * low
		shake *= .12 + exp(-6. * fmod(t * 16., 1.))
		var chatter := 1.25 * low + (mid - low) * (.3 + 1.75 * pulse)
		var slip := sin(791. * phase + 1.6 * sin(47. * phase) + 2.4 * sin(23. * phase))
		rumble.encode_s16(i * 2, roundi(9400. * fade * shake))
		grit.encode_s16(i * 2, roundi(9400. * fade * chatter))
		slide.encode_s16(i * 2, roundi(11000. * fade * (.46 * slip + mid - low)))
		if i < RATE / 2:
			var thud := .78 * sin(65. * phase) + 1.5 * low + .6 * noise
			hit.encode_s16(i * 2, roundi(10700. * thud * exp(-15. * t)))
	kerb = sample(rumble)
	stones = sample(grit)
	scrub = sample(slide)
	impact = sample(hit, false)


static func sample(data: PackedByteArray, loop := true) -> AudioStreamWAV:
	var output := AudioStreamWAV.new()
	output.format = AudioStreamWAV.FORMAT_16_BITS
	output.mix_rate = RATE
	output.data = data
	if loop:
		output.loop_mode = AudioStreamWAV.LOOP_FORWARD
		output.loop_end = data.size() / 2
	return output


func hit_wall():
	stream = impact
	pitch_scale = 1.
	volume_db = -8.
	play()


func mix_contact(car, delta: float):
	var tire = car.tyres
	var source: AudioStreamWAV
	var level := 0.
	var speed := clampf(car.speed / 32., .4, 2.6)
	var pitch := speed
	if car.impact_time > 0.:
		source = stones
		level = car.impact_time
		pitch = 1.8
	elif tire.kind in [Surface.Kind.GRAVEL, Surface.Kind.GRASS]:
		source = stones
		level = minf(.55, tire.resistance * .075)
		pitch = .72 + speed * .37
	elif tire.on_kerb:
		source = kerb
		level = .48
	elif tire.understeer > .04 or absf(tire.rear_slip) > .015:
		source = scrub
		level = clampf(tire.understeer * .42 + absf(tire.rear_slip) * 3., .025, .27)
		pitch = .81 + speed * .12
	level *= smoothstep(.5, 13., car.speed)
	if not playing:
		if level < .004:
			return
		stream = source
		volume_linear = level
		play()
	elif level > .004 and stream != source:
		stream = source
		play()
	volume_linear = lerpf(volume_linear, level, 1. - exp(-30. * delta))
	if level <= .004 and volume_linear < .004:
		stop()
	pitch_scale = pitch
