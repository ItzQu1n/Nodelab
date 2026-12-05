class_name Rules
extends RefCounted
## Small pure helper functions that the game rules share. (Ported from nodelab.py.)


## Python-style round(): halves go to the nearest EVEN number, so results match the Python version exactly.
static func pyround(x: float) -> int:
	var f := floorf(x)
	var d := x - f
	if d < 0.5:
		return int(f)
	if d > 0.5:
		return int(f) + 1
	return int(f) if int(f) % 2 == 0 else int(f) + 1


static func money_fmt(v: float) -> String:
	if v >= 1e6:
		return "$%.2fM" % (v / 1e6)
	if v >= 1e4:
		return "$%.1fk" % (v / 1e3)
	return "$%d" % int(v)


static func is_file(k: String) -> bool:
	return Data.KINDS.has(k) or k == "archive"


## What a phone design needs, costs, sells for and how good it is.
static func design_stats(d: Dictionary) -> Dictionary:
	var needs := {"chip": 1, "screen": 1}
	var value: int = Data.BASE_VALUE
	var q: int = Data.BASE_Q
	var extra := 0
	for key in Data.OPT_ORDER:
		var opt: Array = Data.OPTIONS[key][int(d[key])]
		value += int(opt[1])
		q += int(opt[2])
		extra += int(opt[3])
		if Data.OPT_PARTS.has(key) and int(Data.OPT_PARTS[key][int(d[key])]) != 0:
			needs[key] = int(Data.OPT_PARTS[key][int(d[key])])
	var n := 0
	var cost := 0
	for k in needs:
		n += int(needs[k])
		cost += int(Data.PART_COST[k]) * int(needs[k])
	cost += extra
	return {"needs": needs, "value": value, "q": q, "extra": extra, "time": 6.0 + n - 2, "cost": cost}


## Filter node: does this file match the chosen mode?
static func matches(mode: int, it: Dictionary) -> bool:
	var k: String = it.get("kind", "")
	match mode:
		0:
			return it["size"] >= 3
		1:
			return it["size"] < 3
		2:
			return it["value"] >= 12
		3:
			return k == "text" or k == "image"
		4:
			return k == "audio" or k == "video"
		_:
			return k == "program"


static func hw_fx(key: String, lv: int) -> String:
	## Short "what this level does" text for the Overclock Tree.
	match key:
		"cpu_clock", "gpu_clock":
			return "+%d%% speed" % (20 * lv)
		"cpu_cores":
			return "+%d cycles/chip" % lv
		"cpu_boost":
			return "boost x%.2f" % (2 + 0.25 * lv)
		"cpu_time":
			return "%d s per cycle" % (int(Data.BOOST_SECS) + lv)
		"cpu_cap":
			return "cap %d s" % (int(Data.BOOST_CAP) + 20 * lv)
		"gpu_cores":
			return "%d hash/chip" % (Data.GPU_HASHES + 2 * lv)
		"gpu_eff":
			return "-%d%% hashes/coin" % (4 * lv)
		"hw_eff":
			return "+%d%% output" % (5 * lv)
		"quantum":
			return "+50% output" if lv > 0 else "x1.5 CPU + GPU output"
		"miner_rate":
			return "+%d%% speed" % (25 * lv)
		"miner_yield":
			return "+%d%% coin value" % (4 * lv)
	return ""
