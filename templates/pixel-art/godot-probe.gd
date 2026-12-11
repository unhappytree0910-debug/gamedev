extends Node2D

func _ready() -> void:
	RenderingServer.set_default_clear_color(Color.BLACK)
	var image := Image.create_empty(2, 2, false, Image.FORMAT_RGB8)
	image.set_pixel(0, 0, Color.RED)
	image.set_pixel(1, 0, Color.GREEN)
	image.set_pixel(0, 1, Color.BLUE)
	image.set_pixel(1, 1, Color.WHITE)
	var texture := ImageTexture.create_from_image(image)
	for origin in [Vector2(8.25, 8.25), Vector2(18.25, 12.25)]:
		var sprite := Sprite2D.new()
		sprite.centered = false
		sprite.texture = texture
		sprite.position = origin
		add_child(sprite)
