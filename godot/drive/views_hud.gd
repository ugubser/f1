extends RefCounted
## The lens is previewed across the full window at driving aspect. Keep the
## approach to the corner visible between the editor and the saved shots.
const Views = preload("res://drive/driver_views.gd")
const Rig = preload("res://drive/driver_camera.gd")


static func mirror(ui, views: Views):
	if views.mirror and views.show_mirror():
		var lights: bool = ui.view.event_race != null and ui.view.event_race.waiting()
		var top := 41. if lights else 119.
		# Leave the physical start lights visible through the middle.
		var split := views.rig.mirrors == 2 or (lights and not views.editing)
		views.mirror.draw(ui, split, 34. if views.editing else top, lights and not views.editing)


static func editor(ui, views: Views):
	if views.hidden:
		return
	mirror(ui, views)
	var at := Vector2(24., (ui.size.y - 724.) * .5)
	var rig := views.rig
	ui.box(Rect2(at, Vector2(320, 724)), ui.PANEL, 18)
	var mode: String = ui.view.track.title
	if ui.view.weekend:
		mode = "WEEKEND   /   %s   /   #%d" % [ui.view.weekend.stage.to_upper(), ui.view.number]
	elif ui.view.championship:
		mode = "CAMPAIGN   /   R%d   /   #%d" % [ui.view.round_index + 1, ui.view.number]
	elif ui.view.interactive:
		mode = "SINGLE RACE    /    #%d" % ui.view.number
	elif ui.view.gp:
		mode = "RECORDED GP"
	ui.label(at + Vector2(22, 31), mode + "     /     PAUSED", 13, ui.GREEN, true)
	ui.label(at + Vector2(21, 70), "Driver views", 29, ui.PAPER, true)
	for i in 3:
		var title: String = ["Chase", "Onboard", "TV pod"][i]
		ui.chip(
			["chase", "onboard", "pod"][i],
			Rect2(at + Vector2(22 + 94 * i, 89), Vector2(88, 40)),
			title,
			rig.title() == title
		)
	for i in 4:
		adjustment(ui, views, at + Vector2(22., 149. + i * 53.), i)
	ui.label(at + Vector2(22, 383), "REAR MIRRORS     /     I", 13, ui.MUTED, true)
	for i in 3:
		ui.chip(
			"mirror/%d" % i,
			Rect2(at + Vector2(22 + 94 * i, 397), Vector2(88, 36)),
			Views.MODES[i],
			rig.mirrors == i
		)
	var button := views.rear_button()
	if ui.view.controls.binding and not ui.view.controls.disconnected:
		var hint := "Hold Q" if button < 0 else "Q  /  B%d" % button
		ui.label(at + Vector2(22, 470), hint, 14, ui.PAPER, true)
		var title := "Assign rear look" if button < 0 else "Rebind"
		ui.chip(
			"bind",
			Rect2(at + Vector2(108, 447), Vector2(190 if button < 0 or views.binding else 101, 36)),
			"Press a button…" if views.binding else title,
			views.binding
		)
		if button >= 0 and not views.binding:
			ui.chip("unbind", Rect2(at + Vector2(216, 447), Vector2(82, 36)), "Clear")
	else:
		ui.label(at + Vector2(22, 467), "Hold Q to look behind.", 15, ui.PAPER, true)
	ui.draw_rect(Rect2(at + Vector2(22, 503), Vector2(276, 1)), ui.RAIL)
	ui.label(
		at + Vector2(22, 533), "PREVIEW     /     %d m" % views.current().z, 13, ui.MUTED, true
	)
	for i in ui.view.track.marks.size():
		ui.chip(
			"mark/%d" % i,
			Rect2(at + Vector2(22 + 142 * (i % 2), 547 + (i / 2) * 43), Vector2(134, 36)),
			ui.view.track.marks[i][1],
			views.selected == i
		)
	ui.label(at + Vector2(22, 653), "Preview keeps your lap in place.", 14, ui.MUTED)
	ui.chip("reset_view", Rect2(at + Vector2(22, 670), Vector2(134, 34)), "Reset camera")
	ui.chip("preview", Rect2(at + Vector2(164, 670), Vector2(134, 34)), "Hide UI   H")
	var right := Vector2(ui.size.x - 306., at.y)
	ui.chip("views", Rect2(right + Vector2(92, 0), Vector2(188, 43)), "Done     V", true)
	bookmarks(ui, views, right + Vector2(0., 462.))


static func adjustment(ui, views: Views, at: Vector2, index: int):
	var rig := views.rig
	var key: String = rig.controls()[index]
	var r: Array = Rig.RANGE[key]
	var value: int = rig.settings[key]
	var amount := inverse_lerp(r[1], r[2], value)
	var on := views.focus == index
	ui.label(at + Vector2(0, 20), r[0], 14, ui.PAPER, true)
	ui.draw_rect(Rect2(at + Vector2(0, 32), Vector2(108, 3)), ui.RAIL)
	ui.draw_rect(Rect2(at + Vector2(0, 32), Vector2(108 * amount, 3)), ui.GREEN if on else ui.MUTED)
	ui.chip("subtract/%d" % index, Rect2(at + Vector2(124, 0), Vector2(36, 36)), "−")
	ui.caption(Rect2(at + Vector2(160, 0), Vector2(80, 36)), str(value) + r[5], 15)
	ui.chip("add/%d" % index, Rect2(at + Vector2(240, 0), Vector2(36, 36)), "+")


static func bookmarks(ui, views: Views, at: Vector2):
	ui.box(Rect2(at, Vector2(280, 262)), ui.PANEL, 16)
	ui.label(at + Vector2(20, 30), "SAVED VIEWS", 14, ui.PAPER, true)
	for i in 3:
		var pos := at + Vector2(20, 46 + i * 51)
		var shot := views.bookmark(i)
		ui.label(pos + Vector2(0, 25), Views.SLOTS[i], 17, ui.MUTED, true)
		var rect := Rect2(pos + Vector2(24, 0), Vector2(137, 39))
		if shot:
			var mode := "Eye" if shot.rig.get("onboard") == true else "Chase"
			if shot.rig.get("pod") == true:
				mode = "TV pod"
			ui.chip(
				"load/%d" % i, rect, "%s  ·  %d m" % [mode, shot.marker.z], views.selected == -i - 1
			)
		else:
			ui.box(rect, ui.SURFACE, 7)
			ui.caption(rect, "Empty", 14, ui.MUTED)
		ui.chip("store/%d" % i, Rect2(pos + Vector2(169, 0), Vector2(71, 39)), "Save")
	ui.label(at + Vector2(20, 217), "1 – 3    Load      Shift + 1 – 3    Save", 13, ui.MUTED)
	var hint := views.note if views.note else "↑ ↓    Select       ← →    Adjust"
	ui.label(at + Vector2(20, 242), hint, 14, ui.GREEN if views.note else ui.MUTED)
