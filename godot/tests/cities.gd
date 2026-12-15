extends SceneTree
## Optional capture directory after -- for a visual review on a graphics driver.
# Corner stations, including intermediate timing markers where supplied.
const TURNS := {
	9515: 19,
	9480: 27,
	9472: 15,
	9662: 16,
	9655: 16,
	9636: 15,
	9625: 17,
	9617: 20,
	9606: 19,
	11731: 15,
	9598: 20,
	11369: 24,
	9590: 11,
	9582: 14,
	9566: 16,
	9574: 19,
	9558: 18,
	9550: 10,
	9539: 14,
	9488: 14,
	9673: 16,
	11245: 16,
	9496: 18,
	9507: 19,
	9531: 14,
}
var failures := 0
var viewer


func _initialize():
	run.call_deferred()


func check(condition: bool, message: String):
	if not condition:
		push_error(message)
		failures += 1


func capture(title: String):
	if OS.get_cmdline_user_args().is_empty():
		return
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	var file := OS.get_cmdline_user_args()[0].path_join(title + ".jpg")
	check(root.get_texture().get_image().save_jpg(file, .94) == OK, "Failed capture " + title)


func run():
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_quality(3)
	var race = viewer.race
	viewer.act("venue")
	for key in [9606, 9598, 9507, 9488, 9673, 11245, 9496, 9531, 9539, 9550, 9558, 9574, 9566, 9582, 9590, 11369, 11731, 9617, 9625, 9636, 9655, 9662, 9472, 9480, 9515]:
		viewer.act("venue")
		var name: String = viewer.venue.slug
		check(race.circuit == key and viewer.screens.venue == key, "Wrong venue")
		check(viewer.presets.size() == {11245: 10, 9566: 15}.get(key, 11), "Missing lenses")
		check(
			viewer.scenery.tunnel.is_empty() and viewer.camera.attributes == null,
			"Tunnel exposure retained"
		)
		check(viewer.env.glow_enabled == (key in [9606, 9655, 9662, 9472, 9480]), "Lighting leaked")
		if key == 9606:
			check_marina(race, viewer.scenery)
		elif key in [9655, 9662, 9472, 9480]:
			check((viewer.scenery.attraction != null) == (key in [9472, 9480]), "Wrong fairground in " + name)
			check(viewer.lights.get_child_count() >= 180, "Missing floodlight arrays")
			# Looking south out of Jeddah T13 brings nearly the whole course
			# into one view. Exceeding the Forward+ budget drops nearby lights.
			check(
				viewer.lights.get_child_count() <= int(
					ProjectSettings.get_setting("rendering/limits/cluster_builder/max_clustered_elements")
				),
				"Floodlights exceed the view budget in " + name
			)
		else:
			check(
				(
					viewer.lights.get_child_count() == 0
					and (viewer.scenery.attraction != null) == (key in [9496, 9574, 9515])
				),
				"Retained night scenery"
			)
		var kinds := {}
		for item in viewer.scenery.batches:
			for kind in ["Flags", "Sea", "Fans"]:
				if item.name.begins_with(kind):
					kinds[kind] = true
		check("Flags" in kinds and ("Sea" in kinds or key in [9606, 9655, 9662, 9472, 9480]), "Missing animation in " + name)
		if key in TURNS:
			check(
				"Fans" in kinds and not viewer.scenery.leaves.is_empty(),
				"Missing crowd or wind in " + name
			)
			check(
				viewer.landmarks.size() == TURNS[key],
				"Missing turn markers"
			)
			if not viewer.scenery.leaves.is_empty():
				viewer.scenery.present(4.5)
				var leaf: ShaderMaterial = viewer.scenery.leaves[0]
				check(leaf.get_shader_parameter("scene_seconds") == 4.5, "Incorrect wind clock")
				viewer.scenery.set_enabled(false)
				check(not leaf.get_shader_parameter("moving"), "Wind remained enabled")
				viewer.scenery.set_enabled(true)
			# KEEP_WIDTH matches the horizontal lens in the 16:9 Blender still.
			var lens: Dictionary = viewer.presets[5]
			var wide := tan(deg_to_rad(lens.fov) * .5)
			for pt in viewer.path:
				var local: Vector3 = lens.pose.affine_inverse() * pt
				if absf(local.x) > -local.z * wide or absf(local.y) > -local.z * wide * .5625:
					check(false, "Aerial camera crops the circuit")
					break
		var road = race.road
		check(race.shots.size() == road.line.size(), "Missing shots")
		if key == 11245:
			check(
				road.main_size == 5448 and road.line.size() == road.main_size,
				"Invented 2026 pit lane"
			)
			check(viewer.venue.title == "SHANGHAI 2026", "Wrong title for the second survey")
			name += "-2026"
		else:
			check(road.line.size() > viewer.path.size() + 650, "Missing pit")
		check((viewer.scenery.twilight != null) == (key == 9662), "Retained Yas Island sun")
		if key == 9662:
			check_yas(race, viewer.scenery)
		elif key == 9472:
			check_sakhir(road, viewer.scenery)
		elif key == 9480:
			check_jeddah(road, viewer.scenery)
		elif key == 9515:
			check(road.main_size == 4870 and road.line.size() == 5889, "Incomplete Imola survey")
			check(road.line[4870].distance_to(road.line[4540]) < .08, "Imola pit entry")
			check(road.line[-1].distance_to(road.line[694]) < .08, "Imola pit exit")
			check(road.estimated_shift(4870 + 227, 4.6) == 0., "Parking on the Imola fork")
			check(absf(road.estimated_shift(4870 + 326, 4.6, 1.4) - 4.02) < .002, "Box mark")
			check(road.estimated_shift(4870 + 394, 4.6, 6.4) == 0., "Overshot the service strip")
			check(absf(road.estimated_shift(910, 4.6, .5) - .704) < .002, "Tamburello exit")
			check(road.elevation_delta(2251, 3.) < -.139, "Salita crossfall")
			check(road.elevation_delta(2502, 3.) > .199, "Piratella crossfall")
			check_wheel(viewer.scenery, 24, 166., 14.6)
		elif key == 9655:
			check(road.main_size == 5390 and road.line.size() == 6674, "Incomplete Lusail survey")
			check(road.line[5390].distance_to(road.line[4684]) < .08, "Lusail pit entry")
			check(road.line[-1].distance_to(road.line[598]) < .08, "Lusail pit exit")
			check(road.estimated_shift(5900, 4.6) == 0., "Parking on the T16 fork")
			check(road.estimated_shift(6200, 4.6) > 2.6, "Lusail box on wrong side")
			for i in range(5370, 5390):
				var step: Vector3 = road.line[(i + 1) % road.main_size] - road.line[i]
				check(step.length() > .85 and step.length() < 1.15, "Repeated control line")
				check(step.dot(road.line[1] - road.line[0]) > .86, "Reversed start straight")
		if key == 9598:
			check(road.main_size == 5962 and road.line.size() == 6786, "Incomplete Baku survey")
			check(road.line[5962].distance_to(road.line[5625]) < .08, "Baku pit entry")
			check(road.line[-1].distance_to(road.line[497]) < .08, "Baku pit exit")
			check(road.passing_limits.size() == 11924, "Missing two-sided street profile")
			check(road.estimated_shift(2700, 0., .69) == 0., "Recorded line was displaced")
			check(absf(road.estimated_shift(2700, 4.6, .6) - 1.941) < .003, "Castle right wall")
			check(absf(road.estimated_shift(2700, -4.6, -.6) + 1.73) < .003, "Castle left wall")
			check(road.estimated_shift(2324, -4.6) > -3., "Outgoing boulevard median")
			check(road.estimated_shift(4800, -4.6) > -3.1, "Returning boulevard median")
			check(road.estimated_shift(260, -4.6) > -2., "Azadlıq pit divider")
			check(road.estimated_shift(260, 4.6) > 4.59, "T1 outer lane")
			check(road.estimated_shift(6334, 4.6) < -4.59, "Baku pit boxes on wrong side")
			check(road.estimated_shift(6670, 4.6) == 0., "Pit exit parking offset")
			for k in [260, 1201, 2700, 4800]:
				for side in [-4.6, 4.6]:
					var pose: Transform3D = road.at_station(k, side)
					check(pose.basis.is_conformal() and pose.basis.determinant() > .999, "Baku chassis")
		check((race.wet_surface != null) == (key in [11731, 9636]), "Water leaked into another venue")
		if key == 9636:
			var surface = race.wet_surface
			var state := {"source": "history", "session": {"key": 9636}, "playback": {"start": 500}}
			check(surface.amount == 0., "Wet surface in São Paulo offline tour")
			surface.update(state, 2844500.)
			check(surface.amount == 1., "São Paulo storm missing before the red flag")
			surface.update(state, 4358500.)
			check(absf(surface.amount - .83) < .001, "Wrong water at the rolling restart")
			surface.update(state, 7642500.)
			check(absf(surface.amount - .38) < .001, "The finish should still be damp")
			surface.update(state, 2844500.)
			check(surface.amount == 1., "Water should return on rewind")
			state.session.key = 9869
			surface.update(state, 2844500.)
			check(surface.amount == 0., "São Paulo rain leaked into another year")
			check(road.main_size == 4236 and road.line.size() == 5569, "Incomplete Interlagos survey")
			check(road.line[4236].distance_to(road.line[3864]) < .05, "Pit entry at Arquibancadas")
			check(road.line[-1].distance_to(road.line[993]) < .05, "Reta Oposta merge")
			check(road.line[276].y - road.line[1554].y > 42.8, "Missing lake descent")
			var inside: Transform3D = road.at_station(330, -4.)
			var outside: Transform3D = road.at_station(330, 4.)
			check(absf(outside.origin.y - inside.origin.y - 1.2267) < .005, "Senna S camber")
			check(road.estimated_shift(4715, 4.6) < -4.59, "São Paulo pits on the left")
			check(road.estimated_shift(5010, 4.6) == 0., "Pit parking on the Senna S descent")
			for i in range(4676, 4796):
				check((road.line[i + 1] - road.line[i]).z > .93, "Service lane doubles back")
		if key == 9625:
			check_rebuild("modern")
			check(road.main_size == 4245 and road.line.size() == 5039, "Incomplete Mexico City survey")
			check(road.line[4245].distance_to(road.line[3928]) < .08, "Peraltada pit entry")
			check(road.line[-1].distance_to(road.line[480]) < .08, "Mexico pit exit")
			for i in range(4635, 4715):
				var step: Vector3 = road.line[i + 1] - road.line[i]
				check(step.x > .98, "Mexican pit lane reversed at the stationary trace")
			check(road.estimated_shift(4675, -4.6) > 4.59, "Mexican garages should be on the right")
			check(road.estimated_shift(4820, 4.6) == 0., "Parking beyond the Mexican service strip")
		if key == 9617:
			check(road.main_size == 5430 and road.line.size() == 6278, "Incomplete Austin survey")
			check(road.line[5430].distance_to(road.line[5015]) < .08, "Austin pit entry")
			check(road.line[-1].distance_to(road.line[486]) < .08, "Austin pit exit")
			check(road.line[621].y - road.line[300].y > 25.7, "Lost the climb to Big Red")
			var inside: Transform3D = road.at_station(621, -4.)
			var outside: Transform3D = road.at_station(621, 4.)
			check(absf(outside.origin.y - inside.origin.y - .6234) < .004, "Turn 1 crossfall")
			check(inside.basis.is_conformal() and inside.basis.determinant() > .999, "Austin chassis")
			check(road.estimated_shift(5910, 4.6) < -4.59, "USGP garages should be on the left")
			check(road.estimated_shift(6101, 4.6) == 0., "Parking offset at the Austin exit")
		if key == 11731:
			var surface = race.wet_surface
			var state := {"source": "history", "session": {"key": 11731}, "playback": {"start": 500}}
			check(surface.amount == 0., "Wet material in offline tour")
			surface.update(state, 396000.)
			check(surface.amount > .99, "No damp opening")
			surface.update(state, 760000.)
			check(surface.amount > .35 and surface.amount < .65, "Wrong drying phase")
			state.session.key = 11730
			surface.update(state, 396000.)
			check(surface.amount == 0., "Wet race condition leaked into qualifying")
			state.session.key = 11731
			state.source = "live"
			surface.update(state, 396000.)
			check(surface.amount == 0., "Wet replay condition leaked into live")
			check(road.main_size == 5497 and road.line.size() == 6623, "Incomplete Sepang survey")
			check(road.line[5497].distance_to(road.line[4996]) < .08, "Penang pit entry")
			check(road.line[-1].distance_to(road.line[549]) < .08, "Pangkor Laut pit exit")
			var inside: Transform3D = road.at_station(5105, -4.6)
			var outside: Transform3D = road.at_station(5105, 4.6)
			check(absf(inside.origin.y - outside.origin.y - .368) < .002, "Sepang reverse camber")
			check(outside.basis.is_conformal() and outside.basis.determinant() > .999, "T15 chassis")
			check(road.estimated_shift(6107, 4.6) > 4.59, "Missing Sepang garage offset")
			check(road.estimated_shift(6507, 4.6) == 0., "Parking offset at Sepang exit")
		if key == 11369:
			check(road.main_size == 5342 and road.line.size() == 6269, "Incomplete Madrid survey")
			check(road.line[5342].distance_to(road.line[5107]) < .08, "IFEMA pit entry")
			check(road.line[-1].distance_to(road.line[762]) < .08, "Ribera del Sena pit exit")
			var outside: Transform3D = road.at_station(2627, -4.6)
			var inside: Transform3D = road.at_station(2627, 4.6)
			check(absf(outside.origin.y - inside.origin.y - 2.208) < .002, "La Monumental camber")
			check(outside.basis.is_conformal() and outside.basis.determinant() > .999, "Madrid chassis")
			check(road.estimated_shift(361, 4.6, 1.4) < 2.9, "IFEMA pit divider")
			check(road.estimated_shift(361, -4.6, 1.4) < -4.59, "IFEMA left lane")
		if key == 9590:
			check(road.main_size == 5761 and road.line.size() == 6705, "Incomplete Monza survey")
			check(road.line[5761].distance_to(road.line[5480]) < .18, "Parabolica pit entry")
			check(road.line[-1].distance_to(road.line[661]) < .18, "Monza pit exit")
			check(road.line[2821].y - road.line[3538].y > 4.5, "Lost the Serraglio cutting")
		if key == 9582:
			check_banking(road)
		if key == 9566:
			check(road.main_size == 4330 and road.line.size() == 5249, "Incomplete Mogyoród survey")
			check(road.line[4330].distance_to(road.line[3776]) < .18, "Hungaroring pit entry")
			check(road.line[-1].distance_to(road.line[408]) < .18, "Hungaroring pit exit")
			check(road.line[0].y - road.line[1400].y > 33., "Lost valley after Turn 3")
			check_rebuild("classic")
		if key == 9574:
			check(road.main_size == 6958 and road.line.size() == 7674, "Incomplete Spa survey")
			check(road.line[6958].distance_to(road.line[6678]) < .18, "Chicane pit entry")
			check(road.line[-1].distance_to(road.line[473]) < .18, "La Source pit exit")
			check(road.line[1230].y - road.line[1000].y > 22.9, "Missing Raidillon climb")
			check_wheel(viewer.scenery, 32, 600., 21.65)
		if key == 9558:
			check(road.main_size == 5830 and road.line.size() == 6904, "Incomplete Silverstone survey")
			var lane = road.line.slice(road.main_size)
			check(lane[0].distance_to(road.line[5186]) < .3, "Vale pit entry")
			check(lane[-1].distance_to(road.line[605]) < .3, "Farm Curve pit exit")
			check(lane[0].z - lane[65].z > 56., "Reversed Vale branch")
			check(road.line[185].y - lane[675].y > 1.1, "Missing drop to the pit apron")
		if key == 9550:
			var sources := {}
			for material in viewer.scenery.leaves:
				var atlas = material.get_shader_parameter("leaves")
				if atlas is Texture2D:
					sources[atlas.resource_path.get_file()] = true
			check("spruce.png" in sources and "canopy.png" in sources, "Missing mixed forest foliage")
			check(road.main_size == 4297 and road.line.size() == 5196, "Incomplete Spielberg survey")
			check(road.line[1343].y - road.line[0].y > 60., "Missing Spielberg climb")
			var lane = road.line.slice(road.main_size)
			check(lane[0].distance_to(road.line[3865]) < 2.4, "Spielberg pit entry")
			check(lane[-1].distance_to(road.line[524]) < .85, "Spielberg pit exit")
			check(lane[810].distance_to(road.line[437]) > 15., "Pit exit cut across Lauda")
			check(lane[-1].y - lane[464].y > 18., "Flat Spielberg pit exit")
		if key == 9539:
			check(road.main_size == 4616 and road.line.size() == 5493, "Incomplete Barcelona lap or pit")
			for j in range(500, 550):
				check(road.tangent(4616 + j).z > .79, "Service road doubles back at the box")
			check(road.line[4616].distance_to(road.line[4241]) < .05, "Barcelona pit entry")
			check(road.line[-1].distance_to(road.line[504]) < .05, "Barcelona pit exit")
		if key == 9531:
			check(road.main_size == 4314 and road.line.size() == 5076, "Incomplete Montréal survey")
			for j in range(391, 434):
				var step: Vector3 = road.line[4315 + j] - road.line[4314 + j]
				check(step.z > .91, "Service road reverses under a stopped car")
			check(road.estimated_shift(4234, -4.6) > -4.1, "Passing line clips pit wall")
			check(road.estimated_shift(4234, -4.6, -4.5) == 0., "Moved an outlying position")
			check(road.estimated_shift(4234, 4.6) == 4.6, "Limited the open side")
			check(is_equal_approx(road.estimated_shift(4734, -2.65), -5.2), "Montréal service mark")
			check(road.estimated_shift(4734, -4.8, -5.2) == 0., "Passed the Montréal service mark")
			var right: Vector3 = road.tangent(4234).cross(Vector3.UP).normalized()
			var recorded: Vector3 = road.line[4234] - 2.3 * right
			var raw: Dictionary = road.session_point(recorded)
			var pos: Vector3 = road.pose(Vector2(raw.x, raw.y), 0.).origin
			pos.y = recorded.y
			check(pos.distance_to(recorded) < .001, "Changed recorded horizontal position")
		if key == 9507:
			check(road.main_size == 5350 and road.line.size() == 6080, "Incomplete Miami survey")
			var service: Vector3 = road.line[road.main_size]
			var at_entry: Vector3 = road.line[5035]
			check(service.distance_to(at_entry) < .05, "Miami pit entry ends off track")
			for j in 18:
				var step: Vector3 = road.line[road.main_size + j + 1] - road.line[road.main_size + j]
				check(step.x > .88, "Miami pit join doubles back")
		if key == 9673:
			check(road.main_size == 5375 and road.line.size() == 6221, "Incomplete Shanghai survey")
		if key == 9496:
			check_suzuka(race, viewer.scenery)
		viewer.hud.visible = true
		await capture(name + "-hud")
		viewer.hud.visible = false
		for i in viewer.presets.size():
			viewer.select_view(i)
			await capture(name + "-%02d" % i)
		for marker in viewer.landmarks:
			viewer.seek(marker[0])
			await capture(name + "-lap%d" % marker[0])
		var recent: bool = key in [11369, 11731]
		if recent:
			race.build_models(field_2026(key), 2026)
		else:
			race.build_models()
		var expected: int = 22 if recent else {9488: 19, 9636: 18}.get(key, 20)
		check(
			race.models.size() == expected and race.vehicle.axles.size() == expected,
			"Incomplete field"
		)
		check(
			(
				(key != 9480 or (race.models.has(38) and not race.models.has(55)))
				and race.models.has(50) == (key in [9598, 9636])
				and race.models.has(61) == (key == 9662)
				and race.models.has(43) == (recent or key in [9590, 9598, 9606, 9617, 9625, 9636, 9655, 9662])
				and race.models.has(2) == (not recent and key not in [9488, 9590, 9598, 9606, 9617, 9625, 9636, 9655, 9662])
				and race.models.has(3) == (key not in [9617, 9625, 9636, 9655, 9662])
				and race.models.has(30) == (recent or key in [9617, 9625, 9636, 9655, 9662])
			),
			"Wrong roster in " + name
		)
		for car in race.models.values():
			var paint = car.material_override
			check(paint.get_shader_parameter("night") == viewer.venue.night, "Wrong reflections")
			check(paint.get_shader_parameter("decals").get_width() == 4096, "Missing livery")
		for i in road.line.size():
			var hit: float = race.vehicle.surface_distance(
				road.line[i] + Vector3.UP * .5, Vector3.DOWN
			)
			if absf(hit - .5) >= .09:
				check(false, "%s road contact lost at %d, depth %.3f" % [name, i, hit])
				break
		# Without a screenshot directory the capture calls return immediately.
		# Submit the frame so the renderer can retire the previous circuit
		# before importing the next one, as it does during normal playback.
		await process_frame
		print(name, " checked ", road.line.size(), " m")
	for year in [2023, 2026]:
		viewer.load_city(9625, {}, year)
		check_rebuild("classic" if year == 2023 else "modern")
		await process_frame
	for year in [2025, 2023, 2026]:
		viewer.load_city(9566, {}, year)
		check_rebuild("modern" if year >= 2025 else "classic")
		await process_frame
	viewer.load_city(9523)
	check(viewer.architecture.is_empty(), "Retained rebuilt scenery")
	check(
		race.circuit == 9523 and viewer.scenery.tunnel.size() > 300, "Cycle did not restore Monaco"
	)
	print("City checks completed, failures = ", failures)
	quit(1 if failures else 0)


