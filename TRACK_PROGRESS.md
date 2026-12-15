# Circuit reconstruction

**Current review · G41 across seasons.** Open the [offline review](blender/studies/reviews/index.html) from a checkout to compare 93 races at all 26 circuits. Try the [Las Vegas grid](blender/studies/reviews/index.html#9644/start/9189), [Hungaroring pit buildings](blender/studies/reviews/index.html#9928/circuit/9566) and [Mexico City stadium](blender/studies/reviews/index.html#9181/circuit/9625). For interactive replays use the [Mac launch instructions](godot/README.md#compare-seasons-on-mac) with **0.36.0** or later.

The individual study entries below describe their original reviews. G41 refreshed the linked inspection reports. The paired video comparisons and films still show the earlier builds.

## How each circuit advances

1. Find a clear on-car lap, another angle on the pits, aerial views and the event map. Record the year, URLs and distinctive features. Public footage informs original models. Reused art needs a compatible free licence.
2. Fit a clean OpenF1 lap, pit trace and local map to one coordinate system. Map timestamps from a matching filmed lap to road stations, with extra samples at each turn.
3. Build editable Blender geometry using the [shared tools](blender/INSPECTION.md) and local landmarks. Check sightlines and scale before adding surfaces, spectators, planting and decorative motion.
4. Bake Godot resources and check the real replay, all camera types, animation controls, ground contact and clearances. Inspect the full lap, compare against the references and fix defects.
5. Keep the scene, source notes, review material and machine-readable results together. Commit each circuit separately and record open differences here.

## G14 · Shared tools

The [Blender studio](blender/studies/studio.py), reusable venue assets, [geometric checks](blender/inspection.py), [camera passes](godot/tools/inspect.gd), [frame review](blender/review.py) and [race recorder](godot/tools/record.mjs) are in place. The older Monaco, Las Vegas, Singapore, Baku and Miami studies passed the wheel tests and a stride-240 camera check. Those checks cover every tyre station and director cut with sparse onboard and chase imagery. Their detailed scenery passes are still planned.

## G15 · Melbourne

The [reference notes](blender/studies/MELBOURNE.md) and [198 comparison points](blender/studies/output/Melbourne/reference.csv) describe the March 2024 layout. Try the [opening straight](blender/studies/output/Melbourne/view-0001.png), [old grandstand](blender/studies/output/Melbourne/view-0049.png), [Lakeside Drive](blender/studies/output/Melbourne/view-0073.png) and [full park](blender/studies/output/Melbourne/view-0121.png).

Both silent clips show Godot playing session 9488. The first covers the opening 36 seconds with the [camera cuts](blender/studies/reviews/Melbourne/start.json). The second follows Charles Leclerc for all 79.813 seconds of lap 56. They use the same replay samples and estimated lines as the viewer. The files in Git are 720p at 30 frames per second.

| Check | Result |
| --- | --- |
| [Blender geometry](blender/studies/reviews/Melbourne/geometry.json) | 5,240 road stations, 710 pit stations, both joins, 59 spectator enclosures, 6,172 plantings and 14,365 building support points. No reported defects. |
| [Godot images and wheels](blender/studies/reviews/Melbourne/review.json) | 11,295 reviewed frames at 1280 × 720, High. Full onboard and chase laps, every pit station, 80 director shots, 14 corners and 11 fixed views. Zero automatic image flags and zero failed wheel tests out of 67,800. |
| Replay | 2023–2026 reference sessions 7787, 9488, 9693 and 11234. Verified the 19-car 2024 field including the pit starter. Timing, classification and recorded coordinates stay authoritative. |
| Manual comparison | Reworked the T4 paint, lake views, spectator banks and light direction. Corrected an overhanging gum, the pit merge, and the surface under parked cars. |

**Still approximate.** A driven line sets the shape of the road. Widths, planting, garage detail, crowd distribution and many façades are estimates. The mapped city is newer than the reference event. All four seasons share the same 2024 scenery. Automated checks cannot assess likeness or every position during an incident. The Mac review cleared the calendar rollout. Native performance profiling remains a separate step.

## G16 · Shanghai

The [source notes](blender/studies/SHANGHAI.md) cover the [213 filmed positions](blender/studies/output/Shanghai/reference.csv), [double gallery](blender/studies/output/Shanghai/view-0001.png), [water garden](blender/studies/output/Shanghai/view-0049.png), [Anting](blender/studies/output/Shanghai/view-0073.png) and [T14](blender/studies/output/Shanghai/view-0097.png). The [opening](blender/studies/reviews/Shanghai/start.mp4) and [lap 45](blender/studies/reviews/Shanghai/lap.mp4) use the real 2024 race with camera estimates enabled. Both are silent 720p30 renders.

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Shanghai/geometry.json) | 5,375 main and 846 pit stations, plus 5,448 for 2026. Checked 26 canopy masts, 156 pavilion piles, 53 deck clearances and 4,183 plantings. No reported defects. |
| [Main survey](blender/studies/reviews/Shanghai/review.json) | 11,706 High frames at 1280 × 720 and 70,436 wheel contacts. No image flags or failed contacts. |
| [2026 survey](blender/studies/reviews/Shanghai/review-2026.json) | 10,994 High frames at 1280 × 720 and 65,376 wheel contacts. No image flags or failed contacts. |
| Replay | 9673 and 9998 use the main survey. Car 2 starts in the 2024 pit lane. The 11245 survey has a different line and director, with 18 cars visible one minute into the race. |
| Manual review | Corrected three barrier conflicts, the aerial framing, the T1 seating cover, T2 signs, T7 sightline and opening shot. |

