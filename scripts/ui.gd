class_name UI
extends RefCounted
## Little drawing helpers shared by the canvas, the sidebar and the HUD (rounded boxes, text, colours).

const SIDE := 200
const SZ_BIG := 30
const SZ_FONT := 16
const SZ_MID := 14
const SZ_SMALL := 12

static var _boxes := {}


## [r, g, b] array from the data tables -> Color
static func c(a: Array) -> Color:
	return Color8(int(a[0]), int(a[1]), int(a[2]))


static func rgb(r: int, g: int, b: int) -> Color:
	return Color8(r, g, b)


static func box(ci: CanvasItem, r: Rect2, fill: Color, border: Color = Color(0, 0, 0, 0), bw: int = 0, radius: int = 6) -> void:
	if r.size.x < 1.0 or r.size.y < 1.0:
		return
	var key := "%s|%s|%d|%d" % [fill.to_html(true), border.to_html(true), bw, radius]
	var sb: StyleBoxFlat = _boxes.get(key)
	if sb == null:
		sb = StyleBoxFlat.new()
		sb.bg_color = fill
		sb.draw_center = fill.a > 0.0
		sb.border_color = border
		sb.set_border_width_all(bw)
		sb.set_corner_radius_all(radius)
		sb.anti_aliasing = true
		_boxes[key] = sb
	ci.draw_style_box(sb, r)


static func text(ci: CanvasItem, pos: Vector2, s: String, size: int, col: Color, align: int = HORIZONTAL_ALIGNMENT_LEFT, width: float = -1.0) -> void:
	var f := ThemeDB.fallback_font
	ci.draw_string(f, Vector2(pos.x, pos.y + f.get_ascent(size)), s, align, width, size, col)


static func text_w(s: String, size: int) -> float:
	return ThemeDB.fallback_font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x


## Draw text right-aligned so it ends at x.
static func text_r(ci: CanvasItem, x: float, y: float, s: String, size: int, col: Color) -> void:
	text(ci, Vector2(x - text_w(s, size), y), s, size, col)


static func text_c(ci: CanvasItem, cx: float, y: float, s: String, size: int, col: Color) -> void:
	text(ci, Vector2(cx - text_w(s, size) / 2.0, y), s, size, col)
