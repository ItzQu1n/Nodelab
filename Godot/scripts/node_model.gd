class_name NodeModel
extends RefCounted
## One node on the canvas (Downloader, CPU, Phone Shop...). Pure data, no drawing. (Ported from nodelab.py.)

var id: int
var type: String
var x: float
var y: float
var level: int = 1

var queue: Array = []
var busy = null          # the item being worked on, or null
var done := false
var timer := 0.0
var need := 1.0
var rr := 0              # round-robin pointer for outputs
var mode := 0
var dropped := 0
var stock: Dictionary = {}
var rr_in := -1
var flip := false
var outbox: Array = []   # CPU / GPU / Miner output waiting to leave
var etimer := 0.0
var acc := 0.0
var boost := 0.0         # seconds of boosted speed from CPU cycles
var bmult := 2.0
var coins: Dictionary = {}   # Crypto Seller / Auto Seller holdings


func _init(nid: int, t: String, px: float, py: float, lvl: int = 1) -> void:
	id = nid
	type = t
	x = px
	y = py
	level = lvl
	for k in Data.PART_KINDS:
		stock[k] = 0


var speed: float:
	get:
		return 1.0 + 0.5 * (level - 1)

var eff_speed: float:
	get:
		return speed * (bmult if boost > 0.0 else 1.0)


func in_port() -> Vector2:
	return Vector2(x + Data.NW if flip else x, y + Data.NH / 2)


func out_port() -> Vector2:
	return Vector2(x if flip else x + Data.NW, y + Data.NH / 2)