# No 2024 entries for these circuits. Recreate the rosters at each round.
func field_2026(key: int) -> Dictionary:
	var entries := {}
	var teams := {
		"McLaren": [1, 81], "Red Bull Racing": [3, 30], "Audi": [5, 27],
		"Alpine": [10, 43], "Cadillac": [11, 77], "Mercedes": [12, 63],
		"Aston Martin": [14, 18], "Ferrari": [16, 44], "Racing Bulls": [22, 41],
		"Williams": [23, 55], "Haas F1 Team": [31, 87],
	}
	if key == 11731:
		teams["Red Bull Racing"] = [3, 6]
		teams["Racing Bulls"] = [30, 41]
	for name in teams:
		for n in teams[name]:
			entries[n] = {"teamName": name, "color": "#777777"}
	return entries


func check_banking(road):
	check(road.main_size == 4213 and road.line.size() == 4936, "Incomplete Dutch survey")
	check(road.line[4213].distance_to(road.line[3915]) < .08, "Dutch pit entrance")
	check(road.line[-1].distance_to(road.line[450]) < .08, "Dutch pit exit at Tarzan")
	for j in range(4214, road.line.size() - 1):
		var step: Vector3 = road.line[j] - road.line[j - 1]
		check(step.dot(road.line[j + 1] - road.line[j]) > .73, "Backwards Dutch pit lane")
	# A sub-metre offset used to switch to the merging road for a frame
	# and turn the onboard camera by three to five degrees on a clean lap.
	var projection = road.RoadSample.new()
	for station in [3917, 445]:
		var path: Transform3D = road.at_station(station, .19)
		var fix: Dictionary = road.session_point(path.origin)
		var pose: Transform3D = road.pose(Vector2(fix.x, fix.y), 0., projection)
		check(projection.station == station, "Onboard followed the pit fork")
		check(pose.basis.x.dot(path.basis.x) > .99999, "Onboard yaw at the pit join")
	# Piastri's recorded entry at the lap 33 stop, beyond the split.
	road.pose(Vector2(-134, 1940), 0., projection)
	check(absi(projection.station - 4272) <= 1, "Pit entry still follows the straight")
	var low: Transform3D = road.at_station(777, -4.6)
	var high: Transform3D = road.at_station(777, 4.6)
	check(high.origin.y - low.origin.y > 2., "Flat Hugenholtz")
	check(absf(rad_to_deg(asin(low.basis.z.y)) - 8.34) < .32, "Hugenholtz inside roll")
	check(absf(rad_to_deg(asin(high.basis.z.y)) - 17.13) < .32, "Hugenholtz outside roll")
	for i in [777, 3703]:
		for side in [-4.6, 0., 4.6]:
			var pose: Transform3D = road.at_station(i, side)
			check(pose.basis.is_conformal() and pose.basis.determinant() > .999, "Skewed chassis")
			var cross_track := pose.origin - Vector3(road.line[i])
			check(absf(Vector2(cross_track.x, cross_track.z).length() - absf(side)) < .001, "Short pass")
			if i == 3703:
				check(absf(rad_to_deg(asin(pose.basis.z.y)) + 17.23) < .28, "Final bank roll")
			var sample: Dictionary = road.session_point(pose.origin)
			var measured: Transform3D = road.pose(Vector2(sample.x, sample.y), 0.)
			check(pose.origin.distance_to(measured.origin) < .003, "Position changed by banking")
			check(pose.basis.y.dot(measured.basis.y) > .9999, "Tour and replay roll disagree")


