extends SceneTree
## Run the real view lifecycle with the HTTP replies held until the next step.
## No network or login. Only the test supplies the order of the replies.
const Client = preload("res://replay/client.gd")
var failures := 0
var checks := 0
var stopped := 0


class DelayedClient:
	extends Client
	signal reply(data: Dictionary)
	var calls := []

	func authenticate() -> bool:
		return true

	func request(method: HTTPClient.Method, path: String, _data: Dictionary = {}) -> Dictionary:
		calls.append([method, path])
		return await reply


func check(ok: bool, label: String):
	checks += 1
	if not ok:
		failures += 1
		push_error(label)


func close_view(client: Client):
	await client.stop()
	stopped += 1


func _initialize():
	var client := DelayedClient.new()
	var path := Client.VIEWS
	var create := [HTTPClient.METHOD_POST, path]
	client.start(9590)
	check(client.calls == [create], "Missing create")
	# Return to Solo before the server has sent the new view ID. Then
	# request a different race and cancel that one before it can open.
	close_view(client)
	client.start(9523)
	close_view(client)
	check(not client.active and client.changing_view and not stopped, "Premature close")
	check(client.calls.size() == 1, "Opened the next session during cleanup")
	client.reply.emit({"id": "late"})
	check(client.calls[-1] == [HTTPClient.METHOD_DELETE, path + "/late"], "Lost late view")
	check(client.changing_view and stopped == 0, "Released before the server reply")
	client.reply.emit({})
	check(not client.changing_view and stopped == 2, "Missed a waiting close")
	check(client.calls.size() == 2 and client.view_path.is_empty(), "Reopened cancelled view")
	# A finished race has a view ID. A second stop (quitting the app)
	# must wait even though the visible state has already gone away.
	client.active = true
	client.view_path = path + "/result"
	close_view(client)
	close_view(client)
	check(not client.active and client.view_path.is_empty(), "Kept visible state")
	check(client.calls.size() == 3 and stopped == 2, "Duplicate or incomplete delete")
	check(client.calls[-1] == [HTTPClient.METHOD_DELETE, path + "/result"], "Wrong view")
	client.start(9590)
	check(client.calls.size() == 3, "Restart overlapped the delete")
	client.reply.emit({})
	check(stopped == 4 and client.calls.size() == 4 and client.calls[-1] == create, "Restart lost")
	client.reply.emit({})
	check(not client.changing_view and not client.error.is_empty(), "Failed create blocked retry")
	close_view(client)
	check(stopped == 5 and not client.active and client.calls.size() == 4, "Spurious delete")
	client.free()
	print("View cleanup • %d checks • failures = %d" % [checks, failures])
	quit(int(failures > 0))
