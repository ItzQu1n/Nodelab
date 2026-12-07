class_name PhoneModel
extends RefCounted
## The shape of a phone design as a set of boxes (ported from the Python 3D viewer).
## x = right, y = up, z = toward the viewer (the screen faces +z). Returns {part_id: {c, size, col}}.


static func _tint(c: Array, f: float) -> Color:
	return Color8(clampi(int(c[0] * f), 0, 255), clampi(int(c[1] * f), 0, 255), clampi(int(c[2] * f), 0, 255))


static func parts(d: Dictionary, exploded: bool) -> Dictionary:
	var base: Array = Data.FINISHES[int(d["finish"])][1]
	var cs := int(d["case"])
	var bat := int(d["battery"])
	var cam := int(d["camera"])
	var spk := int(d["speaker"])
	var chip := int(d["chip"])
	var scr := int(d["screen"])
	var body_col := UI.c(base)
	if cs == 2:
		body_col = Color8(mini(255, base[0] + 30), mini(255, base[1] + 30), mini(255, base[2] + 30))   # metal looks brighter
	elif cs == 0:
		body_col = _tint(base, 0.6)                                                                    # bare frame looks plain
	var glow := Color8(95, 150, 235) if scr > 0 else Color8(70, 120, 190)
	var sw := 0.97 if scr > 0 else 0.92
	var sh := 1.93 if scr > 0 else 1.86
	var out := {}
	var back_z := 0.0
	var scr_z := 0.0
	if exploded:
		var sep := 0.5
		var zb := -1.5 * sep
		var zbat := -0.5 * sep
		var zchip := 0.5 * sep
		var zscr := 1.5 * sep
		out["body"] = {"c": Vector3(0, 0, zb), "size": Vector3(1.0, 2.0, 0.06), "col": body_col}
		back_z = zb - 0.03
		if bat > 0:
			out["battery"] = {"c": Vector3(0, -0.1, zbat), "size": Vector3(0.72, 1.1, 0.06) if bat == 1 else Vector3(0.84, 1.45, 0.08), "col": Color8(120, 220, 100)}
		out["board"] = {"c": Vector3(0, 0.2, zchip), "size": Vector3(0.8, 1.2, 0.03), "col": Color8(40, 110, 70)}
		var chip_cols := [Color8(200, 200, 210), Color8(240, 160, 60), Color8(255, 235, 120)]
		var chip_sizes := [0.22, 0.28, 0.36]
		out["chip"] = {"c": Vector3(0, 0.35, zchip + 0.03), "size": Vector3(chip_sizes[chip], chip_sizes[chip], 0.04), "col": chip_cols[chip]}
		out["screen"] = {"c": Vector3(0, 0, zscr), "size": Vector3(sw, sh, 0.03), "col": Color8(28, 36, 58)}
		scr_z = zscr + 0.02
	else:
		var thick: float = [0.12, 0.16, 0.18][cs]
		out["body"] = {"c": Vector3(0, 0, 0), "size": Vector3(1.0, 2.0, thick), "col": body_col}
		back_z = -thick / 2.0
		scr_z = thick / 2.0 + 0.015
		out["screen"] = {"c": Vector3(0, 0, scr_z), "size": Vector3(sw, sh, 0.03), "col": Color8(28, 36, 58)}
		scr_z += 0.02
	out["glow"] = {"c": Vector3(0, 0, scr_z), "size": Vector3(sw - 0.08, sh - 0.12, 0.01), "col": glow, "emit": true}
	for i in range(cam):
		var y: float = 0.72 if cam == 1 else [0.8, 0.5][i]
		out["cam%d_base" % i] = {"c": Vector3(-0.22, y, back_z - 0.03), "size": Vector3(0.4, 0.42 if cam == 1 else 0.26, 0.06), "col": Color8(30, 32, 40)}
		out["cam%d_lens" % i] = {"c": Vector3(-0.22, y, back_z - 0.07), "size": Vector3(0.18, 0.18, 0.04), "col": Color8(90, 140, 220)}
	var xs: Array = []
	if spk == 1:
		xs = [0.0]
	elif spk >= 2:
		xs = [-0.09, 0.0, 0.09]
	for i in range(xs.size()):
		out["spk%d" % i] = {"c": Vector3(xs[i], 0.955, scr_z + 0.005), "size": Vector3(0.05, 0.03, 0.02), "col": Color8(20, 22, 28)}
	return out
