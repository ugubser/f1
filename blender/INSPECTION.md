# Building and reviewing a circuit

The production tools run locally. The checked-in scenes, stills and native viewer work without these tools. Use a separate scratch directory per build. Do not commit the API cache, raw video, exports, intermediate meshes or individual QA frames.

## Inspect installed art

Use Python 3.11+, NumPy, SciPy, Shapely 2.1+, Pillow, Node 22+ and the standard Godot 4.8 editor on a graphics display. Set `GODOT` and `BLENDER` to executable paths when necessary. The commands below start at the project root.

```sh
work=$(mktemp -d)
godot --headless --path godot --import
python3 blender/produce.py Melbourne "$work/quick" --capture --stride 65
python3 blender/produce.py Melbourne "$work/full" --capture --baseline "$work/quick"
```

On macOS the editor is usually `/Applications/Godot.app/Contents/MacOS/Godot`. A Linux machine without an active desktop can run the Python command inside `xvfb-run -a -s '-screen 0 2048x1280x24'` with a working GPU driver. Headless Godot alone cannot render the tests.

Open `index.html` in each output directory. Click an image for the original. Where a station index exists, choosing a matching local reference clip enables paired scrubbing. Click a timed card or use **Previous** and **Next**. The file stays on the machine. The offset belongs to the specific edit of the clip in the study notes. Automated checks find anomalies. Visual likeness still needs a person to compare the two images.

- The default is 1280 × 720, High, one frame at every road and pit station. Allow about 6 GB of scratch space per full inspection. Use `--size`, `--quality 1|2|3` or `--stride` for a spot check.
- The four passes are `--capture onboard`, `--capture chase`, `--capture pod` and `--capture views`. To retry one, use the same folder and settings, then `--capture assemble`. Reports include a hash of the scenes, surveys, director cuts, pit calibration, road mesh, camera and scene scripts, shared shaders, lighting, cockpit meshes and artwork, import settings and selected event graphics. The assembler rejects mixed revisions, changed settings, mismatched contacts, duplicate modes and missing frames.
- [inspect.gd](../godot/tools/inspect.gd) uses an offline car as a scale reference. Each station tests four wheel centres against the exported asphalt. Optional survey metadata adds passing offsets and pit box or parking positions. The threshold is 35 mm after suspension travel. This pass measures physical contact independently of a live race or the camera stride.
- The onboard, chase and TV pod lenses each cover a lap. The other pass visits both ends of the pit lane, every broadcast cut, each marked turn from above and all presets. A turn marker on an older study may represent a sector. Compare camera counts with that study's notes.
- [review.py](review.py) checks exposure, detail, frozen frames and abrupt changes using reduced images. Temporal comparisons only apply to continuous views with stride at most 3. It writes `review.json` and a local contact sheet. Flagged frames need visual review. A baseline compares common frames and lists the largest differences. It cannot establish geographic accuracy.

## Compare all seasons

Open the [offline circuit review](studies/reviews/index.html) from the checkout. It uses a local script and images, so it works without a server or API credentials. The first two tabs use historical replay data. **Circuit** selects a fixed native preset. Some years share that preset and its inspection. The older paired comparisons and films remain records of the original circuit studies.

Run the following from the repository root after importing Godot. The first four checks need only checked-in files. The season check reads the historical cache and requests missing OpenF1 data. It skips telemetry and never signs in to live timing. Its temporary sample files are deleted at the end. Keep the aggregate JSON outside the project.

```sh
work=$(mktemp -d)
godot --headless --path godot --script tests/grid.gd
godot --headless --path godot --script tests/boards.gd
godot --headless --path godot --script tests/finishes.gd
godot --headless --path godot --script tests/cockpits.gd
node godot/tests/seasons.mjs "$work/results.json"
python3 blender/season_review.py "$work/stills" --results "$work/results.json"
```

[seasons.gd](../godot/tests/seasons.gd) opens each race through the normal scene selection and registration code. It checks each numbered livery, the painted grid, all in-window service estimates and each pair of consecutive fixes within the interpolation limit. Wheel checks in that run cover the accepted grid and service positions. They are separate from the offline wheel counts in the circuit reports.

