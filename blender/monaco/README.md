# Monte Carlo | A circuit in the city

For the standalone G5.6 Ferrari animation and five detailed views of Turn 6, open the [offline comparison](study/review/index.html) or read the [Fairmont close-up guide](study/README.md).

This standalone Blender 4.5 study uses the 2024 Grand Prix layout. It has no dependency on a running replay server, external textures, scripts or add-ons when opened. The master scene and six PNG stills are versioned in the output directory. Intermediate survey files are generated locally.

## Review

Open the [G20 comparison viewer](../studies/reviews/Monaco/index.html) to compare six onboard positions, switch between Cycles and Godot, or play the [standing restart](../studies/reviews/Monaco/start.mp4) and [Hamilton’s lap 63](../studies/reviews/Monaco/lap.mp4). The restart begins at 13:47:03.121 UTC, 183 seconds into the replay, when the cars are lined up again after the stoppage. The second row of boxes, passing room and garage offsets in the clips are presentation estimates.

Open `output/MonteCarlo.blend`. The file opens in a fast, solid camera view with material colours. Press F12 for a lit Cycles still. To leave the camera use Numpad 0, or View → Cameras → Active Camera. Orbit with the middle mouse button. The first six seconds cut between the six still cameras. To inspect the circuit continuously, set the current frame to 145 and press Space. For a looping tour, set the start frame to 145.

| Frame | Camera |
| ---: | --- |
| 1 | Fairmont from the hotel side |
| 25 | Hôtel de Paris across Casino Square |
| 49 | Port Hercule from above Tabac |
| 73 | Tunnel gallery looking towards the bend |
| 97 | Hairpin approach at road level |
| 121 | Circuit and coastline |
| 145–3421 | Continuous lap at a camera height of 1.42 m |

The tour advances one sample per frame at 24 fps for about 137 seconds. It follows a smoothed spatial path at a steady inspection speed, independent of the driver's speed. Timeline markers identify the principal corners. The Outliner groups the terrain, circuit, race barriers, tunnel, city blocks, landmarks, planting, lights and cameras. Collection 03 toggles race barriers, fencing and gantries. Grandstands, paint and other structures remain in their geographic collections.

### Godot scenery