**Limits.** The reflecting pool shoreline, remote towers and road widths are estimates. All three seasons share the 2024 scenic treatment. The 2026 pit trace fails the continuity check. Opening positions are missing in that session. The automatic checks cover contact and camera visibility, while exact likeness still needs human judgement.

## G17 · Suzuka

The [source notes](blender/studies/SUZUKA.md) include the [reference times](blender/studies/output/Suzuka/reference.csv) for 234 filmed positions. The [review](blender/studies/reviews/Suzuka/index.html) includes six onboard pairs and six fixed views. Watch the [standing restart](blender/studies/reviews/Suzuka/start.mp4) and [Norris onboard](blender/studies/reviews/Suzuka/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Suzuka/geometry.json) | 5,772 road and 769 pit stations. Checked 56 bridge abutment samples, 25 V2 roof columns, 909 stand piers and 9,807 plantings. |
| [Godot](blender/studies/reviews/Suzuka/review.json) | 12,429 High frames at 1280 × 720 and 75,100 wheel contacts. No image flags or failed contacts. |
| Replay | All four seasons hold the correct deck. Session 9496 opens in the pits. Both retired cars keep their recorded positions. The other 18 cars form nine pairs for the standing restart. |
| Manual review | Moved a pit-exit screen, cleared a signal gantry from the start shot, closed the grandstand ends and deepened the tree-lined cutting on the return from Spoon. |

**Limits.** The April 2024 garage frontage, slopes, trees, bridge structure and amusement park are approximations shared between years. The recorded restart order supports estimated lateral placement only.

## G18 · Miami

The [source notes](blender/studies/MIAMI.md) include the [reference times](blender/studies/output/Miami/reference.csv) for 226 filmed positions. The [review](blender/studies/reviews/Miami/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Miami/start.mp4) and [Piastri onboard](blender/studies/reviews/Miami/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Miami/geometry.json) | 5,350 road and 730 pit stations. Verified eight canopy footings, 63 freeway piers, 48 crowd prototypes and 6,896 trackside props. |
| [Godot](blender/studies/reviews/Miami/review.json) | 11,542 High frames at 1280 × 720 and 68,880 wheel contacts. No image flags or failed contacts. |
| Replay | The 2024 grid straddles the control line with pole on the left. The replay and registration tests include all four seasons. |
| Manual review | Corrected course-side planting across the parallel straights, isolated the crowd meshes from unfinished buildings, separated the North Beach stands and reframed the grid shot. |

**Limits.** The club terraces, ramp grades, boats and signage use 2024 as the common reference. Structures are modelled from plans and public views. They do not reproduce every event-day installation.

## G19 · Montréal

The [source notes](blender/studies/MONTREAL.md) include the [reference times](blender/studies/output/Montreal/reference.csv) for 176 filmed positions. The [review](blender/studies/reviews/Montreal/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Montreal/start.mp4) and [Hamilton onboard](blender/studies/reviews/Montreal/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Montreal/geometry.json) | 4,314 road and 762 pit stations. Verified 145 dome bases, 99 viaduct piers, 1,022 building bases and 8,295 props against the paved forks. |
| [Godot](blender/studies/reviews/Montreal/review.json) | 9,484 High frames at 1280 × 720 and 57,152 wheel contacts. No image flags or failed contacts. |
| Replay | Hamilton’s lap 70 supplies the road. Cars 24 and 77 start in the pits. The pit wall limits the optional passing estimate on the left, preserving the recorded coordinates. |
| Manual review | Joined the outside wall to the pit entry, moved a tree off the exit paving, separated the hairpin stands, raised an obstructing footbridge and reframed the island and grid views. |

**Limits.** The common 2024 setting approximates planting, terrain and event installations. Skies stay overcast. The model does not recreate the changing rain.

## G20 · Monaco

The [source notes](blender/monaco/README.md) include the [reference times](blender/monaco/output/reference.csv) for 176 filmed positions. The [review](blender/studies/reviews/Monaco/index.html) includes six onboard pairs and six fixed views. Watch the [standing restart](blender/studies/reviews/Monaco/start.mp4) and [Hamilton onboard](blender/studies/reviews/Monaco/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Monaco/geometry.json) | 3,277 road and 672 pit stations. Checked all 19 turns, both pit joins, assembled vegetation and broadcast lines of sight. The scene includes 229 individual umbrella pines and 825 textured trees. |
| [Godot](blender/studies/reviews/Monaco/review.json) | 7,317 High frames at 1280 × 720 and 43,908 wheel contacts. No image flags or failed contacts. |
| Replay | Hamilton’s lap 63 supplies the survey. The restart clip starts 183 seconds into the replay. The service lane passes the timing line on the right, with the garage apron to its left. |
| Manual review | Checked the 176 matched positions. Adjusted the stepped skyline, trackside colours, tunnel bays, lighting, party terraces and yacht spacing. Trimmed overhanging tree meshes at Mirabeau Bas and the harbour. |

**Limits.** The time-matched footage supplies landmark references. Driver line, road width, elevations, light, building heights, tree cover and yacht positions can differ from the actual weekend.

## G21 · Barcelona

