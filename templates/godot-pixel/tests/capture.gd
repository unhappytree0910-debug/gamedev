extends SceneTree

const SCENE = preload("res://main.tscn")
const OUT := "res://build/evidence"
const SIZES := [Vector2i(960,540),Vector2i(1280,800)]
const IDLE_FRAME := 8
const WINDUP_FRAME := 38
const IMPACT_FRAME := 44
const RECOVERY_FRAME := 54
const STILLS := {IDLE_FRAME: "idle", WINDUP_FRAME: "anticipation", IMPACT_FRAME: "impact",
	RECOVERY_FRAME: "recovery"}
var metadata: Array[Dictionary] = []
var failed := false


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	root.borderless = true
	root.position = Vector2i.ZERO
	DirAccess.make_dir_recursive_absolute(OUT)
	if "--motion-preview" in OS.get_cmdline_user_args():
		await _record_preview()
		quit()
		return
	for size in SIZES:
		root.size = size
		await process_frame
		var probe := _spawn_probe(false)
		for frame in range(1,RECOVERY_FRAME + 1):
			_replay_step(probe,frame)
			if STILLS.has(frame):
				await _capture(probe,STILLS[frame],size)
		probe.free()
	var file := FileAccess.open(OUT+"/frames.json",FileAccess.WRITE)
	if file == null:
		failed = true
	else:
		file.store_string(JSON.stringify(metadata,"\t")+"\n")
		file.close()
	quit(int(failed))


func _spawn_probe(with_audio: bool) -> Node:
	var probe := SCENE.instantiate()
	root.add_child(probe)
	probe.set_physics_process(false)
	probe.strike_audio.enabled = with_audio
	return probe


func _replay_step(probe, frame: int) -> void:
	probe._physical_step(1.0 if frame > IDLE_FRAME and frame <= WINDUP_FRAME else 0.0)
	if frame == WINDUP_FRAME:
		var attack := InputEventAction.new()
		attack.action = "strike"
		attack.pressed = true
		root.push_input(attack,true)


func _record_preview() -> void:
	root.size = SIZES[0]
	var probe := _spawn_probe(true)
	# Lead in before action. Replay once in each motion setting.
	for cycle in 2:
		if cycle == 1:
			probe.reduced_motion = true
			probe.reset()
		for unused in 36:
			await process_frame
		for frame in range(1,RECOVERY_FRAME + 18):
			_replay_step(probe,frame)
			await process_frame
	probe.free()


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
		"seed":probe.SEED,"camera":[camera.x,camera.y],"hits":probe.hits,
		"hud":probe.hud.phase,"cue":probe.last_cue,"cue_tick":probe.cue_tick,"hitstop":probe.hitstop_left})
