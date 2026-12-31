extends RefCounted
## Only explicitly reviewed surveys can appear in Drive. Their order also
## controls keyboard navigation, the wheel menu and the Mac launchers.
const Venues = preload("res://venues.gd")
const Track = preload("res://drive/track.gd")
const Monza = preload("res://drive/monza.gd")
const Monaco = preload("res://drive/monaco.gd")
const Road = preload("res://replay/road.gd")
const SOURCE := "res://art/circuits.json"
static var entries := _index()


static func _index() -> Dictionary:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SOURCE))
	var result := {}
	for item in data.drive:
		var study: Dictionary = data.studies[item.study]
		var id := int(study.session)
		assert(not result.has(id) and Venues.RACES[id].slug == study.slug)
		assert(Venues.reference_year(id) == study.year)
		var entry: Dictionary = item.duplicate()
		entry.merge(study)
		entry.make_read_only()
		result[id] = entry
	result.make_read_only()
	return result


static func create(id: int, road: Road) -> Track:
	assert(entries.has(id))
	# The two original bakes have their own deck and barrier conventions.
	# Every standard survey uses the same loader, including banked tracks.
	match id:
		Venues.MONZA:
			return Monza.new(road)
		Venues.MONACO:
			return Monaco.new(road)
		_:
			return Track.new(road, id)


static func track_id_2020(id: int) -> int:
	var code: Variant = entries.get(id, {}).get("trackId2020")
	return int(code) if code != null else 0xff