The [source notes](blender/studies/BARCELONA.md) include the [reference times](blender/studies/output/Barcelona/reference.csv) for 184 filmed positions. The [review](blender/studies/reviews/Barcelona/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Barcelona/start.mp4) and [Norris onboard](blender/studies/reviews/Barcelona/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Barcelona/geometry.json) | 4,616 road and 877 pit stations. Checked 26,922 wall heights, 3,274 plantings, 877 pit shoulder contacts, 8 Rooftop columns and 591 grandstand supports. |
| [Godot](blender/studies/reviews/Barcelona/review.json) | 10,207 High frames at 1280 × 720 and 62,452 wheel contacts. No image flags or failed contacts. |
| Replay | Norris’s lap 51 supplies the road. The recorded pit entry branches before Turn 14. Albon starts in the pit lane. |
| Manual review | Reshaped the grass bank above Elf, exposed barriers hidden by the slope at Repsol, graded the pit apron and moved the opening camera beyond the bridge. Matched the turn-by-turn colour changes and the red Rooftop decks to the filmed lap. |

**Limits.** A common June 2024 scene covers all four seasons. Spectator density, runoff depths, placement of equipment and road widths are inferred. The distant relief preserves angles from the centre with approximate parallax.

## G22 · Spielberg

The [source notes](blender/studies/SPIELBERG.md) include the [reference times](blender/studies/output/Spielberg/reference.csv) for 157 filmed positions. The [review](blender/studies/reviews/Spielberg/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Spielberg/start.mp4) and [Verstappen onboard](blender/studies/reviews/Spielberg/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Spielberg/geometry.json) | 4,297 road and 899 pit stations. Checked 25,626 barrier heights, 8,511 plantings, 562 scaffold feet, 400 lorry tyres, 8 arch supports and 18 bull contacts. |
| [Godot](blender/studies/reviews/Spielberg/review.json) | 9,583 High frames at 1280 × 720 and 58,000 wheel contacts. No image flags or failed contacts. |
| Replay | Verstappen’s lap 68 supplies the road and his stop on lap 23 supplies the pit route. The start follows the 20-car field, including Zhou leaving the pit lane. |
| Manual review | Reopened the club entrance at the motorcycle crossing, adjusted the descent to the pits, added a separate texture for the spruce forest and fitted the aerial camera to the hilltop stands and valley. Compared the two branches, painted escape roads, bridges and grandstand silhouettes with the filmed lap. |

**Limits.** The 2024 event artwork also serves the other seasons. The bull’s panels, temporary stands, spectators, road widths and the remote ridge backdrop are approximations. The map postdates the race.

## G23 · Silverstone

The [source notes](blender/studies/SILVERSTONE.md) include the [reference times](blender/studies/output/Silverstone/reference.csv) for 232 filmed positions. The [review](blender/studies/reviews/Silverstone/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Silverstone/start.mp4) and [Sainz onboard](blender/studies/reviews/Silverstone/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Silverstone/geometry.json) | 5,830 road and 1,074 pit stations. Checked 34,755 barrier heights, 519 retaining wall contacts, 122 spectator enclosures, 7,737 plantings and 400 lorry tyres. |
| [Godot](blender/studies/reviews/Silverstone/review.json) | 12,855 High frames at 1280 × 720 and 76,328 wheel contacts. No image flags or failed contacts. |
| Replay | Sainz’s lap 52 supplies the road. His lap 26 pit trace supplies the international pit lane after correcting the backward jump at Vale. The grid leaves Pérez and Gasly in their recorded pit positions. |
| Manual review | Compared the 2024 pole lap and drone views, tapered the paved areas at the Loop and Becketts, extended the retaining wall below Hamilton Straight and corrected the pit exit where the terrain rose through it. Removed the bank that clipped the fence at Village. A second lap comparison corrected the starting gantry signage and removed an extra crossing before Brooklands. |

**Limits.** All four seasons use the 2024 event. Dimensions of the garages, terraces, temporary equipment and practice lanes are estimated. Several Escapade buildings reflect their finished appearance. The topographic map postdates the race.

## G24 · Spa-Francorchamps

The [source notes](blender/studies/SPA.md) include the [reference times](blender/studies/output/Spa/reference.csv) for 266 filmed positions. The [review](blender/studies/reviews/Spa/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Spa/start.mp4) and [Norris onboard](blender/studies/reviews/Spa/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Spa/geometry.json) | 6,958 road and 716 pit stations. Checked 41,499 barrier points, 30,331 pavement faces, 119 spectator enclosures, 20,387 plantings and 54 camera rays. |
| [Godot](blender/studies/reviews/Spa/review.json) | 14,764 High frames at 1280 × 720 and 88,488 wheel contacts. No image flags or failed contacts. |
| Replay | Norris’s lap 31 supplies the road. His lap 15 stop supplies the pit path beyond the Bus Stop jump. Leclerc starts on the right and Pérez on the left with estimated lines enabled. |
| Manual review | Compared the wet qualifying lap with the dry race. Reframed the camera behind the Endurance garages, braced the stands, reshaped the gravel at La Source, graded the island beneath the recovery vehicles and turned the fan-zone wheel towards the approach. |

**Limits.** All four seasons use the 2024 event. The survey estimates the service road, levels, buildings, wheel dimensions, crowd layout and temporary facilities. Map sources postdate the event.

## G25 · Hungaroring

