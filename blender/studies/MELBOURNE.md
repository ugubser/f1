# Albert Park | March 2024

Open [Melbourne.blend](output/Melbourne/Melbourne.blend) in Blender 4.5 LTS. Everything needed to render is packed. Press F12 at frame 1 for Fangio, 25 for the first chicane, 49 for the old brick stand, 73 for the palm avenue, 97 for Waite and 121 for the lake. Frames 145–5384 travel the racing line at about a metre per frame. The timeline marks all 14 turns.

In Godot, cycle through the circuit studies with Z to Melbourne. The six main cameras share the Blender compositions. Additional lenses cover the gantry, lake, St Kilda Road and pit area. B opens the reference race when the local replay API is configured. Other Melbourne seasons use this same 2024 setting with their own sessions, rosters and positions.

## Matching a real view

The [station index](output/Melbourne/reference.csv) pairs 198 road positions with Blender frames and approximate video times. Open the [2024 pole lap](https://www.youtube.com/watch?v=VsdTCkQBDMA) at the indicated seconds. Compare the nearest visible objects on both sides of the track, the horizon and finally the distance between them. Camera height, crop, timing and the racing line can differ.

| Clip time | Location | What to compare |
| --- | --- | --- |
| 0–10 s and the end of the lap | Start, T1–2 | Fangio seating to the left, pit boxes to the right, start lights, Jones, scalloped Brabham roof and skyline |
| 10–19 s | Approach to T3 | Yellow wall panels, overpass, gums and the road crossing |
| 20–26 s | T4–5 | Red brick arches and stepped gables to the right, trackside hospitality, Southbank towers ahead |
| 27–34 s | T6–7 | Green gantry, gravel and red boards |
| 35–48 s | Lakeside Drive | Palms, crowd terraces, paired road lines, green gantries, gaps to water on the right |
| 49–54 s | T9–10 | Waite chicane, dark wall panels and St Kilda Road apartment blocks |
| 54–61 s | T11 braking | Blue bridge, catch fencing, braking boards and broad gravel bed |
| 61–68 s | T12 | Maroon and blue spans and a tighter boundary |
| 69–75 s | T13–14 | Pit entry to the right, dashed paint, Prost and Senna grandstands |

The [FIA circuit map, page 2](https://www.fia.com/sites/default/files/decision-document/2024%20Melbourne%20Event%20-%20Circuit%20Map%20-%20Melbourne%202024.pdf#page=2) and [aerial photography](https://www.lensaloft.com.au/projects/australian-grand-prix-melbourne/) help resolve the layout around the lake. Compare the [race weekend walk](https://www.youtube.com/watch?v=U951PRWtQSc) around 2m35s and 3m35s for Fangio and Jones and the [2025 pit walk](https://www.youtube.com/watch?v=wYTTbF_PY5Q) around 35–55s for garage depth. The latter informs structural details only. The [Victorian heritage record](https://vhdstaging.heritagecouncil.vic.gov.au/places/66338) and [Lakeside Stadium](https://aths.au/track/lakeside-stadium/) inform the historic grandstand and athletic oval. Videos and photos served as references. No footage, audio or photos are distributed with the artwork.

## Geometry and limits

- [OpenF1](https://openf1.org/) race 9488, Charles Leclerc, lap 56 supplies the horizontal path and smoothed elevation. A recorded stop supplies the pit route. The ribbon follows a driven lap and has 5,240 samples. Sample numbers are indices, not official race distances.
- For the comparison clock, qualifying session 9484, car 1, lap 20 supplies independent times. Project each position onto the race survey, unwrap the seam, interpolate the timestamps and add the approximate 4.5 s video lead-in. Sample every 40 stations and include each apex and its approaches and exits at 12 and 24 stations.
- The race line aligns to the [F1 Circuits outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/au-1953.geojson). Both are approximate. Tree types, canopies, wall setbacks, kerb profiles, sign spacing, spectators, garage interiors and building heights are artistic estimates. The wider city uses simplified façades. Later mapping can differ from the 2024 weekend.
- Road and apron checks include the widest estimated passing offsets and service positions. These are illustrative lanes. The API still owns all recorded positions and the replay clock. Off-track incidents, source gaps and temporary structures can produce differences.
- The generator is [melbourne.py](melbourne.py). [lakeside.py](lakeside.py) adds local landmarks. The shared generators, rebuild and checks are documented in the [study guide](README.md).

## Sources and reuse

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), via [BBBike](https://download.bbbike.org/osm/bbbike/Melbourne/). The [adapted database](https://github.com/ugubser/f1/blob/godot-ui/blender/studies/maps/Melbourne.json.gz) is supplied under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). See [map notes](maps/README.md) for the crop and extraction. Additional attribution for the circuit outline, terrain and imagery appears in the embedded credits.

[JE Gray Park](https://polyhaven.com/a/je_gray_park) by Greg Zaal and [Sparse Grass](https://polyhaven.com/a/sparse_grass) by Amal Kumar are from Poly Haven, CC0 1.0. The shared Fairmont library provides CC0 asphalt, vegetation and Mint people. See [asset credits](../../godot/THIRD_PARTY.txt). Track lettering, event panels, buildings and equipment were constructed for this project. Names and marks belong to their respective owners.
