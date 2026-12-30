extends RefCounted
## One USB launch or reconnect, owned by paused Drive. The native helper
## rechecks the same physical connection before changing a B691 to B692.
const MESSAGES := {
	"absent": "No TS-XW detected. Connect the base and retry.",
	"ambiguous": "Connect just one TS-XW, then retry.",
	"changed": "USB connection changed. Reconnect the wheel.",
	"timeout": "Wheel mode did not appear. Check power and USB.",
	"cancelled": "Wheel startup cancelled. Retry when Drive is in front.",
	"error": "Could not start the TS-XW. Check USB access and retry."
}

var child: Dictionary
var pending: bool:
	get:
		return not child.is_empty()
var starting := false
var deadline := 0
var buffer := ""
var product := 0


func begin(binary: String) -> bool:
	if pending or not FileAccess.file_exists(binary):
		return false
	starting = false
	product = 0
	buffer = ""
	child = OS.execute_with_pipe(binary, PackedStringArray(["--drive"]), false)
	deadline = Time.get_ticks_msec() + 4000
	return pending


func close():
	if pending:
		child.stdio.close()
		child.stderr.close()
		child.clear()
	starting = false


func _finish(result: String) -> String:
	close()
	return result


func poll(allow_start: bool) -> String:
	if not pending:
		return ""
	var live := OS.is_process_running(child.pid)
	var now := Time.get_ticks_msec()
	if now >= deadline:
		return _finish("timeout")
	var pipe: FileAccess = child.stdio
	var size := pipe.get_length()
	if size > 0:
		buffer += pipe.get_buffer(mini(128, size)).get_string_from_ascii()
		if buffer.length() > 96:
			return _finish("error")
		while buffer.contains("\n"):
			var end := buffer.find("\n")
			var line := buffer.left(end).strip_edges()
			buffer = buffer.substr(end + 1)
			if line in ["ready b692", "ready b693", "ready b696"]:
				product = line.right(4).hex_to_int()
				return _finish("ready")
			if line in MESSAGES:
				return _finish(line)
			if line != "startup" or starting:
				return _finish("error")
			if not live or not allow_start:
				return _finish("cancelled")
			if not pipe.store_buffer("START\n".to_ascii_buffer()):
				return _finish("error")
			starting = true
			deadline = now + 14000
	if not live:
		return _finish("error")
	return ""