func check_rebuild(expected: String):
	var count := 0
	for obj in viewer.city.get_children():
		if obj.has_meta("era"):
			check(obj.get_meta("era") == expected, "Mixed buildings from two seasons")
			count += 1
	check(viewer.architecture == expected and count > 1, "Missing " + expected + " district")


func check_wheel(scenery, seats: int, period: float, radius: float):
	var wheel = scenery.attraction
	check(wheel.cabins.size() == seats and not wheel.rim.is_empty(), "Incomplete Circuit Wheel")
	for t in [period * .25, period, period * .25, 0.]:
		scenery.present(t)
		for pod in wheel.cabins:
			var distance: float = pod.position.length()
			check(pod.basis == Basis.IDENTITY, "Cabin tilted")
			if t == period * .25:
				check(absf(distance - radius * sqrt(2.)) < .1, "Wheel radius or period")
			else:
				check(distance < .0001, "Cabin drift on seek")


func check_marina(race, scenery):
	var road = race.road
	check(road.main_size == 4864 and road.line.size() == 5627, "Singapore lap or pit missing")
	check(road.line[4864].distance_to(road.line[4522]) < .08, "Flyer pit entrance")
	check(road.line[-1].distance_to(road.line[446]) < .08, "Sheares pit exit")
	check(road.passing_limits.size() == 9728, "Missing Singapore limits")
	check(absf(road.estimated_shift(2791, -4.6, -.3) + 2.6) < .002, "Anderson left wall")
	check(absf(road.estimated_shift(2819, 4.6, .7) - 2.39) < .002, "Anderson right wall")
	check(road.estimated_shift(330, 4.6) > 4.59, "Shortened Sheares apron")
	check(road.estimated_shift(5210, 4.6) < -4.59, "Garages on wrong side")
	check(road.estimated_shift(5450, 4.6) == 0., "Parking outside service apron")
	check_wheel(scenery, 28, 1800., 73.08)
	check(viewer.lights.get_child_count() > 240, "No floodlights")
	check(not scenery.guests.is_empty(), "Singapore crew missing")
	var found := {}
	var seats := 0
	for item in viewer.city.get_children():
		var tag: String = item.name
		if tag.begins_with("Fans_"):
			seats += item.multimesh.instance_count * 6
			if not "Fans" in found:
				check(item.material_override.get_shader_parameter("kind") == 3, "Night crowd motion")
				found.Fans = true
		elif tag.begins_with("Flags") and not "Flags" in found:
			check(item.material_override.get_shader_parameter("kind") == 1, "Night flag motion")
			found.Flags = true
		elif tag.begins_with("Sea"):
			check(item.material_override.get_shader_parameter("bay"), "Lost bay reflections")
			found.Sea = true
		elif tag.begins_with("Boards") and not "Boards" in found:
			check(item.material_override == null, "Night material hid printed panels")
			var panels = item.mesh.surface_get_material(0).get_shader_parameter("panels")
			check(panels.resource_path.ends_with("singapore/boards.png"), "Wrong enamel")
			found.Boards = true
		elif tag.begins_with("Guest_") or tag.begins_with("Gum_") or tag.begins_with("Leaf_"):
			check(item.material_override == null, "Missing texture on " + tag)
	check(found.size() == 4 and seats > 35000, "Missing Marina Bay scenery")


