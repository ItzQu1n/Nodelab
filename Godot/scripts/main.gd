extends Control
## Stage 1 screen: no game canvas yet. It just proves the ported rules engine runs on your machine.

var label: RichTextLabel


func _ready() -> void:
	label = RichTextLabel.new()
	label.bbcode_enabled = true
	label.set_anchors_preset(Control.PRESET_FULL_RECT)
	label.add_theme_font_size_override("normal_font_size", 20)
	add_child(label)
	var s := Sim.new(true, 42)
	s.research["compress"] = true
	var n := s.add("compress", 380, 260)
	s.links.clear()
	s.connect_nodes(1, n.id)
	s.connect_nodes(n.id, 2)
	for _i in range(6000):   # 10 minutes of game time
		s.update(0.1)
	label.text = "[b][font_size=30]NodeLab (Godot port)[/font_size][/b]\n"
	label.text += "Stage 1: the game rules engine is ported. The canvas and menus come in the next stages.\n\n"
	label.text += "Quick check - Downloader -> Compressor -> Uploader, 10 simulated minutes:\n"
	label.text += "  money: %s    files uploaded: %d\n\n" % [Rules.money_fmt(s.money), s.uploaded]
	label.text += "Node types: %d    research items: %d    coins: %d    hardware upgrades: %d\n" % [Data.TYPES.size(), Data.RESEARCH.size(), Data.COINS.size(), Data.HW.size()]
