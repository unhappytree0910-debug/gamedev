extends RefCounted

# A single writer stages the new generation beside the current save.
static func write(path: String, data: Dictionary) -> Error:
	var staged := path + ".tmp"
	var stream := FileAccess.open(staged,FileAccess.WRITE)
	if stream == null:
		return FileAccess.get_open_error()
	stream.store_string(JSON.stringify({"version":1,"data":data}))
	stream.flush()
	var status := stream.get_error()
	stream.close()
	if status != OK:
		return status
	return DirAccess.rename_absolute(staged,path)


static func read(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var decoder := JSON.new()
	if decoder.parse(FileAccess.get_file_as_string(path)) != OK:
		return {}
	var value: Variant = decoder.data
	if value is Dictionary and value.get("version") == 1 and value.get("data") is Dictionary:
		return value.data
	return {}
