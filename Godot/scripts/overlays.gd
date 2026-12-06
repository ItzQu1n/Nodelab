class_name Overlays
extends Control
## The big screens that open over the game: Research, Stats (files + all-nodes tree), Crypto Market,
## Overclock Tree, Rebirth, Phone Lab, Settings and Menu. Layout rectangles are worked out every frame
## (like the Python version) and shared by the drawing and the mouse handling.

const SIDE := 200
const NODE_TREE_COLS := [["Data", "ORDER"], ["Parts", "ORDER_PARTS"], ["Phones", "ORDER_PHONE"]]

var g: Game
var res_scroll := 0.0
var stat_scroll := 0.0
var res_clip: ClipView
var nodes_clip: ClipView
var phone_view: PhoneView

# layout (rebuilt every frame)
var panel: Rect2
var res_view: Rect2
var col_w := 0.0
var box_w := 0.0
var max_scroll := 0.0
var res_rects := {}
var m_panel: Rect2
var m_resume: Rect2
var m_full: Rect2
var m_new: Rect2
var s_panel: Rect2
var s_rows: Array = []
var s_reset: Rect2
var s_close: Rect2
var rb_go: Rect2
var rb_rows := {}
var hw_rects := {}
var mk_rows := {}
var mk_sell := {}
var mk_minus := {}
var mk_plus := {}
var mk_all: Rect2
var stat_tabs := {}
var nv_view: Rect2
var nt_items: Array = []     # [kind, Rect2, obj]
var nt_heads: Array = []
var nt_rows: Array = []
var nt_lines: Array = []
var nt_max := 0.0
var lab_view: Rect2
var rx := 0.0
var rw := 0.0
var lab_tabs := {}
var opt_rects := {}
var finish_rects := {}
var row_y0 := 0.0


func _ready() -> void:
	res_clip = ClipView.new()
	res_clip.painter = _paint_research
	add_child(res_clip)
	nodes_clip = ClipView.new()
	nodes_clip.painter = _paint_nodes
	add_child(nodes_clip)
	phone_view = PhoneView.new()
	phone_view.g = g
	add_child(phone_view)


func _has_point(_p: Vector2) -> bool:
	return g != null and g.overlay != ""


func _process(_d: float) -> void:
	_layout()
	res_clip.visible = g.overlay == "res"
	nodes_clip.visible = g.overlay == "stats" and g.stat_tab == "nodes"
	res_clip.position = res_view.position
	res_clip.size = res_view.size
	nodes_clip.position = nv_view.position
	nodes_clip.size = nv_view.size
	phone_view.visible = g.overlay == "lab"
	phone_view.position = lab_view.position + Vector2(2, 2)
	phone_view.size = lab_view.size - Vector2(4, 4)
	queue_redraw()


# ------------------------------------------------------------------ layout
func _layout() -> void:
	var sim := g.sim
	var W := size.x
	var H := size.y
	panel = Rect2(SIDE + 30, 30, W - SIDE - 60, H - 60)
	res_view = Rect2(panel.position.x + 10, panel.position.y + 84, panel.size.x - 20, panel.size.y - 94)
	col_w = minf(270.0, floorf((panel.size.x - 60) / 3.0))
	box_w = col_w - 28
	var max_row := 0.0
	for k in Data.RESEARCH:
		max_row = maxf(max_row, float(Data.RESEARCH[k]["pos"][1]))
	max_scroll = maxf(0.0, floorf(panel.position.y + 90 + max_row * 105 + 72 - (panel.end.y - 12)))
	res_scroll = clampf(res_scroll, 0.0, max_scroll)
	res_rects.clear()
	for k in Data.RESEARCH:
		var p: Array = Data.RESEARCH[k]["pos"]
		res_rects[k] = Rect2(panel.position.x + 30 + p[0] * col_w, panel.position.y + 90 + floorf(p[1] * 105) - res_scroll, box_w, 72)
	# menu / settings / rebirth
	var cx := SIDE + floorf((W - SIDE) / 2.0)
	var cy := floorf(H / 2.0)
	m_panel = Rect2(cx - 200, cy - 290, 400, 580)
	m_resume = Rect2(m_panel.position.x + 30, m_panel.position.y + 64, 340, 40)
	m_full = Rect2(m_panel.position.x + 30, m_panel.position.y + 112, 340, 40)
	m_new = Rect2(m_panel.position.x + 30, m_panel.position.y + 160, 340, 40)
	var sh := 150 + Data.SETTING_ROWS.size() * 46
	s_panel = Rect2(cx - 240, cy - sh / 2.0, 480, sh)
	s_rows.clear()
	for i in range(Data.SETTING_ROWS.size()):
		s_rows.append(Rect2(s_panel.end.x - 190, s_panel.position.y + 70 + i * 46, 170, 34))
	s_reset = Rect2(s_panel.position.x + 24, s_panel.end.y - 56, 190, 36)
	s_close = Rect2(s_panel.end.x - 214, s_panel.end.y - 56, 190, 36)
	rb_go = Rect2(panel.position.x + 20, panel.position.y + 150, 300, 44)
	rb_rows.clear()
	for i in range(Data.REBIRTH_ORDER.size()):
		rb_rows[Data.REBIRTH_ORDER[i]] = Rect2(panel.position.x + 20, panel.position.y + 262 + i * 62, panel.size.x - 40, 54)
	# overclock tree
	hw_rects.clear()
	for k in Data.HW:
		var p2: Array = Data.HW[k]["pos"]
		hw_rects[k] = Rect2(panel.position.x + 30 + p2[0] * col_w, panel.position.y + 104 + floorf(p2[1] * 100), box_w, 76)
	# crypto market
	var mk_row_h := maxf(72.0, minf(84.0, floorf((panel.size.y - 140) / Data.COIN_ORDER.size())))
	mk_rows.clear()
	mk_sell.clear()
	mk_minus.clear()
	mk_plus.clear()
	for i in range(Data.COIN_ORDER.size()):
		var c: String = Data.COIN_ORDER[i]
		var r := Rect2(panel.position.x + 20, panel.position.y + 90 + i * mk_row_h, panel.size.x - 40, mk_row_h - 8)
		mk_rows[c] = r
		mk_sell[c] = Rect2(r.end.x - 118, r.position.y + 6, 108, 30)
		mk_minus[c] = Rect2(r.end.x - 118, r.position.y + 42, 24, 22)
		mk_plus[c] = Rect2(r.end.x - 34, r.position.y + 42, 24, 22)
	mk_all = Rect2(panel.end.x - 190, panel.position.y + 18, 170, 32)
	# stats
	stat_tabs = {"files": Rect2(panel.end.x - 232, panel.position.y + 14, 104, 30),
			"nodes": Rect2(panel.end.x - 120, panel.position.y + 14, 104, 30)}
	nv_view = Rect2(panel.position.x + 10, panel.position.y + 84, panel.size.x - 20, panel.size.y - 94)
	nt_items = []
	nt_heads = []
	nt_rows = []
	nt_lines = []
	nt_max = 0.0
	if g.overlay == "stats" and g.stat_tab == "nodes":
		_layout_node_tree()
	# phone lab
	lab_view = Rect2(panel.position.x + 20, panel.position.y + 80, floorf(panel.size.x * 0.50), panel.size.y - 130)
	rx = lab_view.end.x + 20
	rw = panel.end.x - rx - 16
	lab_tabs.clear()
	for i in range(3):
		lab_tabs[i] = Rect2(rx + i * floorf(rw / 3), panel.position.y + 84, floorf(rw / 3) - 6, 28)
	opt_rects.clear()
	finish_rects.clear()
	row_y0 = panel.position.y + 124
	for ri in range(Data.OPT_ORDER.size()):
		var key: String = Data.OPT_ORDER[ri]
		var n_opts: int = Data.OPTIONS[key].size()
		var bw := floorf((rw - 64) / n_opts)
		for oi in range(n_opts):
			opt_rects["%s:%d" % [key, oi]] = Rect2(rx + 64 + oi * bw, row_y0 + ri * 42, bw - 4, 32)
	for i in range(Data.FINISHES.size()):
		finish_rects[i] = Rect2(rx + 64 + i * 34, row_y0 + 6 * 42, 28, 28)


