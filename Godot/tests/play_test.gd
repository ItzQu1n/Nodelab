extends SceneTree
## Dev helper: plays the game with fake mouse and keyboard input, checks the results and saves screenshots to /tmp/play_*.png
## Run: xvfb-run -a godot --rendering-driver opengl3 --path . --script tests/play_test.gd

var game: Game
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
	root.get_texture().get_image().save_png("/tmp/play_%s.png" % name)


func gpos(local_canvas: Vector2) -> Vector2:
	return local_canvas + Vector2(game.SIDE, 0)       # canvas-local -> window


func world_to_win(w: Vector2) -> Vector2:
	return gpos(w * game.zoom + game.cam)


func move_to(p: Vector2, held: bool = false) -> void:
	var ev := InputEventMouseMotion.new()
	ev.position = p
	ev.global_position = p
	ev.relative = Vector2.ZERO
	if held:
		ev.button_mask = MOUSE_BUTTON_MASK_LEFT
	Input.parse_input_event(ev)


func drag_to(from: Vector2, to: Vector2, mods: Dictionary = {}) -> void:
	move_to(from)
	press(from, MOUSE_BUTTON_LEFT, true, mods)
	var steps_n := 6
	for i in range(1, steps_n + 1):
		var p := from.lerp(to, i / float(steps_n))
		var ev := InputEventMouseMotion.new()
		ev.position = p
		ev.global_position = p
		ev.relative = (to - from) / steps_n
		ev.button_mask = MOUSE_BUTTON_MASK_LEFT
		Input.parse_input_event(ev)
	press(to, MOUSE_BUTTON_LEFT, false, mods)


func press(p: Vector2, button: int, down: bool, mods: Dictionary = {}) -> void:
	var ev := InputEventMouseButton.new()
	ev.position = p
	ev.global_position = p
	ev.button_index = button
	ev.pressed = down
	ev.alt_pressed = mods.get("alt", false)
	ev.shift_pressed = mods.get("shift", false)
	Input.parse_input_event(ev)


func click(p: Vector2, button: int = MOUSE_BUTTON_LEFT, mods: Dictionary = {}) -> void:
	move_to(p)
	press(p, button, true, mods)
	press(p, button, false, mods)


func key(code: int, ctrl: bool = false, unicode: int = 0, location: int = KEY_LOCATION_UNSPECIFIED) -> void:
	for down in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = code
		ev.physical_keycode = code
		ev.pressed = down
		ev.ctrl_pressed = ctrl
		ev.unicode = unicode if down else 0
		ev.location = location
		Input.parse_input_event(ev)


