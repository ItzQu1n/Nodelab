extends SceneTree
## Dev helper: loads the main scene, waits a few frames, and saves a screenshot to /tmp/main_shot.png

var frames := 0


func _initialize() -> void:
	var scene: PackedScene = load("res://scenes/main.tscn")
	root.add_child(scene.instantiate())


func _process(_d: float) -> bool:
	frames += 1
	if frames == 6:
		root.get_texture().get_image().save_png("/tmp/main_shot.png")
		print("saved")
		quit()
	return false