func _group_list(col: int) -> Array:
	match col:
		0:
			return Data.ORDER
		1:
			return Data.ORDER_PARTS
	return Data.ORDER_PHONE + ["|CPU / GPU"] + Data.ORDER_HW + ["|Crypto"] + Data.ORDER_CRYPTO


func _layout_node_tree() -> void:
	var sim := g.sim
	var ncol_w := floorf((nv_view.size.x - 12) / 3.0)
	var nt_total := 0.0
	var col_names := ["Data", "Parts", "Phones"]
	for ci in range(3):
		var cx := nv_view.position.x + 6 + ci * ncol_w
		var y := nv_view.position.y + 4
		nt_heads.append(["col", Rect2(cx, y, ncol_w - 12, 24), col_names[ci]])
		y += 32
		for t in _group_list(ci):
			if str(t).begins_with("|"):
				var which: Array = Data.ORDER_HW if t == "|CPU / GPU" else Data.ORDER_CRYPTO
				var any := false
				for n in sim.nodes.values():
					if n.type in which:
						any = true
				if any:
					y += 6
					nt_heads.append(["col", Rect2(cx, y, ncol_w - 12, 24), str(t).substr(1)])
					y += 32
				continue
			var group: Array = []
			for n in sim.nodes.values():
				if n.type == t:
					group.append(n)
			if group.is_empty():
				continue
			group.sort_custom(func(a, b): return a.id < b.id)
			var hdr := Rect2(cx, y, ncol_w - 12, 26)
			nt_heads.append(["grp", hdr, t])
			nt_items.append(["grp_up", Rect2(hdr.end.x - 70, hdr.position.y + 2, 68, 22), t])
			y += 30
			var top := y - 4
			for n in group:
				var rr := Rect2(cx + 14, y, ncol_w - 26, 24)
				nt_items.append(["row_go", Rect2(rr.position.x, rr.position.y, 52, rr.size.y), n])
				nt_items.append(["row_up", Rect2(rr.end.x - 104, rr.position.y, 104, rr.size.y), n])
				nt_rows.append([rr, n])
				nt_lines.append(Rect2(cx + 6, rr.get_center().y - 1, 8, 2))
				y += 26
			nt_lines.append(Rect2(cx + 6, top, 2, (y - 26 + 12) - top))
			y += 8
		nt_total = maxf(nt_total, y - nv_view.position.y)
	nt_max = maxf(0.0, nt_total - nv_view.size.y + 6)
	stat_scroll = clampf(stat_scroll, 0.0, nt_max)
	for it in nt_items:
		it[1].position.y -= stat_scroll
	for it in nt_heads:
		it[1].position.y -= stat_scroll
	for it in nt_rows:
		it[0].position.y -= stat_scroll
	for lr in nt_lines:
		lr.position.y -= stat_scroll


# ------------------------------------------------------------------ input
func _gui_input(event: InputEvent) -> void:
	var mb := event as InputEventMouseButton
	if mb == null or not mb.pressed:
		return
	if mb.button_index == MOUSE_BUTTON_WHEEL_UP or mb.button_index == MOUSE_BUTTON_WHEEL_DOWN:
		var dir := -1.0 if mb.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0
		if g.overlay == "res":
			res_scroll += dir * 60.0
		elif g.overlay == "stats" and g.stat_tab == "nodes":
			stat_scroll += dir * 40.0
		return
	if mb.button_index != MOUSE_BUTTON_LEFT:
		return
	var m := mb.position
	match g.overlay:
		"menu":
			_click_menu(m)
		"settings":
			_click_settings(m)
		"rebirth":
			_click_rebirth(m)
		"lab":
			_click_lab(m)
		"hw":
			_click_hw(m)
		"market":
			_click_market(m)
		"stats":
			_click_stats(m)
		"res":
			_click_res(m)


func _click_menu(m: Vector2) -> void:
	if m_resume.has_point(m):
		g.overlay = ""
		g.confirm = false
	elif m_full.has_point(m):
		g.toggle_fullscreen()
	elif m_new.has_point(m):
		if g.confirm:
			g.new_game()
		else:
			g.confirm = true
	elif not m_panel.has_point(m):
		g.overlay = ""
		g.confirm = false


