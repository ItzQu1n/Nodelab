extends SceneTree
## Run with:  godot --headless --path . --script tests/run_tests.gd
## Checks the Godot rules against the Python version (tests/parity.json) and runs the game-logic tests.

var passed := 0
var failed := 0


func check(cond: bool, label: String) -> void:
	if cond:
		passed += 1
	else:
		failed += 1
		print("  FAIL: ", label)


func near(a: float, b: float, label: String, tol: float = 1e-6) -> void:
	var ok := absf(a - b) <= tol * maxf(1.0, absf(b))
	if not ok:
		print("  FAIL: %s  got %s expected %s" % [label, a, b])
		failed += 1
	else:
		passed += 1


func _init() -> void:
	var t0 := Time.get_ticks_msec()
	var par = JSON.parse_string(FileAccess.get_file_as_string("res://tests/parity.json"))
	check(par != null, "parity.json loads")
	if par != null:
		_pure_parity(par["pure"])
		_scenario_parity(par)
	_logic_tests()
	_save_tests()
	print("\n%d passed, %d failed  (%.1fs)" % [passed, failed, (Time.get_ticks_msec() - t0) / 1000.0])
	quit(1 if failed > 0 else 0)


func _pure_parity(p: Dictionary) -> void:
	print("pure number parity...")
	for key in p["design_stats"]:
		var parts: PackedStringArray = key.split(",")
		var d := {}
		var order: Array = Data.OPT_ORDER + ["finish"]
		for i in range(order.size()):
			d[order[i]] = int(parts[i])
		var st := Rules.design_stats(d)
		var ex: Dictionary = p["design_stats"][key]
		check(st["value"] == int(ex["value"]) and st["q"] == int(ex["q"]) and st["extra"] == int(ex["extra"]) and st["cost"] == int(ex["cost"]) and absf(st["time"] - ex["time"]) < 1e-9, "design_stats " + key)
		for k in ex["needs"]:
			check(st["needs"].has(k) and st["needs"][k] == int(ex["needs"][k]), "design needs " + key + " " + k)
		check(st["needs"].size() == ex["needs"].size(), "design needs size " + key)
	var s := Sim.new(false, 1)
	for key in p["costs"]:
		var bits: PackedStringArray = key.split("|")
		var t: String = bits[0]
		s.research = {"discount": true} if bits[1] == "1" else {}
		var n := NodeModel.new(1, t, 0, 0)
		check(s.cost(t) == int(p["costs"][key]["cost"]), "cost " + key)
		for lv in range(1, 31):
			n.level = lv
			check(s.upgrade_cost(n) == int(p["costs"][key]["up"][lv - 1]), "upgrade_cost %s lv%d" % [key, lv])
	for k in p["hw_costs"]:
		for lv in range(p["hw_costs"][k].size()):
			s.hw = {k: lv}
			check(s.hw_cost(k) == int(p["hw_costs"][k][lv]), "hw_cost %s lv%d" % [k, lv])
	for v in p["rebirth_gain"]:
		s.total = float(v)
		check(s.rebirth_gain == int(p["rebirth_gain"][v]), "rebirth_gain " + v)
	for x in p["pyround"]:
		check(Rules.pyround(float(x)) == int(p["pyround"][x]), "pyround " + x)
	for v in p["money_fmt"]:
		check(Rules.money_fmt(float(v)) == p["money_fmt"][v], "money_fmt " + v)
	for key in p["matches"]:
		var bits2: PackedStringArray = key.split("|")
		var kd: Dictionary = Data.KINDS[bits2[1]]
		check(Rules.matches(int(bits2[0]), {"kind": bits2[1], "size": kd["size"], "value": kd["value"]}) == p["matches"][key], "matches " + key)


