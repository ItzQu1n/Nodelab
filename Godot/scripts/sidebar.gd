class_name Sidebar
extends Control
## The left panel: money, tabs, node palette, upgrade/mode/flip buttons and the menu buttons.

const SIDE := 200
const TAB_LABELS := {"data": "Data", "parts": "Parts", "phone": "Phones", "hw": "CPU / GPU", "crypto": "Crypto"}

var g: Game
var tab_rects := {}
var btn := {}
var up_btn: Rect2
var mode_btn: Rect2
var flip_btn: Rect2
var res_btn: Rect2
var stats_btn: Rect2
var rb_btn: Rect2
var menu_btn: Rect2
var set_btn: Rect2
var lab_btn: Rect2


func _ready() -> void:
	var rows := [["data", "parts", "phone"], ["hw", "crypto"]]
	for row in range(rows.size()):
		var names: Array = rows[row]
		var tw := (SIDE - 12 - 4 * (names.size() - 1)) / names.size()
		for i in range(names.size()):
			tab_rects[names[i]] = Rect2(6 + i * (tw + 4), 62 + row * 28, tw, 24)
	for key in Data.TAB_LISTS:
		var lst: Array = Data.TAB_LISTS[key]
		for i in range(lst.size()):
			btn[lst[i]] = Rect2(10, 118 + i * 30, SIDE - 20, 28)
	var half := (SIDE - 26) / 2
	up_btn = Rect2(10, 452, SIDE - 20, 30)
	mode_btn = Rect2(10, 486, SIDE - 20, 30)
	flip_btn = Rect2(10, 520, SIDE - 20, 28)
	res_btn = Rect2(10, 554, SIDE - 20, 32)
	stats_btn = Rect2(10, 592, half, 26)
	rb_btn = Rect2(16 + half, 592, half, 26)
	menu_btn = Rect2(10, 622, half, 26)
	set_btn = Rect2(16 + half, 622, half, 26)
	lab_btn = Rect2(10, 400, SIDE - 20, 30)


func _process(_d: float) -> void:
	queue_redraw()


func _gui_input(event: InputEvent) -> void:
	var mb := event as InputEventMouseButton
	if mb == null or not mb.pressed or mb.button_index != MOUSE_BUTTON_LEFT:
		return
	var m := mb.position
	var sim := g.sim
	for tn in tab_rects:
		if tab_rects[tn].has_point(m):
			g.tab = tn
	for t in Data.TAB_LISTS[g.tab]:
		if btn[t].has_point(m) and sim.unlocked(t):
			g.tool = t
	if up_btn.has_point(m) and sim.nodes.has(g.sel):
		sim.upgrade(sim.nodes[g.sel])
	if mode_btn.has_point(m) and sim.nodes.has(g.sel):
		sim.cycle(sim.nodes[g.sel])
	if flip_btn.has_point(m) and sim.nodes.has(g.sel):
		g.do_flip()
	if res_btn.has_point(m):
		g.open_overlay("res")
	if stats_btn.has_point(m):
		g.open_stats("files")
	if rb_btn.has_point(m):
		g.open_overlay("rebirth")
	if menu_btn.has_point(m):
		g.open_overlay("menu")
	if set_btn.has_point(m):
		g.open_overlay("settings")
	if g.tab == "phone" and lab_btn.has_point(m):
		g.open_overlay("lab")
	if g.tab == "crypto" and lab_btn.has_point(m):
		g.open_overlay("market")
	if g.tab == "hw" and lab_btn.has_point(m):
		g.open_overlay("hw")