func _click_settings(m: Vector2) -> void:
	var hit := false
	for i in range(Data.SETTING_ROWS.size()):
		if s_rows[i].has_point(m):
			var key: String = Data.SETTING_ROWS[i][0]
			var opts: Array = Data.SETTING_ROWS[i][2]
			if Data.DEFAULT_SETTINGS[key] is bool:
				g.settings.d[key] = not g.settings.d[key]
			else:
				g.settings.d[key] = (int(g.settings.d[key]) + 1) % opts.size()
			g.settings.save()
			hit = true
	if s_reset.has_point(m):
		g.settings.d = Data.DEFAULT_SETTINGS.duplicate()
		g.settings.save()
	elif s_close.has_point(m) or (not hit and not s_panel.has_point(m)):
		g.overlay = ""


func _click_rebirth(m: Vector2) -> void:
	var sim := g.sim
	if rb_go.has_point(m):
		if sim.rebirth_gain >= 1:
			if g.rb_confirm:
				g.do_rebirth()
				g.overlay = ""
				g.rb_confirm = false
			else:
				g.rb_confirm = true
		return
	var hit := false
	for k in rb_rows:
		var rr: Rect2 = rb_rows[k]
		var buy := Rect2(rr.end.x - 150, rr.position.y + 10, 136, 34)
		if buy.has_point(m):
			hit = true
			if not sim.buy_rebirth(k):
				g.toast("Not enough rebirth points" if sim.lvl(k) < int(Data.REBIRTH_UPGRADES[k]["max"]) else "Already at max level")
	if not hit and not panel.has_point(m):
		g.overlay = ""
		g.rb_confirm = false


func _click_lab(m: Vector2) -> void:
	var sim := g.sim
	if lab_view.has_point(m):
		return
	var hit := false
	for i in lab_tabs:
		if lab_tabs[i].has_point(m):
			g.lab_slot = i
			hit = true
	for key_idx in opt_rects:
		if opt_rects[key_idx].has_point(m):
			hit = true
			var bits: PackedStringArray = key_idx.split(":")
			if not sim.set_option(g.lab_slot, bits[0], int(bits[1])):
				g.toast("Needs research: " + Data.RESEARCH[Data.OPT_RESEARCH[key_idx]]["name"])
	for i in finish_rects:
		if finish_rects[i].has_point(m):
			sim.set_option(g.lab_slot, "finish", i)
			hit = true
	if not hit and not panel.has_point(m):
		g.overlay = ""


func _click_hw(m: Vector2) -> void:
	var sim := g.sim
	for k in hw_rects:
		if hw_rects[k].has_point(m):
			if not sim.buy_hw(k):
				var st := sim.hw_state(k)
				g.toast("Already maxed" if st == "max" else ("Needs earlier upgrades first" if st == "locked" else "Need %s" % Rules.money_fmt(sim.hw_cost(k))))
			return
	if not panel.has_point(m):
		g.overlay = ""


func _click_market(m: Vector2) -> void:
	var sim := g.sim
	if mk_all.has_point(m):
		var pay := sim.sell_all()
		g.toast("Sold all coins for %s" % Rules.money_fmt(pay) if pay > 0.0 else "No coins to sell")
		return
	for c in Data.COIN_ORDER:
		if sim.coin_ok(c) and Data.COINS[c]["vol"] != 0.0:
			if mk_minus[c].has_point(m):
				sim.rules[c] = maxi(80, int(sim.rules.get(c, 130)) - 5)
			elif mk_plus[c].has_point(m):
				sim.rules[c] = mini(400, int(sim.rules.get(c, 130)) + 5)
	for c in mk_sell:
		if mk_sell[c].has_point(m) and sim.coin_ok(c):
			var pay2 := sim.sell_all(c)
			g.toast("Sold %s for %s" % [Data.COINS[c]["name"], Rules.money_fmt(pay2)] if pay2 > 0.0 else "No %s to sell" % Data.COINS[c]["name"])
	if not panel.has_point(m):
		g.overlay = ""


func _click_stats(m: Vector2) -> void:
	var hit := false
	for tn in stat_tabs:
		if stat_tabs[tn].has_point(m):
			g.stat_tab = tn
			stat_scroll = 0.0
			hit = true
	if g.stat_tab == "nodes" and nv_view.has_point(m):
		for it in nt_items:
			if not it[1].has_point(m):
				continue
			hit = true
			match it[0]:
				"row_up":
					g.upgrade_node_toast(it[2])
				"row_go":
					g.go_to_node(it[2])
				"grp_up":
					g.upgrade_group(it[2])
			break
	if not hit and not panel.has_point(m):
		g.overlay = ""


func _click_res(m: Vector2) -> void:
	var hit := false
	for k in res_rects:
		if res_rects[k].has_point(m) and res_view.has_point(m):
			g.sim.buy_research(k)
			hit = true
	if not hit and not panel.has_point(m):
		g.overlay = ""


# ------------------------------------------------------------------ drawing
func _veil(r: Rect2) -> void:
	draw_rect(r, Color(0, 0, 0, 150.0 / 255.0))


func _panel(r: Rect2) -> void:
	UI.box(self, r, UI.rgb(30, 33, 45), UI.rgb(90, 100, 130), 2, 10)


func _title(t: String, sub: String) -> void:
	UI.text(self, panel.position + Vector2(20, 10), t, 28, UI.rgb(235, 235, 245))
	UI.text(self, panel.position + Vector2(20, 50), sub, UI.SZ_MID, UI.rgb(130, 200, 255))


func _scrollbar(track_top: float, view_h: float, mx: float, scroll: float) -> void:
	if mx <= 0.0:
		return
	var track := Rect2(panel.end.x - 12, track_top, 6, view_h)
	UI.box(self, track, UI.rgb(50, 54, 70), Color(0, 0, 0, 0), 0, 3)
	var th := maxf(30.0, floorf(track.size.y * view_h / (view_h + mx)))
	var ty := track.position.y + floorf((track.size.y - th) * scroll / mx)
	UI.box(self, Rect2(track.position.x, ty, 6, th), UI.rgb(130, 140, 170), Color(0, 0, 0, 0), 0, 3)


