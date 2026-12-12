# Monte Carlo | A circuit in the city

For the standalone G5.6 Ferrari animation and five detailed views of Turn 6, open the [offline comparison](study/review/index.html) or read the [Fairmont close-up guide](study/README.md).

This standalone Blender 4.5 study uses the 2024 Grand Prix layout. It has no dependency on a running replay server, external textures, scripts or add-ons when opened. The master scene and six PNG stills are versioned in the output directory. Intermediate survey files are generated locally.

## Review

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

The Godot 0.5.9 bake runs [riviera.py](riviera.py) when building the native base. It adds the Casino clock and portico, hotel and café, stepped frontage, road furniture, tunnel fittings, quay, swimming pool, restaurant terrace and garage details. The hand-built restaurant replaces building 29 in the native scene. The bake reuses the [credited study assets](study/README.md#sources) for the visitors and planting. Yacht pivots at zero represent fixed bollards and the shore end of each rope.

The [broadcast director](../../godot/tools/director.py) tests the scene from each candidate mount against targets 64 cm above the road centre and 2.4 m to either side, reduced to 1 m in the pit lane. Rebuild the shot list after changing scenery or the path. The separate road and pit checks in [validate.py](validate.py) test a different property, clearance for the cars themselves.

## Reference pass

- [Normal-day drive](https://www.youtube.com/watch?v=oTJaih4W19U) provided street-level references. Look at 1:07–1:42 for Casino Square and the changing frontage, 1:56–2:17 for the descent, 2:30–2:54 for the open tunnel bays, and 3:19–4:25 for the harbour and the last sector.
- [Leclerc's 2024 Monaco pole lap, Formula 1](https://www.youtube.com/watch?v=TmJFVfU1RuI) shows race-weekend enclosure and sightlines. Compare 0:28–0:34 at the hairpin, 0:38–0:44 inside the tunnel and 0:56–1:05 along the water.
- [Fairmont](https://www.senategrandprix.com/uploads/tickets/1/fairmont13.jpg), [Casino Square](https://www.senategrandprix.com/Race-Viewing-Monaco/salle-empire) and [Tabac](https://f1destinations.com/monaco-grand-prix-k1-k2-k3-grandstands-review/) supply additional angles. See the project's [street circuit references](../../docs/STREET-CIRCUITS.md).
- The [Casino façade and clock](https://www.obonparis.com/zh/magazine/monaco) and [La Rascasse terrace](https://www.elfinanciero.com.mx/food-and-drink/2022/05/25/gp-de-monaco-la-rascasse-el-bar-en-la-legendaria-curva-de-f1/) guided the original geometry in the native build.

The videos were sampled at intervals, with closer sequences at landmarks. No video, photographic texture, commercial mesh or event logo is bundled. The original models use the proportions, colours and repeated elements visible in these views. The pole lap informed the scenery only. The road uses Hamilton's clean race lap 63 from OpenF1 session 9523.

## Accuracy

This is an architectural approximation for reviewing sightlines. The recorded racing line doubles as the centre of a nominal 10.5 m road. Obstacles are tested along three paths at centre and ±3.2 m. These samples do not certify every road edge. Measured kerb boundaries, photogrammetry, exact building heights and calibrated lens poses are unavailable. The hills, blocks away from the road, boats, stands, lighting, signs and vegetation are illustrative. The revised master includes a pit lane, apron and garages. The route is fitted to the 2024 session’s pit trace and Leclerc’s recorded exit. Its slope is illustrative because the recorded pit altitude is flat. Validation samples the centre and both sides at ±1.1 m. Race cars are rendered separately in Godot. The six original study stills predate the pit revision.

## Rebuild from the repository root

Use Node 22+, the project dependencies, Python with NumPy, SciPy and Shapely 2.1+, and Blender 4.5 LTS. The survey reads the historical cache and can fetch missing data through the project's history service. Building again replaces the generated scene, so save hand edits separately.

```sh
node blender/monaco/survey.mjs
python3 blender/monaco/land.py
cd blender/monaco
blender -b --factory-startup --python-exit-code 1 -P build.py
blender -b output/MonteCarlo.blend --python-exit-code 1 -P validate.py
blender -b output/MonteCarlo.blend --python-exit-code 1 -P render.py -- 100 18 1 25 49 73 97 121
```

The last command takes resolution percentage, sample count and frame numbers. For the review, the portable Linux binary was installed under `~/.local/opt/blender-4.5.9-linux-x64/`.

## Data credits

[OpenF1](https://openf1.org/) supplies the recorded reference samples. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) via OpenFreeMap and OpenMapTiles. The adapted geographic database is available under ODbL 1.0 in [22.js](../../public/circuits/22.js). Tomislav Bacinger's F1 Circuits provides the MIT registration outline. Mapzen terrain tiles on AWS provide the 64 m elevation grid. [Full notices](../../public/credits.html) are also embedded in the Blender Text Editor.