func check_suzuka(race, scenery):
	var road = race.road
	check(road.main_size == 5772 and road.line.size() == 6541, "Suzuka lap or pit missing")
	check_wheel(scenery, 36, 720., 23.53)
	check_decks(race, 2505, 4864)


func check_decks(race, lower: int, upper: int):
	var road = race.road
	# The same plan coordinate can be on either deck, even after a seek.
	var point: Vector3 = road.line[lower].lerp(road.line[upper], .5)
	var fix: Dictionary = road.session_point(point)
	var xy := Vector2(fix.x, fix.y)
	for station in [upper, lower, upper]:
		var next: Dictionary = road.session_point(point + road.tangent(station) * 8.)
		var sample = race.Road.RoadSample.new()
		var pose: Transform3D = road.pose(xy, 0., sample, Vector2(next.x, next.y) - xy)
		check(absi(sample.station - station) <= 1, "Wrong deck at grade separation")
		check(absf(pose.origin.y - road.line[station].y) < .06, "Wrong bridge elevation")
		check(
			absf(pose.origin.x - point.x) < .001 and absf(pose.origin.z - point.z) < .001,
			"Crossing moved a recorded coordinate"
		)

func check_jeddah(road, scenery):
	check(road.main_size == 6112 and road.line.size() == 7026, "Incomplete Corniche survey")
	check(road.line[6112].distance_to(road.line[5800]) < .08, "Jeddah pit entry")
	check(road.line[-1].distance_to(road.line[610]) < .08, "Turn 2 pit exit")
	for station in [2244, 2384, 2552]:
		var pose: Transform3D = road.at_station(station)
		var bank := 12. if station == 2384 else 0.
		check(absf(rad_to_deg(asin(pose.basis.z.y)) - bank) < .1, "Turn 13 crossfall")
		check(pose.basis.is_conformal() and pose.basis.determinant() > .999, "Skewed in Turn 13")
	check(road.estimated_shift(6406, -2.65) == 0., "Parked on the entrance")
	check(road.estimated_shift(6673, -2.65) == 0., "Parked after the garages")
	# Leclerc in the pits 702.316 seconds into 9480, on the fast-lane trace.
	var fix := Vector2(-1720, 1096)
	var raw: Vector3 = road.world(fix)
	var measured: Transform3D = road.pose(fix, 0.)
	var service: Transform3D = road.pose(fix, -2.65)
	var across: Vector3 = road.tangent(6498).cross(Vector3.UP).normalized()
	var box: Vector3 = road.line[6498] - across * 5.35
	check(service.origin.distance_to(box) < .5, "Missed the Ferrari service marks")
	check(absf((measured.origin - raw).dot(across)) < .001, "Altered the recorded Ferrari fix")
	check(road.estimated_shift(6498, -2.65, -5.4) == 0., "Overshot the left pit box")
	if scenery.attraction:
		check_wheel(scenery, 36, 192., 27.4)
	var lit := 0
	for mat in scenery.materials:
		if mat.shader == preload("res://art/vegas/night.gdshader"):
			lit += 1
			check(mat.get_shader_parameter("corniche"), "Missing waterfront reflections")
	check(lit == 2, "Missing Corniche night materials")
	# Water at a night race stays on the skyline shader. Only the fleet
	# participates in the independent, switchable motion batches.
	var shore := false
	var boats := false
	for item in viewer.city.get_children():
		if item.name.begins_with("Sea") and not item.name.begins_with("Seats"):
			shore = item.material_override.shader == preload("res://art/vegas/night.gdshader")
		if item.name.begins_with("Yachts") and item in scenery.batches:
			boats = true
	check(shore and boats, "Missing Jeddah waterfront")