func _draw() -> void:
	var sim := g.sim
	var W := size.x
	var H := size.y
	var mouse := get_local_mouse_position()
	match g.overlay:
		"res":
			_veil(Rect2(SIDE, 0, W - SIDE, H))
			_panel(panel)
			_title("Research", "%d RP  -  earn RP with Research Lab nodes  -  scroll for more  -  R / Esc close" % int(sim.rp))
			_scrollbar(res_view.position.y, res_view.size.y, max_scroll, res_scroll)
		"stats":
			_veil(Rect2(SIDE, 0, W - SIDE, H))
			_panel(panel)
			if g.stat_tab == "files":
				_title("Stats", "Bigger files upload slower but pay more  -  I / Esc / click outside to close")
				_draw_stats_files()
			else:
				_title("Stats", "Click a price to upgrade a node  -  click #id to jump to it  -  scroll  -  N / Esc close")
				if sim.nodes.is_empty():
					UI.text(self, nv_view.position + Vector2(12, 12), "No nodes yet. Place some from the sidebar.", UI.SZ_FONT, UI.rgb(170, 175, 195))
				_scrollbar(nv_view.position.y, nv_view.size.y, nt_max, stat_scroll)
			for tn in stat_tabs:
				var tr: Rect2 = stat_tabs[tn]
				UI.box(self, tr, UI.rgb(80, 95, 140) if tn == g.stat_tab else UI.rgb(45, 50, 68), Color(0, 0, 0, 0), 0, 6)
				UI.text(self, tr.position + Vector2(12, 7), "Files" if tn == "files" else "Nodes (N)", UI.SZ_MID, UI.rgb(235, 235, 245))
		"hw":
			_veil(Rect2(SIDE, 0, W - SIDE, H))
			_panel(panel)
			_title("Overclock Tree", "%s  -  upgrades apply to every CPU, GPU and Miner  -  click to buy  -  H / Esc close" % Rules.money_fmt(sim.money))
			_draw_hw()
		"market":
			_veil(Rect2(SIDE, 0, W - SIDE, H))
			_panel(panel)
			var bk: Array = sim.by_kind["crypto"]
			_title("Crypto Market", "Coins sold: %d   Earned: %s   -   C / Esc / click outside to close" % [bk[0], Rules.money_fmt(bk[1])])
			_draw_market(mouse)
		"rebirth":
			_veil(Rect2(SIDE, 0, W - SIDE, H))
			_panel(panel)
			_title("Rebirth", "Reset your run for permanent bonuses  -  B / Esc to close")
			_draw_rebirth()
		"lab":
			_veil(Rect2(SIDE, 0, W - SIDE, H))
			_panel(panel)
			_title("Phone Lab", "Design your phone  -  1/2/3: design  -  E: exploded view  -  L / Esc: close")
			_draw_lab()
		"settings":
			_veil(Rect2(0, 0, W, H))
			_panel(s_panel)
			UI.text(self, s_panel.position + Vector2(24, 12), "Settings", 28, UI.rgb(235, 235, 245))
			for i in range(Data.SETTING_ROWS.size()):
				var row: Array = Data.SETTING_ROWS[i]
				var rr: Rect2 = s_rows[i]
				UI.text(self, Vector2(s_panel.position.x + 24, rr.position.y + 8), row[1], UI.SZ_FONT, UI.rgb(225, 225, 235))
				UI.box(self, rr, UI.rgb(60, 70, 110), Color(0, 0, 0, 0), 0, 6)
				var opts: Array = row[2]
				UI.text(self, rr.position + Vector2(14, 8), str(opts[int(g.settings.d[row[0]])]), UI.SZ_FONT, UI.rgb(240, 240, 245))
			UI.box(self, s_reset, UI.rgb(80, 60, 60), Color(0, 0, 0, 0), 0, 8)
			UI.text(self, s_reset.position + Vector2(14, 9), "Reset settings", UI.SZ_FONT, UI.rgb(240, 240, 245))
			UI.box(self, s_close, UI.rgb(70, 120, 80), Color(0, 0, 0, 0), 0, 8)
			UI.text(self, s_close.position + Vector2(14, 9), "Close", UI.SZ_FONT, UI.rgb(240, 240, 245))
		"menu":
			_veil(Rect2(0, 0, W, H))
			_panel(m_panel)
			UI.text(self, m_panel.position + Vector2(30, 10), "Menu", 28, UI.rgb(235, 235, 245))
			for e in [[m_resume, "Resume", UI.rgb(70, 110, 80)], [m_full, "Fullscreen on/off (F11)", UI.rgb(60, 70, 105)],
					[m_new, "Click again to wipe your save" if g.confirm else "Start a new game", UI.rgb(150, 60, 60) if g.confirm else UI.rgb(80, 60, 60)]]:
				UI.box(self, e[0], e[2], Color(0, 0, 0, 0), 0, 8)
				UI.text(self, e[0].position + Vector2(14, 10), e[1], UI.SZ_FONT, UI.rgb(240, 240, 245))
			UI.text(self, m_panel.position + Vector2(30, 218), "Controls", UI.SZ_MID, UI.rgb(200, 205, 225))
			var lines := ["Drag port to port: link nodes", "Right-click: menu (cut, copy, paste, delete)",
					"Alt or Shift + drag: select several nodes", "Ctrl+C / X / V, Delete, Ctrl+A",
					"Drag empty space or WASD: pan", "U: upgrade   T: change node mode",
					"R: research   I: stats   B: rebirth", "L: Phone Lab   O: settings",
					"M: menu   F11: fullscreen", "Esc: cancel placing, close, deselect",
					"F: flip node direction   N: all nodes", "Mouse wheel: zoom   0: reset zoom",
					"C: crypto market   H: overclock tree"]
			for i in range(lines.size()):
				UI.text(self, m_panel.position + Vector2(30, 246 + i * 19), lines[i], UI.SZ_SMALL, UI.rgb(160, 165, 185))
			UI.text(self, Vector2(m_panel.position.x + 30, m_panel.end.y - 26), "NodeLab Godot port - stage 4", UI.SZ_SMALL, UI.rgb(120, 125, 145))


