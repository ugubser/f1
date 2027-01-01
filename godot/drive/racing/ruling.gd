extends RefCounted
## One competitor's record for a single offline race. Keep the measured
## crossing separate from the classified time. No dependency on the viewer.
enum Level { RELAXED, STANDARD, STRICT }
const LEVELS := ["Relaxed", "Standard", "Strict"]
const STINT := preload("res://drive/racing/stint.gd")
var level := Level.STANDARD
var compulsory := false
var compounds := PackedStringArray()
var warnings := 0
var cautions := 0
var cuts := 0
var collisions := 0
var outstanding := 0
var served := 0
var work_at := 0.
var held := 0
var disqualified := false
var log := PackedStringArray()
var message := ""
var message_until := 0.
var clear_since := -1.
var off_since := -1.
var excused_until := -1.
var counted := false
var used_rain_tyres: bool:
	get:
		return compounds.has("INTERMEDIATE") or compounds.has("WET")
var need_change: bool:
	get:
		return compulsory and compounds.size() < 2 and not used_rain_tyres


func configure(setting: int, laps: int, start: String, sprint := false):
	level = setting
	compulsory = not sprint and level != Level.RELAXED and laps >= STINT.SHORT
	compounds = PackedStringArray([start])


func use(rubber: String):
	if not compounds.has(rubber):
		compounds.append(rubber)


func tell(reason: String, lap: int, time: float):
	message = reason
	message_until = time + 5.
	log.append("L%d   %s" % [lap, reason])


func penalise(reason: String, seconds: int, lap: int, time: float):
	if level == Level.RELAXED:
		cautions += 1
		tell("Warning  ·  " + reason, lap, time)
		return
	outstanding += seconds
	tell("+%d s  ·  %s" % [seconds, reason], lap, time)


func contact(other: String, speed: float, lap: int, time: float):
	collisions += 1
	var heavy := speed >= 15. or level == Level.STRICT
	penalise("Causing contact with " + other, 10 if heavy else 5, lap, time)


func limits(outside: bool, lap: int, time: float):
	# A single excursion can span several edges or a timing gate. Arm
	# again only after a stable return. A rival forcing us wide is exempt.
	if not outside:
		if off_since < 0.:
			return
		if clear_since < 0.:
			clear_since = time
		if time - clear_since >= .45:
			counted = false
			off_since = -1.
		return
	clear_since = -1.
	if off_since < 0.:
		off_since = time
	if excused_until >= time:
		counted = true
	if counted or time - off_since < .075:
		return
	counted = true
	cuts += 1
	var budget := 1 if level == Level.STRICT else 3
	if level == Level.RELAXED or cuts <= budget:
		warnings += 1
		var number := str(cuts) if level == Level.RELAXED else "%d / %d" % [cuts, budget]
		tell("Track limits  ·  Warning " + number, lap, time)
	else:
		penalise("Track limits", 5 if cuts == budget + 1 else 10, lap, time)


func arrive(time: float) -> float:
	# Only penalties already issued at arrival can delay this service.
	held = outstanding
	work_at = time + held
	return work_at


func release_tools(time: float, lap: int):
	if held and time + .000001 >= work_at:
		outstanding -= held
		served += held
		tell("%d s served  ·  Tyre change" % held, lap, time)
		held = 0


func classify(ms: int, lap: int) -> int:
	disqualified = need_change
	if need_change:
		log.append("L%d   DSQ  ·  Only used %s" % [lap, compounds[0].capitalize()])
	elif outstanding:
		log.append("L%d   +%d s at the flag" % [lap, outstanding])
	return ms + outstanding * 1000


func summary() -> String:
	if disqualified:
		return "DSQ  ·  One compound"
	var parts := PackedStringArray()
	if served:
		parts.append("%d s served" % served)
	if outstanding:
		parts.append("+%d s" % outstanding)
	var count := warnings + cautions
	if count:
		parts.append("%d warning%s" % [count, "" if count == 1 else "s"])
	return "  ·  ".join(parts) if parts else "Clear"
