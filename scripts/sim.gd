class_name Sim
extends RefCounted
## The whole game simulation: nodes, wires, money, research, phones, crypto, rebirth, saving.
## No drawing in here, so it can be tested without a window. Ported from nodelab.py v0.8.4.

var nodes: Dictionary = {}        # id -> NodeModel (insertion order matters, like the Python dict)
var links: Array = []             # {a, b, items: [{p, it}]}
var money := 100.0
var total := 0.0
var uploaded := 0
var nid := 1
var rp := 0.0
var research: Dictionary = {}     # used as a set: {"compress": true}
var by_kind: Dictionary = {}
var market: Dictionary = {}
var mkt_t := 0.0
var hw: Dictionary = {}
var rules: Dictionary = {}
var parts_spent := 0.0
var demand := 1.0
var critic := 50.0
var phones_sold := 0
var reviews: Array = []
var events: Array = []
var rebirths := 0
var rb := 0
var rb_total := 0
var lifetime := 0.0
var rb_upgrades: Dictionary = {}
var designs: Array = []
var trend := 2
var trend_t := 0.0
var rng := RandomNumberGenerator.new()


## starter = false gives an empty canvas (handy for tests). seed_value >= 0 makes the randomness repeatable.
func _init(starter: bool = true, seed_value: int = -1) -> void:
	if seed_value >= 0:
		rng.seed = seed_value
	else:
		rng.randomize()
	for k in Data.KINDS:
		by_kind[k] = [0, 0.0]
	for k in ["phone", "archive", "crypto"]:
		by_kind[k] = [0, 0.0]
	market = fresh_market()
	rules = Data.DEFAULT_RULES.duplicate()
	for d in Data.DEFAULT_DESIGNS:
		designs.append(d.duplicate())
	if starter:
		add("download", 120, 260)
		add("upload", 640, 260)
		events.append("Tip: wire files into a Research Lab to earn RP")


static func fresh_market() -> Dictionary:
	var m := {}
	for c in Data.COIN_ORDER:
		m[c] = {"x": 0.0, "price": Data.COINS[c]["price"], "hist": [Data.COINS[c]["price"]]}
	return m


# ----- crypto -----
func coin_ok(c: String) -> bool:
	var need = Data.COINS[c]["need"]
	return research.has("crypto") and (need == null or research.has(need))


func held(c: String) -> int:
	var t := 0
	for n in nodes.values():
		if n.type in Data.SELLERS:
			t += int(n.coins.get(c, 0))
	return t


func sell_coins(n: NodeModel, c: String) -> float:
	var cnt: int = int(n.coins.get(c, 0))
	if cnt <= 0:
		return 0.0
	var pay: float = cnt * market[c]["price"] * coin_mult * income_mult
	n.coins[c] = 0
	money += pay
	total += pay
	var bk: Array = by_kind["crypto"]
	bk[0] += cnt
	bk[1] += pay
	return pay


func sell_all(c: String = "") -> float:
	var pay := 0.0
	for n in nodes.values():
		if n.type in Data.SELLERS:
			var which: Array = [c] if c != "" else n.coins.keys()
			for cc in which:
				pay += sell_coins(n, cc)
	return pay


# ----- hardware (overclock tree) -----
func hw_lvl(k: String) -> int:
	return int(hw.get(k, 0))


func hw_cost(k: String) -> int:
	var d: Dictionary = Data.HW[k]
	return int(float(d["base"]) * pow(float(d["grow"]), hw_lvl(k)))


func hw_state(k: String) -> String:
	var d: Dictionary = Data.HW[k]
	var lv := hw_lvl(k)
	if lv >= int(d["max"]):
		return "max"
	for req in d["req"]:
		if hw_lvl(req[0]) < int(req[1]):
			return "locked"
	return "ready" if money >= hw_cost(k) else "poor"


func buy_hw(k: String) -> bool:
	if hw_state(k) != "ready":
		return false
	money -= hw_cost(k)
	hw[k] = hw_lvl(k) + 1
	return true


var hw_eff: float:
	get:
		return 1.0 + 0.05 * hw_lvl("hw_eff") + (0.5 if hw_lvl("quantum") > 0 else 0.0)