The [source notes](blender/studies/HUNGARORING.md) include the [reference times](blender/studies/output/Hungaroring/reference.csv) for 189 filmed positions. The [review](blender/studies/reviews/Hungaroring/index.html) includes six onboard pairs, six fixed views and six matching views of the 2024 and 2025 pit complexes. Watch the [race start](blender/studies/reviews/Hungaroring/start.mp4) and [Russell onboard](blender/studies/reviews/Hungaroring/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Hungaroring/geometry.json) | 4,330 road and 919 pit stations. Checked 25,656 barrier points, 14,172 pavement faces, 155 spectator enclosures, 8,910 plantings, 7,916 parked tyre contacts and the helicopter skids. |
| [2024](blender/studies/reviews/Hungaroring/review.json) and [2025](blender/studies/reviews/Hungaroring/review-2025.json) | Each version passed 9,680 High frames at 1280 × 720 and 58,044 wheel contacts. No image flags or failed contacts. |
| Replay | Russell’s lap 55 and lap 33 stop locate the road and the pit lane. Verified pole on the left, Gasly in pit lane and the automatic architecture change in the four seasons. |
| Manual review | Matched the pole lap and 2024 crowd views with the 2025 aerial and architectural photographs. Connected the service bridge to both hillsides, reopened the view of the striped tower, corrected steep banks at Turn 12 and built the medical centre and rescue pads. |

**Limits.** Two versions of the pits share the 2024 road, seating bank and outer landscape. Team allocations and event boards represent the two reference weekends. Building dimensions, terrain, the pit fork and temporary arrangements are estimates.

## G26 · Zandvoort

The [source notes](blender/studies/ZANDVOORT.md) include the [reference times](blender/studies/output/Zandvoort/reference.csv) for 176 filmed positions. The [review](blender/studies/reviews/Zandvoort/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Zandvoort/start.mp4) and [Piastri onboard](blender/studies/reviews/Zandvoort/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Zandvoort/geometry.json) | 4,213 road and 723 pit stations. Checked 24,897 barrier points, 25,665 pavement samples, 19 spectator enclosures, 10,068 plantings, 804 parked tyre contacts and 98 caravan supports. |
| [Godot](blender/studies/reviews/Zandvoort/review.json) | 9,241 High frames at 1280 × 720 and 54,968 wheel contacts. No image flags or failed contacts. |
| Replay | Piastri’s lap 36 and lap 33 stop locate the road and pit lane. Tested all four race seasons, pole on the left and Magnussen starting in the pits in 2024. Checked the two lines through Hugenholtz and the opposite bank at the final turn. |
| Manual review | Matched the 2024 pole film and race footage with two preparation flights. Checked the club at Tarzan, steep banking, paddock, stands, gravel, lakes and sea. Cut back the terrain under the long escape panels at the Arena. |

**Limits.** The 2024 event setting is shared across seasons. The height survey constrains the slopes. Barriers, pit joins, temporary structures, crowds and the painted areas remain estimates.

## G27 · Monza

The [source notes](blender/studies/MONZA.md) include the [reference times](blender/studies/output/Monza/reference.csv) for 199 filmed positions. The [review](blender/studies/reviews/Monza/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Monza/start.mp4) and [Verstappen onboard](blender/studies/reviews/Monza/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Monza/geometry.json) | 5,761 road and 944 pit stations. Checked 34,446 barrier points, 38,902 pavement points, 735 locations over the banking, 52 spectator enclosures, 23,659 plantings and 23,708 tree and equipment positions against the escape areas. |
| [Godot](blender/studies/reviews/Monza/review.json) | 12,577 High frames at 1280 × 720 and 74,740 wheel contacts. No image flags or failed contacts. |
| Replay | Verstappen’s lap 43 and lap 22 stop supply the road and pit paths. All four seasons loaded the Monza survey. Checked the 2024 McLaren front row, Colapinto’s Williams and the offset between the grid and the timing line. |
| Manual review | Used the 2024 pole and race, the 1954 cross-section and the FIA drawing. Corrected a tree on the escape road, a fold in the verge and beams poking through the upper roadway. |

**Limits.** One 2024 setting serves all years. The deck transitions, natural cover, building heights and track furniture are estimates.

## G28 · Madrid

The [source notes](blender/studies/MADRID.md) include the [reference times](blender/studies/output/Madrid/reference.csv) for 251 filmed positions. The [review](blender/studies/reviews/Madrid/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Madrid/start.mp4) and [Tsunoda onboard](blender/studies/reviews/Madrid/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Madrid/geometry.json) | 5,342 road and 927 pit stations. Checked 31,902 barrier points, 11,409 pavement points, 640 upper lanes, 188 portal and lining bases, 192 points along the access road, 82 spectator enclosures and 8,925 plantings. |
| [Godot](blender/studies/reviews/Madrid/review.json) | 11,732 High frames at 1280 × 720 and 71,500 wheel contacts. No image flags or failed contacts. |
| Replay | Tsunoda’s lap 54 and lap 36 stop supply the road and pit paths. Checked the 2026 race with 22 cars, the front row and the pit starter. The Madrid alias opens IFEMA and Barcelona still opens Catalunya. |
| Manual review | Compared Norris’s pole lap, race footage, the FIA plan and a spectator view with the build. Narrowed inner seats, returned a motorway ramp to its roundabout and cleared the western pit exit. |

**Limits.** Madrid first appears in 2026. Road level under the motorway, slopes approaching the bank, architecture, seating and event dressing are reconstructed.

## G29 · Baku