func _draw_stats_files() -> void:
	var sim := g.sim
	var rows: Array = []
	for k in Data.KINDS:
		rows.append([k, Data.KINDS[k]["name"], Data.KINDS[k]["color"], "size %s   base $%d" % [String.num(Data.KINDS[k]["size"]), int(Data.KINDS[k]["value"])]])
	rows.append(["archive", "Archive", [255, 215, 120], "4 files packed: +25% value"])
	rows.append(["phone", "Phone", [255, 255, 255], "your designs, tested +50%"])
	for i in range(rows.size()):
		var y: float = panel.position.y + 100 + i * 46
		var row: Array = rows[i]
		var bk: Array = sim.by_kind.get(row[0], [0, 0.0])
		draw_circle(Vector2(panel.position.x + 40, y + 12), 10, UI.c(row[2]))
		UI.text(self, Vector2(panel.position.x + 64, y), row[1], UI.SZ_FONT, UI.rgb(235, 235, 245))
		UI.text(self, Vector2(panel.position.x + 64, y + 22), row[3], UI.SZ_SMALL, UI.rgb(170, 175, 195))
		UI.text(self, Vector2(panel.position.x + 300, y + 4), "%d %s" % [bk[0], "sold" if row[0] == "phone" else "uploaded"], UI.SZ_FONT, UI.rgb(235, 235, 245))
		UI.text(self, Vector2(panel.position.x + 520, y + 4), "%s earned" % Rules.money_fmt(bk[1]), UI.SZ_FONT, UI.rgb(120, 255, 150))
	var mix: Dictionary = Data.WEIGHTS_BETTER if sim.research.has("sources") else Data.WEIGHTS
	var tot := 0.0
	for k in mix:
		tot += float(mix[k])
	var parts: Array = []
	for k in mix:
		parts.append("%s %d%%" % [Data.KINDS[k]["name"], roundi(100.0 * mix[k] / tot)])
	var base := panel.position
	UI.text(self, base + Vector2(20, 438), "Download mix: " + "  ".join(parts), UI.SZ_SMALL, UI.rgb(160, 165, 185))
	UI.text(self, base + Vector2(20, 458), "Tip: Compressors halve size, so big files upload twice as fast.", UI.SZ_SMALL, UI.rgb(160, 165, 185))
	UI.text(self, base + Vector2(20, 480), "Parts spent so far: %s" % Rules.money_fmt(sim.parts_spent), UI.SZ_SMALL, UI.rgb(240, 190, 140))
	UI.text(self, base + Vector2(20, 502), "Phone market: demand %d%%, critics %d/100, %d phones sold" % [roundi(sim.demand * 100.0), roundi(sim.critic), sim.phones_sold], UI.SZ_SMALL, UI.rgb(200, 200, 230))
	var shown: Array = sim.reviews.slice(maxi(0, sim.reviews.size() - 2))
	shown.reverse()
	for j in range(shown.size()):
		UI.text(self, base + Vector2(20, 524 + j * 18), "%s %d/10 - %s" % [shown[j][0], shown[j][1], shown[j][2]], UI.SZ_SMALL, UI.rgb(170, 175, 195))
	UI.text(self, base + Vector2(20, 564), "Rebirths: %d    Earned this run: %s    Lifetime: %s" % [sim.rebirths, Rules.money_fmt(sim.total), Rules.money_fmt(sim.lifetime + sim.total)], UI.SZ_SMALL, UI.rgb(200, 190, 150))


func _draw_hw() -> void:
	var sim := g.sim
	var cols := ["CPU", "GPU", "Mining"]
	for ci in range(cols.size()):
		UI.text(self, Vector2(panel.position.x + 30 + ci * col_w + 4, panel.position.y + 76), cols[ci], UI.SZ_FONT, UI.rgb(200, 205, 225))
	var line_col := UI.rgb(90, 100, 130)
	for k in hw_rects:
		var rr: Rect2 = hw_rects[k]
		for req in Data.HW[k]["req"]:
			var qr: Rect2 = hw_rects[req[0]]
			if is_equal_approx(qr.position.x, rr.position.x):
				draw_line(Vector2(qr.get_center().x, qr.end.y), Vector2(rr.get_center().x, rr.position.y), line_col, 3.0)
			else:
				var pa := Vector2(qr.end.x, qr.get_center().y) if rr.position.x > qr.position.x else Vector2(qr.position.x, qr.get_center().y)
				var pb := Vector2(rr.position.x, rr.get_center().y) if rr.position.x > qr.position.x else Vector2(rr.end.x, rr.get_center().y)
				var mx := (pa.x + pb.x) / 2.0
				draw_polyline(PackedVector2Array([pa, Vector2(mx, pa.y), Vector2(mx, pb.y), pb]), line_col, 3.0)
	for k in hw_rects:
		var rr: Rect2 = hw_rects[k]
		var d: Dictionary = Data.HW[k]
		var lv := sim.hw_lvl(k)
		var st := sim.hw_state(k)
		var col: Color = {"max": UI.rgb(90, 230, 255), "ready": UI.rgb(255, 200, 80), "poor": UI.rgb(110, 120, 150), "locked": UI.rgb(60, 64, 80)}[st]
		if lv > 0 and st != "max" and st != "locked":
			col = UI.rgb(90, 200, 140)
		UI.box(self, rr, UI.rgb(44, 48, 64), col, 3, 8)
		var dim := UI.rgb(235, 235, 245) if st != "locked" else UI.rgb(120, 120, 135)
		UI.text(self, rr.position + Vector2(10, 6), d["name"], UI.SZ_FONT, dim)
		UI.text_r(self, rr.end.x - 10, rr.position.y + 10, "Lv %d/%d" % [lv, d["max"]], UI.SZ_SMALL, col if lv > 0 else UI.rgb(150, 155, 175))
		UI.text(self, rr.position + Vector2(10, 29), d["desc"], UI.SZ_SMALL, UI.rgb(170, 175, 195))
		var last := ""
		if st == "max":
			last = "MAX  " + Rules.hw_fx(k, lv)
		elif st == "locked":
			var r0: Array = d["req"][0]
			last = "Needs %s %d%s" % [Data.HW[r0[0]]["name"], r0[1], "..." if d["req"].size() > 1 else ""]
		else:
			last = "%s   next: %s" % [Rules.money_fmt(sim.hw_cost(k)), Rules.hw_fx(k, lv + 1)]
		UI.text(self, rr.position + Vector2(10, 50), last, UI.SZ_SMALL, col if st != "locked" else UI.rgb(120, 120, 135))


