class_name ClipView
extends Control
## A clipped window used for scrolling lists. Whoever owns it sets `painter` (a Callable that receives this control)
## and positions/sizes it; everything the painter draws outside the rectangle is cut off.

var painter: Callable


func _init() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(_d: float) -> void:
	if visible:
		queue_redraw()


func _draw() -> void:
	if painter.is_valid():
		painter.call(self)