The [source notes](blender/studies/BAKU.md) include the [reference times](blender/studies/output/Baku/reference.csv) for 248 filmed positions. The [review](blender/studies/reviews/Baku/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Baku/start.mp4) and [Norris onboard](blender/studies/reviews/Baku/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Baku/geometry.json) | 5,962 road and 824 pit stations. Checked 35,856 barrier samples, 12,084 pavement samples, 160 Old City foundations, 679 quay contacts and 4,240 plantings. |
| [Godot](blender/studies/reviews/Baku/review.json) | 12,875 High frames at 1280 × 720 and 77,616 wheel contacts. No image flags or failed contacts. |
| Replay | Norris’s lap 42 and lap 37 stop underpin the 2024 scene. Checked all four years, both sides of the median, the castle limits and the two pit starters on the 2024 grid. |
| Manual review | Compared Leclerc’s pole lap, race footage, the FIA map, the spectator guide and photographs. Moved four pit cameras clear of the wall, repositioned a stand and shrubs, corrected the pit roof lettering and checked the arches at Maiden Tower. |

**Limits.** The seasons share one scene. The 7.6 m pinch point is documented. The other widths, arcade positions, roof heights, street detail and boat berths are estimates.

## G30 · Kuala Lumpur

The [source notes](blender/studies/SEPANG.md) include the [reference times](blender/studies/output/Sepang/reference.csv) for 211 filmed positions. The [review](blender/studies/reviews/Sepang/index.html) includes six onboard pairs and six fixed views. Watch the [standing start](blender/studies/reviews/Sepang/start.mp4) and [Verstappen onboard](blender/studies/reviews/Sepang/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Sepang/geometry.json) | 5,497 road and 1,126 pit stations. Checked 32,832 barrier samples, 58,130 pavement samples, 4,132 hillstand contacts, 296 gallery supports and 5,765 plantings. |
| [Godot](blender/studies/reviews/Sepang/review.json) | 12,234 High frames at 1280 × 720 and 72,988 wheel contacts. No image flags or failed contacts. |
| Replay | The 2026 start film picks up after the safety car laps. Checked 16 grid places, five cars in the pits, one unusable track signal, pausing and seeking, and the dry return on Verstappen’s lap 55. |
| Manual review | Compared Verstappen’s pole lap, race coverage, circuit photographs and the FIA drawings. Corrected the pit entrance and checked the grandstand roofs, slopes, final turn, spray and the dry return. |

**Limits.** Roof profiles, stand seating, individual palms and banking transitions are estimates. The drying line and spray use a timed visual approximation specific to this race. They are not telemetry.

## G31 · Singapore

The [source notes](blender/studies/SINGAPORE.md) include the [reference times](blender/studies/output/Singapore/reference.csv) for 214 filmed positions. The [review](blender/studies/reviews/Singapore/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Singapore/start.mp4) and [Ricciardo onboard](blender/studies/reviews/Singapore/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Singapore/geometry.json) | 4,864 road and 763 pit stations. Checked 29,958 barrier samples, 10,794 pavement samples, 170 bridge fence posts, 128 viaduct supports, 43,398 spectator anchors and 4,304 plantings. |
| [Godot](blender/studies/reviews/Singapore/review.json) | 10,601 High frames at 1280 × 720 and 63,876 wheel contacts. No image flags or failed contacts. |
| Replay | Twenty cars at the start. Tested the Flyer’s moving rim and level capsules, crowd and flags, water reflections and reduced passing room on Anderson Bridge. Reviewed Ricciardo’s full lap 60. |
| Manual review | Compared Norris’s pole lap, the FIA drawings, circuit park map, race coverage and photographs. Corrected the crossings and waterfront roofs, revised the chicane runoffs and moved the opening camera clear of the starting lights. |

**Limits.** The 2024 event scenery is used across seasons. Facades, planting, beam depths, road widths, construction and reflected light are estimates. The replay and broadcast cameras have different fields of view.

## G32 · Austin

The [source notes](blender/studies/AUSTIN.md) include the [reference times](blender/studies/output/Austin/reference.csv) for 235 filmed positions. The [review](blender/studies/reviews/Austin/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Austin/start.mp4) and [Ocon onboard](blender/studies/reviews/Austin/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Austin/geometry.json) | 5,430 road and 848 pit stations. Checked 33,231 barrier samples, 57,725 pavement samples, 640 intermediate frames, 996 motorhome tyres, 4 tower piers and 8,318 plantings. |
| [Godot](blender/studies/reviews/Austin/review.json) | 11,824 High frames at 1280 × 720 and 70,688 wheel contacts. No image flags or failed contacts. |
| Replay | Checked Norris on the right, Verstappen on the left and Russell in the pit lane. Verified the Lawson and Colapinto assignments, garage side and Turn 1 banking. |
| Manual review | Compared Norris’s qualifying lap, the race, FIA drawings, event plan, USGS surface, roof returns and the architect’s photographs. Corrected the pole sight line, the Turn 12 flag, the bridge faces, the plaza lawn and the pit route. |

**Limits.** The 2024 structures and graphics serve all years. Camber, temporary grandstands, crowds, roof outlines and artwork are estimates. The elevation tiles are complete. The lidar used to check roof heights was partial.

## G33 · Mexico City