var cycles_per_chip: int:
	get:
		return maxi(1, Rules.pyround((Data.CPU_CYCLES + hw_lvl("cpu_cores")) * hw_eff))

var hashes_per_chip: int:
	get:
		return maxi(1, Rules.pyround((Data.GPU_HASHES + 2 * hw_lvl("gpu_cores")) * hw_eff))

var cpu_speed_mult: float:
	get:
		return 1.0 + 0.2 * hw_lvl("cpu_clock")

var gpu_speed_mult: float:
	get:
		return 1.0 + 0.2 * hw_lvl("gpu_clock")

var miner_speed_mult: float:
	get:
		return 1.0 + 0.25 * hw_lvl("miner_rate")

var boost_mult: float:
	get:
		return 2.0 + 0.25 * hw_lvl("cpu_boost")

var boost_secs: float:
	get:
		return Data.BOOST_SECS + hw_lvl("cpu_time")

var boost_cap: float:
	get:
		return Data.BOOST_CAP + 20 * hw_lvl("cpu_cap")

var coin_mult: float:
	get:
		return 1.0 + 0.04 * hw_lvl("miner_yield")


func coin_need(c: String) -> float:
	return Data.COINS[c]["hashes"] * (1.0 - 0.04 * hw_lvl("gpu_eff"))


func _market_tick(dt: float) -> void:
	for c in market:
		var m: Dictionary = market[c]
		var v: float = Data.COINS[c]["vol"]
		if v != 0.0:
			m["x"] += -0.01 * m["x"] * dt + v * 0.1414 * sqrt(dt) * rng.randfn(0.0, 1.0)
			m["x"] = maxf(-1.0, minf(1.1, m["x"]))
			m["price"] = Data.COINS[c]["price"] * exp(m["x"])
	mkt_t += dt
	if mkt_t >= 4.0:
		mkt_t = 0.0
		for c in market:
			var m: Dictionary = market[c]
			m["hist"].append(m["price"])
			while m["hist"].size() > 90:
				m["hist"].pop_front()


# ----- progression -----
func lvl(key: String) -> int:
	return int(rb_upgrades.get(key, 0))


var level_cap: int:
	get:
		var n := 0
		for k in ["caps1", "caps2", "caps3"]:
			if research.has(k):
				n += 1
		return 5 + 5 * n + lvl("cap")

var income_mult: float:
	get:
		return 1.0 + 0.1 * lvl("income") + 0.05 * rebirths

var research_mult: float:
	get:
		return 1.0 + 0.1 * lvl("research")

var rebirth_gain: int:
	get:
		return int(pow(total / Data.REBIRTH_BASE, 0.5))


func buy_rebirth(key: String) -> bool:
	var lv := lvl(key)
	if lv >= int(Data.REBIRTH_UPGRADES[key]["max"]) or rb < lv + 1:
		return false
	rb -= lv + 1
	rb_upgrades[key] = lv + 1
	return true


## Returns the new run (a fresh Sim keeping your permanent stuff), or null if you can't rebirth yet.
func rebirth():
	var gain := rebirth_gain
	if gain < 1:
		return null
	var s := Sim.new(true, rng.randi())
	s.events = []
	s.rebirths = rebirths + 1
	s.rb = rb + gain
	s.rb_total = rb_total + gain
	s.rb_upgrades = rb_upgrades.duplicate()
	s.lifetime = lifetime + total
	s.designs = []
	for d in designs:
		s.designs.append(d.duplicate())
	s.by_kind = {}
	for k in by_kind:
		s.by_kind[k] = by_kind[k].duplicate()
	s.parts_spent = parts_spent
	s.phones_sold = phones_sold
	s.market = {}
	for c in market:
		s.market[c] = {"x": market[c]["x"], "price": market[c]["price"], "hist": market[c]["hist"].duplicate()}
	s.rules = rules.duplicate()
	s.money = 100.0 + 500 * s.lvl("start")
	s.events.append("Reborn! +%d rebirth points" % gain)
	return s


func unlocked(t: String) -> bool:
	return t == "download" or t == "upload" or t == "lab" or research.has(Data.UNLOCK.get(t, ""))


