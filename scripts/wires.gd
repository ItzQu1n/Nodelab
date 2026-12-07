class_name Wires
extends RefCounted
## Wire shapes (curved / straight / angled) and the maths for hit-testing and moving dots along them.


static func bez(p0: Vector2, p3: Vector2, t: float, so: int = 1, si: int = -1) -> Vector2:
	var dx := maxf(60.0, absf(p3.x - p0.x) * 0.5)
	var p1 := Vector2(p0.x + so * dx, p0.y)
	var p2 := Vector2(p3.x + si * dx, p3.y)
	var u := 1.0 - t
	return Vector2(
		pow(u, 3) * p0.x + 3 * u * u * t * p1.x + 3 * u * t * t * p2.x + pow(t, 3) * p3.x,
		pow(u, 3) * p0.y + 3 * u * u * t * p1.y + 3 * u * t * t * p2.y + pow(t, 3) * p3.y)


## style 0 = curved, 1 = straight, 2 = angled. so = side the output leaves toward, si = side the input faces.
static func pts(a: Vector2, b: Vector2, style: int, so: int = 1, si: int = -1) -> PackedVector2Array:
	if style == 1:
		return PackedVector2Array([a, b])
	if style == 2:
		if si == -so and (b.x - a.x) * so >= 40.0:
			var mx := (a.x + b.x) / 2.0
			return PackedVector2Array([a, Vector2(mx, a.y), Vector2(mx, b.y), b])
		var sa := Vector2(a.x + so * 30, a.y)
		var sb := Vector2(b.x + si * 30, b.y)
		var my := (a.y + b.y) / 2.0
		return PackedVector2Array([a, sa, Vector2(sa.x, my), Vector2(sb.x, my), sb, b])
	var out := PackedVector2Array()
	for i in range(25):
		out.append(bez(a, b, i / 24.0, so, si))
	return out


static func path_at(p: PackedVector2Array, t: float) -> Vector2:
	var segs: Array = []
	var total := 0.0
	for i in range(p.size() - 1):
		var l := p[i].distance_to(p[i + 1])
		segs.append(l)
		total += l
	if total == 0.0:
		total = 1.0
	var d := clampf(t, 0.0, 1.0) * total
	for i in range(segs.size()):
		var sl: float = segs[i]
		if d <= sl or i == segs.size() - 1:
			var f := d / sl if sl > 0.0 else 0.0
			f = minf(1.0, f)
			return p[i].lerp(p[i + 1], f)
		d -= sl
	return p[p.size() - 1]


static func seg_dist(p: Vector2, a: Vector2, b: Vector2) -> float:
	var d := b - a
	var ln := d.length_squared()
	var t := 0.0 if ln == 0.0 else clampf((p - a).dot(d) / ln, 0.0, 1.0)
	return p.distance_to(a + d * t)


static func near_path(p: PackedVector2Array, pt: Vector2, r: float = 8.0) -> bool:
	for i in range(p.size() - 1):
		if seg_dist(pt, p[i], p[i + 1]) < r:
			return true
	return false