The [review generator](season_review.py) requires the same race IDs as [shots.json](studies/reviews/shots.json). It verifies the season, district, matching survey, image dimensions and current artwork hash before rebuilding the index. All seven camera counts must be present. The onboard, chase and TV pod counts must each match the selected survey's lap length. Shanghai 2026 uses 5,448 stations and has no pit trace.

When a new race appears, review its fit and pick two shots before refreshing the catalogue. To replace a single pair, use a display and FFmpeg with libwebp. Omit `--session 9644` to record the calendar.

The gallery records at 2560 × 1440 and uses a Lanczos filter to reduce each still to 1440 × 810. This preserves the field of view while smoothing fences and lettering on distant panels. Older 1440 × 810 sources still work with `--encode`. At Yas Marina the recorder finishes the reflection map before capture, so the time spent loading the race cannot carry the tour lights into a sunset shot.

```sh
python3 blender/season_review.py "$work/stills" --session 9644 --capture --encode
python3 blender/season_review.py "$work/stills" --results "$work/results.json"
```

[record.mjs](../godot/tools/record.mjs) starts a disposable loopback API. Each cut gives seconds from the replay start, the camera mode and the driver number. Fixed views add an eye, target and horizontal field of view. The `--stills` mode visits each cut once and waits for the corresponding location samples. Keep the temporary frames, input data and API cache out of Git.

### Recheck edited artwork

The [grid extractor](grid_paint.py) separates repeated starting strokes and a distinct start stripe from permanent road paint. It records the exact triangle ranges and mesh signatures in each venue’s `grid.json`. The [pit survey](pitwall.py) traces lane dividers at car height and exports the service side, distance, bounds and walls into `pit.json`. The Blender inspector checks the supported surface and six heights across the service strip at 25 cm intervals. Both it and the packed Godot test check the orientation of printed ground artwork. Rebuild the venue when a wall, garage, starting surface or mesh partition changes.

A complete calendar pass uses the 27 names in [produce.py](produce.py) plus the 2025 Hungaroring and 2023 Mexico City variants. Each full capture goes in `$work/full-<Study>`. Keep the 2026 Shanghai, 2025 Hungaroring and 2023 Mexico City captures in `full-Shanghai2026`, `full-Hungaroring2025` and `full-Mexico2023` respectively. For example, to check both stadiums, run these commands.

```sh
python3 blender/produce.py Mexico "$work/full-Mexico" --capture
python3 blender/produce.py Mexico "$work/full-Mexico2023" --capture --year 2023
```

Review any flags and publish each accepted report under `studies/reviews/<Study>/review.json`. Alternate reports are `Shanghai/review-2026.json`, `Hungaroring/review-2025.json` and `Mexico/review-2023.json`. Keep each source folder’s report and preset JPEGs when removing temporary lap frames. After all 29 approvals, add `--landmarks "$work"` to the index command to refresh the circuit pictures. The generator checks each source report against its published copy. A changed venue also needs fresh replay stills for the races it hosts.

## Rebuild the Melbourne study

Install project packages with `npm ci`. Blender 4.5 LTS supplies its own Python environment. The system Python handles the map and survey. The distributed ODbL extract and panel atlas are already included. Refresh those separately using the [map instructions](studies/maps/README.md) and [lettering generator](studies/boards.mjs) if needed. The latter uses @napi-rs/canvas 0.1.80 with Liberation Sans and Liberation Serif. Build-time packages can be installed separately and supplied through `NODE_PATH`.

```sh
work=$(mktemp -d)
python3 blender/produce.py Melbourne "$work" --build --stills
python3 blender/produce.py Melbourne "$work/check" --capture
```

