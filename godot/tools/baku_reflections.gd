extends "res://tools/daylight_reflections.gd"
## Preserve the original standalone Baku bake command.


func _initialize():
	run.call_deferred(Venues.BAKU)
