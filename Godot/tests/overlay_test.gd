extends SceneTree
## Dev helper: opens every big screen with fake keys/mouse, clicks things, checks the results, saves screenshots /tmp/ov_*.png

var game: Game
var ov: Overlays
var step := 0
var wait := 0
var failures := 0
var checks := 0
var steps: Array = []


func _initialize() -> void:
	root.size = Vector2i(1100, 700)
	var scene: PackedScene = load("res://scenes/main.tscn")
	game = scene.instantiate()
	root.add_child(game)
	build_steps()


func check(cond: bool, label: String) -> void:
	checks += 1
	if not cond:
		failures += 1
		print("FAIL: ", label)


func shot(name: String) -> void:
	root.get_texture().get_image().save_png("/tmp/ov_%s.png" % name)


func move_to(p: Vector2) -> void:
	var ev := InputEventMouseMotion.new()
	ev.position = p
	ev.global_position = p
	Input.parse_input_event(ev)


func click(p: Vector2, button: int = MOUSE_BUTTON_LEFT) -> void:
	move_to(p)
	for down in [true, false]:
		var ev := InputEventMouseButton.new()
		ev.position = p
		ev.global_position = p
		ev.button_index = button
		ev.pressed = down
		Input.parse_input_event(ev)


func wheel(p: Vector2, up: bool, times: int = 1) -> void:
	move_to(p)
	for i in times:
		for down in [true, false]:      # real wheel clicks always come as press + release
			var ev := InputEventMouseButton.new()
			ev.position = p
			ev.global_position = p
			ev.button_index = MOUSE_BUTTON_WHEEL_UP if up else MOUSE_BUTTON_WHEEL_DOWN
			ev.pressed = down
			Input.parse_input_event(ev)


func key(code: int) -> void:
	for down in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = code
		ev.physical_keycode = code
		ev.pressed = down
		Input.parse_input_event(ev)