**Build writes the local Godot artwork.** It reads historical OpenF1 data through the existing history service and cache, generates the survey, terrain and reference index, then creates `native.blend`, extracts the road and meshes, computes broadcast cuts and runs [inspection.py](inspection.py). The geometry check precedes installation. Godot bakes compressed districts and props. Review the packed scene, six Cycles PNGs, geometry and frame reports together. Copy approved source scenes and stills to `studies/output/<name>/` and the compact checks to `studies/reviews/<name>/`. Keep the intermediate files in the scratch directory.

Blender checks the spacing and seams of strips, transformed support points on the appropriate terrain or deck, barrier clearance against oriented spectator enclosures, camera bindings, packed images, fore and overhead clearance, chase views and three director rays per station. For meshes marked `exposed_surface`, it checks each horizontal or sloping face centre against the local terrain and skips any tagged side skirt. On quads spanning more than eight metres it also samples at 10, 30, 70 and 90 percent along the longer axis. It casts nine rays eight metres into the central area of each exported fixed view to catch nearby obstructions. It checks pit joins on measured studies. The [ray index](rays.py) shares one local bounding volume hierarchy per mesh and indexes transformed instances spatially. The checks use the static survey frame and authored support points. Unlabelled geometry and motion beyond those tests still need review.

## Rebuild Shanghai

Use the same environment and temporary work directory as Melbourne. The [event atlas source](studies/boards.mjs) requires the Noto Sans CJK SC font. The atlas, [map subset](studies/maps/README.md) and textures are already in the checkout. Run `node blender/studies/boards.mjs Shanghai` only when updating the event artwork.

```bash
python3 blender/produce.py Shanghai "$work/shanghai" --build --stills
python3 blender/produce.py Shanghai "$work/main" --capture
python3 blender/produce.py Shanghai2026 "$work/alternate" --capture
```

One build creates the physical scene and the two different paths. Each capture uses its own full pass. The second has no pit road or service offsets. The [scene notes](studies/SHANGHAI.md) cover the reference timing and the join at pit entry.

## Rebuild Suzuka

Use Noto Sans CJK JP when regenerating the [event lettering](studies/boards.mjs). The [survey notes](studies/SUZUKA.md) include the clock alignment, the two decks of the crossover and the separate standing restart. The latter is 218 seconds into the available recording. Run the [season registration test](../godot/tests/registration.gd) to check the lower and upper approaches in every available year.

```bash
python3 blender/produce.py Suzuka "$work/suzuka" --build --stills
python3 blender/produce.py Suzuka "$work/suzuka-check" --capture
node godot/tools/record.mjs 9496 "$work/suzuka-start" --shotlist blender/studies/reviews/Suzuka/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9496 "$work/suzuka-lap" --driver 4 --lap 51 --fps 30 --size 1280x720
node godot/tests/registration.mjs
```

## Rebuild Miami