func _draw_market(mouse: Vector2) -> void:
	var sim := g.sim
	var held_total := 0.0
	for c in Data.COIN_ORDER:
		held_total += sim.held(c) * sim.market[c]["price"]
	UI.box(self, mk_all, UI.rgb(70, 110, 70) if held_total > 0.0 else UI.rgb(50, 54, 70), Color(0, 0, 0, 0), 0, 8)
	UI.text(self, mk_all.position + Vector2(14, 8), "Sell everything", UI.SZ_MID, UI.rgb(235, 235, 245))
	for c in mk_rows:
		var r: Rect2 = mk_rows[c]
		var cd: Dictionary = Data.COINS[c]
		var m: Dictionary = sim.market[c]
		var ok := sim.coin_ok(c)
		var ccol := UI.c(cd["color"])
		UI.box(self, r, UI.rgb(40, 44, 60) if ok else UI.rgb(34, 37, 48), ccol if ok else UI.rgb(60, 64, 80), 2, 8)
		var dimc := UI.rgb(235, 235, 245) if ok else UI.rgb(110, 112, 125)
		draw_circle(Vector2(r.position.x + 22, r.position.y + 22), 10, ccol if ok else UI.rgb(70, 72, 85))
		UI.text(self, r.position + Vector2(40, 6), "%s (%s)" % [cd["name"], cd["sym"]], UI.SZ_FONT, dimc)
		var sub := ""
		if ok:
			sub = "%d hash per coin" % cd["hashes"] if int(cd["hashes"]) == 1 else "%d hashes per coin" % cd["hashes"]
		else:
			sub = "Needs %s research" % Data.RESEARCH[cd["need"] if cd["need"] != null else "crypto"]["name"]
		UI.text(self, r.position + Vector2(40, 30), sub, UI.SZ_SMALL, UI.rgb(150, 155, 175))
		var ch := Rect2(r.position.x + 235, r.position.y + 8, maxf(80.0, r.size.x - 235 - 255), r.size.y - 16)
		UI.box(self, ch, UI.rgb(28, 31, 42), Color(0, 0, 0, 0), 0, 4)
		if not ok:
			continue
		var hist: Array = m["hist"].slice(maxi(0, m["hist"].size() - 90))
		hist.append(m["price"])
		var base_p: float = cd["price"]
		var lo := minf(float(hist.min()), base_p * 0.75) * 0.95
		var hi := maxf(float(hist.max()), base_p * 1.25) * 1.05
		var ybase := ch.end.y - 2 - (base_p - lo) / (hi - lo) * (ch.size.y - 4)
		draw_line(Vector2(ch.position.x + 2, ybase), Vector2(ch.end.x - 2, ybase), UI.rgb(70, 76, 100), 1.0)
		if hist.size() >= 2:
			var pts := PackedVector2Array()
			for i in range(hist.size()):
				var v: float = clampf(hist[i], lo, hi)
				pts.append(Vector2(ch.position.x + 2 + i * (ch.size.x - 4) / (hist.size() - 1), ch.end.y - 2 - (v - lo) / (hi - lo) * (ch.size.y - 4)))
			draw_polyline(pts, ccol, 2.0, true)
		var ratio: float = m["price"] / base_p
		var rc := UI.rgb(120, 230, 140) if ratio >= 1.02 else (UI.rgb(240, 120, 120) if ratio <= 0.98 else UI.rgb(200, 205, 220))
		UI.text(self, Vector2(ch.end.x + 12, r.position.y + 6), "$%.2f" % m["price"], UI.SZ_FONT, rc)
		UI.text(self, Vector2(ch.end.x + 12, r.position.y + 28), "%+d%% vs normal" % roundi((ratio - 1.0) * 100.0), UI.SZ_SMALL, rc)
		var cnt_h := sim.held(c)
		UI.text(self, Vector2(ch.end.x + 12, r.position.y + 46), "Held %d  ($%d)" % [cnt_h, int(cnt_h * m["price"] * sim.coin_mult)], UI.SZ_SMALL, UI.rgb(200, 205, 220))
		var mn: Rect2 = mk_minus[c]
		var pl: Rect2 = mk_plus[c]
		if cd["vol"] != 0.0:
			for e in [[mn, "-"], [pl, "+"]]:
				UI.box(self, e[0], UI.rgb(62, 68, 96), Color(0, 0, 0, 0), 0, 5)
				UI.text(self, e[0].position + Vector2(8, 3), e[1], UI.SZ_MID, UI.rgb(235, 235, 245))
			UI.text_c(self, (mn.end.x + pl.position.x) / 2.0, mn.position.y + 4, "Auto %d%%" % int(sim.rules.get(c, 130)), UI.SZ_SMALL, UI.rgb(200, 205, 220))
		else:
			UI.text(self, mn.position + Vector2(6, 4), "Auto: any price", UI.SZ_SMALL, UI.rgb(150, 155, 175))
		var sb: Rect2 = mk_sell[c]
		UI.box(self, sb, UI.rgb(70, 130, 90) if cnt_h > 0 else UI.rgb(54, 57, 70), Color(0, 0, 0, 0), 0, 6)
		UI.text_c(self, sb.get_center().x, sb.position.y + 7, "Sell all", UI.SZ_MID, UI.rgb(235, 235, 245) if cnt_h > 0 else UI.rgb(140, 142, 155))
	UI.text(self, Vector2(panel.position.x + 20, panel.end.y - 26), "Thin line = normal price. Auto Sellers sell a coin once its price reaches the % you set (- / +).", UI.SZ_SMALL, UI.rgb(160, 165, 185))


