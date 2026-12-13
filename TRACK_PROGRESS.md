# Circuit reconstruction

**Current review · G15 Melbourne.** Start with the [interactive comparison](blender/studies/reviews/Melbourne/index.html). It opens locally and links to the [race start](blender/studies/reviews/Melbourne/start.mp4), [full onboard lap](blender/studies/reviews/Melbourne/lap.mp4) and [packed Blender scene](blender/studies/output/Melbourne/Melbourne.blend). Launch the [Mac viewer](godot/README.md#review-albert-park-on-mac) with `./godot/Run\ Monaco.command -- --tour Melbourne` and confirm **0.10.0** in Settings. The next circuit is Shanghai after the Mac review.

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

**Still approximate.** A driven line sets the shape of the road. Widths, planting, garage detail, crowd distribution and many façades are estimates. The mapped city is newer than the reference event. All four seasons share the same 2024 scenery. Automated checks cannot assess likeness or every position during an incident. Native Metal, performance and the final visual judgement remain for the Mac review.

## Circuit order

The sequence follows the agreed replay catalogue. “Refine” indicates an existing Blender study. “Rebuild” indicates the converted web scene currently used by Godot.

| Stage | Circuit | Next visual work |
| --- | --- | --- |
| G15 | Melbourne | Review the park, lake and race facilities on Mac |
| G16 | Shanghai | Rebuild the main grandstand and overhead structures. Check both surveys. |
| G17 | Suzuka | Rebuild the crossover, slopes and amusement park |
| G18 | Miami | Refine the stadium, marina and hospitality |
| G19 | Montreal | Rebuild the islands, waterways and bridges |
| G20 | Monaco | Refine the harbour, terrain and street façades |
| G21 | Barcelona | Rebuild the terraces and Mediterranean landscape |
| G22 | Spielberg | Rebuild the elevation and alpine surroundings |
| G23 | Silverstone | Rebuild the Wing, hangars and airfield |
| G24 | Spa-Francorchamps | Rebuild wooded slopes and valley sightlines |
| G25 | Hungaroring | Rebuild the hillside amphitheatre |
| G26 | Zandvoort | Rebuild dunes, stands and banking |
| G27 | Monza | Rebuild the park, historic banking and trees |
| G28 | Madrid | Rebuild the urban and exhibition precincts |
| G29 | Baku | Refine the Old City and seafront |
| G30 | Kuala Lumpur | Rebuild tropical planting and grandstand roofs |
| G31 | Singapore | Refine floodlighting and the dense skyline |
| G32 | Austin | Rebuild the tower, amphitheatre and climb |
| G33 | Mexico City | Rebuild the stadium section and city park |
| G34 | Interlagos | Rebuild hills, stands and residential skyline |
| G35 | Las Vegas | Refine hotels, signs and displays |
| G36 | Lusail | Rebuild the desert and floodlighting |
| G37 | Abu Dhabi | Rebuild the hotel, marina and twilight lighting |
| G38 | Bahrain | Rebuild the tower and night environment |
| G39 | Jeddah | Rebuild the waterfront and narrow street corridor |
| G40 | Imola | Rebuild the historic park and waterside |
| G41 | All venues | Check consistency and seasonal differences |
| G42 | Apple silicon | Profile, tune graphics scaling and revisit memory use |