func build_steps() -> void:
	steps = [
		func(): shot("1_start"); check(game.sim.nodes.size() == 2, "starter canvas has 2 nodes"),
		# dev mode through the real key sequence: tap Left Ctrl, type the code
		func(): key(KEY_CTRL, false, 0, KEY_LOCATION_LEFT),
		func(): check(game.listening, "tapping Left Ctrl starts listening"),
		func():
			for ch in "215DEVMODE":
				key(ch.unicode_at(0), false, ch.unicode_at(0)),
		func(): check(game.dev, "typing 215DEVMODE turns dev mode on"); shot("2_dev_on"),
		func(): game.dev_do("unlock"); game.sim.money = 50000.0,
		# pick Compressor in the sidebar and place it
		func(): click(Vector2(100, 118 + 30 + 14)),
		func(): check(game.tool == "compress", "clicking Compressor selects it for placing"),
		func(): click(gpos(Vector2(330, 160))),
		func(): check(game.sim.nodes.size() == 3, "clicking the canvas places the node"); game.tool = "",
		# link Downloader -> Compressor -> Uploader by dragging port to node
		func():
			var dl: NodeModel = game.sim.nodes[1]
			var comp: NodeModel = game.sim.nodes[3]
			drag_to(world_to_win(dl.out_port()), world_to_win(comp.in_port())),
		func():
			var comp: NodeModel = game.sim.nodes[3]
			var up: NodeModel = game.sim.nodes[2]
			check(game.sim.links.size() == 1, "dragging port to port makes a wire")
			drag_to(world_to_win(comp.out_port()), world_to_win(up.in_port())),
		func(): check(game.sim.links.size() == 2, "second wire"),
		func(): shot("3_linked"),
		# select, flip with F, upgrade with U
		func(): click(world_to_win(Vector2(game.sim.nodes[3].x + 60, game.sim.nodes[3].y + 32))),
		func(): check(game.sel == 3, "clicking a node selects it"),
		func(): key(KEY_F),
		func(): check(game.sim.nodes[3].flip, "F flips the node"),
		func(): key(KEY_U),
		func(): check(game.sim.nodes[3].level == 2, "U upgrades the node"),
		func(): shot("4_selected_flipped"),
		func(): key(KEY_F),
		# drag the node
		func():
			var n: NodeModel = game.sim.nodes[3]
			game.msel = {}
			var from := world_to_win(Vector2(n.x + 60, n.y + 32))
			drag_to(from, from + Vector2(0, 120)),
		func(): check(absf(game.sim.nodes[3].y - 248.0) < 1.0, "dragging moves the node (y=%s)" % game.sim.nodes[3].y),
		# zoom with the wheel at the canvas centre, then reset with 0
		func():
			move_to(gpos(Vector2(400, 300)))
			for i in 3:
				press(gpos(Vector2(400, 300)), MOUSE_BUTTON_WHEEL_UP, true)
				press(gpos(Vector2(400, 300)), MOUSE_BUTTON_WHEEL_UP, false),
		func(): check(game.zoom > 1.3, "wheel zooms in (%s)" % game.zoom); shot("5_zoomed"),
		func(): key(KEY_0),
		func(): check(absf(game.zoom - 1.0) < 1e-6, "0 resets zoom"),
		# marquee select with Alt + drag, copy and paste
		func(): drag_to(gpos(Vector2(60, 150)), gpos(Vector2(760, 440)), {"alt": true}),
		func(): check(game.msel.size() == 3, "alt-drag selects all three nodes (%d)" % game.msel.size()); shot("6_marquee"),
		func(): key(KEY_C, true),
		func(): check(game.clip != null and game.clip["nodes"].size() == 3, "Ctrl+C copies"),
		func(): move_to(gpos(Vector2(200, 480))),
		func(): key(KEY_V, true),
		func(): check(game.sim.nodes.size() == 6 and game.sim.links.size() == 4, "Ctrl+V pastes nodes and wires (%d nodes, %d wires)" % [game.sim.nodes.size(), game.sim.links.size()]); shot("7_pasted"),
		# right click menu on empty space
		func(): click(gpos(Vector2(620, 60)), MOUSE_BUTTON_RIGHT),
		func(): check(game.ctx != null, "right click opens the menu"); shot("8_context"),
		func(): key(KEY_ESCAPE),
		# delete the pasted group
		func(): key(KEY_DELETE),
		func(): check(game.sim.nodes.size() == 3, "Delete removes the selected nodes (%d left)" % game.sim.nodes.size()),
		# run the economy for a while and look at the result
		func(): for i in 800: game.sim.update(0.1),
		func(): check(game.sim.uploaded > 0, "the wired chain uploads files (%d)" % game.sim.uploaded); shot("9_running"),
		# delete a wire through the right-click menu
		func():
			var lk: Dictionary = game.sim.links[0]
			var mid := Wires.path_at(game.wire_of(lk), 0.5)
			click(world_to_win(mid), MOUSE_BUTTON_RIGHT),
		func():
			check(game.ctx != null and game.ctx["link"] != null, "right click on a wire offers Delete wire")
			var r: Dictionary = game.canvas.ctx_rects()[0]
			check(r["act"] == "delwire", "first menu item is Delete wire")
			click(gpos(r["rect"].get_center())),
		func(): check(game.sim.links.size() == 1, "Delete wire removes the wire (%d left)" % game.sim.links.size()),
		# cut and paste (moves, free)
		func():
			game.sel = 3
			game.msel = {}
			var before := game.sim.money
			key(KEY_X, true),
		func(): check(game.clip != null and game.clip["cut"] != null, "Ctrl+X cuts"),
		func(): click(gpos(Vector2(300, 500)), MOUSE_BUTTON_RIGHT),       # paste through the right-click menu (uses the click position)
		func():
			for r in game.canvas.ctx_rects():
				if r["act"] == "paste":
					check(r["ok"], "Paste is offered after cutting")
					click(gpos(r["rect"].get_center())),
		func(): check(game.clip == null and absf(game.sim.nodes[3].y - game.to_world(Vector2(300, 500)).y) < 1.0, "cut + paste moves the node to the mouse (y=%s)" % game.sim.nodes[3].y),
		# every node type draws and runs without errors
		func():
			var i := 0
			for t in Data.TYPES:
				var n := game.sim.add(t, -300 + (i % 8) * 140, 460 + (i / 8) * 90)
				if t == "assembler" or t == "miner" or t == "filter" or t == "split":
					n.mode = 1
				i += 1
			game.cam = Vector2(260, -180),
		func(): for i in 300: game.sim.update(0.1),
		func(): shot("13_all_nodes"); check(game.sim.nodes.size() > 25, "all node types placed"),
		func(): game.tab = "crypto"; game.sim.money = 50000,
		func(): shot("10_crypto_tab"),
		func(): game.tab = "phone",
		func(): shot("11_phone_tab"),
		func(): game.tab = "hw",
		func(): shot("12_hw_tab"),
	]


func _process(_d: float) -> bool:
	if wait > 0:
		wait -= 1
		return false
	if step >= steps.size():
		print("\nplay test: %d checks, %d failed" % [checks, failures])
		quit(1 if failures > 0 else 0)
		return false
	steps[step].call()
	step += 1
	wait = 2
	return false
