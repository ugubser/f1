extends "street_session.gd"
## Daylight circuits with baked offscreen reflections in wet races.
const Surface = preload("res://visuals/surface.gd")


func check_shadow(detailed: bool):
	var sun: DirectionalLight3D = viewer.sun
	check(
		(sun.directional_shadow_mode == DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS) == detailed,
		"Daylight shadow profile"
	)
	check(sun.directional_shadow_blend_splits == detailed, "Cascades")


func storm_grid():
	await choose("weather/3")
	var fx := event.weather_view
	check(not fx.night and fx.road and fx.depth and not fx.asphalt.is_empty(), "Wet streets")
	var atlas: Texture2D = fx.road.get_shader_parameter("daylight_skyline")
	check(atlas and atlas.get_size() == Vector2(512, 8192), "Skyline atlas")
	check(viewer.sun.light_energy < energy and fx.storm > .6, "Missing storm light")
	check_road()
	check_tread("WET")
	if atlas:
		var slug: String = viewer.venue.slug
		check(atlas.resource_path == "res://art/%s/skyline.png" % slug, "Stale reflections")


func finish_storm():
	var fx := event.weather_view
	var atlas: Texture2D = fx.road.get_shader_parameter("daylight_skyline")
	check_road()
	check(fx.field.spray.emitters[16].visible, "No player spray")
	if not movie:
		viewer.set_quality(1)
		check_shadow(false)
		check(not viewer.env.ssr_enabled, "Screen-space reflections on Low")
		check(
			fx.road.get_shader_parameter("daylight_skyline") == atlas, "Lost offscreen reflections"
		)
		await show("wet-light")
		viewer.set_quality(3)
		check_shadow(true)
	drive.pause()
	await process_frame
