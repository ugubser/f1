# Sepang | Bahrain Grand Prix in Malaysia

The replay lists this event under **Kuala Lumpur**. [Formula 1’s race results](https://www.formula1.com/en/results/2026/races/1308/malasia-sepang/race-result) and [the FIA map and pit drawing](https://www.fia.com/system/files/decision-document/2026_bahrain_grand_prix_in_malaysia_-_competition_notes_-_circuit_map_pit_lane_drawing_emergency_exits_map_and_red_zone.pdf) identify the venue. Use session 11731. The Sakhir races keep their own scene.

Max Verstappen’s lap 55 supplies the road. The [2026 pole lap](https://www.youtube.com/watch?v=q7iVFMM0XQA) starts 2.1 seconds into the clip. The [alignment table](output/Sepang/reference.csv) projects his qualifying samples from session 11730, lap 11, onto the race line. The turn numbers follow the FIA map because the provider’s corner file was unavailable. These markers guide the offline tour.

The [race highlights](https://www.youtube.com/watch?v=U-V7IfBwN1I) and [race report](https://www.formula1.com/en/latest/article/verstappen-wins-rain-hit-bahrain-gp-in-malaysia-over-antonelli-as-russell-retires-late-on.6qfpIHPch8mIVj2YgfHdCp) show the effects of rain. The start film jumps to the standing start after the laps behind the safety car. The full replay retains the earlier samples.


## From the main straight to Penang

Use the times below in the qualifying clip. The [camera list](reviews/Sepang/start.json) cuts between the grid, the pit wall and the first three turns during the race.

| Clip | Where to look | How it was built |
| --- | --- | --- |
| 0:02–0:08 | The two tiers on the left, garages on the right and the large K1 roof at the end of the straight | The [circuit architect’s description](https://www.sepangcircuit.com/architecture) and [pit photograph](https://commons.wikimedia.org/wiki/File:Sepang_international_circuit_pit_lane.jpg) set the depth of the garages and terraces. The numbering and shared half bays follow the 33 positions on the FIA drawing. |
| 0:09–0:22 | Pangkor Laut, the hairpins and the long downhill right | K1 opens out around a segmented inner rail. A flag spreads across the north bank at the entrance to Turn 3. The outer fence follows a separate path where the road doubles back. |
| 0:23–0:39 | The steep spectator slopes at Langkawi, the palm rows and the view through Genting | Short, level grass benches turn with the slopes. The oil palms have cut leaf bases, drooping fronds and irregular paired leaflets. The support roads, kart circuit and driving school sit on the same terrain. |
| 0:40–0:47 | The stand on the left just before the two KLIA apexes | The [F stand](https://www.sepangcircuit.com/f-grandstand) has seven lattice spans. The measured location of the front edge constrains the gravel trap. |
| 0:48–1:14 | The other face of the main grandstand, the tight left and the crowd under the low roofs through Turns 10 and 11 | Two roads share a narrow strip of land here. The hillstand benches get shallower as the fences draw together. |
| 1:15–1:24 | Penang Straight, the second set of pit doors and the scoring pylon | The [South Paddock](https://www.sepangcircuit.com/facilities-support-paddock-south) has three groups of six garages with open hospitality terraces and separate glazed ends. The pylon carries slot numbers only. |
| 1:25–1:37 | Last braking zone, the turn away from pit entry and the high inside line | The [2016 changes](https://www.autosport.com/f1/news/malaysian-grand-prix-f1-venue-sepang-features-nine-changed-corners-5033981/5033981/) raised the inside at Turn 15. The road blends to an estimated [four percent reverse camber](https://www.sepangtravel.com/guides/sepang-track-guide/) and then flattens. The pit entry follows the outside branch. |

## Between the straights

The [main grandstand](https://www.sepangcircuit.com/main-grandstand) faces the two straights. Each side has 36 roof bays with an ivory skin, a darker underside and triangular steel frames. Compare the [promenade](https://commons.wikimedia.org/wiki/File:Sepang_International_Circuit_grandstand_square_2016_Malaysian_GP.jpg) with the [view between the galleries](https://commons.wikimedia.org/wiki/File:Sepang_International_Circuit_Grandstand_Tower_distance_2016_Malaysian_GP.jpg). The [Welcome Centre](https://www.sepangcircuit.com/facilities-welcome) stands at the west end. At the other end, the [Bunga Raya roof](https://commons.wikimedia.org/wiki/File:Sepang_tribune.jpg) has 32 radial petals over a horseshoe of seats. A [wire globe](https://commons.wikimedia.org/wiki/File:Sepang_International_Circuit_Grandstand_Tower_2016_Malaysian_GP.jpg) supports the flag. Use camera 5 to see how it joins the two galleries.

## Race and tour

The opening clip begins 388 seconds after the first lap clock starts. Race control called for the original grid and subsequently a standing start. The optional 3D estimate uses the timing feed’s initial positions, checked against the [starting grid](https://www.formula1.com/en/results/2026/races/1308/malasia-sepang/starting-grid), and requires a stationary group followed by a launch. Pole is on the right. Five drivers start from the pits. Number 30 reports a point more than 500 metres away during staging. The native view hides the car until the measurements return. The source record and 2D map are unchanged.

For this historical race only, a reflective road and a mist behind moving rear tyres suggest the wet opening. The footage shows spray and a drier racing line later. The amount of surface water is an artistic estimate. It eases from full strength at 392 seconds to zero at 1,200 seconds. Wind and tyre motion use the replay clock. The scenery control also turns off the spray. The Blender stills and the offline Godot tour show an overcast lap without water effects.

## Limits and sources

The [open map extract and relief](maps/README.md#sepang) set the scale and the surrounding hills. Distances along the recorded path differ from the homologated length. Pit entry joins the mapped lane where the inferred approach initially pointed backwards. That repair affects the surface and the inspection route only. Wall returns, camber transitions, roof heights, palms, crowd density, vehicles, team fit-out and sponsor placements are approximations. Older architectural photos establish permanent forms. Event boards take precedence from the 2026 footage. All circuit-specific forms, type and graphics are original. Photos and video are used for reference only.