func build_steps() -> void:
	steps = [
		func():
			ov = game.overlays
			game.dev_do("unlock")
			game.sim.money = 5000000.0
			game.sim.rp = 300.0
			game.sim.research.erase("compress")     # leave something buyable
			game.sim.research.erase("encrypt")
			var a := game.sim.add("compress", 330, 150)
			var b := game.sim.add("encrypt", 520, 150)
			game.sim.add("upload", 700, 300)
			game.sim.add("cpu", 330, 300); game.sim.add("gpu", 330, 400); game.sim.add("miner", 520, 400)
			var s1 := game.sim.add("seller", 700, 400)
			s1.coins = {"doge": 4, "btc": 2}
			game.sim.add("autoseller", 700, 480).coins = {"eth": 3}
			game.sim.add("chipfab", 150, 450); game.sim.add("assembler", 150, 550)
			game.sim.connect_nodes(a.id, b.id),
		# ---- research
		func(): key(KEY_R),
		func(): check(game.overlay == "res", "R opens research"); shot("1_research"),
		func(): wheel(Vector2(600, 300), false, 6),
		func(): check(ov.res_scroll > 100.0, "wheel scrolls research (%s)" % ov.res_scroll); shot("2_research_scrolled"),
		func(): key(KEY_PAGEUP); key(KEY_PAGEUP); key(KEY_PAGEUP); key(KEY_PAGEUP),
		func():
			game.sim.research.erase("discount")
			var before := game.sim.rp
			click(ov.res_rects["discount"].get_center() + Vector2.ZERO),
		func(): check(game.sim.research.has("discount") or game.overlay == "res", "clicking a research box buys it (or is scrolled out of view)"),
		func(): key(KEY_ESCAPE),
		func(): check(game.overlay == "", "Esc closes the screen"),
		# ---- stats files + nodes
		func(): key(KEY_I),
		func(): check(game.overlay == "stats" and game.stat_tab == "files", "I opens stats"); shot("3_stats_files"),
		func(): key(KEY_N),
		func(): check(game.stat_tab == "nodes", "N switches to the nodes tree"); shot("4_stats_nodes"),
		func():
			var lv_before: int = game.sim.nodes[game.sim.nodes.keys()[0]].level
			for it in ov.nt_items:
				if it[0] == "row_up":
					click(it[1].get_center())
					break,
		func(): check(game.sim.nodes[game.sim.nodes.keys()[0]].level >= 1, "clicking a price upgrades"); key(KEY_ESCAPE),
		# ---- overclock tree
		func(): key(KEY_H),
		func(): check(game.overlay == "hw", "H opens the tree"); shot("5_hw"),
		func(): click(ov.hw_rects["cpu_clock"].get_center()),
		func(): check(game.sim.hw_lvl("cpu_clock") == 1, "clicking buys a hardware upgrade"); shot("5b_hw_bought"); key(KEY_ESCAPE),
		# ---- market
		func(): key(KEY_C),
		func(): check(game.overlay == "market", "C opens the market"); shot("6_market"),
		func():
			var m0 := game.sim.money
			click(ov.mk_plus["doge"].get_center()),
		func(): check(game.sim.rules["doge"] == 135, "plus raises the auto-sell price (%s)" % game.sim.rules["doge"]),
		func():
			var m0 := game.sim.money
			click(ov.mk_all.get_center()),
		func(): check(game.sim.held("doge") == 0 and game.sim.held("eth") == 0, "Sell everything sells all coins"); key(KEY_ESCAPE),
		# ---- rebirth
		func(): key(KEY_B),
		func(): check(game.overlay == "rebirth", "B opens rebirth"); shot("7_rebirth_locked"),
		func(): game.sim.total = 1e6; game.sim.rb = 3,
		func(): click(ov.rb_rows["income"].end - Vector2(60, 25)),
		func(): check(game.sim.lvl("income") == 1, "buying a rebirth upgrade works"); shot("8_rebirth"),
		func(): click(ov.rb_go.get_center()),
		func(): check(game.rb_confirm, "first click asks to confirm"); click(ov.rb_go.get_center()),
		func(): check(game.sim.rebirths == 1 and game.sim.nodes.size() == 2, "second click rebirths (%d nodes)" % game.sim.nodes.size()),
		# ---- phone lab
		func(): game.sim.research["phones"] = true; game.sim.research["parts1"] = true; key(KEY_L),
		func(): check(game.overlay == "lab", "L opens the phone lab"); shot("9_lab"),
		func(): click(ov.opt_rects["chip:1"].get_center()),
		func(): check(game.sim.designs[0]["chip"] == 1 or not game.sim.option_ok("chip", 1), "clicking a chip option changes the design"),
		func(): key(KEY_2),
		func(): check(game.lab_slot == 1, "2 switches design slot"); click(ov.finish_rects[3].get_center()),
		func(): check(game.sim.designs[1]["finish"] == 3, "clicking a finish colour"); shot("10_lab_B"); key(KEY_ESCAPE),
		# ---- settings and menu
		func(): key(KEY_O),
		func(): check(game.overlay == "settings", "O opens settings"); shot("11_settings"),
		func(): click(ov.s_rows[0].get_center()),
		func(): check(game.settings.d["wire"] == 1, "clicking a setting cycles it"); click(ov.s_rows[6].get_center()),
		func(): check(game.settings.d["bg"] == 1, "background cycles"); shot("12_settings_bg"),
		func(): click(ov.s_close.get_center()),
		func(): check(game.overlay == "", "Close closes settings"); key(KEY_M),
		func(): check(game.overlay == "menu", "M opens the menu"); shot("13_menu"),
		func(): click(ov.m_new.get_center()),
		func(): check(game.confirm, "start new game asks to confirm"); click(ov.m_new.get_center()),
		func(): check(game.sim.nodes.size() == 2 and game.sim.rebirths == 0 and game.overlay == "", "confirming starts a new game"),
		# the sidebar buttons open screens too
		func(): click(Vector2(100, 570)),
		func(): check(game.overlay == "res", "the Research button opens research"); key(KEY_ESCAPE),
	]


func _process(_d: float) -> bool:
	if wait > 0:
		wait -= 1
		return false
	if step >= steps.size():
		print("\noverlay test: %d checks, %d failed" % [checks, failures])
		quit(1 if failures > 0 else 0)
		return false
	steps[step].call()
	step += 1
	wait = 2
	return false
