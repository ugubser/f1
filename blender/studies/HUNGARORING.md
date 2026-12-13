# Hungaroring | Mogyoród, Hungary

The [comparison viewer](reviews/Hungaroring/index.html) includes the [2024 start](reviews/Hungaroring/start.mp4), [George Russell onboard](reviews/Hungaroring/lap.mp4) and six matched views of the pit complex. Choose **Rebuild** and **Split** to slide between the 2024 and 2025 buildings.

Open [Hungaroring.blend](output/Hungaroring/Hungaroring.blend) in Blender 4.5 LTS. Frames 1, 25, 49, 73, 97 and 121 show Super Gold, the hairpin, the valley, the chicane, the final turn and the circuit from above. The lap begins at frame 145. To see the later architecture, switch off the 2024 collection under **04** and enable its 2025 counterpart for both viewport and rendering. Keep all other collections visible.

## Match the filmed lap

[George Russell on race lap 55](https://api.openf1.org/v1/laps?session_key=9566&driver_number=63&lap_number=55) supplied the road. His 80.305 s lap has no position gap longer than 0.5 s. There are 4,330 metre-scale stations along the smoothed line. The official circuit length follows a different line.

Use [Lando Norris’s pole lap](https://www.youtube.com/watch?v=8ldY26M5Yg0) to check the sequence against the [189 registered views](output/Hungaroring/reference.csv). His [qualifying lap 17](https://api.openf1.org/v1/laps?session_key=9562&driver_number=4&lap_number=17) took 75.227 s. The timing line in the video is near 0:05.52. Match location along the two laps before comparing a frame. The scene uses the brighter daylight in the [2024 race](https://www.youtube.com/watch?v=YJ0NYHONwts).

| Pole video | Section | Details to compare |
| --- | --- | --- |
| 0:06–0:15 | Grid and Turn 1 | Green truss, white hospitality canopy, falling straight, black apron and striped tower |
| 0:15–0:25 | Valley | Service bridge, tricolour wall, marquee roofs and blue runoff below the paddock |
| 0:25–0:35 | Turns 3–4 | Wooded climb out of the low point, blind crest and maroon apron |
| 0:35–0:45 | Turn 5 and chicane | Spectators on the left, TV scaffold, yellow and green kerbs, blue paint and the white driving centre |
| 0:45–0:57 | Turns 8–11 | Tree cover, banked viewing areas, blue and green exit paint and the start of the descent |
| 0:57–1:06 | Turn 12 | Lower grandstand, service strip, elevated panels and the approach to the paddock |
| 1:06–1:16 | Turns 13–14 | Concrete wall below open terraces, pit branch on the right and the hillside of seats around the final turn |
| 1:16–1:21 | Pit entry and straight | Two landing pads inside the bend, pit wall and alternating grid slots |

The [road builder](hungaroring.py) labels the two intermediate timing markers 1A and 12A. This preserves 16 recorded markers around the 14 numbered turns. The map in the [2024 event notes](https://www.fia.com/sites/default/files/decision-document/2024%20Hungarian%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20Drawing%20and%20Red%20Zones.pdf) gives the competition numbering.

## Two generations of the pit straight

[Super Gold](supergold.py) uses the [2023 pit plan](https://www.fia.com/sites/default/files/decision-document/2023%20Hungarian%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20and%20Red%20Zone.pdf), the 2024 event notes and [the view from the pit exit](https://www.youtube.com/watch?v=QX2LsBUNNL4). The first version has the tubular green main stand, workshop doors 6–59, three through aisles, dark control room and a row of white hospitality tents.

The [2025 event plan](https://www.fia.com/system/files/decision-document/2025_hungarian_grand_prix_-_event_notes_-_circuit_map_pit_lane_emergency_exits_map_quarantine_zone_and_red_zones.pdf) locates the replacement garages. The [circuit announcement](https://hungaroring.hu/site/en/media/news/hungaroring-the-future-has-begun), [builder’s account](https://www.market.hu/en/reference/hungaroring/) and [architectural photographs](https://dvmgroup.com/en/references/projects/hungaroring) guide the new roof and galleries. The model includes 36 numbered garages, four lettered bays, five aisles, a recessed red portal, rooftop cooling equipment, 21 cantilever sections and solar panels. Compare the [2025 qualifying lap](https://www.youtube.com/watch?v=t0STbmZj1pM) with the [race aerial](https://www.youtube.com/watch?v=hrPtK5D5yn4) for the massing and rooflines.

Godot uses the session start year to select a single collection. The 2023–24 races share the first version and 2025–26 share the second. The offline tour opens in 2024 unless you pass `--tour Hungaroring --year 2025`. **I** cycles through detail cameras including the pit roof, grandstand, garage row and parked air ambulance. Check both the [classic](reviews/Hungaroring/review.json) and [modern](reviews/Hungaroring/review-2025.json) runs.

## Position and terrain checks

The [service lane](mogyorod.py) follows the branch from station 3,776, uses the mapped Bokszutca bend to correct the backwards entry found in most pit traces, then rejoins [Russell’s lap 33 stop](https://api.openf1.org/v1/pit?session_key=9566&driver_number=63&lap_number=33). It has 919 stations and returns at 408. On the grid Norris is on the left, Piastri on the right and Gasly starts from the pit lane. These checks apply to the 3D scene. The API, timing and 2D replay retain recorded positions.

The [hillside model](pest.py) combines the [map subset and elevation sources](maps/README.md#hungaroring) with the recorded height profile. Check the overpass approaches, the low side of the pit complex at Turn 13 and the [two rescue pads](rescue.py) in the final bend. The [Blender inspection](reviews/Hungaroring/geometry.json) tests foundations, wheel and skid supports, wall clearance and camera paths.

The terrain, widths, temporary event signs, vehicles, crowds and building dimensions are estimates. Garage branding and the shared seating bank represent the two reference weekends. Temporary layouts and team allocations may differ in adjacent years. The model uses original geometry, redrawn signs and [credited reusable assets](../../godot/THIRD_PARTY.txt). The reference footage and photographs stay outside the distribution.
