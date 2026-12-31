# Miami International Autodrome · May 2024

Start with the [matched views and race clips](reviews/Miami/index.html). In the [Blender study](output/Miami/Miami.blend), frames 1, 25, 49, 73, 97 and 121 show Hard Rock Stadium, the starting straight, the marina, the Beach Club, the Turnpike and the whole campus. The inspection camera starts at frame 145. Use the [station list](output/Miami/reference.csv) for the corresponding time in the reference video.

## Registration

[Oscar Piastri’s lap 43](https://api.openf1.org/v1/laps?session_key=9507&driver_number=81&lap_number=43) in session 9507 lasted 90.634 seconds. It supplies 5,350 roughly metre-spaced samples. These follow the measured driving line. The FIA centreline is longer. The 730-point pit road follows the same driver's service trace. At Turn 18 the closest-point attachment went backwards. The pavement now starts at station 5035 and meets the road again at station 464. The divider tapers at the pinch by Turn 19 without moving the measured lines. In the [FIA event map and pit drawing](https://www.fia.com/sites/default/files/decision-document/2024%20Miami%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20Drawing%20and%20Red%20Zone.pdf), page 2 locates the start ahead of the control line and page 3 places pole on the left and assigns the 37 bays.

The [2024 pole onboard](https://www.youtube.com/watch?v=rweng8ZTfm4) is matched using [qualifying lap 14](https://api.openf1.org/v1/laps?session_key=9498&driver_number=1&lap_number=14), car 1 in session 9498. The lap timer starts about 5.18 seconds into the clip. Each of the 226 reference times comes from projecting the timed qualifying locations onto the race survey. These times are for visual checks. Replay timing stays under API control.

## What to compare

| Section | Public reference | Reconstructed details |
| --- | --- | --- |
| Grid through T3 | [Views from the stands, 0–24 s](https://www.youtube.com/watch?v=vnxApCBmFbg) | Open garage groups, control desks, the timing pylon, partial shade roofs and blue hospitality fascia |
| South Campus to T8 | [Aerial view, 49–61 s and 79–91 s](https://www.youtube.com/watch?v=VWlrAV-lS14&t=49s) | Palm motifs, the curved display basin, stern-to yachts, three bleachers and the practice fields |
| T9 to T12 | [North and South Beach views, 27–65 s](https://www.youtube.com/watch?v=vnxApCBmFbg&t=27s) | The pool deck, open two-storey club, pink and teal diamonds, concert stage and video walls |
| T13 to T16 | [Onboard from 57 s](https://www.youtube.com/watch?v=rweng8ZTfm4&t=57s) | A rise onto the closed access ramp and three separate overpasses before the straight |
| T17 through T19 | [West stands, 69–100 s](https://www.youtube.com/watch?v=vnxApCBmFbg&t=69s) | The deep escape area, infield screens, service-road split and the view back to the stadium |

The mapped footprint and [engineering account](https://www.structuremag.org/article/hard-rock-stadium/) informed the four masts, eight columns, main trusses and 64 stays. [Thornton Tomasetti](https://www.thorntontomasetti.com/project/hard-rock-stadium) describes the open canopy and corner screens. [HOK’s campus study](https://www.hok.com/projects/view/formula-1-crypto-com-miami-grand-prix/) shows the permanent Paddock Club and its connections to the stadium. The model depicts the 2024 infield team village. The [earlier aerial](https://www.youtube.com/watch?v=VWlrAV-lS14&t=10s) guides the exterior silhouette and marina.

## Limits and reuse

The stadium location, garage outline, surrounding streets, tennis courts, water, buildings and the ramp paths use the [Miami map subset](maps/README.md#miami). The map is newer than the event. Bridge profiles, seating capacities, precise wall offsets, canopy engineering, team buildings and individual yachts are visual approximations. The temporary layout, sponsor artwork and static pit assignments depict 2024 across the available seasons. Car selection and timing come from the selected session. Screens carry original graphics. No source images or footage are packaged.

The [course](miami.py), [stadium](stadium.py) and [campus](gardens.py) are separate from the reusable [pit modules](workshop.py), [vegetation](park.py) and [event lettering](boards.mjs). The [inspection guide](../INSPECTION.md#rebuild-miami) covers the build. The [geometry report](reviews/Miami/geometry.json) includes checks for detached objects, misplaced spectator geometry and props beside parallel roads. The [render report](reviews/Miami/review.json) covers the cameras and wheel contact.

## Miami Drive · G57

The original matched views above document G18. For the current scene use the [rebuild commands](../INSPECTION.md#rebuild-miami) and open `native.blend` from the build folder. The G57 study keeps the same coordinate fit, road mesh, racing line and pit survey. It adds [campus structures](miami_campus.py) to the shared study. The curved boardwalk, hospitality rails, shade sails, seating, pit signs and overpass supports are modelled locally. Use frames 1, 25, 49, 73, 97 and 121 to inspect them. The [driving guide](../../godot/MIAMI_DRIVE.md) connects the views to the practice sections.

| Area | Reference and what to look for |
| --- | --- |
| Stadium and garage row | The [campus walks and sight lines](https://oversteer48.com/campus-pass-f1-miami-general-admission/) show the spectator decks, paths and roofline. The pit drawing above locates the service side and team order. |
| Marina | The [walk around the yachts](https://www.businessinsider.com/f1-miami-grand-prix-marina-yachts-cost) shows the height of the decks, gaps between hulls and how the boardwalk meets the temporary basin. |
| Beach Club | The [stage photograph](https://www.casinolifemagazine.com/news/formula-1%C2%AE-cryptocom-miami-grand-prix-2025-and-hard-rock-international-reveal-star-studded) is a later reference for the roof trusses and shade structures. The 2024 map and footage take precedence for placement. |
| Turnpike | The [chicane profile](https://www.motorsport.com/f1/news/miami-chicane-fix-fia-rules/10304009/) and [overpass constraints](https://www.autosport.com/f1/news/why-key-corners-of-miamis-f1-track-are-on-the-limits-of-design/10247959/) explain the tight sequence under the ramps. Check the abutments, soffits and overhead clearances at car height. |

[Cross sections](cross_sections.py) and the [Miami pit taper](miami_survey.py) are shared by the Blender study and the driving surface. The three-dimensional joins remain intact at both gates. The pit stripe lies 304.18 m along the lane, before the Ferrari bay. In wet weather the road samples 512 overcast views rendered from the actual game scene. Traffic, weather and the reflection blend are computed by Godot.

At T14–15 the inside edge climbs much faster than the outside edge. Flat lighting on each half of a quad produced alternating bright and dark reflections. The [Godot export](../../godot/tools/extract.py) now computes [pavement normals](../road_normals.py) along each edge and across the road before splitting it into rendering batches. Both sides of every join share a normal, including the start line. The pit entrance and exit use separate one-sided slopes. The tyre contact triangles stay unchanged. [Regression tests](../test_road_normals.py) cover the chicane, banked Las Vegas strips and both pit ends.

The G57 build checked 16,426 objects, 946,379 faces and 193,417 geometry conditions. The 2024 inspection rendered 16,892 frames and checked all 69,304 wheel contacts. No automated geometry or visibility checks failed. These tests measure consistency within the model. Real-world dimensions still have the uncertainties described above.