func _draw() -> void:
	var sim := g.sim
	var mouse := get_local_mouse_position()
	draw_rect(Rect2(0, 0, SIDE, size.y), UI.rgb(30, 33, 45))
	UI.text(self, Vector2(12, 8), Rules.money_fmt(sim.money), UI.SZ_BIG, UI.rgb(120, 255, 150))
	UI.text(self, Vector2(12, 42), "%d uploads" % sim.uploaded, UI.SZ_SMALL, UI.rgb(170, 175, 195))
	UI.text_r(self, SIDE - 12, 42, "%d RP" % int(sim.rp), UI.SZ_SMALL, UI.rgb(130, 200, 255))
	for tn in tab_rects:
		var tr: Rect2 = tab_rects[tn]
		UI.box(self, tr, UI.rgb(70, 80, 110) if tn == g.tab else UI.rgb(45, 50, 68), Color(0, 0, 0, 0), 0, 6)
		UI.text_c(self, tr.get_center().x, tr.position.y + 4, TAB_LABELS[tn], UI.SZ_SMALL, UI.rgb(235, 235, 245))
	g.hover_type = ""
	for t in Data.TAB_LISTS[g.tab]:
		var r: Rect2 = btn[t]
		var info: Dictionary = Data.TYPES[t]
		var open_: bool = sim.unlocked(t)
		var ok: bool = open_ and sim.money >= sim.cost(t)
		if r.has_point(mouse):
			g.hover_type = t
		var col := UI.c(info["color"]) if ok else UI.rgb(90, 90, 100)
		UI.box(self, r, UI.rgb(80, 90, 120) if t == g.tool else UI.rgb(55, 60, 80), col, 2, 6)
		UI.text(self, r.position + Vector2(8, 5), info["name"], UI.SZ_MID, UI.rgb(235, 235, 245) if open_ else UI.rgb(120, 120, 132))
		var side_txt := "$%d" % sim.cost(t) if open_ else "locked"
		UI.text_r(self, r.end.x - 8, r.position.y + 7, side_txt, UI.SZ_SMALL, UI.rgb(140, 230, 160) if ok else UI.rgb(150, 150, 160))
	if sim.nodes.has(g.sel):
		var n: NodeModel = sim.nodes[g.sel]
		var at_cap: bool = n.level >= sim.level_cap
		var ok2: bool = sim.money >= sim.upgrade_cost(n) and not at_cap
		UI.box(self, up_btn, UI.rgb(60, 100, 70) if ok2 else UI.rgb(60, 60, 66), Color(0, 0, 0, 0), 0, 6)
		var label := "MAX level (cap %d)" % sim.level_cap if at_cap else "Upgrade (U) $%d" % sim.upgrade_cost(n)
		UI.text(self, up_btn.position + Vector2(8, 7), label, UI.SZ_MID, UI.rgb(235, 235, 245) if not at_cap else UI.rgb(170, 170, 180))
		if Data.MODES.has(n.type):
			UI.box(self, mode_btn, UI.rgb(70, 60, 100), Color(0, 0, 0, 0), 0, 6)
			UI.text(self, mode_btn.position + Vector2(8, 7), "T: " + str(Data.MODES[n.type][n.mode]), UI.SZ_MID, UI.rgb(235, 235, 245))
		UI.box(self, flip_btn, UI.rgb(55, 80, 100), Color(0, 0, 0, 0), 0, 6)
		UI.text(self, flip_btn.position + Vector2(8, 6), "Flip direction (F)", UI.SZ_MID, UI.rgb(235, 235, 245))
	var ready := false
	for k in Data.RESEARCH:
		if sim.research_state(k) == "ready":
			ready = true
			break
	UI.box(self, res_btn, UI.rgb(50, 70, 110), UI.rgb(255, 200, 80) if ready else UI.rgb(90, 110, 150), 2, 6)
	UI.text(self, res_btn.position + Vector2(8, 7), "Research (R)", UI.SZ_FONT, UI.rgb(235, 235, 245))
	for e in [[stats_btn, "Stats (I)", false], [rb_btn, "Rebirth (B)", sim.rebirth_gain >= 1],
			[menu_btn, "Menu (M)", false], [set_btn, "Settings (O)", false]]:
		var rr: Rect2 = e[0]
		UI.box(self, rr, UI.rgb(50, 58, 82), UI.rgb(255, 200, 80) if e[2] else Color(0, 0, 0, 0), 2 if e[2] else 0, 6)
		UI.text(self, rr.position + Vector2(7, 5), e[1], UI.SZ_SMALL, UI.rgb(235, 235, 245))
	if g.tab == "hw":
		_draw_hw_box()
	elif g.tab == "crypto":
		_draw_crypto_box()
	elif g.tab == "phone":
		_draw_phone_box()


func _lab_button(label: String, enabled: bool, col: Color, off_text: String) -> void:
	if enabled:
		UI.box(self, lab_btn, col, Color(0, 0, 0, 0), 0, 6)
		UI.text(self, lab_btn.position + Vector2(8, 7), label, UI.SZ_MID, UI.rgb(235, 235, 245))
	else:
		UI.box(self, lab_btn, UI.rgb(40, 44, 58), Color(0, 0, 0, 0), 0, 6)
		UI.text(self, lab_btn.position + Vector2(6, 8), off_text, UI.SZ_SMALL, UI.rgb(130, 130, 145))


func _draw_hw_box() -> void:
	var sim := g.sim
	var bx := Rect2(10, 190, SIDE - 20, 198)
	UI.box(self, bx, UI.rgb(36, 40, 54), Color(0, 0, 0, 0), 0, 6)
	UI.text(self, bx.position + Vector2(8, 5), "Your hardware", UI.SZ_MID, UI.rgb(235, 235, 245))
	var rows := [
		["CPU makes", "%d cycles/chip" % sim.cycles_per_chip],
		["Boost", "x%.2f for %ds" % [sim.boost_mult, int(sim.boost_secs)]],
		["Boost cap", "%d s" % int(sim.boost_cap)],
		["GPU makes", "%d hash/chip" % sim.hashes_per_chip],
		["Hash cost", "-%d%%" % (4 * sim.hw_lvl("gpu_eff"))],
		["Coin value", "+%d%%" % (4 * sim.hw_lvl("miner_yield"))],
		["CPU speed", "+%d%%" % (20 * sim.hw_lvl("cpu_clock"))],
		["GPU speed", "+%d%%" % (20 * sim.hw_lvl("gpu_clock"))]]
	for i in range(rows.size()):
		UI.text(self, bx.position + Vector2(8, 28 + i * 20), rows[i][0], UI.SZ_SMALL, UI.rgb(150, 155, 175))
		UI.text_r(self, bx.end.x - 8, bx.position.y + 28 + i * 20, rows[i][1], UI.SZ_SMALL, UI.rgb(235, 235, 245))
	_lab_button("Overclock Tree (H)", sim.research.has("cpu"), UI.rgb(80, 70, 120), "Tree: research Processors")