func _draw_rebirth() -> void:
	var sim := g.sim
	var gain := sim.rebirth_gain
	UI.text(self, panel.position + Vector2(20, 88), "Rebirths: %d      Rebirth points: %d      Earned this run: %s" % [sim.rebirths, sim.rb, Rules.money_fmt(sim.total)], UI.SZ_FONT, UI.rgb(235, 235, 245))
	var nxt: float = Data.REBIRTH_BASE * pow(gain + 1, 2)
	var cur: float = Data.REBIRTH_BASE * pow(gain, 2)
	var frac := clampf((sim.total - cur) / (nxt - cur), 0.0, 1.0)
	UI.box(self, Rect2(panel.position.x + 20, panel.position.y + 122, panel.size.x - 40, 10), UI.rgb(50, 54, 70), Color(0, 0, 0, 0), 0, 5)
	UI.box(self, Rect2(panel.position.x + 20, panel.position.y + 122, (panel.size.x - 40) * frac, 10), UI.rgb(255, 200, 80), Color(0, 0, 0, 0), 0, 5)
	UI.text(self, panel.position + Vector2(340, 166), "Next rebirth point at %s earned this run" % Rules.money_fmt(nxt), UI.SZ_SMALL, UI.rgb(160, 165, 185))
	var lbl := ""
	if gain >= 1:
		UI.box(self, rb_go, UI.rgb(150, 60, 60) if g.rb_confirm else UI.rgb(70, 120, 80), Color(0, 0, 0, 0), 0, 8)
		lbl = "Click again to confirm" if g.rb_confirm else "Rebirth now: +%d points" % gain
	else:
		UI.box(self, rb_go, UI.rgb(55, 58, 70), Color(0, 0, 0, 0), 0, 8)
		lbl = "Earn %s to unlock" % Rules.money_fmt(Data.REBIRTH_BASE)
	UI.text(self, rb_go.position + Vector2(14, 12), lbl, UI.SZ_FONT, UI.rgb(240, 240, 245))
	UI.text(self, panel.position + Vector2(20, 210), "Resets: money, nodes, wires, research, market.   Keeps: designs, stats, bonuses.", UI.SZ_SMALL, UI.rgb(170, 175, 195))
	UI.text(self, panel.position + Vector2(20, 230), "Each rebirth also gives +5% money. Upgrades cost 1, 2, 3... points per level.", UI.SZ_SMALL, UI.rgb(170, 175, 195))
	for k in rb_rows:
		var rr: Rect2 = rb_rows[k]
		var u: Dictionary = Data.REBIRTH_UPGRADES[k]
		var lv := sim.lvl(k)
		UI.box(self, rr, UI.rgb(44, 48, 64), UI.rgb(100, 110, 140), 2, 8)
		UI.text(self, rr.position + Vector2(12, 6), "%s   Lv %d/%d" % [u["name"], lv, u["max"]], UI.SZ_FONT, UI.rgb(235, 235, 245))
		UI.text(self, rr.position + Vector2(12, 30), u["desc"], UI.SZ_SMALL, UI.rgb(170, 175, 195))
		var buy := Rect2(rr.end.x - 150, rr.position.y + 10, 136, 34)
		var can := lv < int(u["max"]) and sim.rb >= lv + 1
		UI.box(self, buy, UI.rgb(70, 120, 80) if can else UI.rgb(60, 62, 74), Color(0, 0, 0, 0), 0, 6)
		UI.text(self, buy.position + Vector2(14, 9), "MAX" if lv >= int(u["max"]) else "Buy: %d RB" % (lv + 1), UI.SZ_SMALL, UI.rgb(235, 235, 245))


func _wrap(text: String, width: float, size: int) -> Array:
	var lines: Array = []
	var cur := ""
	for word in text.split(" "):
		var trial := word if cur == "" else cur + " " + word
		if UI.text_w(trial, size) > width and cur != "":
			lines.append(cur)
			cur = word
		else:
			cur = trial
	if cur != "":
		lines.append(cur)
	return lines


func _draw_lab() -> void:
	var sim := g.sim
	var d: Dictionary = sim.designs[g.lab_slot]
	var st := Rules.design_stats(d)
	UI.box(self, lab_view, UI.rgb(22, 26, 38), UI.rgb(70, 78, 105), 2, 10)
	UI.text(self, Vector2(lab_view.position.x + 4, lab_view.end.y + 8), "Drag to rotate   -   wheel: zoom   -   E: exploded view", UI.SZ_SMALL, UI.rgb(150, 155, 175))
	for i in lab_tabs:
		var rr: Rect2 = lab_tabs[i]
		UI.box(self, rr, UI.rgb(80, 95, 140) if i == g.lab_slot else UI.rgb(45, 50, 68), Color(0, 0, 0, 0), 0, 6)
		UI.text(self, rr.position + Vector2(10, 6), "Design " + Data.DESIGN_NAMES[i], UI.SZ_MID, UI.rgb(235, 235, 245))
	var labels := {"chip": "Chip", "screen": "Screen", "battery": "Battery", "case": "Case", "camera": "Camera", "speaker": "Speaker"}
	for ri in range(Data.OPT_ORDER.size()):
		var key: String = Data.OPT_ORDER[ri]
		UI.text(self, Vector2(rx, row_y0 + ri * 42 + 9), labels[key], UI.SZ_SMALL, UI.rgb(200, 205, 220))
		for oi in range(Data.OPTIONS[key].size()):
			var opt: Array = Data.OPTIONS[key][oi]
			var rr: Rect2 = opt_rects["%s:%d" % [key, oi]]
			var okopt := sim.option_ok(key, oi)
			var chosen: bool = int(d[key]) == oi
			UI.box(self, rr, UI.rgb(70, 130, 90) if chosen else (UI.rgb(52, 56, 74) if okopt else UI.rgb(38, 40, 50)),
					UI.rgb(150, 230, 170) if chosen else Color(0, 0, 0, 0), 2 if chosen else 0, 6)
			UI.text(self, rr.position + Vector2(6, 8), str(opt[0]), UI.SZ_SMALL, UI.rgb(235, 235, 245) if okopt else UI.rgb(110, 110, 122))
	UI.text(self, Vector2(rx, row_y0 + 6 * 42 + 8), "Finish", UI.SZ_SMALL, UI.rgb(200, 205, 220))
	for i in finish_rects:
		var rr: Rect2 = finish_rects[i]
		draw_circle(rr.get_center(), 13, UI.c(Data.FINISHES[i][1]))
		if int(d["finish"]) == i:
			draw_arc(rr.get_center(), 15, 0, TAU, 32, Color.WHITE, 2.0)
		if sim.trend == i:
			draw_circle(Vector2(rr.end.x - 2, rr.position.y + 2), 4, UI.rgb(255, 215, 90))
	var yy := row_y0 + 6 * 42 + 44
	var parts: Array = []
	for k in st["needs"]:
		parts.append("%dx %s" % [st["needs"][k], k] if int(st["needs"][k]) > 1 else k)
	var lines: Array = [
		["Needs: " + ", ".join(parts), UI.rgb(200, 205, 220)],
		["Parts cost $%d (incl. $%d materials)" % [st["cost"], st["extra"]], UI.rgb(240, 190, 140)],
		["Value $%d   tested $%d" % [st["value"], int(st["value"] * 1.5)], UI.rgb(120, 255, 150)],
		["Critic quality %d   tested %d" % [st["q"], mini(100, st["q"] + 30)], UI.rgb(150, 200, 255)],
		["Build time %ss   Trend: %s +8%%" % [String.num(st["time"]), Data.FINISHES[sim.trend][0]], UI.rgb(200, 200, 215)]]
	if not sim.design_ok(d):
		lines.append(["Uses locked options: research them to build this", UI.rgb(255, 170, 90)])
	for ln in lines:
		for piece in _wrap(ln[0], rw, UI.SZ_SMALL):
			UI.text(self, Vector2(rx, yy), piece, UI.SZ_SMALL, ln[1])
			yy += 17
		yy += 3