func _scenario_parity(par: Dictionary) -> void:
	print("scenario parity (Godot vs Python simulation)...")
	for spec in par["scenarios"]:
		var s := Sim.new(false, 7)
		s.research = {}
		for r in spec.get("research", []):
			s.research[r] = true
		s.money = float(spec.get("money", 1000.0))
		s.hw = {}
		for k in spec.get("hw", {}):
			s.hw[k] = int(spec["hw"][k])
		for k in spec.get("rb_upgrades", {}):
			s.rb_upgrades[k] = int(spec["rb_upgrades"][k])
		s.rebirths = int(spec.get("rebirths", 0))
		var ids: Array = []
		for nd in spec["nodes"]:
			var n := s.add(nd["type"], float(nd.get("x", 0)), float(nd.get("y", 0)))
			n.level = int(nd.get("level", 1))
			n.mode = int(nd.get("mode", 0))
			n.flip = bool(nd.get("flip", false))
			ids.append(n.id)
		for pair in spec["links"]:
			check(s.connect_nodes(ids[int(pair[0])], ids[int(pair[1])]), "%s: link %s" % [spec["name"], str(pair)])
		var cps: Array = []
		for c in spec["checkpoints"]:
			cps.append(int(c))
		var expected: Array = par["results"][spec["name"]]
		var ei := 0
		for step in range(1, int(spec["steps"]) + 1):
			s.update(0.1)
			if step in cps:
				var ex: Dictionary = expected[ei]
				ei += 1
				var tag := "%s @%d" % [spec["name"], step]
				near(s.money, ex["money"], tag + " money")
				near(s.total, ex["total"], tag + " total")
				check(s.phones_sold == int(ex["phones_sold"]), tag + " phones_sold %d vs %d" % [s.phones_sold, int(ex["phones_sold"])])
				near(s.rp, ex["rp"], tag + " rp")
				near(s.critic, ex["critic"], tag + " critic")
				near(s.demand, ex["demand"], tag + " demand")
				near(s.parts_spent, ex["parts_spent"], tag + " parts_spent")
				var coins := 0
				var boost := 0.0
				var queued := 0
				for n in s.nodes.values():
					for c in n.coins:
						coins += int(n.coins[c])
					boost += n.boost
					queued += n.queue.size() + n.outbox.size()
				check(coins == int(ex["coins"]), tag + " coins")
				near(boost, ex["boost"], tag + " boost")
				check(queued == int(ex["queued"]), tag + " queued %d vs %d" % [queued, int(ex["queued"])])
				check(s.by_kind["crypto"][0] == int(ex["crypto_sold"]), tag + " crypto sold")
		print("  ", spec["name"], " -> money ", snappedf(s.money, 0.01), ", phones ", s.phones_sold)


func _fresh(seed_value: int = 3) -> Sim:
	var s := Sim.new(false, seed_value)
	for k in Data.RESEARCH:
		s.research[k] = true
	s.money = 1e7
	return s


