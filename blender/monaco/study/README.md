# Fairmont hairpin · Monaco 2024

[Watch the four-second pass](review/Fairmont.mp4) or open [Fairmont.blend](Fairmont.blend) in Blender 4.5 LTS. The scene includes its textures and keyframes. You can inspect it offline without running Godot, the API or any scripts. This review covers Turn 6 only. The [Godot viewer](../../../godot/README.md) uses real-time versions of these assets from G5.6 onward.

![Leclerc at the hairpin](review/trackside.png)

The viewport starts in solid shading. Press F12 for the lit Cycles image at frame 49, the same replay instant and trackside framing as the G5.5 comparison. For the moving shot, select **06 · Hairpin pan** in the Outliner and choose View → Cameras → Set Active Object as Camera in the 3D viewport. Start at frame 1 and press Space. The viewport can skip frames on slower machines. Use the movie to judge timing.

| Camera | Frame | What to inspect |
| --- | ---: | --- |
| [01 · Trackside](review/trackside.png) | 49 | Front steering, tyre contact, paint and marshal detail |
| [02 · Hotel](review/hotel.png) | 49 | The road split, island profile and surrounding buildings |
| [03 · Above the rail](review/overhead.png) | 49 | Wheel alignment and clearance |
| [04 · Upper garden](review/garden.png) | 49 | Foliage, kerb and terraces |
| [05 · Exit](review/exit.png) | 85 | Downhill section as the car leaves the bend |

## How the shot was built

The offline converter reads Charles Leclerc’s #16 from the authenticated Monaco race replay, session 9523. It uses the native viewer’s position sampling, lateral hints and road projection at 24 fps from +40 to +44 seconds. It rejects missing or stale poses and checks the hard compound at the midpoint. All 97 transforms are keyed. The movie renders frames 1–96, with the last key at the four-second boundary. The camera tracks a point above the car. Other race cars are omitted for this inspection.

The chassis follows the replay. The front wheels steer independently using estimated curvature and Ackermann geometry. Each wheel spins according to its hub travel. A ray to the local road mesh sets hub height and a lattice flattens the contact patch by about 12 mm. These are visual estimates. The replay cannot establish the actual steering angles, suspension travel, tyre slip or deformation.

The [2024 race photo](https://racingclothesline.com/formula-1/2024/05/26/weekly-f1-recap-leclerc-beats-monaco-andretti-hires-symonds-and-more/), [Ferrari hairpin view](https://formula1-data.com/media/53088) and [hotel terrace view](https://www.senategrandprix.com/uploads/tickets/1/fairmont13.jpg) informed the paved apron, garden, sightlines and camera positions. No pixels from these references are used as textures. The geometry, markings, clothing, lighting and lenses remain approximate. Spectators and marshals hold fixed poses. Distant buildings and the edges of the cropped district are intended only for the six views.

## Sources

The [download manifest](sources.json) records the URLs and SHA-256 digests for the additional free assets. The downloaded originals stay in a temporary directory. The Blender file contains the derived meshes and packed maps.

- [Poly Haven CC0](https://polyhaven.com/license) plants include [Island Tree](https://polyhaven.com/a/island_tree_01), [Shrub 02](https://polyhaven.com/a/shrub_02), [Shrub 03](https://polyhaven.com/a/shrub_03), [Periwinkle](https://polyhaven.com/a/periwinkle_plant) and [Gazania](https://polyhaven.com/a/flower_gazania). The canopy uses reduced geometry and the leaves use separate opacity masks.
- Poly Haven surface scans include [Asphalt 04](https://polyhaven.com/a/asphalt_04), [Gravelly Sand](https://polyhaven.com/a/gravelly_sand), [Brick Pavement 02](https://polyhaven.com/a/brick_pavement_02), [Sandstone Blocks 05](https://polyhaven.com/a/sandstone_blocks_05), [Concrete Wall 006](https://polyhaven.com/a/concrete_wall_006) and [Rough Plaster 03](https://polyhaven.com/a/rough_plaster_03). [Piazza Bologni](https://polyhaven.com/a/piazza_bologni) supplies reflection lighting only.
- Mint’s CC0 character models include [Oil Rig Worker](https://mint.gg/free-3d-models/oil-rig-worker), [Engineer](https://mint.gg/free-3d-models/engineer-in-hard-hat), [Man in Casual Clothes](https://mint.gg/free-3d-models/man-in-casual-clothes), [Middle Aged Man](https://mint.gg/free-3d-models/middle-aged-man), [Realistic Young Woman](https://mint.gg/free-3d-models/realistic-young-woman), [Tourist](https://mint.gg/free-3d-models/tourist-with-camera) and [Woman in Casual Clothes](https://mint.gg/free-3d-models/woman-in-casual-clothes). These are illustrative AI-generated figures. The worker is adapted to hold a rolled flag.
- The project supplies the SF-24 mesh, car atlas and Monaco master. See the [data credits](../README.md#data-credits) and [third-party notices](../../../godot/THIRD_PARTY.txt). Existing map data, trade marks and sponsor artwork retain their own terms.

## Rebuild from the repository root

Use the [Monaco prerequisites](../README.md#rebuild-from-the-repository-root), Python 3.10+, Blender 4.5 LTS, Godot 4.8 and FFmpeg. Run the configured local API with `npm start` in a separate terminal. Use the existing loopback UI credential setup. The build uses the checked-in car atlas and writes temporary geometry outside the project.

```sh
set -e
work=$(mktemp -d)
study=blender/monaco/study
node blender/monaco/survey.mjs
python3 blender/monaco/land.py
godot --headless --editor --path godot --import
F1_API_URL=http://127.0.0.1:3000 godot --headless --path godot --script tools/fairmont_take.gd -- "$work/take.json"
node godot/tools/cars.mjs "$work" Ferrari --geometry-only
python3 "$study/fetch.py" "$work"
blender -b --factory-startup --python-exit-code 1 -P blender/monaco/build.py -- --study-base "$work"
blender -b --python-exit-code 1 -P "$study/library.py" -- "$work"
blender -b "$work/base.blend" --python-exit-code 1 -P "$study/assemble.py" -- "$work" "$work/Fairmont.blend"
blender -b "$work/Fairmont.blend" --python-exit-code 1 -P "$study/validate.py" -- "$work/take.json"
blender -b "$work/Fairmont.blend" --python-exit-code 1 -P "$study/render.py" -- "$work" stills
blender -b "$work/Fairmont.blend" --python-exit-code 1 -P "$study/render.py" -- "$work" clip
ffmpeg -framerate 24 -start_number 1 -i "$work/clip/%04d.png" -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -movflags +faststart "$work/Fairmont.mp4"
```

For a standalone check of the committed scene, run `blender -b blender/monaco/study/Fairmont.blend --python-exit-code 1 -P blender/monaco/study/validate.py`. Supplying the temporary take additionally checks all keyed positions against the new capture.
