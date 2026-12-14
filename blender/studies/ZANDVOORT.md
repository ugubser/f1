# Circuit Zandvoort | North Holland

Open the [comparison viewer](reviews/Zandvoort/index.html) for the [start](reviews/Zandvoort/start.mp4), [Oscar Piastri onboard](reviews/Zandvoort/lap.mp4) and six matched positions. In [Zandvoort.blend](output/Zandvoort/Zandvoort.blend), frames 1, 25, 49, 73, 97 and 121 look down the straight, over Tarzan, into Hugenholtz, across the dunes, into the Arena and out to the North Sea. The moving camera starts at frame 145.

## Follow the filmed lap

[Piastri’s race lap 36](https://api.openf1.org/v1/laps?session_key=9582&driver_number=81&lap_number=36) took 74.237 s with at most 700 ms between recorded positions. His line gives 4,213 metre-scale road stations. The length follows that lap and its smoothing. For each [reference position](output/Zandvoort/reference.csv), use the distance along the course to locate the equivalent point on [Norris’s 69.673 s qualifying lap](https://api.openf1.org/v1/laps?session_key=9578&driver_number=4&lap_number=13). The timing line in the [2024 pole film](https://www.youtube.com/watch?v=WHHRjx52gKo) is near 0:05.82. There are 176 comparisons, with closer spacing through the bends.

| Pole film | Section | What to look for |
| --- | --- | --- |
| 0:06–0:14 | Straight and Tarzan | Orange main stand, pit balconies on the right, rounded club building, outside screen and the pit exit inside the turn |
| 0:14–0:22 | Gerlach and Hugenholtz | Short dip, recovery equipment, steep left bowl and turquoise paint rising around the high line |
| 0:22–0:30 | Hunserug to Slotemaker | Change in horizon at the crest, terraced pavilion, red crane arms, orange and white kerbs |
| 0:30–0:39 | Scheivlak to Masters | Sand and bushes above the fence, gravel outside the long right, yellow spans |
| 0:39–0:50 | Turns 9 and 10 | Reversing grade, isolated spectator banks, dark blue apron and broad escape bed |
| 0:50–1:02 | Arena | Approach under the maroon bridge, TV tower, angled stands, gravel tongue and paved escape lane |
| 1:02–1:12 | Kumho and Arie Luyendyk | Green inside apron, second banked turn, pit branch and the rear of the grandstand |
| 1:12–1:16 | Back to the grid | Narrow strip of grass below the seats, pit divider and staggered boxes |

Use the [race broadcast](https://www.youtube.com/watch?v=cFM_6zb35rI) to check the start and orange crowd. The [17 August drone survey by Jorg de Bruijn](https://www.youtube.com/watch?v=h4DfnTFtS5k) and [earlier preparation flight](https://www.youtube.com/watch?v=yK3eZ1VzxRs) show how the hospitality roofs, sand, infield lakes, campsite and seafront fit together. Temporary structures were still being assembled. The [FIA layout and pit drawing](https://www.fia.com/sites/default/files/decision-document/2024%20Dutch%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20Drawing%20and%20Red%20Zones.pdf) gives competition numbering and garage allocation. See also the [circuit guide](https://www.circuitzandvoort.nl/en/corners/) and [grandstand guide](https://dutchgp.com/app/uploads/2025/08/20250129-DGP-Sales-Brochure-Algemeen-ENG-02.pdf#page=22).

## How the car follows the banking

[Dromo](https://studiodromo.it/portfolio/zandvoort/) describes the progressive 4.5° to 19° camber at Hugenholtz and the roughly 18° final turn. A single roll angle through the hairpin would give the low and high lines the same slope.

The [coastal survey](dutch_coast.py) fits 19 transverse height samples at half-metre intervals to each road station. It gives lower weight to isolated height returns such as drains and kerbs. A quadratic term varies the slope across Hugenholtz. At station 777 the fitted gradient changes from about 8° to 17° between offsets −4.6 m and +4.6 m. The opposite bank at station 3,703 is about 17°. [Blender](autodrome.py) builds the road in strips and [Godot](../../godot/replay/road.gd) evaluates the same profile at each car’s lateral position. The chassis takes its pitch and roll from the surface. Turning off estimated lines retains the reported horizontal position.

The 723 pit stations combine the lap 33 stop with the mapped split. Two short reversals in the position samples are omitted when constructing pavement. The road and pit meshes share the slope near their joins. When the two lines coincide, the renderer favours the main lap within about a metre to keep the onboard heading steady. This changes the scenery only. The API and recorded race times are unchanged.

## What is estimated

The [source notes](maps/README.md#zandvoort) cover the Dutch elevation survey, aerial classification and OpenStreetMap. The nine aerial tiles span RD New bounds (97120, 488640) to (98320, 489840) metres. The scene uses material classes, with geometry for [grass, scrub, barriers and bleachers](dunes.py), [pits and paddock](pitgebouw.py) and [the boulevard, campsite and pavilion](zeekant.py). No reference footage, photographs or sound are bundled.

All replay years use the 2024 setting. Surface fitting, kerbs, wall offsets, markings, building heights and crowd distribution are estimates. The inspection checks geometry and camera visibility. It cannot verify temporary structures or reconstruct an individual driver’s exact wheel line.
