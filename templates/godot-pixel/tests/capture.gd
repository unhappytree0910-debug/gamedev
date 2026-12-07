extends SceneTree

const SCENE = preload("res://main.tscn")
const OUT := "res://build/evidence"
const SIZES := [Vector2i(960,540),Vector2i(1280,800)]
var metadata: Array[Dictionary] = []
var failed := false


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	root.borderless = true
	root.position = Vector2i.ZERO
	DirAccess.make_dir_recursive_absolute(OUT)
	for size in SIZES:
		root.size = size
		await process_frame
		var probe := SCENE.instantiate()
		root.add_child(probe)
		probe.set_physics_process(false)
		for unused in 8:
			probe._physical_step(0.0)
		await _capture(probe,"idle",size)
		for unused in 30:
			probe._physical_step(1.0)
		var attack := InputEventAction.new()
		attack.action = "strike"
		attack.pressed = true
		root.push_input(attack,true)
		await _capture(probe,"anticipation",size)
		for unused in 6:
			probe._physical_step(0.0)
		if probe.hits != 1 or not probe.spark_is_visible():
			push_error("Fixture strike missed")
			failed = true
		await _capture(probe,"impact",size)
		for unused in 10:
			probe._physical_step(0.0)
		await _capture(probe,"recovery",size)
		probe.free()
	var file := FileAccess.open(OUT+"/frames.json",FileAccess.WRITE)
	if file == null:
		failed = true
	else:
		file.store_string(JSON.stringify(metadata,"\t")+"\n")
		file.close()
	quit(int(failed))


func _capture(probe, phase: String, size: Vector2i) -> void:
	await process_frame
	await RenderingServer.frame_post_draw
	await process_frame
	var logical := root.get_texture().get_image()
	var label := "%s-%dx%d" % [phase,size.x,size.y]
	if logical.get_size() != Vector2i(320,180) or root.size != size:
		push_error("Capture size mismatch for " + label)
		failed = true
		return
	var geometry := "%dx%d+%d+%d" % [size.x,size.y,root.position.x,root.position.y]
	var image_path := ProjectSettings.globalize_path("%s/%s.png" % [OUT,label])
	var output := []
	var status := OS.execute("import",["-window","root","-crop",geometry,"+repage",image_path],output,true)
	if logical.save_png("%s/%s-logical.png" % [OUT,label]) != OK or status != 0:
		push_error("Could not save " + label)
		print(output)
		failed = true
	var camera: Vector2 = probe.rig.position
	metadata.append({"name":label,"phase":phase,"size":[size.x,size.y],"tick":probe.tick,
		"seed":probe.SEED,"camera":[camera.x,camera.y],"hits":probe.hits})
