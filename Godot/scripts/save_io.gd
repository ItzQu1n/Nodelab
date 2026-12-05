class_name SaveIO
extends RefCounted
## Reading and writing save files. Godot saves live in Godot's user folder; if there is no Godot save yet,
## a save from the Python version is imported (same file format).


static func godot_path() -> String:
	return "user://save.json"


## Where the Python version keeps its save (same places it used before).
static func python_save_path() -> String:
	var base := ""
	match OS.get_name():
		"Windows":
			base = OS.get_environment("APPDATA")
		"macOS":
			base = OS.get_environment("HOME") + "/Library/Application Support"
		_:
			base = OS.get_environment("XDG_DATA_HOME")
			if base == "":
				base = OS.get_environment("HOME") + "/.local/share"
	return base + "/nodelab/save.json"


static func save(sim: Sim, path: String = "") -> bool:
	var f := FileAccess.open(path if path != "" else godot_path(), FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(JSON.stringify(sim.to_json()))
	return true


static func _read(path: String) -> Variant:
	if not FileAccess.file_exists(path):
		return null
	var data = JSON.parse_string(FileAccess.get_file_as_string(path))
	return data if data is Dictionary else null


## Returns the saved game, or a brand new one. imported_from_python is set when the Python save was used.
static func load_game(offline: bool = true, path: String = "", py_path: String = "") -> Dictionary:
	var data = _read(path if path != "" else godot_path())
	var imported := false
	if data == null:
		data = _read(py_path if py_path != "" else python_save_path())
		imported = data != null
	if data == null:
		return {"sim": Sim.new(), "imported_from_python": false, "loaded": false}
	return {"sim": Sim.from_json(data, offline), "imported_from_python": imported, "loaded": true}
