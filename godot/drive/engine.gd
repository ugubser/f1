extends Node
## Original, quiet, looping engine and air noise. Nearby opponents share
## the sample but are panned and attenuated in 3D from their actual poses.
## The engine loop is pitched from a 7200 rpm reference. Integer harmonics
## and modulation cycles keep the sample continuous across its seam.
const RATE := 24000
var motor := AudioStreamPlayer.new()
var air := AudioStreamPlayer.new()
var muted := false
var rivals := {}


func _ready():
	add_child(motor)
	add_child(air)
	var samples := PackedByteArray()
	var wind := PackedByteArray()
	samples.resize(RATE * 2)
	wind.resize(RATE * 2)
	var rng := RandomNumberGenerator.new()
	rng.seed = 16024
	var low := 0.
	var high := 0.
	for i in RATE:
		var t := i * TAU / RATE
		var cycle := 60. * t + .035 * sin(7. * t) + .012 * sin(23. * t)
		var exhaust := sin(6. * cycle) + .33 * sin(12. * cycle + .4) + .13 * sin(18. * cycle)
		var intake := .48 * sin(3. * cycle) + .23 * sin(2. * cycle + .7)
		var pulse := .83 + .09 * sin(cycle) + .06 * sin(11. * t)
		var noise := rng.randf_range(-1., 1.)
		high += .36 * (noise - high)
		low += .085 * (noise - low)
		var fade := minf(1., minf(i, RATE - i) / 160.)
		var rush := (high - low) * fade
		samples.encode_s16(i * 2, roundi(14600. * (pulse * (exhaust + intake) + .18 * rush)))
		wind.encode_s16(i * 2, roundi(19000. * rush))
	motor.stream = stream(samples)
	air.stream = stream(wind)


func stream(data: PackedByteArray) -> AudioStreamWAV:
	var sound := AudioStreamWAV.new()
	sound.format = AudioStreamWAV.FORMAT_16_BITS
	sound.mix_rate = RATE
	sound.data = data
	sound.loop_mode = AudioStreamWAV.LOOP_FORWARD
	sound.loop_end = RATE
	return sound


func silence():
	motor.stop()
	air.stop()
	for voice in rivals.values():
		voice.stop()


func clear_field():
	for voice in rivals.values():
		voice.free()
	rivals.clear()


func mix_field(field, delta: float):
	if muted:
		return
	for n in rivals:
		if not field.nearby.has(n) and rivals[n].playing:
			rivals[n].stop()
	for n in field.nearby:
		var voice: AudioStreamPlayer3D = rivals.get(n)
		if not voice:
			voice = AudioStreamPlayer3D.new()
			voice.stream = motor.stream
			voice.unit_size = 6.
			voice.max_distance = 53.
			voice.max_db = -22.
			rivals[n] = voice
			add_child(voice)
		voice.position = field.replay.models[n].position
		var power := clampf(field.nearby[n] / 78., 0., 1.)
		var pitch: float = .57 + sqrt(power) * 1.04 + (n % 7 - 3) * .009
		voice.volume_db = -29. + 5. * power
		if voice.playing:
			voice.pitch_scale = lerpf(voice.pitch_scale, pitch, 1. - exp(-6. * delta))
		else:
			voice.pitch_scale = pitch
			voice.play(fposmod(n * .117, 1.))


func mix_state(car, delta: float):
	if muted:
		return
	var target: float = car.rpm / 7200.
	var level: float = -19. + 8. * car.throttle - (4. if car.shift_time > 0. else 0.)
	var speed := clampf(car.speed / 90., 0., 1.)
	var smooth := 1. - exp(-19. * delta)
	motor.pitch_scale = lerpf(motor.pitch_scale, target, smooth) if motor.playing else target
	motor.volume_db = lerpf(motor.volume_db, level, smooth) if motor.playing else level
	air.pitch_scale = .78 + speed * .42
	air.volume_db = linear_to_db(.001 + speed * speed * .20)
	if not motor.playing:
		motor.play()
		air.play()
