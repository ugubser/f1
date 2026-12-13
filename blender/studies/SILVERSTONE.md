# Silverstone | British Grand Prix, July 2024

Open [Silverstone.blend](output/Silverstone/Silverstone.blend) in Blender 4.5 LTS. Frames 1, 25, 49, 73, 97 and 121 show Hamilton Straight, the Wing, Village, the National pits, Becketts and the full airfield. The [offline comparison](reviews/Silverstone/index.html) pairs six onboard views with the previous version and includes the [start](reviews/Silverstone/start.mp4) and [lap 52](reviews/Silverstone/lap.mp4).

## Follow the lap

[Carlos Sainz on lap 52](https://api.openf1.org/v1/laps?session_key=9558&driver_number=55&lap_number=52) supplies the 88.293 s road trace. [George Russell on qualifying lap 25](https://api.openf1.org/v1/laps?session_key=9554&driver_number=63&lap_number=25) supplies the 85.819 s visual reference. The [pole onboard](https://www.youtube.com/watch?v=06XagbM8J6I) crosses the timing line near 0:05.20. [232 comparison positions](output/Silverstone/reference.csv) map the two traces through local distance. The 5,830 one-metre samples follow a smoothed driven line. Their count differs from the official circuit length of 5.891 km.

| Video time | Section | What to check |
| --- | --- | --- |
| 0:05–0:11 | Hamilton Straight to Abbey | V-shaped bridge supports, rise past the lower pit lane, left grass and black and white kerbs, maroon apron |
| 0:11–0:27 | Farm, Village, the Loop and Aintree | Pit return on the right, opposite stands, orange apex ridges, narrowing grass islands and green exit strip |
| 0:27–0:38 | Wellington and Brooklands | Low yellow girder bridge, grass banks, braking boards, turn back towards the club |
| 0:38–0:51 | Luffield and Woodcote | Covered blue stands, old control room, two separate runs of National garages and a second painted grid |
| 0:51–1:06 | Copse to Chapel | Glazed projecting balconies, gravel, short-course links, Becketts stand and green left exit |
| 1:06–1:17 | Hangar Straight and Stowe | Second road bridge, white cylindrical driving school, long approach and three angled stands |
| 1:17–1:31 | Vale, Club and the finish | Pit entry on the right, curved seating, the Wing's tall end fin, grid and covered hotel link |

The [race opening](https://www.youtube.com/watch?v=yPvoKz6tyJs&t=6s) provides race-weekend colours, grid and sightlines. Follow the [aerial pursuit from 9:33](https://www.youtube.com/watch?v=9pEqyr_uT-k&t=573s) past the practice loops, the old pit lane, the short-course split at Maggotts and the return to Club. The aerial film shows a different event configuration. Race references take precedence for paint and temporary installations.

## Reconstruct the landmarks

- [Populous](https://populous.com/showcases/silverstone-circuit) shows the long folded roof, front galleries and upswept fin. The [circuit's bridge photos](https://www.silverstone.co.uk/news/silverstone-bridges-gap-connect-trackside-hotel-international-conference-and-exhibition-centre) and [view from the hotel](https://gpdestinations.com/2023-british-grand-prix-silverstone-hilton-garden-inn-review/) connect the two sides of the straight. [silverstone_wing.py](silverstone_wing.py) builds the hall, individual garage interiors, bridge and hotel. The garage fronts sit back from the mapped footprint to keep the working lane clear.
- The [FIA plan](https://www.fia.com/sites/default/files/decision-document/2024%20British%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20Drawing%20and%20Red%20Zones.pdf) locates DRS, the 41 numbered openings and three service gaps. The [event plan](https://www.coloma.it/images/F1E-Silverstone-2024-Circuit-Map-Positive%20%281%29.pdf) and [circuit media guide](https://www.silverstone.co.uk/sites/default/files/pdf/2024%20Formula%201%20Qatar%20Airways%20British%20Grand%20Prix%20-%20Media%20Guide.pdf) indicate public and team areas. [northants.py](northants.py) places the spectator terraces, service crossings, team vehicles and tree belts.
- The [BRDC clubhouse](https://brdc.co.uk/about/clubhouse/), [converted museum hangar](https://cube-designltd.co.uk/architecture-projects/silverstone-museum/), [Porsche Experience Centre](https://silverstone.porsche.com/en/experience-centre/) and [Escapade steel frames](https://www.whitbywood.com/projects/escapade-silverstone/) inform [airfield.py](airfield.py). Compare the [residential terraces](https://www.youtube.com/watch?v=0VkQJwFxD_s&t=100s) with the buildings between Copse and Maggotts. Some details show a later stage of construction.
- [silverstone_survey.py](silverstone_survey.py) samples the [map subset](maps/README.md#silverstone) against both sides of the path. The [road builder](silverstone.py) uses the resulting sections for gravel, steel rails and catch fencing. It interpolates the longitudinal position of the outside wall at Becketts where perpendicular samples would cross.

## Check the international pit route

All ten continuous pit traces checked for 2024 double back near Vale. The trace from Sainz's lap 26 stop jumps from station 5,306 to 5,261. Start at the branch at 5,186, keep the forward samples from point 26 and return at 605 after Abbey. The [architect's explanation](https://www.motorsport.com/f1/news/silverstone-debrief-a-fan-posts-a-question-the-architect-replies/3218019/) describes the drop beside the pit exit. The apron follows a shallow grade. The [merge projection](reference.py) matches the shared pavement at both ends and the final ground cut keeps the ramp clear. The recorded timing, race order, 2D positions and API remain unchanged.

The [start shot list](reviews/Silverstone/start.json) leaves Pérez and Gasly where the feed places them in the pit lane. The spectator and crew figures, building heights, advertising, exact widths, elevation and parked vehicles are estimates. The four replay seasons share this 2024 reconstruction. Photos and filmed laps served as visual references only. The project distributes original models and artwork with the credited reusable materials and geographic data.
