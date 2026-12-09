extends SceneTree

const HarnessRunner = preload("res://tests/HarnessRunner.gd")


func _initialize() -> void:
	root.add_child.call_deferred(HarnessRunner.new())