var phone_lab_open: bool:
	get:
		return research.has("phones")


func cost(t: String) -> int:
	return int(float(Data.TYPES[t]["cost"]) * (0.85 if research.has("discount") else 1.0))


func upgrade_cost(n: NodeModel) -> int:
	return int(float(cost(n.type)) * pow(1.8, n.level) * 0.9)


func upgrade(n: NodeModel) -> bool:
	if n.level >= level_cap:
		return false
	var c := upgrade_cost(n)
	if money >= c:
		money -= c
		n.level += 1
		return true
	return false


var wire_speed: float:
	get:
		return 1.2 if research.has("wires") else 0.8

var qcap: int:
	get:
		return 8 if research.has("buffers") else 4


func research_state(k: String) -> String:
	var r: Dictionary = Data.RESEARCH[k]
	if research.has(k):
		return "owned"
	if r.get("soon", false):
		return "soon"
	for q in r["req"]:
		if not research.has(q):
			return "locked"
	return "ready" if rp >= r["cost"] else "poor"


func buy_research(k: String) -> bool:
	if research_state(k) == "ready":
		rp -= Data.RESEARCH[k]["cost"]
		research[k] = true
		return true
	return false


# ----- phone designs and market -----
func option_ok(key: String, idx: int) -> bool:
	var need = Data.OPT_RESEARCH.get("%s:%d" % [key, idx], null)
	return need == null or research.has(need)


func design_ok(d: Dictionary) -> bool:
	for k in Data.OPT_ORDER:
		if not option_ok(k, int(d[k])):
			return false
	return true


func set_option(slot: int, key: String, idx: int) -> bool:
	if key == "finish":
		designs[slot]["finish"] = idx % Data.FINISHES.size()
		return true
	if not option_ok(key, idx):
		return false
	designs[slot][key] = idx
	return true


func sell_phone(it: Dictionary) -> float:
	var quality: float = minf(100.0, float(it.get("q", 50)) + (30.0 if it.get("tested", false) else 0.0))
	critic += (quality - critic) * 0.08
	var price: float = float(it["value"]) * (0.7 + critic / 100.0 * 0.6) * demand
	if int(it.get("finish", -1)) == trend:
		price *= 1.08
	demand = maxf(0.3, demand - 0.04)
	phones_sold += 1
	if phones_sold % 10 == 0:
		review()
	return price


func review() -> void:
	var score: int = maxi(1, mini(10, Rules.pyround(critic / 10.0)))
	var name: String = Data.CRITICS[(phones_sold / 10 - 1) % Data.CRITICS.size()]
	var blurb := ""
	if score >= 9:
		blurb = "A must-buy"
	elif score >= 7:
		blurb = "Great and well tested"
	elif score >= 5:
		blurb = "Decent but rough"
	else:
		blurb = "Untested and it shows"
	reviews.append([name, score, blurb])
	while reviews.size() > 6:
		reviews.pop_front()
	demand = minf(1.5, demand + (score - 5) * 0.03)
	events.append("%s gives your phone %d/10" % [name, score])


## T key / mode button: step through the node's modes.
func cycle(n: NodeModel) -> void:
	if n.type == "miner":
		for _i in range(Data.COIN_ORDER.size()):
			n.mode = (n.mode + 1) % Data.COIN_ORDER.size()
			if coin_ok(Data.COIN_ORDER[n.mode]):
				break
		n.acc = 0.0
	elif n.type in Data.SELLERS:
		n.mode = (n.mode + 1) % Data.MODES[n.type].size()
	elif n.type == "assembler":
		n.mode = (n.mode + 1) % Data.DESIGN_NAMES.size()
	elif Data.MODES.has(n.type):
		n.mode = (n.mode + 1) % Data.MODES[n.type].size()