The [source notes](blender/studies/MEXICO.md) include the [reference times](blender/studies/output/Mexico/reference.csv) for 190 filmed positions. The [review](blender/studies/reviews/Mexico/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Mexico/start.mp4) and [Leclerc onboard](blender/studies/reviews/Mexico/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Mexico/geometry.json) | 4,245 road and 794 pit stations. Checked 25,899 barrier points, 26,861 pavement samples, 72,884 spectator positions, 7,853 plantings and 12,406 distant building bases. |
| [Godot](blender/studies/reviews/Mexico/review.json) | 9,379 High frames at 1280 × 720 and 56,260 wheel contacts. No image flags or failed contacts. |
| Replay | The [2023 pass](blender/studies/reviews/Mexico/classic.json) adds 9,379 High frames and 56,260 wheel contacts without defects. Verified the open crest and newer roof separately. Sainz starts on the left, Verstappen on the right and Ocon in the pit lane in 2024. |
| Manual review | Compared Sainz’s pole lap, race cameras, earlier and later editions, FIA drawings, the stadium plans and the elevation survey. Reworked the tricolour, screen, last bleachers, urban backdrop and sloping queue below the stadium. |

**Limits.** The model has brighter daylight and some more regularly spaced trees than the footage. The 2018 surface predates both new stadium roofs. The outer neighbourhoods use estimated roof groups in gaps between surveyed footprints. Most event dressing follows 2024.

## G34 · Interlagos

The [source notes](blender/studies/INTERLAGOS.md) include the [reference times](blender/studies/output/Interlagos/reference.csv) for 177 filmed positions. The [review](blender/studies/reviews/Interlagos/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Interlagos/start.mp4) and [Verstappen onboard](blender/studies/reviews/Interlagos/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Interlagos/geometry.json) | 4,236 road and 1,333 pit stations. Checked 27,393 wall samples, 28,931 pavement samples, 5,148 plantings, 48 spectator decks, 8,528 building bases and the raised pit entry. |
| [Godot](blender/studies/reviews/Interlagos/review.json) | 9,906 High frames at 1280 × 720 and 58,476 wheel contacts. No image flags or failed contacts. |
| Replay | Checked the front row, Sainz in the pit lane, 18 visible starters and Bearman in the Haas. Verified estimated surface water at the stoppage and finish, after seeking and on other sessions. |
| Manual review | Compared Norris’s wet lap with the dry 2025 lap, the race, the FIA map and photographs of the stands. Fixed the start camera, Junção seating, two false peaks, the pit parapet above Laranjinha and the outer signs at Pinheirinho. |

**Limits.** The 2017 survey predates the 2024 resurfacing. Crossfalls, soil under the buildings, vegetation and surface water are inferred. The 2024 structures and graphics serve all four years.

## G35 · Las Vegas

The [source notes](blender/studies/LASVEGAS.md) include the [reference times](blender/studies/output/LasVegas/reference.csv) for 238 filmed positions. The [review](blender/studies/reviews/LasVegas/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/LasVegas/start.mp4) and [Norris onboard](blender/studies/reviews/LasVegas/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/LasVegas/geometry.json) | 6,155 road and 661 pit stations. Checked 37,377 wall samples, 13,035 pavement samples, 2,464 plantings, 32 spectator decks, 74 tower sections and 2,958 avenue lamps. |
| [Godot](blender/studies/reviews/LasVegas/review.json) | 13,092 High frames at 1280 × 720 and 78,232 wheel contacts. No image flags or failed contacts. |
| Replay | Verified the front row, Colapinto’s pit start after the recorded off-grid samples, all 28 wheel cabins, fountain clock, seeks and lighting reset. |
| Manual review | Compared the Leclerc lap with 2024 race footage and stills, the circuit map and spectator plan. Corrected the High Roller axle, garage spacing, Turn 3 lounges, five camera platforms and the first and last start angles. |

**Limits.** The model uses the 2024 event footprint in all seasons. The 2023 pole lap has different signs and darker shopfronts. The fountain display and animated Sphere graphics are original sequences. The survey predates the race facilities.

## G36 · Lusail

The [source notes](blender/studies/LUSAIL.md) include the [reference times](blender/studies/output/Lusail/reference.csv) for 213 filmed positions. The [review](blender/studies/reviews/Lusail/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Lusail/start.mp4) and [Norris onboard](blender/studies/reviews/Lusail/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Lusail/geometry.json) | 5,390 road and 1,284 pit stations. Checked 32,334 wall samples, 80,099 pavement samples, 3,986 plantings, 24 spectator decks and 530 perimeter masts. |
| [Godot](blender/studies/reviews/Lusail/review.json) | 12,180 High frames at 1280 × 720 and 72,272 wheel contacts. No image flags or failed contacts. |
| Replay | Checked the two starting lanes, service offsets, control-line continuity and removal of night lighting on circuit changes. Trimming a repeated distance sample reduced the 2024 registration RMS error from 2.01 m to 0.26 m. The other 92 measurements were unchanged. |
| Manual review | Checked the Verstappen qualifying lap, race photographs and fan views against the filmed positions. Revised the blue pattern and fence on the straight, the backlit T7 sign, the T13 lights and the opening camera. Increased the density of the perimeter arrays. |

**Limits.** All years use the 2024 layout. The pit entry fork follows the inside of Turn 16, while historical positions separate later. Lighting, facades, paint and furniture are approximate. Distant buildings are compressed to fit the camera range.

## G37 · Abu Dhabi

