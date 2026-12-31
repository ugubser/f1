extends Control
## Draw in viewport units so the interface stays sharp as 3D resolution changes.
const RED := Color("ff394b")
const MUTED := Color("bbc5d4")
const PANEL := Color("0c111bf5")
const GREEN := Color("67e2ba")
const INK := Color("101621")
var view
var buttons := {}
var hover := ""
var font := ThemeDB.fallback_font
var bold := FontVariation.new()


func setup(viewer):
	view = viewer
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	bold.base_font = font
	bold.variation_embolden = 0.68


func hit_test(point: Vector2) -> String:
	for key in buttons:
		if buttons[key].has_point(point):
			return key
	return ""


func chip(action: String, rect: Rect2, title: String, selected := false, font_size := 14):
	box(rect, Color("d72e41") if selected else Color("202b3c"), 7)
	button(action, rect)
	draw_string(
		bold,
		rect.position + Vector2(0, rect.size.y / 2 + 5),
		title,
		HORIZONTAL_ALIGNMENT_CENTER,
		rect.size.x,
		font_size,
		Color.WHITE
	)


func box(rect: Rect2, tint: Color, rounding := 12):
	var style := StyleBoxFlat.new()
	style.bg_color = tint
	style.set_corner_radius_all(rounding)
	if tint == PANEL:
		style.shadow_size = 8
		style.shadow_color = Color(0, 0, 0, 0.24)
		style.set_border_width_all(1)
		style.border_color = Color(1, 1, 1, 0.14)
	draw_style_box(style, rect)


func label(at: Vector2, value: String, height := 15, tint := Color.WHITE, strong := false):
	draw_string(bold if strong else font, at, value, HORIZONTAL_ALIGNMENT_LEFT, -1, height, tint)


func button(action: String, rect: Rect2):
	buttons[action] = rect
	if hover == action and action != "seek":
		box(rect, Color(1, 1, 1, 0.13), 8)