func _draw_crypto_box() -> void:
	var sim := g.sim
	var bx := Rect2(10, 214, SIDE - 20, 148)
	UI.box(self, bx, UI.rgb(36, 40, 54), Color(0, 0, 0, 0), 0, 6)
	UI.text(self, bx.position + Vector2(8, 5), "Coin prices", UI.SZ_MID, UI.rgb(235, 235, 245))
	for i in range(Data.COIN_ORDER.size()):
		var c: String = Data.COIN_ORDER[i]
		var ok := sim.coin_ok(c)
		var ratio: float = sim.market[c]["price"] / Data.COINS[c]["price"]
		var col := UI.c(Data.COINS[c]["color"]) if ok else UI.rgb(90, 92, 105)
		UI.text(self, bx.position + Vector2(8, 27 + i * 18), Data.COINS[c]["sym"], UI.SZ_SMALL, col)
		if ok:
			var rc := UI.rgb(120, 230, 140) if ratio >= 1.02 else (UI.rgb(240, 120, 120) if ratio <= 0.98 else UI.rgb(170, 175, 195))
			UI.text(self, bx.position + Vector2(60, 27 + i * 18), "$%.2f  %+d%%" % [sim.market[c]["price"], roundi((ratio - 1.0) * 100.0)], UI.SZ_SMALL, rc)
		else:
			UI.text(self, bx.position + Vector2(60, 27 + i * 18), "locked", UI.SZ_SMALL, UI.rgb(90, 92, 105))
	_lab_button("Crypto Market (C)", sim.research.has("crypto"), UI.rgb(70, 90, 60), "Market: research Crypto Mining")


func _draw_phone_box() -> void:
	var sim := g.sim
	var bx := Rect2(10, 276, SIDE - 20, 118)
	UI.box(self, bx, UI.rgb(36, 40, 54), Color(0, 0, 0, 0), 0, 6)
	UI.text(self, bx.position + Vector2(8, 5), "Phone market", UI.SZ_MID, UI.rgb(235, 235, 245))
	UI.text(self, bx.position + Vector2(8, 25), "Demand %d%%" % roundi(sim.demand * 100.0), UI.SZ_SMALL, UI.rgb(170, 175, 195))
	UI.box(self, Rect2(bx.position + Vector2(8, 42), Vector2(bx.size.x - 16, 8)), UI.rgb(50, 54, 70), Color(0, 0, 0, 0), 0, 4)
	var dcol := UI.rgb(120, 230, 140) if sim.demand >= 0.85 else (UI.rgb(240, 190, 90) if sim.demand >= 0.55 else UI.rgb(240, 110, 110))
	UI.box(self, Rect2(bx.position + Vector2(8, 42), Vector2((bx.size.x - 16) * minf(1.0, sim.demand / 1.5), 8)), dcol, Color(0, 0, 0, 0), 0, 4)
	UI.text(self, bx.position + Vector2(8, 55), "Critics %d/100" % roundi(sim.critic), UI.SZ_SMALL, UI.rgb(170, 175, 195))
	UI.box(self, Rect2(bx.position + Vector2(8, 72), Vector2(bx.size.x - 16, 8)), UI.rgb(50, 54, 70), Color(0, 0, 0, 0), 0, 4)
	UI.box(self, Rect2(bx.position + Vector2(8, 72), Vector2((bx.size.x - 16) * sim.critic / 100.0, 8)), UI.rgb(130, 200, 255), Color(0, 0, 0, 0), 0, 4)
	var rev := "No reviews yet"
	if not sim.reviews.is_empty():
		var last: Array = sim.reviews[sim.reviews.size() - 1]
		rev = "%s %d/10" % [last[0], int(last[1])]
	UI.text(self, bx.position + Vector2(8, 85), rev, UI.SZ_SMALL, UI.rgb(150, 155, 175))
	UI.text(self, bx.position + Vector2(8, 99), "Trend: %s +8%%" % Data.FINISHES[sim.trend][0], UI.SZ_SMALL, UI.c(Data.FINISHES[sim.trend][1]))
	_lab_button("Phone Lab 3D (L)", sim.phone_lab_open, UI.rgb(60, 70, 110), "Phone Lab: research Phone Factory")