The [source notes](blender/studies/ABUDHABI.md) include the [reference times](blender/studies/output/AbuDhabi/reference.csv) for 207 filmed positions. The [review](blender/studies/reviews/AbuDhabi/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/AbuDhabi/start.mp4) and [Magnussen onboard](blender/studies/reviews/AbuDhabi/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/AbuDhabi/geometry.json) | 5,233 road and 1,173 pit stations. Checked 31,263 wall samples, 30,556 pavement samples, 3,519 overhead pit clearances, 939 plantings and 40 spectator decks. |
| [Godot](blender/studies/reviews/AbuDhabi/review.json) | 11,753 High frames at 1280 × 720 and 69,760 wheel contacts. No image flags or failed contacts. |
| Replay | Fixed a momentary jump from the pit tunnel to the road at Turn 1. Across four seasons, 4,432 passes on the circuit and 128 pit exits produced no deck changes in 889,481 checks near the crossing. All 93 race alignments passed, with a maximum RMS error of 1.74 m. |
| Manual review | Compared the Norris pole lap to the road cameras. Checked the pier positions, hotel approach, ramp headroom and the transition from a sunlit grid to the final laps under floodlights. Followed car 20 through the [tunnel](blender/studies/reviews/AbuDhabi/pit.mp4) after its stop. |

**Limits.** All years share the 2024 design. The pit grades, roof heights, berth occupancy and lighting are estimates. The sun follows replay time. The model does not reproduce cloud conditions or individual yachts.

## G38 · Bahrain

The [source notes](blender/studies/BAHRAIN.md) include the [reference times](blender/studies/output/Bahrain/reference.csv) for 209 filmed positions. The [review](blender/studies/reviews/Bahrain/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Bahrain/start.mp4) and [Verstappen onboard](blender/studies/reviews/Bahrain/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Bahrain/geometry.json) | 5,339 road and 840 pit stations. Checked 32,028 wall samples, 40,887 pavement samples, 400 floodlight bases, 2,929 plantings and 16 spectator decks. |
| [Godot](blender/studies/reviews/Bahrain/review.json) | 11,627 High frames at 1280 × 720 and 69,916 wheel contacts. No image flags or failed contacts. |
| Replay | Sessions 7953, 9472 and 10014 use the Sakhir survey. Checked the 20-car grid and car 1 stopping at the first box. All 93 race alignments passed, with a maximum RMS error of 1.74 m. |
| Manual review | Compared all 209 camera pairs with the 2024 pole lap. Reframed the opening, University and the painted esses. Adjusted the domes and the full-circuit framing. Verified the [pit stop](blender/studies/reviews/Bahrain/pit.mp4) after correcting the sideways estimate at the painted box. |

**Limits.** The three races share the 2024 event. The pit entry branches earlier than some recorded positions. Wall placement, roofs, lighting, jets and fairground motion are estimates. The pit staff do not move.

## G39 · Jeddah

The [source notes](blender/studies/JEDDAH.md) include the [reference times](blender/studies/output/Jeddah/reference.csv) for 286 filmed positions. The [review](blender/studies/reviews/Jeddah/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Jeddah/start.mp4) and [Leclerc onboard](blender/studies/reviews/Jeddah/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Jeddah/geometry.json) | 6,112 road and 914 pit stations. Checked 37,578 wall samples, 17,331 pavement samples, 487 floodlight bases, 5,092 building bases, 1,095 plantings and 48 spectator decks. |
| [Godot](blender/studies/reviews/Jeddah/review.json) | 13,273 High frames at 1280 × 720 and 78,920 wheel contacts. No image flags or failed contacts. |
| Replay | Sessions 7779, 9480 and 10022 use the Corniche survey. Checked the 20-car grid, Bearman’s substitution and car 16 on the Ferrari service mark. All 93 race alignments passed, with a maximum RMS error of 1.74 m. |
| Manual review | Compared all 286 views to the 2024 pole lap. Matched the first chicane, painted waves, both hospitality crossings and the wheel. Fixed dropped lighting when looking down the long straight after Turn 13. Reframed the grid, lagoon, tower and [Leclerc pit stop](blender/studies/reviews/Jeddah/pit.mp4). |

**Limits.** The three races share the 2024 appearance. Some measured pit entries jump sideways after the physical divider starts. The lagoon outline, heights, bank transition, crowd, lighting, vessel positions and service lanes are estimates. Pit staff are stationary.

## G40 · Imola

The [source notes](blender/studies/IMOLA.md) include the [reference times](blender/studies/output/Imola/reference.csv) for 215 filmed positions. The [review](blender/studies/reviews/Imola/index.html) includes six onboard pairs and six fixed views. Watch the [race start](blender/studies/reviews/Imola/start.mp4) and [Russell onboard](blender/studies/reviews/Imola/lap.mp4).

| Check | Result |
| --- | --- |
| [Blender](blender/studies/reviews/Imola/geometry.json) | 4,870 road and 1,019 pit stations. Checked 29,139 wall samples, 43,746 pavement samples, 8,820 plantings, 5,172 house foundations and 56 spectator decks. Reproduced the terrain, road profiles and both stripe traces from the source tiles. |
| [Godot](blender/studies/reviews/Imola/review.json) | 10,868 High frames at 1280 × 720 and 64,556 wheel contacts. No image flags or failed contacts. |
| Replay | Sessions 9515 and 9987 share the terrain. Checked the grid, the pit starters and the right-hand service lane. All 93 race alignments passed with a maximum RMS error of 1.74 m. |
| Manual review | Compared all 215 pairs against the 2024 pole lap. Checked the white rails and chicanes, the two hillsides above Tosa and Rivazza, the terraces and tower, and [Verstappen’s pit stop](blender/studies/reviews/Imola/pit.mp4). Moved three camera cuts to keep the field in sight and widened the overview to include the whole lap. |

**Limits.** The two races share 2024 garage colours and event signage. The road follows filtered ground measurements with local adjustments to accommodate the replay line. The timing feed can jump at pit entry. The villas, planting, river, crowds and service animation are approximations.

