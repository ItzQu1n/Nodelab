class_name Game
extends Control
## The running game: owns the Sim, the selection/tool state, the game loop, saving and the keyboard.
## The canvas, sidebar and HUD are children that draw and read input; they call back into here.

const SIDE := 200

var sim: Sim
var settings := GameSettings.new()

var tool := ""                 # node type being placed, or ""
var sel := -1                  # selected node id, or -1
var msel := {}                 # multi-selection {id: true}
var clip = null                # clipboard {nodes, links, cut}
var ctx = null                 # open right-click menu
var cam := Vector2.ZERO        # canvas pan, in canvas pixels
var zoom := 1.0
var zoom_t := -10.0
var tab := "data"
var hover_type := ""

var overlay := ""              # "", "res", "stats", "hw", "market", "rebirth", "lab", "settings", "menu"
var stat_tab := "files"
var lab_slot := 0
var lab_explode := false
var lab_yaw := 0.6
var lab_pitch := 0.3
var confirm := false
var rb_confirm := false

var dev := false
var dev_speed := 1
var listening := false
var lbuf := ""
var ltime := 0.0
var lctrl_down := false
var lctrl_clean := false

var toasts: Array = []         # [message, expires_at_seconds]
var autosave_t := 0.0

var canvas: WorldCanvas
var sidebar: Sidebar
var overlays: Overlays
var hud: Hud


func _ready() -> void:
	get_window().title = "NodeLab (Godot)"
	get_window().min_size = Vector2i(1000, 660)
	var loaded := SaveIO.load_game(settings.d["offline"])
	sim = loaded["sim"]
	canvas = WorldCanvas.new()
	canvas.g = self
	canvas.anchor_right = 1.0
	canvas.anchor_bottom = 1.0
	canvas.offset_left = SIDE
	canvas.clip_contents = true
	add_child(canvas)
	sidebar = Sidebar.new()
	sidebar.g = self
	sidebar.anchor_bottom = 1.0
	sidebar.offset_right = SIDE
	add_child(sidebar)
	overlays = Overlays.new()
	overlays.g = self
	overlays.anchor_right = 1.0
	overlays.anchor_bottom = 1.0
	add_child(overlays)
	hud = Hud.new()
	hud.g = self
	hud.anchor_right = 1.0
	hud.anchor_bottom = 1.0
	add_child(hud)
	if loaded["imported_from_python"]:
		toast("Imported your save from the Python version")


func now_s() -> float:
	return Time.get_ticks_msec() / 1000.0


func toast(msg: String, secs: float = 4.0) -> void:
	toasts.append([msg, now_s() + secs])


func snap(v: float) -> float:
	return roundf(v / 20.0) * 20.0 if settings.d["snap"] else v


func to_world(p: Vector2) -> Vector2:
	return (p - cam) / zoom


func set_zoom(z: float, anchor: Vector2) -> void:
	z = clampf(z, 0.35, 2.5)
	if absf(z - zoom) < 1e-6:
		return
	var w := to_world(anchor)
	zoom = z
	cam = anchor - w * zoom
	zoom_t = now_s()


func node_rect(n: NodeModel) -> Rect2:
	return Rect2(n.x, n.y, Data.NW, Data.NH)


func wire_of(l: Dictionary) -> PackedVector2Array:
	var a: NodeModel = sim.nodes[l["a"]]
	var b: NodeModel = sim.nodes[l["b"]]
	return Wires.pts(a.out_port(), b.in_port(), int(settings.d["wire"]), -1 if a.flip else 1, 1 if b.flip else -1)


func node_at(w: Vector2) -> NodeModel:
	var list: Array = sim.nodes.values()
	list.reverse()
	for n in list:
		if node_rect(n).has_point(w):
			return n
	return null


func port_hit(w: Vector2, which: String) -> NodeModel:
	for n in sim.nodes.values():
		var ok: bool = Data.TYPES[n.type]["out" if which == "out" else "inp"]
		var p: Vector2 = n.out_port() if which == "out" else n.in_port()
		if ok and p.distance_to(w) <= maxf(13.0, 13.0 / zoom):
			return n
	return null


func link_at(w: Vector2):
	for l in sim.links:
		if Wires.near_path(wire_of(l), w, maxf(8.0, 8.0 / zoom)):
			return l
	return null