func _logic_tests() -> void:
	print("game logic tests...")
	# connection rules
	var s := _fresh()
	var dl := s.add("download", 0, 0); var up := s.add("upload", 0, 0); var fab := s.add("chipfab", 0, 0)
	var scr := s.add("screenmaker", 0, 0); var store := s.add("partstore", 0, 0); var cpu := s.add("cpu", 0, 0)
	var gpu := s.add("gpu", 0, 0); var mi := s.add("miner", 0, 0); var se := s.add("seller", 0, 0)
	var au := s.add("autoseller", 0, 0); var comp := s.add("compress", 0, 0); var asm := s.add("assembler", 0, 0)
	var shop := s.add("shop", 0, 0)
	check(s.connect_nodes(fab.id, cpu.id) and s.connect_nodes(fab.id, gpu.id) and s.connect_nodes(store.id, gpu.id), "chips into cpu/gpu")
	check(not s.connect_nodes(dl.id, cpu.id) and not s.connect_nodes(scr.id, gpu.id) and not s.connect_nodes(asm.id, cpu.id) and not s.connect_nodes(mi.id, gpu.id) and not s.connect_nodes(gpu.id, cpu.id), "bad inputs to cpu/gpu refused")
	check(s.connect_nodes(cpu.id, gpu.id) and s.connect_nodes(cpu.id, comp.id) and s.connect_nodes(cpu.id, up.id) and s.connect_nodes(cpu.id, asm.id) and s.connect_nodes(cpu.id, mi.id) and s.connect_nodes(cpu.id, shop.id), "cpu cycles can boost processors")
	check(s.connect_nodes(gpu.id, mi.id) and not s.connect_nodes(gpu.id, comp.id) and not s.connect_nodes(gpu.id, up.id) and not s.connect_nodes(gpu.id, asm.id) and not s.connect_nodes(gpu.id, se.id) and not s.connect_nodes(gpu.id, store.id), "gpu only feeds miners")
	check(s.connect_nodes(mi.id, se.id) and s.connect_nodes(mi.id, au.id) and not s.connect_nodes(mi.id, comp.id) and not s.connect_nodes(mi.id, shop.id), "miner only feeds sellers")
	check(not s.connect_nodes(dl.id, se.id) and not s.connect_nodes(fab.id, au.id) and not s.connect_nodes(cpu.id, se.id) and not s.connect_nodes(se.id, se.id), "sellers refuse non-coins")
	check(not s.connect_nodes(cpu.id, store.id), "cycles can't go into part storage")
	# part storage
	var s2 := _fresh()
	var c2 := s2.add("chipfab", 0, 0); var st2 := s2.add("partstore", 0, 0)
	s2.connect_nodes(c2.id, st2.id)
	for _i in range(6000):
		s2.update(0.1)
	check(st2.queue.size() == 30, "part storage fills to 30 (got %d)" % st2.queue.size())
	check(not s2.can_accept(st2, {"kind": "phone", "size": 3, "value": 100}) and not s2.can_accept(st2, {"kind": "text", "size": 1, "value": 3}), "storage only takes parts")
	# upgrade discount and costs
	var s3 := Sim.new(false, 1)
	var n3 := s3.add("download", 0, 0)
	check(s3.upgrade_cost(n3) == int(int(Data.TYPES["download"]["cost"]) * 1.8 * 0.9), "upgrade cost is 10% off")
	# hardware tree
	var s4 := _fresh()
	s4.money = 1e9
	check(s4.hw_state("cpu_clock") == "ready" and s4.hw_state("cpu_cores") == "locked" and s4.hw_state("quantum") == "locked", "tree start states")
	check(s4.buy_hw("cpu_clock") and not s4.buy_hw("cpu_cores"), "cores need clock level 2")
	for _r in range(60):
		for k in Data.HW:
			s4.buy_hw(k)
	var all_max := true
	for k in Data.HW:
		if s4.hw_lvl(k) != int(Data.HW[k]["max"]):
			all_max = false
	check(all_max, "whole tree can be bought to max")
	check(s4.cycles_per_chip == 22 and s4.hashes_per_chip == 56 and absf(s4.boost_mult - 4.0) < 1e-9 and s4.boost_cap == 220.0, "maxed tree numbers")
	# auto seller
	var s5 := _fresh()
	var a5 := s5.add("autoseller", 0, 0)
	a5.coins = {"usdt": 4, "doge": 5, "btc": 2}
	s5.rules["doge"] = 130
	s5.rules["btc"] = 140
	s5.market["doge"]["x"] = log(1.2)       # the market recomputes prices from "x" every tick
	s5.market["btc"]["x"] = log(1.3)
	s5.update(0.0)   # dt 0: no random price movement
	check(int(a5.coins["usdt"]) == 0 and int(a5.coins["doge"]) == 5 and int(a5.coins["btc"]) == 2, "auto seller waits for your prices, sells Tether")
	s5.market["doge"]["x"] = log(1.35)
	s5.update(0.0)
	check(int(a5.coins["doge"]) == 0 and int(a5.coins["btc"]) == 2, "doge sells above its rule")
	s5.rules["btc"] = 120
	s5.update(0.0)
	check(int(a5.coins["btc"]) == 0, "lowering the rule sells btc")
	a5.coins = {"doge": 3}
	a5.mode = 1
	s5.market["doge"]["x"] = log(2.0)
	s5.update(0.0)
	check(int(a5.coins["doge"]) == 3, "paused auto seller holds")
	var m0 := s5.money
	var pay := s5.sell_all("doge")
	check(pay > 0.0 and s5.money > m0, "sell all works on auto sellers")
	# save / load / old saves / rebirth
	var s6 := _fresh()
	var se6 := s6.add("seller", 5, 5)
	se6.mode = 3
	se6.coins = {"btc": 2}
	var json_text := JSON.stringify(s6.to_json())
	var t6 := Sim.from_json(JSON.parse_string(json_text), false, 5)
	var first: NodeModel = t6.nodes.values()[0]
	check(first.type == "autoseller" and first.mode == 0 and int(first.coins["btc"]) == 2, "old auto-mode seller becomes an Auto Seller")
	var s7 := _fresh()
	s7.hw = {"cpu_clock": 3, "quantum": 1}
	s7.rules["btc"] = 175
	s7.add("partstore", 1, 2).flip = true
	s7.designs[1]["finish"] = 4
	s7.reviews.append(["PocketTech", 8, "Great and well tested"])
	var t7 := Sim.from_json(JSON.parse_string(JSON.stringify(s7.to_json())), false, 5)
	check(t7.hw_lvl("cpu_clock") == 3 and t7.hw_lvl("quantum") == 1 and t7.rules["btc"] == 175, "hardware + rules saved")
	check(t7.nodes.values()[0].flip and t7.designs[1]["finish"] == 4 and t7.reviews.size() == 1 and t7.research.size() == s7.research.size(), "flip, designs, reviews, research saved")
	s7.total = 1e6
	var r7 = s7.rebirth()
	check(r7 != null and r7.hw.is_empty() and r7.rules["btc"] == 175 and r7.rebirths == 1, "rebirth resets hardware, keeps rules")
	var poor := Sim.new(false, 2)
	check(poor.rebirth() == null, "can't rebirth with nothing earned")
	# the starter canvas
	var starter := Sim.new(true, 1)
	check(starter.nodes.size() == 2 and starter.unlocked("download") and not starter.unlocked("compress"), "starter canvas")
	# markets stay in range and Tether is flat
	var sm := Sim.new(false, 9)
	for _i in range(20000):
		sm._market_tick(1.0)
	var flat := true
	var inrange := true
	for c in sm.market:
		var ratio: float = sm.market[c]["price"] / Data.COINS[c]["price"]
		if Data.COINS[c]["vol"] == 0.0 and absf(ratio - 1.0) > 1e-12:
			flat = false
		if ratio < 0.36 or ratio > 3.01:
			inrange = false
	check(flat and inrange, "market: Tether flat, others within 0.37x-3.0x")