## G41 · Across seasons

The [local review](blender/studies/reviews/index.html) contains two Godot replay frames for each of the 93 available races, plus 29 views of the underlying circuit scenes. Select a year and **Compare years**. The circuit tab shows a single image when the two editions share scenery. The [review guide](blender/INSPECTION.md#compare-all-seasons) describes how to regenerate the pictures and results.

| Check | Result |
| --- | --- |
| Calendar | 22 races in 2023, 24 in 2024, 24 in 2025 and 23 in 2026. The 27 reference races kept their survey transforms. The other 66 used their own session laps with a maximum alignment error of 1.62 m RMS. The independent fast-lap test covered all 93 races and peaked at 1.74 m RMS. |
| Scenery | Checked the second Shanghai survey for 2026, the rebuilt Hungaroring pits from 2025 and the roofed Mexico City stadium from 2024. Fixed 71 mirrored panels in Madrid and a water shader applied to eight seating batches in Monaco. |
| Blender | 6,999,177 checks of the 26 saved scenes, including 31,506 service surface samples, 189,036 clearance probes and 6,942 ground lettering triangles. No reported defects. |
| Godot | 324,077 frames across 29 full High inspections at 1280 × 720. Covered every onboard, chase and pit station, 2,335 director views, 491 corner views and 329 fixed presets. No automatic image flags or failed wheel checks in 1,943,484 contacts. |
| Race data | 1,903 driver entries, including seven without a position in the replay window. Checked the car and livery for every entry. Scanned 40,965,559 position samples and checked 17,968 tyre contacts at grid and service positions. |
| Grid | Verified and painted 1,661 of 1,691 proposed positions across 86 races. Six races had no identified grid. Miami 2025 had a bunched opening. Those seven retain the original track markings. |
| Pit lane | Of 2,910 in-window service estimates, 2,831 were on a checked apron, including 19 at the tapered ends. Another 18 were outside its bounds. The remaining 61 had no position usable on the surveyed roads. |
| Continuity | The 3D view holds the last sample for 791 segments crossing pit dividers and 42,261 implausible jumps. The map, replay clock and classification still follow the source. |

**Limits.** OpenF1 returned no pit feed for Bahrain, Saudi Arabia, Australia, Baku, Miami and Monaco in 2023. The 2026 Shanghai survey lacks a pit path. Repeated remote coordinates in Hungary 2026 account for 24,574 implausible jumps. Cars can still jump or disappear as samples change. Estimates cannot recover a driver’s exact lateral path or prove which garage was used. Most venue art remains shared across seasons. A clean geometric inspection cannot establish visual likeness. The Apple silicon package was checked on Linux. Native Metal timing remains deferred.

## Circuit order

The sequence follows the agreed replay catalogue. G15 through G40 cover the individual Blender studies. G41 compares them across seasons.

| Stage | Circuit | Status |
| --- | --- | --- |
| G15 | Melbourne | Reviewed on Mac |
| G16 | Shanghai | [Complete · both surveys](blender/studies/reviews/Shanghai/index.html) |
| G17 | Suzuka | [Complete](blender/studies/reviews/Suzuka/index.html) |
| G18 | Miami | [Complete](blender/studies/reviews/Miami/index.html) |
| G19 | Montreal | [Complete](blender/studies/reviews/Montreal/index.html) |
| G20 | Monaco | [Complete](blender/studies/reviews/Monaco/index.html) |
| G21 | Barcelona | [Complete](blender/studies/reviews/Barcelona/index.html) |
| G22 | Spielberg | [Complete](blender/studies/reviews/Spielberg/index.html) |
| G23 | Silverstone | [Complete](blender/studies/reviews/Silverstone/index.html) |
| G24 | Spa-Francorchamps | [Complete](blender/studies/reviews/Spa/index.html) |
| G25 | Hungaroring | [Complete](blender/studies/reviews/Hungaroring/index.html) |
| G26 | Zandvoort | [Complete](blender/studies/reviews/Zandvoort/index.html) |
| G27 | Monza | [Complete](blender/studies/reviews/Monza/index.html) |
| G28 | Madrid | [Complete](blender/studies/reviews/Madrid/index.html) |
| G29 | Baku | [Complete](blender/studies/reviews/Baku/index.html) |
| G30 | Kuala Lumpur | [Complete](blender/studies/reviews/Sepang/index.html) |
| G31 | Singapore | [Complete](blender/studies/reviews/Singapore/index.html) |
| G32 | Austin | [Complete](blender/studies/reviews/Austin/index.html) |
| G33 | Mexico City | [Complete](blender/studies/reviews/Mexico/index.html) |
| G34 | Interlagos | [Complete](blender/studies/reviews/Interlagos/index.html) |
| G35 | Las Vegas | [Complete](blender/studies/reviews/LasVegas/index.html) |
| G36 | Lusail | [Complete](blender/studies/reviews/Lusail/index.html) |
| G37 | Abu Dhabi | [Complete](blender/studies/reviews/AbuDhabi/index.html) |
| G38 | Bahrain | [Complete](blender/studies/reviews/Bahrain/index.html) |
| G39 | Jeddah | [Complete](blender/studies/reviews/Jeddah/index.html) |
| G40 | Imola | [Complete](blender/studies/reviews/Imola/index.html) |
| G41 | All venues | [Complete · compare 93 races](blender/studies/reviews/index.html) |
| G42 | Apple silicon | Deferred · profile, tune graphics scaling and revisit memory use |
