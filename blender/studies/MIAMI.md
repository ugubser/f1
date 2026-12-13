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
