extends AudioStreamPlayer
## Fine rain against the car and a lower rushing note from the tyres.
## Both effects follow the local simulated water, including after rainfall.
const Sound = preload("res://drive/road_sound.gd")
const Race = preload("res://drive/racing/race.gd")
var rush := AudioStreamPlayer.new()


func _ready():
	add_child(rush)
	var drops := PackedByteArray()
	var water := PackedByteArray()
	var count := 2 * Sound.RATE
	drops.resize(count * 2)
	water.resize(count * 2)
	var rng := RandomNumberGenerator.new()
	rng.seed = 1500
	var bass := 0.
	var mid := 0.
	var pulse := 0.
	var pitch := .1
	var angle := 0.
	for i in count:
		var noise := rng.randf_range(-1., 1.)
		bass += .046 * (noise - bass)
		mid += .33 * (noise - mid)
		if noise > .993:
			pulse = rng.randf_range(.18, .78)
			pitch = rng.randf_range(.45, 1.25)
			angle = 0.
		pulse *= .973
		angle += pitch
		var fade := minf(1., minf(i, count - i) / 48.)
		var patter := .32 * noise + .53 * mid + pulse * sin(angle)
		var hiss := 1.24 * bass + .41 * (mid - bass) + .11 * noise
		drops.encode_s16(i * 2, roundi(13600. * patter * fade))
		water.encode_s16(i * 2, roundi(16100. * hiss * fade))
	stream = Sound.sample(drops)
	rush.stream = Sound.sample(water)


func mix_water(sim: Race):
	var rain := sim.weather.rain_at(sim.car.station)
	if rain > .01:
		volume_db = -9. + linear_to_db(rain)
		if not playing:
			play()
	else:
		stop()
	var speed := clampf(sim.car.speed / 82., 0., 1.)
	var strength := sqrt(sim.player.stint.water) * speed
	if strength > .01:
		rush.volume_db = -5. + linear_to_db(strength)
		rush.pitch_scale = .66 + .63 * speed
		if not rush.playing:
			rush.play()
	else:
		rush.stop()


func silence():
	stop()
	rush.stop()
