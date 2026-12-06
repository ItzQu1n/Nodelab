class_name WorldCanvas
extends Control
## The play area: grid, wires, nodes, selection, dragging, linking, zoom, right-click menu.
## Positions here are in canvas pixels; the world is moved by g.cam and scaled by g.zoom.

var g: Game

var drag := -1
var grab := Vector2.ZERO
var linking := -1
var panning := false
var marquee = null            # [world_start, world_now] or null
var base_sel := {}


func _process(_d: float) -> void:
	queue_redraw()


# ---------------------------------------------------------------- input
func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		var mb := event as InputEventMouseButton
		if mb.pressed:
			if mb.button_index == MOUSE_BUTTON_WHEEL_UP or mb.button_index == MOUSE_BUTTON_WHEEL_DOWN:
				if g.ctx == null:
					var steps := 1.0 if mb.button_index == MOUSE_BUTTON_WHEEL_UP else -1.0
					g.set_zoom(g.zoom * pow(1.1, steps), mb.position)
			else:
				_press(mb)
		elif mb.button_index == MOUSE_BUTTON_LEFT:
			_release(mb)
	elif event is InputEventMouseMotion:
		_motion(event as InputEventMouseMotion)


func ctx_rects() -> Array:
	var out: Array = []
	if g.ctx == null:
		return out
	var items: Array = g.ctx["items"]
	var h := 28 * items.size() + 8
	var x := minf(g.ctx["pos"].x, size.x - 208.0)
	var y := minf(g.ctx["pos"].y, size.y - h - 4.0)
	for i in range(items.size()):
		out.append({"rect": Rect2(x + 4, y + 4 + i * 28, 192, 26), "act": items[i][1], "ok": items[i][2], "label": items[i][0]})
	return out


func _press(mb: InputEventMouseButton) -> void:
	var mouse := mb.position
	if g.ctx != null:
		if mb.button_index == MOUSE_BUTTON_LEFT:
			var hit := ""
			for r in ctx_rects():
				if r["rect"].has_point(mouse) and r["ok"]:
					hit = r["act"]
			var c: Dictionary = g.ctx
			g.ctx = null
			if hit != "":
				g.ctx_do(hit, c)
			return
		g.ctx = null          # right-click elsewhere: close this menu and open a new one below
	var w := g.to_world(mouse)
	if mb.button_index == MOUSE_BUTTON_RIGHT:
		if g.tool != "":
			g.tool = ""
		else:
			var n := g.node_at(w)
			var lk = null if n != null else g.link_at(w)
			if n != null and not g.msel.has(n.id):
				g.msel = {n.id: true}
				g.sel = n.id
			g.open_ctx(mouse, w, lk)
	elif mb.button_index == MOUSE_BUTTON_LEFT:
		if (mb.alt_pressed or mb.shift_pressed) and g.tool == "":
			marquee = [w, w]
			base_sel = g.msel.duplicate() if mb.shift_pressed else {}
			return
		if g.tool != "":
			var c: int = g.sim.cost(g.tool)
			if g.sim.money >= c:
				g.sim.money -= c
				var nn := g.sim.add(g.tool, g.snap(w.x - Data.NW / 2), g.snap(w.y - Data.NH / 2))
				g.sel = nn.id
			return
		var src := g.port_hit(w, "out")
		var n2 := g.node_at(w)
		if src != null:
			linking = src.id
		elif n2 != null:
			g.sel = n2.id
			drag = n2.id
			grab = w - Vector2(n2.x, n2.y)
			if not g.msel.has(n2.id):
				g.msel = {}
		else:
			g.sel = -1
			panning = true
			g.msel = {}


func _release(mb: InputEventMouseButton) -> void:
	var w := g.to_world(mb.position)
	if marquee != null:
		var a: Vector2 = marquee[0]
		var rect := Rect2(minf(a.x, w.x), minf(a.y, w.y), absf(w.x - a.x), absf(w.y - a.y))
		g.msel = base_sel.duplicate()
		for n in g.sim.nodes.values():
			if g.node_rect(n).intersects(rect):
				g.msel[n.id] = true
		g.sel = g.msel.keys()[0] if g.msel.size() == 1 else -1
		marquee = null
	if linking != -1:
		var dst := g.port_hit(w, "in")
		if dst == null:
			dst = g.node_at(w)
		if dst != null and Data.TYPES[dst.type]["inp"] and g.sim.nodes.has(linking):
			g.sim.connect_nodes(linking, dst.id)
	linking = -1
	drag = -1
	panning = false