# ------------------------------------------------------------------ scrolling content (painted into clipped child controls)
func _paint_research(ci: CanvasItem) -> void:
	var sim := g.sim
	ci.draw_set_transform(-res_view.position)
	var line_col := UI.rgb(90, 100, 130)
	for k in res_rects:
		var rr: Rect2 = res_rects[k]
		for q in Data.RESEARCH[k]["req"]:
			var qr: Rect2 = res_rects[q]
			if is_equal_approx(qr.position.x, rr.position.x):
				ci.draw_line(Vector2(qr.get_center().x, qr.end.y), Vector2(rr.get_center().x, rr.position.y), line_col, 3.0)
			else:
				var right := rr.position.x > qr.position.x
				var pa := Vector2(qr.end.x, qr.get_center().y) if right else Vector2(qr.position.x, qr.get_center().y)
				var pb := Vector2(rr.position.x, rr.get_center().y) if right else Vector2(rr.end.x, rr.get_center().y)
				var mx := (pa.x + pb.x) / 2.0
				ci.draw_polyline(PackedVector2Array([pa, Vector2(mx, pa.y), Vector2(mx, pb.y), pb]), line_col, 3.0)
	for k in res_rects:
		var rr: Rect2 = res_rects[k]
		var st := sim.research_state(k)
		var col: Color = {"owned": UI.rgb(90, 200, 140), "ready": UI.rgb(255, 200, 80), "poor": UI.rgb(110, 120, 150),
				"locked": UI.rgb(60, 64, 80), "soon": UI.rgb(60, 64, 80)}[st]
		var dim := UI.rgb(235, 235, 245) if st in ["owned", "ready", "poor"] else UI.rgb(120, 120, 135)
		UI.box(ci, rr, UI.rgb(44, 48, 64), col, 3, 8)
		UI.text(ci, rr.position + Vector2(10, 6), Data.RESEARCH[k]["name"], UI.SZ_FONT, dim)
		UI.text(ci, rr.position + Vector2(10, 30), Data.RESEARCH[k]["desc"], UI.SZ_SMALL, UI.rgb(170, 175, 195))
		var label := "%d RP" % int(Data.RESEARCH[k]["cost"])
		match st:
			"owned":
				label = "Researched"
			"soon":
				label = "Coming soon"
			"locked":
				label = "Needs earlier research"
		UI.text(ci, rr.position + Vector2(10, 49), label, UI.SZ_SMALL, col)


func _paint_nodes(ci: CanvasItem) -> void:
	var sim := g.sim
	var mouse := get_local_mouse_position()
	ci.draw_set_transform(-nv_view.position)
	for lr in nt_lines:
		ci.draw_rect(lr, UI.rgb(70, 78, 105))
	for h in nt_heads:
		var hr: Rect2 = h[1]
		if h[0] == "col":
			UI.text(ci, hr.position, h[2], UI.SZ_FONT, UI.rgb(235, 235, 245))
			ci.draw_line(Vector2(hr.position.x, hr.end.y), Vector2(hr.end.x, hr.end.y), UI.rgb(90, 100, 130), 2.0)
		else:
			var cnt_n := 0
			for n in sim.nodes.values():
				if n.type == h[2]:
					cnt_n += 1
			ci.draw_circle(Vector2(hr.position.x + 7, hr.get_center().y), 6, UI.c(Data.TYPES[h[2]]["color"]))
			UI.text(ci, hr.position + Vector2(20, 4), "%s  x%d" % [Data.TYPES[h[2]]["name"], cnt_n], UI.SZ_MID, UI.rgb(235, 235, 245))
	for e in nt_rows:
		var rr: Rect2 = e[0]
		var n: NodeModel = e[1]
		UI.box(ci, rr, UI.rgb(44, 48, 64), Color(0, 0, 0, 0), 0, 5)
		UI.text(ci, rr.position + Vector2(24, 5), "#%d" % n.id, UI.SZ_SMALL, UI.rgb(200, 205, 225))
		UI.text(ci, rr.position + Vector2(58, 5), "Lv %d/%d" % [n.level, sim.level_cap], UI.SZ_SMALL, UI.rgb(170, 175, 195))
		ci.draw_circle(Vector2(rr.position.x + 12, rr.get_center().y), 5, UI.c(Data.TYPES[n.type]["color"]))
	for it in nt_items:
		var rr: Rect2 = it[1]
		var hot := rr.has_point(mouse) and nv_view.has_point(mouse)
		match it[0]:
			"row_go":
				if hot:
					UI.box(ci, rr, Color(0, 0, 0, 0), UI.rgb(70, 84, 120), 2, 5)
			"row_up":
				var n: NodeModel = it[2]
				var at_cap := n.level >= sim.level_cap
				var can := not at_cap and sim.money >= sim.upgrade_cost(n)
				UI.box(ci, rr.grow(-2), UI.rgb(70, 130, 90) if can else UI.rgb(54, 57, 70), UI.rgb(170, 235, 190) if (hot and can) else (UI.rgb(110, 115, 135) if hot else Color(0, 0, 0, 0)), 2 if hot else 0, 5)
				var txt := "MAX" if at_cap else "Up %s" % Rules.money_fmt(sim.upgrade_cost(n))
				UI.text(ci, rr.position + Vector2(10, 5), txt, UI.SZ_SMALL, UI.rgb(235, 235, 245) if can else UI.rgb(150, 152, 165))
			_:
				UI.box(ci, rr, UI.rgb(60, 100, 85) if hot else UI.rgb(50, 82, 72), Color(0, 0, 0, 0), 0, 5)
				UI.text(ci, rr.position + Vector2(14, 4), "All +1", UI.SZ_SMALL, UI.rgb(235, 235, 245))