func open_overlay(name: String) -> void:
	if name == "lab" and not sim.phone_lab_open:
		toast("Research the Phone Factory to unlock the Phone Lab")
		return
	if name == "market" and not sim.research.has("crypto"):
		toast("Research Crypto Mining to open the Crypto Market")
		return
	if name == "hw" and not sim.research.has("cpu"):
		toast("Research Processors to unlock the Overclock Tree")
		return
	overlay = "" if overlay == name else name
	tool = ""
	confirm = false
	rb_confirm = false
	ctx = null
	if overlay == "lab":
		lab_slot = sim.nodes[sel].mode if sim.nodes.has(sel) and sim.nodes[sel].type == "assembler" else 0


func open_stats(which: String) -> void:
	if overlay == "stats" and stat_tab == which:
		open_overlay("stats")       # same tab again: close
	else:
		stat_tab = which
		overlays.stat_scroll = 0.0
		if overlay != "stats":
			open_overlay("stats")


func toggle_fullscreen() -> void:
	var fs := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if fs else DisplayServer.WINDOW_MODE_FULLSCREEN)


func new_game() -> void:
	sim = Sim.new()
	cam = Vector2.ZERO
	sel = -1
	tool = ""
	msel = {}
	ctx = null
	clip = null
	overlay = ""
	confirm = false
	SaveIO.save(sim)
	toast("New game started")


func go_to_node(n: NodeModel) -> void:
	sel = n.id
	msel = {}
	cam = canvas.size / 2.0 - Vector2(n.x + Data.NW / 2.0, n.y + Data.NH / 2.0) * zoom
	overlay = ""


func upgrade_node_toast(n: NodeModel) -> void:
	if not sim.upgrade(n):
		if n.level >= sim.level_cap:
			toast("Already at max level (cap %d)" % sim.level_cap)
		else:
			toast("Need %s to upgrade" % Rules.money_fmt(sim.upgrade_cost(n)))


func upgrade_group(t: String) -> void:
	var group: Array = []
	for n in sim.nodes.values():
		if n.type == t and n.level < sim.level_cap:
			group.append(n)
	group.sort_custom(func(a, b): return sim.upgrade_cost(a) < sim.upgrade_cost(b))
	var done := 0
	for n in group:
		if sim.upgrade(n):
			done += 1
	if done > 0:
		toast("Upgraded %d %s node%s" % [done, Data.TYPES[t]["name"], _plural(done)])
	elif group.is_empty():
		toast("All %s nodes are at max level" % Data.TYPES[t]["name"])
	else:
		toast("Not enough money to upgrade")


func targets() -> Array:
	var ids: Array = []
	for i in msel:
		if sim.nodes.has(i):
			ids.append(i)
	if ids.is_empty() and sim.nodes.has(sel):
		ids = [sel]
	return ids


func do_flip() -> void:
	var ids := targets()
	if ids.is_empty():
		toast("Select a node first, then press F to flip it")
		return
	for i in ids:
		sim.nodes[i].flip = not sim.nodes[i].flip


func _plural(n: int) -> String:
	return "" if n == 1 else "s"


func do_copy(cut: bool = false) -> void:
	var ids := targets()
	if ids.is_empty():
		toast("Select nodes first (Alt or Shift + drag)")
		return
	ids.sort()
	var list: Array = []
	for i in ids:
		list.append(sim.nodes[i])
	var bx: float = list[0].x
	var by: float = list[0].y
	for n in list:
		bx = minf(bx, n.x)
		by = minf(by, n.y)
	var index := {}
	for k in range(list.size()):
		index[list[k].id] = k
	var lk: Array = []
	for l in sim.links:
		if index.has(l["a"]) and index.has(l["b"]):
			lk.append([index[l["a"]], index[l["b"]]])
	var items: Array = []
	for n in list:
		items.append({"type": n.type, "dx": n.x - bx, "dy": n.y - by, "mode": n.mode, "flip": n.flip})
	clip = {"nodes": items, "links": lk, "cut": ids.duplicate() if cut else null}
	msel = {}
	for i in ids:
		msel[i] = true
	if cut:
		toast("Cut %d node%s: paste to move them (free)" % [list.size(), _plural(list.size())])
	else:
		var total := 0
		for n in list:
			total += sim.cost(n.type)
		toast("Copied %d node%s: pasting costs %s" % [list.size(), _plural(list.size()), Rules.money_fmt(total)])