# ----- graph rules -----
func can_accept(n: NodeModel, it: Dictionary) -> bool:
	var k: String = it.get("kind", "")
	var t := n.type
	var cap: int = {"buffer": 20, "archiver": 8, "partstore": 30}.get(t, qcap)
	if k == "cycle" and not (t in Data.RELAYS):
		return t in Data.BOOSTABLE and n.boost < boost_cap - 1
	if t == "cpu" or t == "gpu":
		return k == "chip" and n.queue.size() < cap
	if t == "miner":
		return k == "hash" and n.queue.size() < cap
	if t in Data.SELLERS:
		return k == "coin" and n.queue.size() < cap
	if t == "assembler":
		var needs: Dictionary = Rules.design_stats(designs[n.mode])["needs"]
		return needs.has(k) and n.stock[k] < maxi(4, 2 * int(needs[k]))
	if t == "partstore":
		return k in Data.PART_KINDS and n.queue.size() < cap
	if t == "tester":
		return k == "phone" and not it.get("tested", false) and n.queue.size() < cap
	if t == "shop" or t == "phonelab":
		return k == "phone" and n.queue.size() < cap
	if t in ["compress", "encrypt", "upload", "lab", "archiver"]:
		return Rules.is_file(k) and n.queue.size() < cap
	if t == "marketing":
		return false
	return n.queue.size() < cap


func new_file() -> Dictionary:
	var w: Dictionary = Data.WEIGHTS_BETTER if research.has("sources") else Data.WEIGHTS
	var tot := 0.0
	for k in w:
		tot += float(w[k])
	var r := rng.randf() * tot
	var pick: String = w.keys()[0]
	var acc := 0.0
	for k in w:
		acc += float(w[k])
		if r < acc:
			pick = k
			break
	return {"kind": pick, "size": Data.KINDS[pick]["size"], "value": Data.KINDS[pick]["value"]}


func add(t: String, x: float, y: float) -> NodeModel:
	var n := NodeModel.new(nid, t, x, y)
	nodes[n.id] = n
	nid += 1
	return n


func outs(n: NodeModel) -> Array:
	var r: Array = []
	for l in links:
		if l["a"] == n.id:
			r.append(l)
	return r


func connect_nodes(a: int, b: int) -> bool:
	var na: NodeModel = nodes[a]
	var nb: NodeModel = nodes[b]
	if a == b or not Data.TYPES[na.type]["out"] or not Data.TYPES[nb.type]["inp"]:
		return false
	for l in links:
		if l["a"] == a and l["b"] == b:
			return false
	if nb.type == "split":
		for l in links:
			if l["b"] == b:
				return false
	if na.type == "merge":
		for l in links:
			if l["a"] == a:
				return false
	if na.type == "filter" and outs(na).size() >= 2:
		return false
	var no_cpu := ["gpu", "miner", "seller", "autoseller"]   # crypto nodes whose output a normal node can't use
	if nb.type in ["compress", "encrypt", "upload", "lab", "archiver"] and na.type in Data.PART_NODES + Data.PHONE_NODES + no_cpu:
		return false
	if nb.type == "assembler" and na.type in Data.FILE_NODES + Data.PHONE_NODES + no_cpu:
		return false
	if nb.type == "partstore" and na.type in Data.FILE_NODES + Data.PHONE_NODES + Data.CRYPTO_NODES:
		return false
	if nb.type in ["tester", "shop", "phonelab"] and na.type in Data.FILE_NODES + Data.PART_NODES + no_cpu:
		return false
	var chip_bad: Array = Data.FILE_NODES + Data.PHONE_NODES + ["miner", "seller", "autoseller"]
	for t in Data.PART_NODES:
		if t != "chipfab" and t != "partstore":
			chip_bad.append(t)
	if nb.type == "cpu" and (na.type in chip_bad or na.type in ["cpu", "gpu"]):
		return false
	if nb.type == "gpu" and (na.type in chip_bad or na.type == "gpu"):
		return false
	if nb.type == "miner" and na.type in Data.FILE_NODES + Data.PHONE_NODES + Data.PART_NODES + ["miner"] + Data.SELLERS:
		return false
	if nb.type in Data.SELLERS and na.type in Data.FILE_NODES + Data.PHONE_NODES + Data.PART_NODES + ["cpu", "gpu"] + Data.SELLERS:
		return false
	if nb.type == "tester" and na.type == "tester":
		return false
	links.append({"a": a, "b": b, "items": []})
	return true


