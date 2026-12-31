extends RefCounted
## Pack the labels at the actual HUD font size. Paging is a browsing action
## only. Choosing a new track during a run still requires confirmation.
const FONT_SIZE := 13
const WIDTH := 404.
const ARROW := 32.
const GAP := 3.
var pages: Array[Array] = [[]]
var page := 0
var widths := {}
var entries: Dictionary


func _init(catalog: Dictionary, font: Font, current: int):
	entries = catalog
	var confirm := font.get_string_size("End run?", HORIZONTAL_ALIGNMENT_LEFT, -1, FONT_SIZE).x
	var total := 0.
	for id in catalog:
		var title: String = catalog[id].label
		var text := font.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, FONT_SIZE).x
		# The confirmation must fit without moving any click targets.
		widths[id] = maxf(confirm, text) + 4.
		total += widths[id] + GAP
	var available := WIDTH if total <= WIDTH else WIDTH - ARROW * 2.
	var free := available
	for id in widths:
		if widths[id] + GAP > free and not pages[-1].is_empty():
			distribute(pages[-1], free)
			pages.append([])
			free = available
		pages[-1].append(id)
		free -= widths[id] + GAP
	distribute(pages[-1], free)
	reveal(current)


func distribute(ids: Array, free: float):
	for id in ids:
		widths[id] += free / ids.size()


func reveal(id: int):
	for i in pages.size():
		if id in pages[i]:
			page = i
			return


func browse(step: int):
	page = posmod(page + step, pages.size())


func draw(panel, at: Vector2, current: int, pending: int):
	var pos := at + Vector2(12, 11)
	if pages.size() > 1:
		var size := Vector2(ARROW - GAP, 33)
		panel.chip("tracks/back", Rect2(pos, size), "‹", false, 20)
		panel.chip("tracks/more", Rect2(pos + Vector2(WIDTH - ARROW, 0), size), "›", false, 20)
		pos.x += ARROW
	for id in pages[page]:
		var width: float = widths[id]
		var caption: String = "End run?" if id == pending else entries[id].label
		panel.chip(
			"circuit/%d" % id, Rect2(pos, Vector2(width, 33)), caption, current == id, FONT_SIZE
		)
		pos.x += width + GAP
