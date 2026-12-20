extends "res://art/trackside/tyre_spray.gd"
## Estimated surface water, local to a single recorded race. Time always
## comes from the displayed sample, including during a seek or a recording.
var road_material: ShaderMaterial
var session: int
var profile: PackedVector2Array
var seconds := 0.
var amount := 0.


func _init(surface: ShaderMaterial, key: int, wetness: Array):
	super(key)
	road_material = surface
	session = key
	profile = PackedVector2Array(wetness)
	assert(not profile.is_empty())
	for j in profile.size():
		assert(profile[j].y >= 0. and profile[j].y <= 1.)
		assert(j == 0 or profile[j - 1].x < profile[j].x)


func surface_water(at: float) -> float:
	for j in range(1, profile.size()):
		var end := profile[j]
		if at <= end.x:
			var start := profile[j - 1]
			return lerpf(start.y, end.y, smoothstep(start.x, end.x, at))
	return profile[-1].y


func update(state: Dictionary, at_ms: float):
	var active: bool = (
		state.get("source") == "history"
		and state.session.key == session
		and at_ms >= state.playback.start
	)
	seconds = (at_ms - state.playback.start) * .001 if active else 0.
	amount = surface_water(seconds) if active else 0.
	road_material.set_shader_parameter("damp", amount)


func present(n: int, metres_per_second: float, curvature: float):
	spray(n, metres_per_second, curvature, amount, seconds)