Use the [Miami survey notes](studies/MIAMI.md) and the [Florida map subset](studies/maps/README.md#miami). The driver view should clear the start of pit lane, the three Turnpike ramps and the parallel stretch behind Turn 19. The inspector checks sight lines, crowd rows, the marina deck, freeway structure and clearance to both roads. The build writes `native.blend` to the working folder and replaces the Godot districts. Bake the 512 wet panoramas with a graphics driver after the geometry is final. For driving tests see [Miami verification](../godot/MIAMI_DRIVE.md#verification).

```bash
node blender/studies/boards.mjs Miami
python3 blender/produce.py Miami "$work/miami" --build --stills
python3 godot/tools/miami_limits.py
python3 godot/tools/miami_limits.py --check
godot --headless --editor --path godot --import
godot --path godot --script res://tools/daylight_reflections.gd -- miami
godot --headless --editor --path godot --import
python3 blender/produce.py Miami "$work/miami-check" --capture all --year 2024 --quality 3 --stride 1
node godot/tools/record.mjs 9507 "$work/miami-start" --shotlist blender/studies/reviews/Miami/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9507 "$work/miami-lap" --driver 81 --lap 43 --fps 30 --size 1280x720
```

## Rebuild Montréal

Use the [Montréal survey notes](studies/MONTREAL.md) and the [map subset](studies/maps/README.md#montréal). Check the painted run-off and both pit junctions in the onboard pass. The inspector also tests plantings and trackside equipment against the paved fork triangles, including the space between the main and service routes.

```bash
node blender/studies/boards.mjs Montreal
python3 blender/produce.py Montreal "$work/montreal" --build --stills
python3 blender/produce.py Montreal "$work/montreal-check" --capture
node godot/tools/record.mjs 9531 "$work/montreal-start" --shotlist blender/studies/reviews/Montreal/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9531 "$work/montreal-lap" --driver 44 --lap 70 --fps 30 --size 1280x720
```

## Rebuild Monaco

Use the [Monaco survey notes](monaco/README.md) and the [map subset](studies/maps/README.md#monaco). The current master combines the city with the planting and visitors from the Fairmont study. Check the assembled scene before replacing the six standalone renders. Its intermediate files stay in the scratch directory.

```bash
node blender/studies/boards.mjs Monaco
python3 blender/produce.py Monaco "$work/monaco" --build --stills
python3 blender/produce.py Monaco "$work/monaco-check" --capture
node godot/tools/record.mjs 9523 "$work/monaco-start" --shotlist blender/studies/reviews/Monaco/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9523 "$work/monaco-lap" --driver 44 --lap 63 --fps 30 --size 1280x720
```

## Rebuild Barcelona

Use the [Barcelona survey notes](studies/BARCELONA.md) and the [map subset](studies/maps/README.md#barcelona). Keep the regional terrain survey in the maps directory. The ground inspection checks the exposed height at each end and the centre of every barrier face. Its fixture buries the middle of a panel to exercise this check.

```bash
node blender/studies/boards.mjs Barcelona
python3 blender/produce.py Barcelona "$work/barcelona" --build --stills
python3 blender/produce.py Barcelona "$work/barcelona-check" --capture
node godot/tools/record.mjs 9539 "$work/barcelona-start" --shotlist blender/studies/reviews/Barcelona/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9539 "$work/barcelona-lap" --driver 4 --lap 51 --fps 30 --size 1280x720
```

## Rebuild Spielberg

Use the [Spielberg survey notes](studies/SPIELBERG.md) and the [map subset](studies/maps/README.md#spielberg). Reopen the saved scene to check the arch feet, transporters and scaffold bases. Confirm both foliage atlases load in the baked client and the wide camera includes the entire lap.

```bash
node blender/studies/boards.mjs Spielberg
python3 blender/produce.py Spielberg "$work/spielberg" --build --stills
python3 blender/produce.py Spielberg "$work/spielberg-check" --capture
node godot/tools/record.mjs 9550 "$work/spielberg-start" --shotlist blender/studies/reviews/Spielberg/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9550 "$work/spielberg-lap" --driver 1 --lap 68 --fps 30 --size 1280x720
```

## Rebuild Silverstone

Use the [Silverstone survey notes](studies/SILVERSTONE.md) and the [map subset](studies/maps/README.md#silverstone). Inspect the two pit merges, the lower garage apron and the separating wall from the pit camera. Check the bend in the terrace at Club and look down on the two layouts at Becketts.

```bash
node blender/studies/boards.mjs Silverstone
python3 blender/produce.py Silverstone "$work/silverstone" --build --stills
python3 blender/produce.py Silverstone "$work/silverstone-check" --capture
node godot/tools/record.mjs 9558 "$work/silverstone-start" --shotlist blender/studies/reviews/Silverstone/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9558 "$work/silverstone-lap" --driver 55 --lap 52 --fps 30 --size 1280x720
```

## Rebuild Spa-Francorchamps

Use the [Spa-Francorchamps survey notes](studies/SPA.md) and the [map subset](studies/maps/README.md#spa-francorchamps). Check clearance under each fixed lens and around the service island. Inspect the old garages and the second road beside Eau Rouge. Seek through the climb and confirm the wheel cabins stay level.

```bash
node blender/studies/boards.mjs Spa
python3 blender/produce.py Spa "$work/spa" --build --stills
python3 blender/produce.py Spa "$work/spa-check" --capture
node godot/tools/record.mjs 9574 "$work/spa-start" --shotlist blender/studies/reviews/Spa/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9574 "$work/spa-lap" --driver 4 --lap 31 --fps 30 --size 1280x720
```

## Rebuild Hungaroring

Use the [Hungaroring survey notes](studies/HUNGARORING.md) and the [map subset](studies/maps/README.md#hungaroring). Check the service bridge, the apron under the last pit boxes and the view from Turn 13. Compare the same six views of the two pit complexes with **Rebuild** in the study viewer.

```bash
node blender/studies/boards.mjs Hungaroring
python3 blender/produce.py Hungaroring "$work/hungaroring" --build --stills
python3 blender/produce.py Hungaroring "$work/hungaroring-check" --capture
python3 blender/produce.py Hungaroring "$work/hungaroring-modern" --year 2025 --capture
node godot/tools/record.mjs 9566 "$work/hungaroring-start" --shotlist blender/studies/reviews/Hungaroring/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9566 "$work/hungaroring-lap" --driver 63 --lap 55 --fps 30 --size 1280x720
```

## Rebuild Zandvoort

Use the [Zandvoort survey notes](studies/ZANDVOORT.md) and the [map subset](studies/maps/README.md#zandvoort). Use the two reduced Dutch survey grids for the terrain and vegetation. Check both lines through Turn 3, the pit joins and the long gravel panels at the Arena.

```bash
node blender/studies/boards.mjs Zandvoort
python3 blender/produce.py Zandvoort "$work/zandvoort" --build --stills
python3 blender/produce.py Zandvoort "$work/zandvoort-check" --capture
node godot/tools/record.mjs 9582 "$work/zandvoort-start" --shotlist blender/studies/reviews/Zandvoort/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9582 "$work/zandvoort-lap" --driver 81 --lap 36 --fps 30 --size 1280x720
```

## Rebuild Monza

Use the [Monza survey notes](studies/MONZA.md) and the [map subset](studies/maps/README.md#monza). Check clearance above and below the high-speed ring. Test the straight escape lane against the tree and equipment footprints.

```bash
node blender/studies/boards.mjs Monza
python3 blender/produce.py Monza "$work/monza" --build --stills
python3 blender/produce.py Monza "$work/monza-check" --capture
node godot/tools/record.mjs 9590 "$work/monza-start" --shotlist blender/studies/reviews/Monza/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9590 "$work/monza-lap" --driver 1 --lap 43 --fps 30 --size 1280x720
```

## Rebuild Madrid

Use the [Madrid survey notes](studies/MADRID.md) and the [map subset](studies/maps/README.md#madrid). Check the separating wall at the pit exit, the tunnels, the upper carriageways and the western slip road.

```bash
node blender/studies/boards.mjs Madrid
python3 blender/produce.py Madrid "$work/madrid" --build --stills
python3 blender/produce.py Madrid "$work/madrid-check" --capture
node godot/tools/record.mjs 11369 "$work/madrid-start" --shotlist blender/studies/reviews/Madrid/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 11369 "$work/madrid-lap" --driver 22 --lap 54 --fps 30 --size 1280x720
```

## Rebuild Baku

Use the [Baku survey notes](studies/BAKU.md) and the [map subset](studies/maps/README.md#baku). Check the uphill wall, the two sides of the median, the pit exit around Turn 1 and the piers. The build writes `native.blend` to the working folder and replaces the five Godot districts. Regenerate the driving limits and 512 wet panoramas after changing the track. The panoramas need a graphics driver. See [Drive verification](../godot/BAKU_DRIVE.md#verification) for timing and race checks. The estimated lines are limited by the room on each side of the road.

```bash
node blender/studies/boards.mjs Baku
python3 blender/produce.py Baku "$work/baku" --build --stills
python3 godot/tools/baku_limits.py
godot --headless --editor --path godot --import
godot --path godot --script res://tools/baku_reflections.gd
godot --headless --editor --path godot --import
python3 blender/produce.py Baku "$work/baku-check" --capture all --year 2024 --quality 3 --stride 1
node godot/tools/record.mjs 9598 "$work/baku-start" --shotlist blender/studies/reviews/Baku/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9598 "$work/baku-lap" --driver 4 --lap 42 --fps 30 --size 1280x720
```

## Rebuild Kuala Lumpur

Use the [Kuala Lumpur survey notes](studies/SEPANG.md) and the [map subset](studies/maps/README.md#sepang). Check the fall through Turns 2 and 3, the opposing fences at Turn 9, the reverse camber into Turn 15 and both pit forks. The 2026 standing start is 391 seconds into the full replay. Compare the wet opening and lap 55.

```bash
node blender/studies/boards.mjs Sepang
python3 blender/produce.py Sepang "$work/sepang" --build --stills
python3 blender/produce.py Sepang "$work/sepang-check" --capture
node godot/tools/record.mjs 11731 "$work/sepang-start" --shotlist blender/studies/reviews/Sepang/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 11731 "$work/sepang-lap" --driver 3 --lap 55 --fps 30 --size 1280x720
```

## Rebuild Singapore

Use the [Singapore survey notes](studies/SINGAPORE.md) and the [map subset](studies/maps/README.md#singapore). Follow the light rails through the chicane and under the viaducts. Check the river decks and the pit exit around Turn 2. Compare the bottom and top capsules as the wheel turns.

```bash
node blender/studies/boards.mjs Singapore
python3 blender/produce.py Singapore "$work/singapore" --build --stills
python3 blender/produce.py Singapore "$work/singapore-check" --capture
node godot/tools/record.mjs 9606 "$work/singapore-start" --shotlist blender/studies/reviews/Singapore/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9606 "$work/singapore-lap" --driver 3 --lap 60 --fps 30 --size 1280x720
```

## Rebuild Austin

Use the [Austin survey notes](studies/AUSTIN.md) and the [map subset](studies/maps/README.md#austin). Check the Turn 1 crest and the reverse slope on the way down. Look for the two staircases and the red veil on the observation tower. Follow the pit entry through the last turn and the exit back onto the climb.

```bash
node blender/studies/boards.mjs Austin
python3 blender/produce.py Austin "$work/austin" --build --stills
python3 blender/produce.py Austin "$work/austin-check" --capture
node godot/tools/record.mjs 9617 "$work/austin-start" --shotlist blender/studies/reviews/Austin/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9617 "$work/austin-lap" --driver 31 --lap 53 --fps 30 --size 1280x720
```

## Rebuild Mexico City

Use the [Mexico City survey notes](studies/MEXICO.md) and the [map subset](studies/maps/README.md#mexico-city). Compare the exposed 2023 light banks with the orange roof in 2024. Inspect the stars in the stadium, the Peraltada pit entry and the last pit exit stripes.

```bash
node blender/studies/boards.mjs Mexico
python3 blender/produce.py Mexico "$work/mexico" --build --stills
python3 blender/produce.py Mexico "$work/mexico-check" --capture
python3 blender/produce.py Mexico "$work/mexico-2023" --capture --year 2023
node godot/tools/record.mjs 9625 "$work/mexico-start" --shotlist blender/studies/reviews/Mexico/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9625 "$work/mexico-lap" --driver 16 --lap 71 --fps 30 --size 1280x720
```

## Rebuild Interlagos

Use the [Interlagos survey notes](studies/INTERLAGOS.md) and the [map subset](studies/maps/README.md#interlagos). Follow the control line downhill to the left, inspect the height of the raised pit entry above Laranjinha and look across the hillside toward the waterworks. Check the estimated tyre spray at the start, before the red flag and on the final lap.

```bash
node blender/studies/boards.mjs Interlagos
python3 blender/produce.py Interlagos "$work/interlagos" --build --stills
python3 blender/produce.py Interlagos "$work/interlagos-check" --capture
node godot/tools/record.mjs 9636 "$work/interlagos-start" --shotlist blender/studies/reviews/Interlagos/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9636 "$work/interlagos-lap" --driver 1 --lap 67 --fps 30 --size 1280x720
```

## Rebuild Las Vegas

Use the [Las Vegas survey notes](studies/LASVEGAS.md) and the [map subset](studies/maps/README.md#las-vegas). Inspect the start and pit fork, the change of direction by the Sphere, the bridge over Koval Lane and the illuminated buildings along the Strip. Compare the wheel cabins and jets before and after a seek.

```bash
node blender/studies/boards.mjs LasVegas
python3 blender/produce.py LasVegas "$work/lasvegas" --build --stills
python3 blender/produce.py LasVegas "$work/lasvegas-check" --capture
node godot/tools/record.mjs 9644 "$work/lasvegas-start" --shotlist blender/studies/reviews/LasVegas/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9644 "$work/lasvegas-lap" --driver 4 --lap 50 --fps 30 --size 1280x720
```

## Rebuild Lusail

Use the [Lusail survey notes](studies/LUSAIL.md) and the [map subset](studies/maps/README.md#lusail). Check the turn onto the separate pit approach, the timing desks and the colour change in each sector. Compare the film with the gallery by Turn 1, the back straight display and the lights beyond Turn 13.

```bash
node blender/studies/boards.mjs Lusail
python3 blender/produce.py Lusail "$work/lusail" --build --stills
python3 blender/produce.py Lusail "$work/lusail-check" --capture
node godot/tools/record.mjs 9655 "$work/lusail-start" --shotlist blender/studies/reviews/Lusail/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9655 "$work/lusail-lap" --driver 4 --lap 56 --fps 30 --size 1280x720
```

## Rebuild Abu Dhabi

Use the [Abu Dhabi survey notes](studies/ABUDHABI.md) and the [map subset](studies/maps/README.md#abu-dhabi). Check both levels below Turn 1. The 2024 start shows low sun, the pit exit shows the last light in the west and the lap runs under floodlights.

```bash
node blender/studies/boards.mjs AbuDhabi
python3 blender/produce.py AbuDhabi "$work/abudhabi" --build --stills
python3 blender/produce.py AbuDhabi "$work/abudhabi-check" --capture
node godot/tools/record.mjs 9662 "$work/abudhabi-start" --shotlist blender/studies/reviews/AbuDhabi/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9662 "$work/abudhabi-pit" --shotlist blender/studies/reviews/AbuDhabi/pit.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9662 "$work/abudhabi-lap" --driver 20 --lap 57 --fps 30 --size 1280x720
```

## Rebuild Bahrain

Use the [Bahrain survey notes](studies/BAHRAIN.md) and the [map subset](studies/maps/README.md#bahrain). Compare both sides of Turn 7 and the tower from Turns 1 and 10. On the pit clip, watch the right-hand service area at 16 seconds.

```bash
node blender/studies/boards.mjs Bahrain
python3 blender/produce.py Bahrain "$work/bahrain" --build --stills
python3 blender/produce.py Bahrain "$work/bahrain-check" --capture
node godot/tools/record.mjs 9472 "$work/bahrain-start" --shotlist blender/studies/reviews/Bahrain/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9472 "$work/bahrain-pit" --shotlist blender/studies/reviews/Bahrain/pit.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9472 "$work/bahrain-lap" --driver 1 --lap 39 --fps 30 --size 1280x720
```

## Rebuild Jeddah

Use the [Jeddah survey notes](studies/JEDDAH.md) and the [map subset](studies/maps/README.md#jeddah). Check the paired hospitality crossings and the first chicane from both directions. Compare Turn 13 with the marina view and look south at the start of the long straight. Test the pit box with car 16 at 702.316 s.

```bash
node blender/studies/boards.mjs Jeddah
python3 blender/produce.py Jeddah "$work/jeddah" --build --stills
python3 blender/produce.py Jeddah "$work/jeddah-check" --capture
node godot/tools/record.mjs 9480 "$work/jeddah-start" --shotlist blender/studies/reviews/Jeddah/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9480 "$work/jeddah-pit" --shotlist blender/studies/reviews/Jeddah/pit.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9480 "$work/jeddah-lap" --driver 16 --lap 50 --fps 30 --size 1280x720
```

## Rebuild Imola

Use the [Imola survey notes](studies/IMOLA.md) and the [map subset](studies/maps/README.md#imola). Look for the staggered front row, the rise out of Tosa, the descent into Acque Minerali and the approach to Rivazza. Check the right-hand pit service mark with car 1 around 1,958 seconds into the race.

```bash
node blender/studies/boards.mjs Imola
python3 blender/produce.py Imola "$work/imola" --build --stills
python3 blender/produce.py Imola "$work/imola-check" --capture
node godot/tools/record.mjs 9515 "$work/imola-start" --shotlist blender/studies/reviews/Imola/start.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9515 "$work/imola-pit" --shotlist blender/studies/reviews/Imola/pit.json --fps 30 --size 1280x720
node godot/tools/record.mjs 9515 "$work/imola-lap" --driver 63 --lap 54 --fps 30 --size 1280x720
```

## Review a real race

The [recorder](../godot/tools/record.mjs) starts a disposable loopback API with an ephemeral application key. Historical frames use the real position windows. The live service is a test fixture and no upstream F1 account is connected. A missing or stale camera subject stops the take. Specify one completed lap or an ordered shot list with time in seconds, lens and driver number. Shots start at the session replay start unless a UTC millisecond start is supplied.

```sh
node godot/tools/record.mjs 9488 "$work/lap" --driver 16 --lap 56
node godot/tools/record.mjs 9488 "$work/start" --shotlist blender/studies/reviews/Melbourne/start.json --fps 30 --size 1280x720
ffmpeg -framerate 60 -i "$work/lap/race-%05d.jpg" -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart "$work/lap.mp4"
```

The [Shanghai opening](studies/reviews/Shanghai/start.json) includes a fixed lens looking back down the grid. Its shot format is `[seconds, "fixed", driver, eye, target, fov]`. Both points use local metres in Godot order, east, up and south. The angle is in degrees. The recorder verifies that the selected driver has a current position during each shot.

These are silent renders. Use a new directory per take to avoid mixing numbered frames. The frame clock resamples API coverage at the requested rate. The scheduled inspection tour has a different purpose and moves one station per frame.

## Publish a comparison for review

Open [Melbourne's comparison](studies/reviews/Melbourne/index.html) directly from the checkout. The onboard images show the two versions. The scenery images pair the six Cycles stills with their Godot presets. The page runs locally and needs no build tools or network.

Keep a capture from the previous viewer before replacing a circuit. After approving the new `review.json`, choose six positions by matching distance, driving direction and visible landmarks. In the review page's `pairing` block, each row contains the old and new station numbers, a short label, the onboard location and the corresponding fixed view's name. The order follows the six Blender cameras. For Melbourne the old survey had 2,620 stations and the new one has 5,240. The old Godot captures are 960 × 540 and the new ones are 1280 × 720. Both use High. The old and new camera images can differ slightly in framing.

```sh
node blender/studies/compare.mjs Melbourne "$work/previous" "$work/full"
```

This repacks the selected JPEGs with ffmpeg after checking both manifests, the artwork hash and the six Blender stills. It works across different sampling grids. Use the stricter `--baseline` pass for numeric comparisons on a common survey.

## Tests

```sh
python3 -m unittest discover -s blender -v
blender -b --factory-startup --python-exit-code 1 -P blender/tests/inspection_fixture.py
node godot/tests/registration.mjs
F1_TEST_SEASONS=1 node godot/tests/replay.mjs
npm test
npm run test:lines
```

Use the [Godot graphics checks](../godot/README.md#test-replay-and-rebuild-the-cars) as well. The Blender fixture deliberately displaces objects and breaks joins. A clean render alone cannot prove the detector would catch these mistakes.