func paste_cost() -> int:
	if clip == null or clip["cut"] != null:
		return 0
	var t := 0
	for it in clip["nodes"]:
		t += sim.cost(it["type"])
	return t


func do_paste(wpos: Vector2) -> void:
	if clip == null:
		toast("Nothing to paste")
		return
	var ax := snap(wpos.x)
	var ay := snap(wpos.y)
	if clip["cut"] != null:
		var ids: Array = []
		for i in clip["cut"]:
			if sim.nodes.has(i):
				ids.append(i)
		if ids.is_empty():
			clip = null
			toast("Nothing to paste")
			return
		var mx: float = sim.nodes[ids[0]].x
		var my: float = sim.nodes[ids[0]].y
		for i in ids:
			mx = minf(mx, sim.nodes[i].x)
			my = minf(my, sim.nodes[i].y)
		for i in ids:
			sim.nodes[i].x = ax + (sim.nodes[i].x - mx)
			sim.nodes[i].y = ay + (sim.nodes[i].y - my)
		msel = {}
		for i in ids:
			msel[i] = true
		sel = ids[0] if ids.size() == 1 else -1
		clip = null
		toast("Moved %d node%s" % [ids.size(), _plural(ids.size())])
		return
	var items: Array = clip["nodes"]
	for it in items:
		if not sim.unlocked(it["type"]):
			toast("Research needed to paste: " + Data.TYPES[it["type"]]["name"])
			return
	var total := paste_cost()
	if sim.money < total:
		toast("Need %s to paste (you have %s)" % [Rules.money_fmt(total), Rules.money_fmt(sim.money)])
		return
	sim.money -= total
	var new_ids: Array = []
	for it in items:
		var nn := sim.add(it["type"], ax + it["dx"], ay + it["dy"])
		nn.mode = int(it["mode"])
		nn.flip = bool(it.get("flip", false))
		new_ids.append(nn.id)
	for pair in clip["links"]:
		sim.connect_nodes(new_ids[pair[0]], new_ids[pair[1]])
	msel = {}
	for i in new_ids:
		msel[i] = true
	sel = new_ids[0] if new_ids.size() == 1 else -1
	toast("Pasted %d node%s for %s" % [items.size(), _plural(items.size()), Rules.money_fmt(total)])


func do_delete() -> void:
	var ids := targets()
	if ids.is_empty():
		return
	var refund := 0.0
	for i in ids:
		refund += Data.TYPES[sim.nodes[i].type]["cost"] * 0.5
		sim.delete_node(i)
	msel = {}
	sel = -1
	if clip != null and clip["cut"] != null:
		var keep: Array = []
		for i in clip["cut"]:
			if sim.nodes.has(i):
				keep.append(i)
		clip["cut"] = keep
		if keep.is_empty():
			clip = null
	toast("Deleted %d node%s, refunded %s" % [ids.size(), _plural(ids.size()), Rules.money_fmt(refund)])


func open_ctx(pos: Vector2, wpos: Vector2, link) -> void:
	var has := not targets().is_empty()
	var items: Array = []
	if link != null:
		items.append(["Delete wire", "delwire", true])
	items.append(["Cut", "cut", has])
	items.append(["Copy", "copy", has])
	if clip != null and clip["cut"] != null:
		items.append(["Paste (move, free)", "paste", true])
	elif clip != null:
		items.append(["Paste (%s)" % Rules.money_fmt(paste_cost()), "paste", true])
	else:
		items.append(["Paste", "paste", false])
	items.append(["Flip direction (F)", "flip", has])
	items.append(["Delete", "delete", has])
	if link == null:
		items.append(["Select all", "all", not sim.nodes.is_empty()])
	ctx = {"pos": pos, "w": wpos, "items": items, "link": link}


func ctx_do(act: String, c: Dictionary) -> void:
	match act:
		"cut":
			do_copy(true)
		"copy":
			do_copy()
		"paste":
			do_paste(c["w"])
		"delete":
			do_delete()
		"flip":
			do_flip()
		"delwire":
			sim.links.erase(c["link"])
		"all":
			msel = {}
			for i in sim.nodes:
				msel[i] = true


func do_rebirth() -> void:
	var new = sim.rebirth()
	if new != null:
		sim = new
		cam = Vector2.ZERO
		sel = -1
		tool = ""
		msel = {}
		ctx = null
		clip = null
		overlay = ""
		SaveIO.save(sim)


