extends RefCounted
## Pair a single Wi-Fi rim by the two values shown in its menu. The match
## guards against a DHCP change. No discovery, broadcast or USB operation.
const Display = preload("res://sf1000/display.gd")
const PRIVATE := FileAccess.UNIX_READ_OWNER | FileAccess.UNIX_WRITE_OWNER
var path := ""
var ip := ""
var mac := ""


static func canonical_mac(address: String, short_octets := false) -> String:
	var parts := address.to_lower().replace("-", ":").split(":")
	if parts.size() != 6:
		return ""
	for i in parts.size():
		var part := parts[i]
		if short_octets and part.length() == 1:
			part = "0" + part
		if (
			part.length() != 2
			or part[0] not in "0123456789abcdef"
			or part[1] not in "0123456789abcdef"
		):
			return ""
		parts[i] = part
	if parts[0].hex_to_int() & 1 or "".join(parts) == "000000000000":
		return ""
	return ":".join(parts)


static func matches(row: String, address: String, hardware: String) -> bool:
	# macOS arp can omit leading zeros in individual octets.
	var fields := row.strip_edges().replace("\t", " ").split(" ", false)
	return (
		fields.size() >= 6
		and fields[1] == "(" + address + ")"
		and fields[2] == "at"
		and fields[4] == "on"
		and not hardware.is_empty()
		and canonical_mac(fields[3], true) == hardware
	)


static func check(address: String, hardware: String) -> bool:
	# Run on a worker. Only use the validated numeric address as a command
	# argument. A rim can answer ARP without replying to ICMP.
	if OS.get_name() != "macOS" or not Display.local_address(address):
		return false
	if hardware.is_empty() or canonical_mac(hardware) != hardware:
		return false
	# Keep both command outputs out of the launcher and Godot log.
	var ping := []
	OS.execute("/sbin/ping", ["-n", "-c", "1", "-W", "600", "-t", "2", address], ping, true)
	var rows := []
	if OS.execute("/usr/sbin/arp", ["-n", address], rows, true) != 0:
		return false
	for text in rows:
		for row in str(text).split("\n", false):
			if matches(row, address, hardware):
				return true
	return false


func setup(preferences: String):
	if not preferences:
		return
	path = preferences.get_basename() + "-sf1000.cfg"
	if FileAccess.file_exists(path):
		read(path)
		return
	# Import the companion's private file locally. Never put it in a PCK.
	if OS.has_feature("editor"):
		read("res://sf1000/tools/wheel.local")
	elif OS.get_name() == "macOS":
		var base := OS.get_executable_path().get_base_dir().path_join("../../..").simplify_path()
		read(base.path_join("sf1000/tools/wheel.local"))


func read(file: String):
	if not FileAccess.file_exists(file):
		return
	var f := FileAccess.open(file, FileAccess.READ)
	if not f or f.get_length() > 128:
		return
	var pair := f.get_as_text().strip_edges().replace("\t", " ").split(" ", false)
	if pair.size() != 2:
		return
	var hardware := canonical_mac(pair[1])
	if Display.local_address(pair[0]) and hardware:
		ip = pair[0]
		mac = hardware


func store(address: String, hardware: String) -> bool:
	if address or hardware:
		if (
			not Display.local_address(address)
			or not hardware
			or canonical_mac(hardware) != hardware
		):
			return false
	ip = address
	mac = hardware
	if not path:
		return false
	# An empty file means Forget was intentional. Do not re-import wheel.local.
	var f := FileAccess.open(path, FileAccess.WRITE)
	if not f:
		return false
	if OS.get_name() in ["macOS", "Linux"] and FileAccess.set_unix_permissions(path, PRIVATE) != OK:
		return false
	if ip:
		f.store_line(ip + " " + mac)
	f.flush()
	return f.get_error() == OK