The master includes subdivided red and white flags, seated spectators and individually anchored yachts. Meshes with a `motion` property have a two-component point attribute for the native shaders. Keep this attribute when editing or splitting those meshes. The hidden distant spectator objects provide simplified geometry for the native viewer. The [Godot guide](../../godot/README.md#rebuild-the-art) describes conversion and playback. In Blender the scenery holds its rest pose during the camera tour.

The full build runs [riviera.py](riviera.py) when building the native base. It adds the Casino clock and portico, hotel and café, stepped frontage, road furniture, tunnel fittings, quay, swimming pool, restaurant terrace and garage details. The hand-built restaurant replaces building 29 in the native scene. The bake reuses the [credited study assets](study/README.md#sources) for the visitors and planting. Yacht pivots at zero represent fixed bollards and the shore end of each rope.

[Corniche](corniche.py) builds the street elevations, Ste Dévote ravine, villa balconies, shopping arcades, pins parasols, palace, ramparts and viewing terraces. It seats the trees on the final triangulated terrain. The [harbour](harbour.py) uses the shore and pier alignments for 100 motor yachts and 90 sailing boats. Their size, berth and design are representative. The smaller boats are admitted only in clear water. The [street kit](weekend.py) varies the two fence faces separately around the lap. Panel lettering is drawn locally from [vector instructions](../studies/boards.mjs).

The [broadcast director](../../godot/tools/director.py) checks 58 fixed cameras against targets 64 cm above the road. Its ray tests use the same wrapping divider as the geometry inspector. Rebuild the shot list whenever scenery or the route changes.

## Reference pass

- [Normal-day drive](https://www.youtube.com/watch?v=oTJaih4W19U) provided street-level references. Look at 1:07–1:42 for Casino Square and the changing frontage, 1:56–2:17 for the descent, 2:30–2:54 for the open tunnel bays, and 3:19–4:25 for the harbour and the last sector.
- [Leclerc's 2024 Monaco pole lap, Formula 1](https://www.youtube.com/watch?v=TmJFVfU1RuI) shows race-weekend enclosure and sightlines. Compare 0:28–0:34 at the hairpin, 0:38–0:44 inside the tunnel and 0:56–1:05 along the water.
- [Fairmont](https://www.senategrandprix.com/uploads/tickets/1/fairmont13.jpg), [Casino Square](https://www.senategrandprix.com/Race-Viewing-Monaco/salle-empire) and [Tabac](https://f1destinations.com/monaco-grand-prix-k1-k2-k3-grandstands-review/) supply additional angles. See the project's [street circuit references](../../docs/STREET-CIRCUITS.md).
- The [Casino façade and clock](https://www.obonparis.com/zh/magazine/monaco) and [La Rascasse terrace](https://www.elfinanciero.com.mx/food-and-drink/2022/05/25/gp-de-monaco-la-rascasse-el-bar-en-la-legendaria-curva-de-f1/) guided the original geometry in the native build.

- The [evening circuit walk](https://www.youtube.com/watch?v=NV7H3Hwz24Q) gives the reverse angle on the race barriers, grandstand stairs, temporary structures and narrow waterfront.
- The [FIA circuit map and pit drawing](https://www.fia.com/sites/default/files/decision-document/2024%20Monaco%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20Drawing%20and%20Red%20Zone.pdf) show the right-hand pole box, SC lines, entry, exit and garage order. In the pit view the team headers read from Red Bull at the entry to Haas at the exit.
- Street photographs guided the [chapel](https://commons.wikimedia.org/wiki/File:Monaco_%C3%89glise_Sainte-D%C3%A9vote_Ext%C3%A9rieure_Facade.jpg), [ravine](https://commons.wikimedia.org/wiki/File:Sainte_Devote%2C_Monaco_%2820260620-IMG_3873%29.jpg), [Sainte Dévote villas](https://commons.wikimedia.org/wiki/File:Circuit_de_Monaco_-_Virage_de_Sainte-D%C3%A9vote_%2854763470773%29.jpg), [Beau Rivage gallery](https://commons.wikimedia.org/wiki/File:Circuit_de_Monaco_-_Beau_Rivage_%2854763477444%29.jpg) and [Massenet balustrades](https://commons.wikimedia.org/wiki/File:Circuit_de_Monaco_-_Virage_de_Massenet_%2854762430112%29.jpg).
- Compare the [hillside](https://commons.wikimedia.org/wiki/File:Monaco-LaCondamine-MonteCarlo.jpg), [yacht decks](https://commons.wikimedia.org/wiki/File:View_of_luxury_yachts_on_Port_Hercules_from_Avenue_de_la_Porte_Neuve%2C_Monaco_%2853968259502%29.jpg), [Le Rocher](https://commons.wikimedia.org/wiki/File:Port_Hercule_Monaco_with_yachts_and_Le_Rocher_2026.JPG) and [palace](https://commons.wikimedia.org/wiki/File:Palais_des_Princes_de_Monaco.jpg). These show architectural vocabulary at other dates. They do not determine 2024 event signage.

The [176 reference times](output/reference.csv) follow car 16 in qualifying session 9519, lap 25. The timing overlay crosses zero near 5.20 s. Projecting those samples onto the race trace gives a separate film time for each landmark. Video frames and photographs are used for observation and remain outside the project. Signs and structures are drawn from scratch.

## Accuracy

Hamilton’s lap 63 in OpenF1 session 9523 defines the 3,277-station spine. The nominal 10.5 m road follows that smoothed line. The 672-position service path fits the recorded pit trace and exit. Its vertical profile is inferred from the joins because the service altitude is flat. The 2024 setting is also used for adjacent seasons. Building heights, fine terrain, lane widths, event installations, light and camera intrinsics remain approximate.

[Blender](../studies/reviews/Monaco/geometry.json) checks the road, headroom, forward and chase clearance, joints, support points and camera targets. [Godot](../studies/reviews/Monaco/review.json) checks the tyres on the delivered triangles at the centre and up to 3.95 m on each side. The available width on the right narrows beside the service lane across station zero. Parking estimates point left and taper away at both ends of the apron. The display rules leave measured horizontal positions and session timing alone. These samples cannot rule out every collision between cars.

## Rebuild from the repository root

Install the [production requirements](../INSPECTION.md), Blender 4.5 LTS and Godot 4.8. Use a graphics driver for the Godot bake. The [map data](../studies/maps/README.md#monaco), panel atlas and Fairmont assets are already in the repository. Use the existing historical cache or let the history service obtain missing samples.

```sh
work=$(mktemp -d)
python3 blender/produce.py Monaco "$work/scene" --build --stills
python3 blender/produce.py Monaco "$work/check" --capture
```

The build writes local Godot art, the scene `MonteCarlo.blend` and six stills. The intermediate `native.blend` keeps the street meshes separate for the game. [The assembly script](dress.py) reads the same Fairmont batches as the Godot bake and restores their linked visitors and planting for the standalone scene. It uses the packed tree textures with the transparent margins trimmed. Review before replacing the published master. The no-argument Blender builder retains the original lightweight study workflow. Use the full build for the current scene, including the packed graphics and city details. The separate [Fairmont animation](study/README.md) uses its own cropped base.

## Data credits

[OpenF1](https://openf1.org/) supplies the recorded reference samples. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) via OpenFreeMap and OpenMapTiles. The adapted geographic database is available under ODbL 1.0 in [22.js](../../public/circuits/22.js) and the [cross-border subset](../studies/maps/Monaco.json.gz) derived from Geofabrik and OpenStreetMap France. Tomislav Bacinger's F1 Circuits provides the MIT registration outline. Mapzen terrain tiles on AWS provide the 64 m elevation grid. [Full notices](../../public/credits.html) are also embedded in the Blender Text Editor.