func _save_tests() -> void:
	print("saving and loading (including a real save made by the Python version)...")
	var py = JSON.parse_string(FileAccess.get_file_as_string("res://tests/python_save.json"))
	var ex = JSON.parse_string(FileAccess.get_file_as_string("res://tests/python_save_expect.json"))
	var s := Sim.from_json(py, false, 11)
	near(s.money, ex["money"], "python save: money")
	near(s.total, ex["total"], "python save: total")
	check(s.nodes.size() == int(ex["nodes"]), "python save: nodes %d" % s.nodes.size())
	check(s.links.size() == int(ex["links"]), "python save: links %d" % s.links.size())
	check(s.research.size() == int(ex["research"]), "python save: research")
	check(s.phones_sold == int(ex["phones"]) and s.uploaded == int(ex["uploaded"]), "python save: counters")
	near(s.rp, ex["rp"], "python save: rp")
	check(s.market["doge"]["hist"].size() == int(ex["hist"]), "python save: market history")
	check(s.hw_lvl("cpu_clock") == 3 and s.rules["btc"] == 150 and s.designs[1]["finish"] == 4, "python save: hardware, rules, designs")
	for _i in range(3000):   # it keeps running without trouble
		s.update(0.1)
	check(s.money > float(ex["money"]) and not is_nan(s.money), "python save keeps earning in Godot")
	# round trip through a file
	var tmp := "user://test_save.json"
	check(SaveIO.save(s, tmp), "write save file")
	var r = SaveIO.load_game(false, tmp, "user://does_not_exist.json")
	check(r["loaded"] and not r["imported_from_python"] and r["sim"].nodes.size() == s.nodes.size(), "load own save")
	near(r["sim"].money, s.money, "round trip money")
	var r2 = SaveIO.load_game(false, "user://nope.json", "res://tests/python_save.json")
	check(r2["loaded"] and r2["imported_from_python"], "falls back to the Python save")
	var r3 = SaveIO.load_game(false, "user://nope.json", "user://nope2.json")
	check(not r3["loaded"] and r3["sim"].nodes.size() == 2, "no save: new game")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(tmp))
	# offline catch-up
	var d: Dictionary = py.duplicate(true)
	d["saved_at"] = Time.get_unix_time_from_system() - 3600.0
	var off := Sim.from_json(d, true, 4)
	check(off.events.size() == 1 and "Welcome back" in str(off.events[0]), "offline catch-up message: " + str(off.events))
	check(off.money > float(ex["money"]), "offline earnings added")
