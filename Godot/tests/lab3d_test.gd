extends SceneTree
## Dev helper: opens the 3D Phone Lab, turns the phone around, explodes it, drags it with the mouse, screenshots /tmp/lab_*.png

var game: Game
var step := 0
var wait := 0
var failures := 0
var checks := 0
var steps: Array = []


func _initialize() -> void:
	root.size = Vector2i(1100, 700)
	game = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	root.add_child(game)
	build_steps()


func check(cond: bool, label: String) -> void:
	checks += 1
	if not cond:
		failures += 1
		print("FAIL: ", label)


func shot(name: String) -> void:
	root.get_texture().get_image().save_png("/tmp/lab_%s.png" % name)


func key(code: int) -> void:
	for down in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = code
		ev.physical_keycode = code
		ev.pressed = down
		Input.parse_input_event(ev)


func mouse(p: Vector2, down: bool, rel: Vector2 = Vector2.ZERO, button: int = MOUSE_BUTTON_LEFT) -> void:
	if rel != Vector2.ZERO:
		var mv := InputEventMouseMotion.new()
		mv.position = p
		mv.global_position = p
		mv.relative = rel
		mv.button_mask = MOUSE_BUTTON_MASK_LEFT
		Input.parse_input_event(mv)
	else:
		var ev := InputEventMouseButton.new()
		ev.position = p
		ev.global_position = p
		ev.button_index = button
		ev.pressed = down
		Input.parse_input_event(ev)


func spread(img: Image, r: Rect2i) -> float:
	# how many different colours are in the area (a blank panel has almost none)
	var seen := {}
	for y in range(r.position.y, r.end.y, 3):
		for x in range(r.position.x, r.end.x, 3):
			seen[img.get_pixel(x, y).to_html(false)] = true
	return seen.size()


func build_steps() -> void:
	steps = [
		func():
			game.dev_do("unlock")
			game.sim.designs[0] = {"chip": 2, "screen": 1, "battery": 2, "case": 2, "camera": 2, "speaker": 2, "finish": 3}
			game.sim.designs[1] = {"chip": 0, "screen": 0, "battery": 0, "case": 0, "camera": 0, "speaker": 0, "finish": 0}
			key(KEY_L),
		func(): check(game.overlay == "lab" and game.overlays.phone_view.visible, "L opens the lab with the 3D view"),
		func():
			game.lab_pitch = 0.25
			game.lab_yaw = 0.3,
		func(): shot("0_front"),
	]
	var i := 1
	for yaw in [2.2, 3.14, 4.1, 5.3]:
		steps.append(func(): game.lab_pitch = 0.3; game.lab_yaw = yaw)
		steps.append(func(): shot("%d_yaw" % i))
		i += 1
	steps += [
		func(): key(KEY_E),
		func(): check(game.lab_explode, "E toggles the exploded view"),
		func(): for k in 40: await_frame_hint(),
	]
	i = 1
	for yaw in [0.4, 2.4, 3.14, 4.0, 5.2]:
		steps.append(func(): game.lab_pitch = 0.3; game.lab_yaw = yaw)
		steps.append(func(): shot("x%d_exploded" % i))
		i += 1
	steps += [
		func(): key(KEY_E),
		func(): game.lab_yaw = 0.5; game.lab_pitch = 0.2; game.lab_slot = 1,
		func(): shot("plain_design_B"),
		# drag with the mouse to rotate
		func():
			game.lab_slot = 0
			var c: Vector2 = game.overlays.lab_view.get_center()
			mouse(c, true),
		func():
			var c: Vector2 = game.overlays.lab_view.get_center()
			var y0 := game.lab_yaw
			mouse(c + Vector2(50, 0), true, Vector2(50, 0)),
		func():
			var c: Vector2 = game.overlays.lab_view.get_center()
			mouse(c + Vector2(50, 0), false),
		func(): check(game.overlays.phone_view.dragging == false, "releasing the mouse ends the drag"),
		func():
			var img := root.get_texture().get_image()
			var v: Rect2 = game.overlays.lab_view
			check(spread(img, Rect2i(int(v.position.x) + 4, int(v.position.y) + 4, int(v.size.x) - 8, int(v.size.y) - 8)) > 40, "the 3D view is not blank"),
	]


func await_frame_hint() -> void:
	pass


func _process(_d: float) -> bool:
	if wait > 0:
		wait -= 1
		return false
	if step >= steps.size():
		print("\nlab3d test: %d checks, %d failed" % [checks, failures])
		quit(1 if failures > 0 else 0)
		return false
	steps[step].call()
	step += 1
	wait = 3
	return false
