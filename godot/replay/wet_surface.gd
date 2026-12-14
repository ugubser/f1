extends RefCounted
## Estimated surface water, local to a single recorded race. Time always
## comes from the displayed sample, including during a seek or a recording.
const SPRAY = preload("res://art/trackside/tyre_spray.gdshader")
const COUNT := 320
var road_material: ShaderMaterial
var session: int
var profile: PackedVector2Array
var seconds := 0.
var amount := 0.
var emitters := {}
var particles := MultiMesh.new()
var enabled := true


func _init(surface: ShaderMaterial, key: int, wetness: Array):
	road_material = surface
	session = key
	profile = PackedVector2Array(wetness)
	assert(not profile.is_empty())
	for j in profile.size():
		assert(profile[j].y >= 0. and profile[j].y <= 1.)
		assert(j == 0 or profile[j - 1].x < profile[j].x)
	particles.transform_format = MultiMesh.TRANSFORM_3D
	particles.use_custom_data = true
	particles.mesh = QuadMesh.new()
	particles.instance_count = COUNT
	particles.custom_aabb = AABB(Vector3(-36, -1, -9), Vector3(35, 8, 18))
	var rng := RandomNumberGenerator.new()
	rng.seed = key
	for i in COUNT:
		particles.set_instance_transform(i, Transform3D.IDENTITY)
		particles.set_instance_custom_data(
			i, Color((i + rng.randf()) / COUNT, rng.randf(), rng.randf(), float(i % 2))
		)


func attach(car: MeshInstance3D, n: int):
	var mist := MultiMeshInstance3D.new()
	mist.name = "WheelSpray"
	mist.multimesh = particles
	mist.visible = false
	mist.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mist.visibility_range_end = 225.
	var material := ShaderMaterial.new()
	material.shader = SPRAY
	material.set_shader_parameter("strength", 0.)
	material.set_shader_parameter("phase", fposmod(n * .618034, 1.))
	mist.material_override = material
	car.add_child(mist)
	emitters[n] = mist


func set_enabled(value: bool):
	enabled = value
	for mist in emitters.values():
		mist.visible = enabled and mist.material_override.get_shader_parameter("strength") > 0.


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
	# A discontinuous tracking fix can imply a physically impossible speed.
	var speed := metres_per_second if metres_per_second < 121. else 0.
	var strength := smoothstep(7., 50., speed) * amount * amount
	var mist: MultiMeshInstance3D = emitters[n]
	mist.visible = enabled and strength > 0.
	var material: ShaderMaterial = mist.material_override
	material.set_shader_parameter("strength", strength)
	if strength > 0.:
		material.set_shader_parameter("seconds", seconds)
		material.set_shader_parameter("speed", speed)
		material.set_shader_parameter("curvature", curvature)
