# Madrid | IFEMA and Valdebebas

The 2026 Spanish Grand Prix is the only Madrid race in the 2023–26 replay library. Use **Madrid** or **Madring** for the Godot tour. **Barcelona** still opens Catalunya.

The [operator’s guide](https://www.madring.com/en/circuit) and [La Monumental construction report](https://www.madring.com/en/press-releases/monumental-asfaltada) give the sequence and character of the turns. The bank is 24 percent, about 13.5 degrees. It rises to the left as drivers circle to the right. The model uses the published maximum and estimates the transitions in a 550 m stretch. It does not use the pre-construction terrain to set the road height.

The [FIA map and pit drawing](https://www.fia.com/system/files/decision-document/2026_spanish_grand_prix_-_competition_notes_-_circuit_map_pit_lane_drawing_and_emergency_exits_map.pdf) give the racing and pit routes, including turns 5A and 20A. Local viewing marks are projected onto the recorded lap. They do not supply turn data to the API.

The race path uses Yuki Tsunoda, session 11369, lap 54. The pit path uses his lap 36 stop. The stationary trace retraces about nine metres. The road mesh spans that section once. No race sample, time, standing or pit duration changes.

## Reading the lap

[The pole lap](https://www.youtube.com/watch?v=c54YIyy1r7w) is the visual reference. Projecting the qualifying fixes from Lando Norris, session 11365, lap 18, onto the race path gives the [reference times](output/Madrid/reference.csv). The 91.824 s lap starts approximately 2.16 seconds into the clip. Check an adjacent frame as well at corners. A time fix and the camera on the car can project to different places. The labels combine published turn names and local descriptions. The extra lettered bends are viewing marks.

| Clip time | Landmarks and cross-checks |
| --- | --- |
| 0–8 s | The pit blocks face curved red stand roofs. The race start and pit stops in the [race highlights](https://www.youtube.com/watch?v=NK7AfP_wi8M) show the open lounge between roofs, engineers on the wall, green and blue apron strip and the start gantry. The FIA diagram orders the garages and service areas. |
| 8–14 s | Follow the left-right sequence to the round pavilion. The [operator’s dimensions](https://www.madring.com/notas-prensa/presentacion-obras-circuito-junio) give a 54 m mast and a 25 × 16.66 m flag. The painted island and screen use the [race configuration](https://www.europapress.es/madrid/noticia-ayuntamiento-asegura-habra-sanciones-si-gran-premio-espana-f1-supero-limites-ruido-20260914161328.html). |
| 14–28 s | The [GC01 spectator view](https://www.youtube.com/watch?v=_zZzevsL0kQ) locates the screens, overpasses and trees on Ribera del Sena. The [construction walk](https://www.youtube.com/watch?v=alnN02r1SYw) shows the M-11 crossings and embankments. Follow the chicane into the short underpass. |
| 28–42 s | Climb past blue boards to El Búnker. The open crest drops towards a wooded edge and the claret walls and painted apron of La Chicane. |
| 42–50 s | Compare Formula 1’s photographs of the [outer seating, cranes and flags](https://www.formula1.com/en/latest/article/what-we-learned-from-f1s-first-visit-to-the-madring.7gkOP8vYszgWmb9e2SyfgD) and [the inner club](https://www.formula1.com/en/latest/article/antonelli-clinches-victory-over-verstappen-and-norris-in-spanish-gp.644ZZfPzRPEaUh2JBHcB9). The inner seating sections use the space available at their narrower rear edge. The crest of the outer bank rises above the blue apron. |
| 50–69 s | Red walls give way to yellow through the links. A short blue straight leads to the green entrance of the second underpass. The carriageways on top follow 13 street-map ways. The local elevation grid predates the circuit, so separate profiles carry the upper ramps above the racing lanes. |
| 69–94 s | The [exhibition plan](https://tts2018.org/about/madrid-and-venue/congress-venue-ifema) identifies the central avenue, service façades and east halls. Look for two yellow crossings, a glazed walkway and the narrow turn around Hall 14. The last right turn beside Hall 12 opens onto the straight. |

## What is estimated

The [map and height sources](maps/README.md#madrid) supply footprints, access roads, trees and the surrounding terrain. The timing fixes are approximate. Widths, transition lengths, tunnel lining and overhead levels, building heights, club structure, crowds, seating, signage and service areas are reconstructed. The two pit blocks share an architectural vocabulary. The timing desks use the wide part of the wall to avoid crowding the narrowing fast lane. The flag has a simplified shield. Cranes and half-built façades represent race weekend. All race lettering is original vector artwork. Photographs and clips served only as references.

The [review](reviews/Madrid/index.html) compares corresponding positions with the previous calendar scene. Keys **1–6** show the grid, flag, west underpass, La Monumental, the halls and the complete lap. **I** cycles through four closer angles. The timing and 2D map continue to come from the API.

For a rebuild, follow [the inspection instructions](../INSPECTION.md#rebuild-madrid). The survey can be checked against the exported path with `python3 -m unittest discover -s blender -p test_madrid.py`.
