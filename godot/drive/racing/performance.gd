extends RefCounted
## Offline 2024 team estimates. One setup belongs to a car, not to the
## shared track, the tyre set or its driver. Legacy is read-only in Start.
enum Mode { TEAMS, EQUAL, LEGACY }
const NAMES := ["2024 teams", "Equal cars", "Classic"]
const CHOICES := [Mode.TEAMS, Mode.EQUAL]
const DATA := "res://art/performance.json"
static var book: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA))

var mode: Mode
var chassis: String
var power := 1.
var straight := 1.
var corner := 1.
var braking := 1.
var drag := 1.
var turn_speed := 1.


func _init(session := 0, frame := "", choice := Mode.EQUAL):
	mode = choice
	chassis = frame
	if mode != Mode.TEAMS:
		return
	var data: Dictionary = book.circuits[str(session)][frame]
	var pace: float = data.pace * .0001
	var trap: float = data.speed * .0001
	# Game calibration, not measured power or downforce. Two cars with a
	# similar lap time can gain that time at opposite ends of a straight.
	power += 2.5 * pace + .65 * trap
	straight += .56 * pace + 1.25 * trap
	corner += 2.9 * pace - .85 * trap
	braking += 1.85 * pace - .20 * trap
	turn_speed = sqrt(corner)
	# At terminal speed wheel power balances nearly cubic drag power.
	drag = power / (straight * straight * straight)


func aero(wake: float) -> float:
	return drag * (1. - .14 * wake)


func speed_scale(target: float, wake := 0.) -> float:
	# The surveyed pace envelope blends from a lateral grip limit in
	# corners to a straight-line target. The integrator still has to get there.
	return lerpf(turn_speed, straight * (1. + .035 * wake), smoothstep(54., 88., target))


static func driver_gain(number: int, timed := false) -> float:
	# Only compare drivers who shared equipment. The paired residual stays
	# with the AI in both modes. Never change a player's input or lap time.
	var pair: Dictionary = book.drivers[str(number)]
	return lerpf(pair.race, pair.qualifying, .80 if timed else .20) * .0001