func check_sakhir(road, scenery):
	check(road.main_size == 5339 and road.line.size() == 6179, "Incomplete Sakhir survey")
	check(road.line[5339].distance_to(road.line[5020]) < .08, "Bahrain entry")
	check(road.line[-1].distance_to(road.line[515]) < .08, "Bahrain exit")
	check(road.estimated_shift(5577, 4.6) == 0., "Bahrain box on the entry lane")
	check(road.estimated_shift(5698, 4.6) > 4.5, "Bahrain first garage")
	check(road.estimated_shift(5969, -4.6) > 4.5, "Bahrain last garage")
	check(road.estimated_shift(6030, 4.6) == 0., "Bahrain box in the exit")
	# Car 1, 1,658 s into session 9472. The recorded fix is in the fast lane.
	var fix := Vector2(-201, 1882)
	var raw: Vector3 = road.world(fix)
	var recorded: Transform3D = road.pose(fix, 0.)
	var service: Transform3D = road.pose(fix, 2.65)
	var entering: Transform3D = road.pose(fix, 1.325)
	var across: Vector3 = road.tangent(5698).cross(Vector3.UP).normalized()
	var box: Vector3 = road.line[5698] + across * 5.66
	check((service.origin - box).length() < .5, "Bahrain stop outside the blue service box")
	check(absf((recorded.origin - raw).dot(across)) < .001, "Altered the recorded stop")
	check(entering.origin.distance_to(recorded.origin.lerp(service.origin, .5)) < .01, "Box ramp")
	check(road.estimated_shift(5698, 2.65, 6.) == 0., "Moved a fix already beyond its mark")
	check(road.line[1477].y - road.line[2182].y > 15., "Lost T4 to T8 descent")
	if scenery.attraction:
		check_wheel(scenery, 30, 138., 17.75)
	var lit := 0
	for mat in scenery.materials:
		if mat.shader != preload("res://art/vegas/night.gdshader"):
			continue
		lit += 1
		var p: Vector3 = mat.get_shader_parameter("tower_origin")
		check(p.distance_to(Vector3(100.565, 1.373, -411.655)) < .05, "Misplaced Sakhir LED rings")
		check(is_equal_approx(mat.get_shader_parameter("pond_level"), 12.46), "Unanchored spray")
		for time in [18.25, 4.5, 18.25]:
			scenery.present(time)
			check(mat.get_shader_parameter("scene_seconds") == time, "Sakhir seek")
	check(lit == 2, "Missing Sakhir light materials")


