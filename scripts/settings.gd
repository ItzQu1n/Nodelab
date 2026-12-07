class_name GameSettings
extends RefCounted
## Player settings (wire style, grid, snap, autosave, background...). Stored next to the save file.

var d: Dictionary = {}


func _init() -> void:
	d = Data.DEFAULT_SETTINGS.duplicate()
	var f := FileAccess.get_file_as_string("user://settings.json")
	if f != "":
		var loaded = JSON.parse_string(f)
		if loaded is Dictionary:
			for k in d:
				if loaded.has(k):
					d[k] = loaded[k]
	d["wire"] = int(d["wire"]) % 3
	d["autosave"] = int(d["autosave"]) % Data.AUTOSAVE_CHOICES.size()
	d["bg"] = int(d["bg"]) % Data.BACKGROUNDS.size()


func save() -> void:
	var f := FileAccess.open("user://settings.json", FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(d))