func delete_node(node_id: int) -> void:
	var n: NodeModel = nodes[node_id]
	if n.type in Data.SELLERS:     # don't lose coins: cash them in
		for c in n.coins.keys():
			sell_coins(n, c)
	nodes.erase(node_id)
	money += Data.TYPES[n.type]["cost"] * 0.5
	var keep: Array = []
	for l in links:
		if l["a"] != node_id and l["b"] != node_id:
			keep.append(l)
	links = keep


func emit(n: NodeModel, item: Dictionary) -> bool:
	var o := outs(n)
	if o.is_empty():
		return false
	if n.type == "filter":
		var hit := Rules.matches(n.mode, item)
		if not hit and o.size() < 2:
			n.dropped += 1
			return true
		var l: Dictionary = o[0 if hit else 1]
		if l["items"].size() < 6:
			l["items"].append({"p": 0.0, "it": item})
			return true
		return false
	var overflow := n.type == "split" and n.mode == 1
	var start := 0 if overflow else n.rr
	for k in range(o.size()):
		var l: Dictionary = o[(start + k) % o.size()]
		if l["items"].size() < 6:
			l["items"].append({"p": 0.0, "it": item})
			if not overflow:
				n.rr = (start + k + 1) % o.size()
			return true
	return false


## Part Storage: hand out the first stored part that a connected node can actually use right now,
## so a mix of parts never gets stuck behind one kind the Assembler is already full of.
func _store_emit(n: NodeModel) -> bool:
	var o := outs(n)
	if o.is_empty():
		return false
	for qi in range(n.queue.size()):
		var it: Dictionary = n.queue[qi]
		for k in range(o.size()):
			var l: Dictionary = o[(n.rr + k) % o.size()]
			if l["items"].size() >= 6:
				continue
			var same := 0
			for e in l["items"]:
				if e["it"].get("kind", "") == it.get("kind", ""):
					same += 1
			if same >= 2:
				continue
			if not can_accept(nodes[l["b"]], it):
				continue
			l["items"].append({"p": 0.0, "it": it})
			n.queue.remove_at(qi)
			n.rr = (n.rr + k + 1) % o.size()
			return true
	return false


