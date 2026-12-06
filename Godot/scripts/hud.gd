class_name Hud
extends Control
## Things drawn on top of everything: toasts, the sidebar tooltip, the dev-code banner and the dev panel.

var g: Game


func _process(_d: float) -> void:
	queue_redraw()


func dev_panel() -> Rect2:
	var h := 44 + Data.DEV_ROWS.size() * 28 + 90
	return Rect2(size.x - 236, 10, 226, h)


## Only the dev panel catches the mouse; everything else falls through to the canvas and sidebar.
func _has_point(point: Vector2) -> bool:
	return g != null and g.dev and dev_panel().has_point(point)


func _gui_input(event: InputEvent) -> void:
	var mb := event as InputEventMouseButton
	if mb == null or not mb.pressed or mb.button_index != MOUSE_BUTTON_LEFT:
		return
	var p := dev_panel()
	for i in range(Data.DEV_ROWS.size()):
		if Rect2(p.position.x + 8, p.position.y + 44 + i * 28, p.size.x - 16, 24).has_point(mb.position):
			g.dev_do(Data.DEV_ROWS[i][1])


func _draw() -> void:
	var sim := g.sim
	var mouse := get_local_mouse_position()
	var area_cx := UI.SIDE + (size.x - UI.SIDE) / 2.0
	if g.dev:
		var p := dev_panel()
		UI.box(self, p, UI.rgb(46, 30, 36), UI.rgb(230, 90, 90), 2, 8)
		UI.text(self, p.position + Vector2(8, 5), "DEV MODE", UI.SZ_MID, UI.rgb(255, 170, 170))
		UI.text(self, p.position + Vector2(8, 23), "type 215DEVMODE again to exit", UI.SZ_SMALL, UI.rgb(200, 150, 150))
		for i in range(Data.DEV_ROWS.size()):
			var rr := Rect2(p.position.x + 8, p.position.y + 44 + i * 28, p.size.x - 16, 24)
			UI.box(self, rr, UI.rgb(100, 56, 66) if rr.has_point(mouse) else UI.rgb(80, 44, 52), Color(0, 0, 0, 0), 0, 5)
			var key: String = Data.DEV_ROWS[i][1]
			var label: String = "Speed: x%d" % g.dev_speed if key == "speed" else Data.DEV_ROWS[i][0]
			UI.text(self, rr.position + Vector2(8, 4), label, UI.SZ_SMALL, UI.rgb(240, 225, 225))
		var dy := p.position.y + 44 + Data.DEV_ROWS.size() * 28 + 8
		var items_on := 0
		for l in sim.links:
			items_on += l["items"].size()
		var lines := ["FPS %d" % Engine.get_frames_per_second(),
				"Nodes %d   Wires %d" % [sim.nodes.size(), sim.links.size()],
				"Items on wires %d" % items_on,
				"Demand %.2f   Critics %.0f" % [sim.demand, sim.critic],
				"Level cap %d   RB %d" % [sim.level_cap, sim.rb]]
		for i in range(lines.size()):
			UI.text(self, Vector2(p.position.x + 8, dy + i * 16), lines[i], UI.SZ_SMALL, UI.rgb(210, 190, 190))
	if g.hover_type != "" and g.ctx == null and g.overlay == "":
		var t: String = g.hover_type
		var txt: String = Data.TYPES[t]["desc"] if sim.unlocked(t) else "Locked - research %s" % Data.RESEARCH[Data.UNLOCK[t]]["name"]
		var tw := UI.text_w(txt, UI.SZ_SMALL) + 16
		var btn_y: float = g.sidebar.btn[t].position.y
		var tr := Rect2(UI.SIDE + 6, btn_y + 3, tw, 24)
		UI.box(self, tr, UI.rgb(20, 22, 30), UI.rgb(110, 120, 150), 1, 6)
		UI.text(self, tr.position + Vector2(8, 5), txt, UI.SZ_SMALL, UI.rgb(235, 235, 245))
	if g.listening:
		var msg := "Listening for keys...  " + (g.lbuf if g.lbuf != "" else "(type the code, Esc to cancel)")
		var lw := UI.text_w(msg, UI.SZ_FONT) + 28
		var lr := Rect2(area_cx - lw / 2.0, size.y - 16 - 36, lw, 36)
		var pulse := 150 + int(90 * sin(Time.get_ticks_msec() / 180.0))
		UI.box(self, lr, UI.rgb(50, 40, 20), UI.rgb(255, pulse, 60), 2, 8)
		UI.text(self, lr.position + Vector2(14, 8), msg, UI.SZ_FONT, UI.rgb(255, 235, 180))
	for i in range(g.toasts.size()):
		var s: String = g.toasts[i][0]
		var w := UI.text_w(s, UI.SZ_MID) + 24
		var tr2 := Rect2(area_cx - w / 2.0, 14 + i * 36, w, 30)
		UI.box(self, tr2, UI.rgb(40, 52, 80), UI.rgb(110, 140, 200), 2, 8)
		UI.text(self, tr2.position + Vector2(12, 7), s, UI.SZ_MID, UI.rgb(235, 235, 245))