func check_yas(race, scenery):
	var road = race.road
	check(road.main_size == 5233 and road.line.size() == 6406, "Incomplete Yas Marina survey")
	check(road.line[5233].distance_to(road.line[4884]) < .08, "Yas pit entry")
	check(road.line[-1].distance_to(road.line[819]) < .08, "Yas pit exit")
	check(road.estimated_shift(5604, 4.6) > 3., "Yas garages on wrong side")
	check(road.estimated_shift(5988, 4.6) == 0., "Garage in the pit tunnel")
	check(road.line[384].y - road.line[5988].y > 5.8, "Missing lower road")
	check_decks(race, 5988, 384)
	var water := false
	var boats := false
	for item in viewer.city.get_children():
		if item.name.begins_with("Sea"):
			water = item.material_override.get_shader_parameter("island") == true
		elif item.name.begins_with("Yachts"):
			boats = item.material_override.get_shader_parameter("kind") == 2
	check(water and boats, "Missing harbour lighting or boat motion")
	var light = scenery.twilight
	if not light:
		return
	var start := 1733663015033
	var aim: Vector3 = light.direction(start / 1000)
	check(aim.x < -.86 and aim.y > .075 and aim.y < .12 and aim.z > .35, "Yas sun orientation")
	check(light.arrays.size() > 220 and light.surfaces.size() == 2, "Unlit Yas sky or district")
	scenery.set_enabled(false)
	light.present(start)
	var day: float = light.daylight
	var power: float = light.arrays[0].light_energy
	light.present(start + 1800000)
	check(day > .96 and light.daylight < .75 and light.daylight > .44, "Sunset missing")
	light.present(start + 4900000)
	check(light.daylight == 0. and light.arrays[0].light_energy > 2. * power, "Missing night")
	light.present(start)
	check(light.daylight == day and light.arrays[0].light_energy == power, "Wrong sky after seek")
	light.present(-1.)
	check(light.daylight == 0., "Wrong offline sky")
	scenery.set_enabled(true)