# ----- simulation step -----
func update(dt: float) -> void:
	demand += (1.0 - demand) * minf(1.0, 0.05 * dt)
	_market_tick(dt)
	trend_t += dt
	if trend_t >= 300.0:
		trend_t = 0.0
		trend = (trend + rng.randi_range(1, Data.FINISHES.size() - 1)) % Data.FINISHES.size()
		events.append("Trending finish: %s (+8%% price)" % Data.FINISHES[trend][0])
	for n in nodes.values():
		var sp: float = n.speed
		if n.boost > 0.0:
			sp *= boost_mult
			n.bmult = boost_mult
			if n.busy != null:
				n.boost = maxf(0.0, n.boost - dt)
		if n.type == "marketing":
			var spend: float = 4.0 * n.level * dt
			if money >= spend:
				money -= spend
				demand = minf(1.5, demand + 0.02 * n.level * dt)
			continue
		if n.type in Data.SOURCES:
			if n.type == "download":
				n.need = 2.0 / sp
			else:
				n.need = float(Data.PART_DEF[n.type]["time"]) / sp
			n.timer = minf(n.timer + dt, n.need)
			if n.timer >= n.need:
				var item: Dictionary
				var price: float
				if n.type == "download":
					item = new_file()
					price = 0.0
				else:
					var pd: Dictionary = Data.PART_DEF[n.type]
					item = {"kind": pd["kind"], "size": pd["size"], "value": 0}
					price = float(pd["cost"])
				if money >= price and emit(n, item):
					money -= price
					parts_spent += price
					n.timer = 0.0
			continue
		if n.type == "partstore":
			n.timer = minf(n.timer + dt, 1.0)
			if not n.queue.is_empty() and n.timer >= 0.3 / sp and _store_emit(n):
				n.timer = 0.0
			continue
		if n.type in ["cpu", "gpu", "miner"]:
			n.etimer = minf(n.etimer + dt, 1.0)
			if not n.outbox.is_empty() and n.etimer >= 0.15 / sp and emit(n, n.outbox[0]):
				n.outbox.pop_front()
				n.etimer = 0.0
			if n.busy == null and not n.queue.is_empty() and n.outbox.size() < 12:
				n.busy = n.queue.pop_front()
				n.timer = 0.0
				n.done = false
				var hwm: float = {"cpu": cpu_speed_mult, "gpu": gpu_speed_mult, "miner": miner_speed_mult}[n.type]
				n.need = {"cpu": 2.0, "gpu": 2.5, "miner": 1.0}[n.type] / (sp * hwm)
			if n.busy != null:
				n.timer += dt
				if n.timer >= n.need:
					n.busy = null
					if n.type == "cpu":
						for _i in range(cycles_per_chip):
							n.outbox.append({"kind": "cycle", "size": 1, "value": 0})
					elif n.type == "gpu":
						for _i in range(hashes_per_chip):
							n.outbox.append({"kind": "hash", "size": 1, "value": 0})
					else:
						if not coin_ok(Data.COIN_ORDER[n.mode]):
							n.mode = 0
							n.acc = 0.0
						n.acc += 1.0
						var cname: String = Data.COIN_ORDER[n.mode]
						var need := coin_need(cname)
						if n.acc >= need - 1e-9:
							n.acc -= need
							n.outbox.append({"kind": "coin", "coin": cname, "size": 1, "value": 0})
			continue
		if n.type in Data.SELLERS:
			while not n.queue.is_empty():
				var it2: Dictionary = n.queue.pop_front()
				n.coins[it2["coin"]] = int(n.coins.get(it2["coin"], 0)) + 1
			if n.mode == 0:
				for c in n.coins.keys():
					if int(n.coins[c]) <= 0:
						continue
					if n.type == "seller":                       # Crypto Seller: sell at whatever the price is
						sell_coins(n, c)
					else:                                        # Auto Seller: only at your set prices
						var ratio: float = market[c]["price"] / Data.COINS[c]["price"]
						if Data.COINS[c]["vol"] == 0.0 or ratio * 100.0 >= float(rules.get(c, 130)):
							sell_coins(n, c)
			continue
		if n.type == "assembler" and n.busy == null:
			var d: Dictionary = designs[n.mode]
			var st: Dictionary = Rules.design_stats(d)
			var enough := true
			for k in st["needs"]:
				if n.stock[k] < int(st["needs"][k]):
					enough = false
			if design_ok(d) and money >= st["extra"] and enough:
				for k in st["needs"]:
					n.stock[k] -= int(st["needs"][k])
				money -= st["extra"]
				parts_spent += st["extra"]
				n.busy = {"kind": "phone", "size": 3, "value": st["value"], "q": st["q"],
						"tier": Data.DESIGN_NAMES[n.mode], "finish": d["finish"]}
				n.timer = 0.0
				n.done = false
				n.need = float(st["time"]) / sp
		if n.type == "archiver" and n.busy == null and n.queue.size() >= 4:
			var batch: Array = n.queue.slice(0, 4)
			n.queue = n.queue.slice(4)
			var sz := 0.0
			var val := 0.0
			for b in batch:
				sz += float(b["size"])
				val += float(b["value"])
			n.busy = {"kind": "archive", "size": maxf(0.5, sz * 0.7), "value": val * 1.25}
			n.timer = 0.0
			n.done = false
			n.need = 2.0 / sp
		if n.type != "archiver" and n.busy == null and not n.queue.is_empty():
			n.busy = n.queue.pop_front()
			n.timer = 0.0
			n.done = false
			var it3: Dictionary = n.busy
			var times := {"compress": 1.5, "encrypt": 2.0, "split": 0.2, "merge": 0.2, "filter": 0.3,
					"buffer": 0.3, "tester": 3.0, "shop": 1.0, "shredder": 0.1, "phonelab": 3.0}
			n.need = float(times.get(n.type, float(it3["size"]) / 1.5)) / sp
		if n.busy != null:
			var it4: Dictionary = n.busy
			if not n.done:
				n.timer += dt
				if n.timer >= n.need:
					n.done = true
					if n.type == "compress":
						it4["size"] = maxf(0.5, float(it4["size"]) * 0.5)
					elif n.type == "encrypt":
						it4["value"] = float(it4["value"]) * 2
					elif n.type == "tester":
						it4["value"] = float(it4["value"]) * 1.5
						it4["tested"] = true
			if n.done:
				if n.type == "upload" or n.type == "shop":
					var base: float = sell_phone(it4) if n.type == "shop" else float(it4["value"])
					var pay := base * income_mult
					money += pay
					total += pay
					if n.type == "upload":
						uploaded += 1
					var kk: String = it4.get("kind", "text")
					if not by_kind.has(kk):
						by_kind[kk] = [0, 0.0]
					by_kind[kk][0] += 1
					by_kind[kk][1] += pay
					n.busy = null
				elif n.type == "lab":
					rp += maxi(1, Rules.pyround(float(it4["value"]) / 6.0)) * research_mult
					n.busy = null
				elif n.type == "phonelab":
					rp += maxi(1, Rules.pyround(float(it4["value"]) / 12.0)) * research_mult
					n.busy = null
				elif n.type == "shredder":
					n.busy = null
				elif emit(n, it4):
					n.busy = null
	_deliver(dt)


