# Spa-Francorchamps | Belgian Grand Prix, July 2024

Open [Spa.blend](output/Spa/Spa.blend) in Blender 4.5 LTS. Frames 1, 25, 49, 73, 97 and 121 show the pit straight, La Source, Eau Rouge, Raidillon, Double Gauche and the whole valley. Frame 145 starts the lap. The [comparison viewer](reviews/Spa/index.html) pairs six onboard images with the old scene and includes the [opening](reviews/Spa/start.mp4) and [lap 31](reviews/Spa/lap.mp4).

## Follow the recorded lap

[Lando Norris on race lap 31](https://api.openf1.org/v1/laps?session_key=9574&driver_number=4&lap_number=31) supplies a continuous 105.563 s trace. The 6,958 one-metre stations follow his smoothed racing line. Official track length and distance driven can differ. The measured profile rises roughly 24 m from the bottom of Eau Rouge to the crest and spans about 102 m across the whole lap.

Use [Max Verstappen’s fastest qualifying lap](https://www.youtube.com/watch?v=LjqGu7dRMKA) for the trackside sequence. His [session 9570, lap 17](https://api.openf1.org/v1/laps?session_key=9570&driver_number=1&lap_number=17) took 113.159 s in the wet. The [266 comparisons](output/Spa/reference.csv) match positions along the two lines, with the video clock starting near 0:05.64. The [race footage](https://www.youtube.com/watch?v=pQaG0ay957M) takes priority for dry-day colours and track furniture.

| Video | Section | What to check |
| --- | --- | --- |
| 0:06–0:12 | La Source | Red roof opposite the pits, timing bridge, green apron, two painted panels and service island inside the turn |
| 0:12–0:24 | Old straight | Downhill garage bays, grey Endurance stands, white fan-zone wheel, maroon advertising and timing tower |
| 0:24–0:27 | Raidillon | Red and yellow stripes, high cantilever on the left, short covered stand and second service road on the right |
| 0:27–0:46 | Kemmel to Malmedy | Tall trees, spectator bank, successive direction changes and the diagonal escape lane at Les Combes |
| 0:46–0:59 | Bruxelles | Open braking area, gravel bed, broad green exit and a second, lower corner at Speaker’s Corner |
| 0:59–1:16 | Pouhon and Double Gauche | Forested descent, deep gravel and orange grandstands, green crossing before Fagnes |
| 1:16–1:39 | Fagnes to Stavelot | Two close apexes, blue and black advertising, automotive school, karting loop and rolling climb |
| 1:39–1:59 | Blanchimont and Bus Stop | Fast lefts, uphill dash, pit branch on the right, staggered grid and the return to the finish |

## Build the two paddocks

[francorchamps.py](francorchamps.py) follows the [FIA circuit and garage plan](https://www.fia.com/sites/default/files/decision-document/2024%20Belgian%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20Drawing%20and%20Red%20Zones%20V2.pdf) and [circuit terrace photographs](https://www.spa-francorchamps.be/en/directory/rooms/224_formula-1-terrace). Forty-two numbered doors and seven service gaps span the rising Formula 1 apron. The old garages step downhill beside the [Endurance grandstand](https://www.spa-francorchamps.be/en/news/325_the-endurance-grandstand-and-terraces-are-open-to-the-public). The control room and chalet sit just before the left at Eau Rouge.

Compare the [aerial view at 2:30](https://www.youtube.com/watch?v=LNP6lgxiTTg&t=150s) with the [reconstructed Raidillon infrastructure](https://www.spa-francorchamps.be/en/news/262_inauguration-of-the-new-infrastructure-of-the-circuit-of-spa-francorchamps) and [the view from the 2024 fan zone](https://www.youtube.com/watch?v=N6UVi5hRMS0). The aerial was filmed later. The [2024 event map](https://www.spa-francorchamps.be/assets/1dc2f8bb-48fc-4ab8-b013-404fc31a0ba3/spagp-map-2024.pdf) and [hospitality map](https://www.coloma.it/images/F1E-Belgium-2024-Circuit-Map.pdf) guide the seating blocks in [ardennes.py](ardennes.py). The hillside under each grandstand sets its front level. Stepped support bays descend to the hillside independently. In Godot, the wheel rotates around the axle once every ten replay minutes and the 32 cabins stay upright when seeking. These motion settings are estimates.

## Verify the service routes

The [survey](spa_survey.py) and [road builder](spa.py) keep the F1 pit path and the separate Endurance lane distinct. The 19 continuous pit traces reviewed turn back at the Bus Stop. For the model, follow the mapped branch from station 6,678 and rejoin the measured [lap 15 pit trace](https://api.openf1.org/v1/pit?session_key=9574&driver_number=4&lap_number=15) beyond the jump. Skip a second, ten-metre retrace at the box. The fixes hold a single elevation along the pit straight, so the working apron follows the adjacent track grade. The 716-station pit path returns to the main surface at 473. Compare the two merges, the height of the pit wall and the camera at La Source.

The [2023](https://www.fia.com/sites/default/files/decision-document/2023%20Belgian%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20and%20Red%20Zone.pdf), [2024](https://www.fia.com/sites/default/files/decision-document/2024%20Belgian%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20Drawing%20and%20Red%20Zones%20V2.pdf), [2025](https://www.fia.com/system/files/decision-document/2025_belgian_grand_prix_-_event_notes_-_circuit_map_pit_lane_emergency_exits_quarantine_zone_and_red_zones.pdf) and [2026](https://www.fia.com/system/files/decision-document/2026_belgian_grand_prix_-_competition_notes_-_circuit_map_pit_lane_drawing_emergency_exits_map_and_red_zone.pdf) plans put the first grid slot on the right. The [start sequence](reviews/Spa/start.json) shows Leclerc there and Pérez on the left. This affects optional 3D presentation. Recorded positions, lap times, the map and race order stay as supplied.

The four seasons share the 2024 scenery. The [topographic sources](maps/README.md#spa-francorchamps) are newer. The study estimates dimensions, advertising, grades, vehicles, crowd layout and distant buildings. It uses original geometry, redrawn graphics and credited reusable materials. Footage and photographs served as references only.