func _motion(mm: InputEventMouseMotion) -> void:
	if marquee != null:
		marquee = [marquee[0], g.to_world(mm.position)]
	elif drag != -1 and g.sim.nodes.has(drag):
		var w := g.to_world(mm.position)
		var n0: NodeModel = g.sim.nodes[drag]
		var nx := g.snap(w.x - grab.x)
		var ny := g.snap(w.y - grab.y)
		var dx := nx - n0.x
		var dy := ny - n0.y
		if g.msel.has(drag) and g.msel.size() > 1:
			for i in g.msel:
				if g.sim.nodes.has(i):
					g.sim.nodes[i].x += dx
					g.sim.nodes[i].y += dy
		else:
			n0.x = nx
			n0.y = ny
	elif panning:
		g.cam += mm.relative


# ---------------------------------------------------------------- drawing
func _fit_size(s: String, base: int, max_w: float) -> int:
	var sz := base
	while sz > 9 and UI.text_w(s, sz) > max_w:
		sz -= 1
	return sz


func _draw() -> void:
	var sim := g.sim
	var z := g.zoom
	var ox := g.cam.x
	var oy := g.cam.y
	var bg: Array = Data.BACKGROUNDS[int(g.settings.d["bg"])]
	draw_rect(Rect2(Vector2.ZERO, size), UI.c(bg[1]))
	# grid
	if g.settings.d["grid"]:
		var step := 40.0 * z
		if step >= 10.0:
			var gcol := UI.c(bg[2])
			var gx := fposmod(ox, step)
			while gx < size.x:
				draw_line(Vector2(gx, 0), Vector2(gx, size.y), gcol)
				gx += step
			var gy := fposmod(oy, step)
			while gy < size.y:
				draw_line(Vector2(0, gy), Vector2(size.x, gy), gcol)
				gy += step
	var off := func(p: Vector2) -> Vector2: return Vector2(p.x * z + ox, p.y * z + oy)
	var cnt := {}
	var wire_w := maxf(1.0, floorf(3.0 * z))
	for l in sim.links:
		var na: NodeModel = sim.nodes[l["a"]]
		var pts := g.wire_of(l)
		var spts := PackedVector2Array()
		for p in pts:
			spts.append(off.call(p))
		draw_polyline(spts, UI.rgb(90, 100, 130), wire_w, true)
		if na.type == "filter" or na.type == "split":
			var idx: int = cnt.get(na.id, 0)
			cnt[na.id] = idx + 1
			var txt := ""
			var tc := Color.WHITE
			if na.type == "filter":
				txt = "match" if idx == 0 else "other"
				tc = UI.rgb(120, 230, 140) if idx == 0 else UI.rgb(240, 130, 130)
			else:
				txt = str(idx + 1)
				tc = UI.rgb(240, 190, 200)
			if z >= 0.6:
				UI.text(self, off.call(Wires.path_at(pts, 0.12)), txt, UI.SZ_SMALL, tc)
		if g.settings.d["dots"]:
			for e in l["items"]:
				var kind: String = e["it"].get("kind", "")
				var col: Color = UI.c(Data.ITEM_COLORS[kind]) if Data.ITEM_COLORS.has(kind) else Color.WHITE
				var rad := maxf(2.0, (3.0 + minf(float(e["it"]["size"]), 5.0) * 0.8) * z)
				draw_circle(off.call(Wires.path_at(pts, e["p"])), rad, col)
	if linking != -1 and sim.nodes.has(linking):
		draw_line(off.call(sim.nodes[linking].out_port()), get_local_mouse_position(), UI.rgb(200, 200, 255), 2.0, true)
	var port_r := maxf(3.0, floorf(8.0 * z))
	var view := Rect2(Vector2.ZERO, size).grow(60)
	for n in sim.nodes.values():
		var info: Dictionary = Data.TYPES[n.type]
		var r := Rect2(n.x * z + ox, n.y * z + oy, Data.NW * z, Data.NH * z)
		if not view.intersects(r):
			continue
		var col := UI.c(info["color"])
		var cutting: bool = g.clip != null and g.clip["cut"] != null and n.id in g.clip["cut"]
		if g.msel.has(n.id):
			UI.box(self, r.grow(5.0 * z + 1.0), Color(0, 0, 0, 0), UI.rgb(150, 220, 255), 2, int(11 * z) + 1)
		var bw := maxi(1, roundi((3 if n.id != g.sel else 5) * z))
		var border := Color(col.r * 0.5, col.g * 0.5, col.b * 0.5) if cutting else col
		UI.box(self, r, UI.rgb(30, 33, 44) if cutting else UI.rgb(40, 44, 58), border, bw, maxi(2, int(8 * z)))
		var tsz := maxi(1, roundi(_fit_size(info["name"], 15, Data.NW - 14) * z))
		if tsz >= 7:
			UI.text(self, r.position + Vector2(8, 5) * z, info["name"], tsz, UI.rgb(235, 235, 245))
			var ssz := maxi(1, roundi(11 * z))
			if ssz >= 7:
				var boosted: bool = n.boost > 0.0
				UI.text(self, r.position + Vector2(8, 26) * z, "Lv %d/%d  x%.1f" % [n.level, sim.level_cap, n.eff_speed], ssz,
						UI.rgb(255, 215, 110) if boosted else UI.rgb(170, 175, 195))
				UI.text(self, r.position + Vector2(8, 43) * z, g.node_line(n), ssz, UI.rgb(170, 175, 195))
		var frac: float = n.timer / n.need if n.need > 0.0 else 0.0
		if n.type in Data.SOURCES or n.busy != null:
			draw_rect(Rect2(r.position + Vector2(6, Data.NH - 8) * z, Vector2((Data.NW - 12) * z * minf(1.0, frac), maxf(1.0, 4.0 * z))), col)
		if info["inp"]:
			draw_circle(off.call(n.in_port()), port_r, UI.rgb(200, 205, 225))
		if info["out"]:
			draw_circle(off.call(n.out_port()), port_r, col)
	if marquee != null:
		var a: Vector2 = marquee[0]
		var b: Vector2 = marquee[1]
		var mr := Rect2(minf(a.x, b.x) * z + ox, minf(a.y, b.y) * z + oy, absf(b.x - a.x) * z, absf(b.y - a.y) * z)
		draw_rect(mr, Color8(120, 190, 255, 45))
		draw_rect(mr, UI.rgb(150, 220, 255), false, 1.0)
	if g.tool != "":
		var gh := Rect2(Vector2.ZERO, Vector2(Data.NW * z, Data.NH * z))
		gh.position = get_local_mouse_position() - gh.size / 2.0
		UI.box(self, gh, Color(0, 0, 0, 0), UI.c(Data.TYPES[g.tool]["color"]), 2, int(8 * z))
	if g.now_s() - g.zoom_t < 1.5:
		UI.text(self, Vector2(12, size.y - 26), "Zoom %d%%   (0 resets)" % roundi(g.zoom * 100), UI.SZ_MID, UI.rgb(200, 205, 225))
	# right-click menu
	if g.ctx != null:
		var rects := ctx_rects()
		var first: Rect2 = rects[0]["rect"]
		var last: Rect2 = rects[rects.size() - 1]["rect"]
		var outer := Rect2(first.position - Vector2(4, 4), Vector2(200, last.end.y - first.position.y + 8))
		UI.box(self, outer, UI.rgb(26, 29, 40), UI.rgb(110, 120, 150), 1, 8)
		var mp := get_local_mouse_position()
		for r in rects:
			if r["ok"] and r["rect"].has_point(mp):
				UI.box(self, r["rect"], UI.rgb(60, 80, 120), Color(0, 0, 0, 0), 0, 5)
			UI.text(self, r["rect"].position + Vector2(10, 5), r["label"], UI.SZ_SMALL + 1,
					UI.rgb(235, 235, 245) if r["ok"] else UI.rgb(110, 112, 125))