func dev_do(key: String) -> void:
	match key:
		"m1k":
			sim.money += 1000
		"m100k":
			sim.money += 100000
		"m10m":
			sim.money += 10000000
		"mm1k":
			sim.money = maxf(0.0, sim.money - 1000)
		"m0":
			sim.money = 0.0
		"rp100":
			sim.rp += 100
		"rpm100":
			sim.rp = maxf(0.0, sim.rp - 100)
		"unlock":
			for k in Data.RESEARCH:
				sim.research[k] = true
		"maxnode":
			if sim.nodes.has(sel):
				sim.nodes[sel].level = sim.level_cap
		"speed":
			dev_speed = {1: 5, 5: 20, 20: 1}[dev_speed]
		"market":
			sim.demand = 1.0
			sim.critic = 50.0
			sim.market = Sim.fresh_market()
		"sim1h":
			var before := sim.money
			for _i in range(14400):
				sim.update(0.25)
			sim.events = ["Simulated 1h: %s" % Rules.money_fmt(sim.money - before)]
		"clear":
			for l in sim.links:
				l["items"] = []
			for nd in sim.nodes.values():
				nd.queue = []
				nd.busy = null
				nd.done = false
				nd.outbox = []
				nd.boost = 0.0
				for k in Data.PART_KINDS:
					nd.stock[k] = 0
		"rebirth":
			sim.total = maxf(sim.total, Data.REBIRTH_BASE)
			do_rebirth()
		"rb10":
			sim.rb += 10


## The small second line under a node's name.
func node_line(n: NodeModel) -> String:
	if Data.PART_DEF.has(n.type):
		return "$%d / part" % int(Data.PART_DEF[n.type]["cost"])
	if n.type == "marketing":
		return "$%d/s" % (4 * n.level)
	if n.type == "download":
		return ""
	if n.type == "assembler":
		var d: Dictionary = sim.designs[n.mode]
		if not sim.design_ok(d):
			return "%s  locked" % Data.DESIGN_NAMES[n.mode]
		var needs: Dictionary = Rules.design_stats(d)["needs"]
		var have := 0
		for k in needs:
			if n.stock[k] >= int(needs[k]):
				have += 1
		return "%s  %d/%d parts" % [Data.DESIGN_NAMES[n.mode], have, needs.size()]
	if n.type == "cpu" or n.type == "gpu":
		return "in %d  out %d" % [n.queue.size() + (1 if n.busy != null else 0), n.outbox.size()]
	if n.type == "miner":
		var cn: String = Data.COIN_ORDER[n.mode]
		return "%s %d/%d  out %d" % [Data.COINS[cn]["sym"], int(n.acc), ceili(sim.coin_need(cn) - 1e-9), n.outbox.size()]
	if n.type in Data.SELLERS:
		var val := 0.0
		for c in n.coins:
			val += n.coins[c] * sim.market[c]["price"]
		val *= sim.coin_mult
		return "%s  $%d" % [Data.MODE_TAG[n.type][n.mode], int(val)]
	var q: int = n.queue.size() + (1 if n.busy != null else 0)
	var tag: String = (Data.MODE_TAG[n.type][n.mode] + "  ") if Data.MODE_TAG.has(n.type) else ""
	var extra := " -%d" % n.dropped if n.dropped > 0 else ""
	return "%sq%d%s" % [tag, q, extra]


func _process(delta: float) -> void:
	var dt := minf(delta, 0.1)
	if not listening and overlay == "":
		var pan := Vector2(
			float(Input.is_key_pressed(KEY_A)) - float(Input.is_key_pressed(KEY_D)),
			float(Input.is_key_pressed(KEY_W)) - float(Input.is_key_pressed(KEY_S)))
		cam += pan * 400.0 * dt
	if listening and now_s() - ltime > 12.0:
		listening = false
	for _i in range(dev_speed if dev else 1):
		sim.update(dt)
	var now := now_s()
	while not sim.events.is_empty():
		toasts.append([sim.events.pop_front(), now + 5.0])
	var keep: Array = []
	for t in toasts:
		if t[1] > now:
			keep.append(t)
	toasts = keep.slice(maxi(0, keep.size() - 4))
	autosave_t += dt
	if autosave_t > float(Data.AUTOSAVE_CHOICES[int(settings.d["autosave"])]):
		autosave_t = 0.0
		SaveIO.save(sim)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST and sim != null:
		SaveIO.save(sim)