## Move items along wires and hand them to nodes. When several wires feed one node,
## free slots are given out round-robin so no wire gets starved.
func _deliver(dt: float) -> void:
	var ready := {}
	for gi in range(links.size()):
		var l: Dictionary = links[gi]
		var any_ready := false
		for e in l["items"]:
			e["p"] = minf(1.0, e["p"] + dt * wire_speed)
			if e["p"] >= 1.0:
				any_ready = true
		if any_ready:
			if not ready.has(l["b"]):
				ready[l["b"]] = []
			ready[l["b"]].append([gi, l])
	for tid in ready:
		var tgt: NodeModel = nodes[tid]
		var entries: Array = ready[tid]
		var moved := true
		while moved:
			moved = false
			var order: Array = entries.duplicate()
			var rrin := tgt.rr_in
			order.sort_custom(func(x, y):
				var ax := 1 if x[0] <= rrin else 0
				var ay := 1 if y[0] <= rrin else 0
				if ax != ay:
					return ax < ay
				return x[0] < y[0])
			for entry in order:
				var gi: int = entry[0]
				var l: Dictionary = entry[1]
				for i in range(l["items"].size()):
					var e: Dictionary = l["items"][i]
					if e["p"] >= 1.0 and can_accept(tgt, e["it"]):
						l["items"].remove_at(i)
						if e["it"]["kind"] == "cycle" and not (tgt.type in Data.RELAYS):
							tgt.boost = minf(boost_cap, tgt.boost + boost_secs)
						elif tgt.type == "assembler":
							tgt.stock[e["it"]["kind"]] += 1
						else:
							tgt.queue.append(e["it"])
						tgt.rr_in = gi
						moved = true
						break
				if moved:
					break


# ----- saving (same file format as the Python version, so old saves load) -----
func to_json() -> Dictionary:
	var node_list: Array = []
	for n in nodes.values():
		node_list.append({"id": n.id, "type": n.type, "x": n.x, "y": n.y, "level": n.level, "mode": n.mode,
				"flip": n.flip, "coins": n.coins})
	var link_list: Array = []
	for l in links:
		link_list.append([l["a"], l["b"]])
	var mk := {}
	for c in market:
		mk[c] = {"x": market[c]["x"], "hist": market[c]["hist"]}
	var rs: Array = research.keys()
	rs.sort()
	return {"money": money, "total": total, "uploaded": uploaded, "nid": nid, "rp": rp, "research": rs,
			"by_kind": by_kind, "parts_spent": parts_spent, "demand": demand, "critic": critic,
			"phones_sold": phones_sold, "reviews": reviews, "saved_at": Time.get_unix_time_from_system(),
			"rebirths": rebirths, "rb": rb, "rb_total": rb_total, "rb_upgrades": rb_upgrades,
			"lifetime": lifetime, "designs": designs, "trend": trend, "trend_t": trend_t,
			"market": mk, "hw": hw, "rules": rules, "nodes": node_list, "links": link_list}


