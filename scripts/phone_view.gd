class_name PhoneView
extends SubViewportContainer
## The real 3D phone in the Phone Lab: drag to rotate, wheel to zoom, E (or the button) to explode it.

var g: Game
var vp: SubViewport
var model: Node3D
var cam: Camera3D
var meshes := {}           # part_id -> MeshInstance3D
var mats := {}             # part_id -> StandardMaterial3D
var explode_t := 0.0
var distance := 6.0
var dragging := false


func _init() -> void:
	stretch = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	vp = SubViewport.new()
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.handle_input_locally = false
	add_child(vp)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color8(22, 26, 38)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.62, 0.64, 0.7)
	env.ambient_light_energy = 1.0
	var we := WorldEnvironment.new()
	we.environment = env
	vp.add_child(we)
	var light := DirectionalLight3D.new()
	light.rotation_degrees = Vector3(-40, 35, 0)
	light.light_energy = 0.9
	vp.add_child(light)
	var fill := DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(30, -140, 0)
	fill.light_energy = 0.35
	vp.add_child(fill)
	cam = Camera3D.new()
	cam.fov = 30.0
	cam.position = Vector3(0, 0, distance)
	vp.add_child(cam)
	model = Node3D.new()
	vp.add_child(model)


func _gui_input(event: InputEvent) -> void:
	var mb := event as InputEventMouseButton
	if mb != null:
		if mb.button_index == MOUSE_BUTTON_LEFT:
			dragging = mb.pressed
		elif mb.pressed and mb.button_index == MOUSE_BUTTON_WHEEL_UP:
			distance = maxf(3.5, distance - 0.4)
		elif mb.pressed and mb.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			distance = minf(10.0, distance + 0.4)
		return
	var mm := event as InputEventMouseMotion
	if mm != null and dragging:
		g.lab_yaw += mm.relative.x * 0.01
		g.lab_pitch = clampf(g.lab_pitch + mm.relative.y * 0.01, -1.2, 1.2)


func _mat(id: String) -> StandardMaterial3D:
	if not mats.has(id):
		var m := StandardMaterial3D.new()
		m.roughness = 0.55
		m.metallic = 0.05
		mats[id] = m
	return mats[id]


func _process(delta: float) -> void:
	if not visible or g == null:
		return
	if not dragging:
		g.lab_yaw += delta * 0.7
	var target := 1.0 if g.lab_explode else 0.0
	explode_t = move_toward(explode_t, target, delta * 2.5)
	var ease := explode_t * explode_t * (3.0 - 2.0 * explode_t)
	cam.position = Vector3(0, 0, distance)
	model.basis = Basis(Vector3.RIGHT, g.lab_pitch) * Basis(Vector3.UP, g.lab_yaw)
	var d: Dictionary = g.sim.designs[g.lab_slot]
	var a := PhoneModel.parts(d, false)
	var b := PhoneModel.parts(d, true)
	var ids := {}
	for k in b:
		ids[k] = true
	for k in a:
		ids[k] = true
	for id in ids:
		var pa = a.get(id, null)
		var pb = b.get(id, null)
		var node: MeshInstance3D = meshes.get(id, null)
		if node == null:
			node = MeshInstance3D.new()
			node.mesh = BoxMesh.new()
			node.material_override = _mat(id)
			model.add_child(node)
			meshes[id] = node
		var c: Vector3
		var sz: Vector3
		var col: Color
		if pa != null and pb != null:
			c = pa["c"].lerp(pb["c"], ease)
			sz = pa["size"].lerp(pb["size"], ease)
			col = pa["col"].lerp(pb["col"], ease)
		elif pb != null:                       # only exists when exploded: grows out of the middle
			c = Vector3.ZERO.lerp(pb["c"], ease)
			sz = pb["size"] * ease
			col = pb["col"]
		else:
			c = pa["c"]
			sz = pa["size"]
			col = pa["col"]
		node.visible = sz.x > 0.001 and sz.y > 0.001 and sz.z > 0.001
		node.position = c
		(node.mesh as BoxMesh).size = Vector3(maxf(sz.x, 0.0001), maxf(sz.y, 0.0001), maxf(sz.z, 0.0001))
		var m := _mat(id)
		m.albedo_color = col
		var src: Dictionary = pb if pb != null else pa
		if src.get("emit", false):
			m.emission_enabled = true
			m.emission = col
			m.emission_energy_multiplier = 0.55