func _unhandled_key_input(event: InputEvent) -> void:
	var ev := event as InputEventKey
	if ev == null:
		return
	# Left Ctrl tap = start listening for the dev code
	if ev.keycode == KEY_CTRL and (ev.location == KEY_LOCATION_LEFT or ev.location == KEY_LOCATION_UNSPECIFIED):
		if ev.pressed and not ev.echo:
			lctrl_down = true
			lctrl_clean = true
		elif not ev.pressed:
			if lctrl_down and lctrl_clean:
				listening = not listening
				lbuf = ""
				ltime = now_s()
			lctrl_down = false
		return
	if not ev.pressed:
		return
	if lctrl_down:
		lctrl_clean = false      # Ctrl was used as a modifier, not a tap
	if listening:
		if ev.keycode == KEY_ESCAPE:
			listening = false
		elif ev.unicode > 0:
			var ch := char(ev.unicode).to_upper()
			if (ch >= "0" and ch <= "9") or (ch >= "A" and ch <= "Z"):
				lbuf = (lbuf + ch).right(24)
				ltime = now_s()
				if lbuf.ends_with("215DEVMODE"):
					dev = not dev
					listening = false
					lbuf = ""
					toast("Dev mode ON" if dev else "Dev mode OFF")
		get_viewport().set_input_as_handled()
		return
	var cmd := ev.is_command_or_control_pressed()
	var center_world := to_world(canvas.size / 2.0)
	if overlay != "":
		match ev.keycode:
			KEY_ESCAPE:
				overlay = ""
				confirm = false
				rb_confirm = false
			KEY_1, KEY_2, KEY_3:
				if overlay == "lab":
					lab_slot = ev.keycode - KEY_1
			KEY_E:
				if overlay == "lab":
					lab_explode = not lab_explode
			KEY_UP:
				if overlay == "res":
					overlays.res_scroll -= 70.0
			KEY_DOWN:
				if overlay == "res":
					overlays.res_scroll += 70.0
			KEY_PAGEUP:
				if overlay == "res":
					overlays.res_scroll -= 350.0
			KEY_PAGEDOWN:
				if overlay == "res":
					overlays.res_scroll += 350.0
			KEY_R:
				open_overlay("res")
			KEY_I:
				open_stats("files")
			KEY_N:
				open_stats("nodes")
			KEY_B:
				open_overlay("rebirth")
			KEY_L:
				open_overlay("lab")
			KEY_O:
				open_overlay("settings")
			KEY_M:
				open_overlay("menu")
			KEY_C:
				open_overlay("market")
			KEY_H:
				open_overlay("hw")
			KEY_F11:
				toggle_fullscreen()
		return
	match ev.keycode:
		KEY_C:
			if cmd:
				do_copy()
			else:
				open_overlay("market")
		KEY_X:
			if cmd:
				do_copy(true)
		KEY_V:
			if cmd:
				var mp := canvas.get_local_mouse_position()
				var inside := Rect2(Vector2.ZERO, canvas.size).has_point(mp)
				do_paste(to_world(mp) if inside else center_world)
		KEY_A:
			if cmd:
				msel = {}
				for i in sim.nodes:
					msel[i] = true
		KEY_DELETE:
			do_delete()
		KEY_ESCAPE:
			if ctx != null:
				ctx = null
			else:
				tool = ""
				msel = {}
		KEY_M:
			open_overlay("menu")
		KEY_L:
			open_overlay("lab")
		KEY_R:
			open_overlay("res")
		KEY_I:
			open_stats("files")
		KEY_N:
			open_stats("nodes")
		KEY_H:
			open_overlay("hw")
		KEY_O:
			open_overlay("settings")
		KEY_B:
			open_overlay("rebirth")
		KEY_F:
			do_flip()
		KEY_0:
			set_zoom(1.0, canvas.size / 2.0)
		KEY_F11:
			toggle_fullscreen()
		KEY_U:
			if sim.nodes.has(sel):
				sim.upgrade(sim.nodes[sel])
		KEY_T:
			if sim.nodes.has(sel):
				sim.cycle(sim.nodes[sel])