## offline = true catches up on the time you were away (up to 2 hours), like the Python version.
static func from_json(d: Dictionary, offline: bool = true, seed_value: int = -1) -> Sim:
	var s := Sim.new(false, seed_value)
	s.events = []
	s.money = float(d["money"])
	s.total = float(d["total"])
	s.uploaded = int(d.get("uploaded", 0))
	s.nid = int(d["nid"])
	s.rp = float(d.get("rp", 0))
	for k in d.get("research", []):
		s.research[str(k)] = true
	for k in d.get("by_kind", {}):
		var v: Array = d["by_kind"][k]
		s.by_kind[k] = [int(v[0]), float(v[1])]
	s.parts_spent = float(d.get("parts_spent", 0.0))
	s.demand = float(d.get("demand", 1.0))
	s.critic = float(d.get("critic", 50.0))
	s.phones_sold = int(d.get("phones_sold", 0))
	s.reviews = []
	for r in d.get("reviews", []):
		s.reviews.append([str(r[0]), int(r[1]), str(r[2])])
	s.rebirths = int(d.get("rebirths", 0))
	s.rb = int(d.get("rb", 0))
	s.rb_total = int(d.get("rb_total", 0))
	for k in d.get("rb_upgrades", {}):
		s.rb_upgrades[k] = int(d["rb_upgrades"][k])
	s.lifetime = float(d.get("lifetime", 0.0))
	s.trend = int(d.get("trend", 2))
	s.trend_t = float(d.get("trend_t", 0.0))
	for c in d.get("market", {}):
		if s.market.has(c) and Data.COINS[c]["vol"] != 0.0:
			var m: Dictionary = d["market"][c]
			s.market[c]["x"] = float(m.get("x", 0.0))
			s.market[c]["price"] = Data.COINS[c]["price"] * exp(s.market[c]["x"])
			var hist: Array = []
			for v in m.get("hist", []):
				hist.append(float(v))
			if hist.size() > 90:
				hist = hist.slice(hist.size() - 90)
			s.market[c]["hist"] = hist if not hist.is_empty() else [s.market[c]["price"]]
	for k in d.get("hw", {}):
		if Data.HW.has(k):
			s.hw[k] = int(d["hw"][k])
	for c in d.get("rules", {}):
		if Data.COINS.has(c):
			s.rules[c] = int(d["rules"][c])
	var ds: Array = d.get("designs", [])
	for i in range(mini(3, ds.size())):
		for k in ds[i]:
			if s.designs[i].has(k):
				s.designs[i][k] = int(ds[i][k])
	for nd in d["nodes"]:
		if not Data.TYPES.has(nd["type"]):
			continue
		var ntype: String = nd["type"]
		var nmode := int(nd.get("mode", 0))
		if ntype == "seller" and nmode >= 2:        # v0.8.2 auto-sell modes became the Auto Seller node
			ntype = "autoseller"
			nmode = 0
		var n := NodeModel.new(int(nd["id"]), ntype, float(nd["x"]), float(nd["y"]), int(nd["level"]))
		n.mode = nmode % int(Data.MODES[ntype].size()) if Data.MODES.has(ntype) else nmode
		n.flip = bool(nd.get("flip", false))
		for c in nd.get("coins", {}):
			if Data.COINS.has(c):
				n.coins[c] = int(nd["coins"][c])
		s.nodes[n.id] = n
	for n in s.nodes.values():
		if Data.UNLOCK.has(n.type):
			s.research[Data.UNLOCK[n.type]] = true
	for pair in d["links"]:
		var a := int(pair[0])
		var b := int(pair[1])
		if s.nodes.has(a) and s.nodes.has(b):
			s.connect_nodes(a, b)
	var sa = d.get("saved_at", null)
	if sa != null and offline:
		var away := minf(maxf(0.0, Time.get_unix_time_from_system() - float(sa)), Data.OFFLINE_CAP)
		if away > 60.0:
			var before := s.money
			for _i in range(int(away / 0.25)):
				s.update(0.25)
			s.events = []
			var gain := s.money - before
			if gain > 0.0:
				var mins := int(away / 60.0)
				var span := "%dh %dm" % [mins / 60, mins % 60] if mins >= 60 else "%dm" % mins
				s.events.append("Welcome back! +%s while you were away (%s)" % [Rules.money_fmt(gain), span])
	return s
