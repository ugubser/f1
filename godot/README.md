# F1 Replay in Godot · 0.5.6

The viewer starts offline above Fairmont. Choose **Sessions** to browse completed races by season and circuit. The API supplies the list from 2023 through the current year. Monte Carlo 2024 opens the native Monaco scene. Other races and live timing use their own 2D map and standings. A map needs a reference lap from that session. The offline circuit tour lasts about 137 seconds at 1×.

### Review G5.6 at Fairmont

1. Open **Race replay** for Monaco 2024 with **B**. For the comparison, use the single pane layout. Press **P** and select **High**, then close Settings. Press **0** to pause the field at 0:42 with a trackside view of Leclerc. Press **H** for an unobstructed view.
2. Press **Y** to cue the [Blender study](../blender/monaco/study/README.md) tracking shot, then **Space**. From 0:40 to 0:44 the active camera pans with Leclerc. Afterwards it holds its last direction as the replay continues. This shortcut seeks all panes together and keeps their telemetry assignments. **0** returns to the portrait.
3. Drag to orbit the car. **1** restores the overhead view at the same instant. **F** jumps to 0:44.5. **C** returns to the assigned driver. The fixed camera leaves each pane’s driver and telemetry selection intact.
4. At 1×, open **P** and choose **Fairmont test**. It returns the active lens to the 0:42 bookmark and plays the race. After a one-second warmup it measures ten seconds of frame intervals and shows FPS, median and p95. Playback continues when the report opens. Use the same single pane, window dimensions, quality and scenery motion on both machines. Repeat after shaders have warmed up. Compare frame times against 16.7 ms for 60 FPS. The software renderer used for development cannot predict either GPU’s performance.

The new scenery covers the hairpin. Hotel room layouts, the garden, temporary track furniture, spectators, lighting and vehicle trim are visual estimates. The [hotel terrace view](https://www.senategrandprix.com/uploads/tickets/1/fairmont13.jpg) and [2024 trackside photograph](https://formula1-data.com/media/53088) informed the reconstruction. No photo pixels are part of the meshes or paint. The hotel guests and marshals have fixed poses. G5 motion still drives the existing animated spectators and vegetation.

The native viewer shares the study's kerb, palm, plants, hotel guests, marshals and surface scans. [Sources and licences](../blender/monaco/study/README.md#sources) cover the Poly Haven and Mint assets. The tree uses nine intersecting slices of its canopy, while smaller plants and people use simplified meshes. The renderer uses the existing daylight environment and real-time shadows.

Both Ferraris use the study's articulated geometry with separate paint and current tyre compounds. Steering uses local curvature. Wheel phase comes from the projected road distance with an inside/outside correction. Contact height follows the exported road triangles around Fairmont and the fitted road plane elsewhere. The wheel animation and flattened contact patch are estimates. These details never change the recorded position, lateral hints, or camera target.

### See the scenery move

Choose **Scenery** on the offline screen to cycle through the Fairmont flags (**7**), Port Hercule moorings (**8**) and Tabac grandstand (**9**). The fixed viewpoints and free camera have ambient motion as soon as you open them. The palms at Fairmont (**1**) are a good place to see the wind. Toggle motion with **N** or **Settings → Scenery motion**. The preference defaults to on and is saved locally.

During the circuit tour the animation follows the tour timeline. During Monaco replay it follows the server-timed position buffer across all cameras, including at high playback speeds. Pause, change viewpoints or seek back to check that the same timestamp gives the same scenery. Flags, trees, spectators, water and boats are illustrative. They carry no information about the actual race, wind, marshal signals or spectator reactions.

### Try four cameras

1. Choose **Race replay** for Monaco 2024. The replay opens paused at 1×. On first use you follow the leader. The earliest samples already show cars near the pit lane.
2. Choose the fourth layout icon for a grid, or the fifth for one large pane and three smaller panes. Click the fourth pane and press **F**. All four panes jump to 0:44.5, with the selected camera overlooking Fairmont.
3. Click a pane, then a driver in the standings or a dot on the map. Click the pane’s driver badge to cycle chase, onboard and overhead. Press **Space** to play.
4. Double-click a pane or use its corner button to expand it. Repeat to restore the layout. The cameras share the same replay time, world and field. Hidden panes stop rendering. Each pane can also hold a fixed or manually positioned camera.
5. The app saves the layout, driver choices, perspectives, camera poses, map visibility and graphics profile in Godot’s local `user://viewer.cfg`. Playback, live connections and credentials are never restored from this file.

## Try it on a Mac

Install the [standard Godot 4.8 editor](https://godotengine.org/download/archive/4.8-stable/) in Applications. From an existing checkout of the repository, run the following commands.

```sh
git fetch origin
git switch godot-ui
git pull --ff-only
./godot/Run\ Monaco.command
```

You can also double-click **Run Monaco.command** in Finder or import [project.godot](project.godot) into Godot and press **Run Project**. The launcher accepts a `GODOT` environment variable pointing to a custom Godot executable. The packed scene is checked in. You only need the editor and this checkout when using the existing server.

Race mode defaults to `https://f1.tribecans.com`. It obtains the same application credential as the web client from that origin’s `/ui-config.json`, creates a private view and uses a single-use WebSocket ticket. Historical replay needs no F1 login. Switching sessions or returning to the tour closes only this client’s view. A cold server cache may take several minutes to load.

**Open live view** joins the existing feed, including when it is idle. **Connect to F1** explicitly requests an upstream connection using the server’s saved sign-in. For initial sign-in or renewed verification use the existing web interface. Leaving live timing keeps the shared connection running. Live data must be streaming and fresh for positions to appear. The native live view has no TV delay control or car telemetry.

To use the local Node server, start it as described in the [project README](../README.md) and run `F1_API_URL=http://127.0.0.1:3000 ./godot/Run\ Monaco.command`. Custom remote origins require HTTPS. An explicit `F1_API_URL` can be paired with an application token supplied via `F1_API_TOKEN` instead of the UI bootstrap. Keep credentials out of this repository and command history.

| Control | Action |
| --- | --- |
| O / P | Sessions / Settings, including version, server status, GPU, graphics and frame timing |
| B | Open Monaco 2024 or return to the offline tour |
| V / Tab | Cycle layouts / select next pane |
| X / M | Expand selected pane / toggle map and standings |
| F11 | Toggle application full screen |
| Left or right arrow | Previous or next driver by classification in the race, previous or next viewpoint in the tour |
| C, or click the camera badge | Chase, onboard and overhead. Returns to chase from a fixed or free view |
| 0 | Pause at the trackside Ferrari portrait, 42 seconds into Monaco 2024 |
| Y | Cue the Fairmont pan at 0:40, then press Space |
| F | Pause at Fairmont, 44.5 seconds into the replay |
| J / K | Seek back or forward five race seconds |
| L | Toggle server-estimated 3D lines where supplied |
| 1–6 | Fairmont, Hôtel de Paris, Port Hercule, Galerie, Spélugues and the aerial view |
| 7 / 8 / 9 | Fairmont flags / moored yachts / Tabac spectators |
| N | Toggle scenery motion |
| Drag, Shift + drag | Orbit or pan |
| Pinch, two-finger scroll or wheel | Dolly in or out |
| W A S D, Q E, Shift | Fly, move down or up, increase speed |
| R | Return to the last preset |
| Space, T, drag the timeline | Play or pause, cycle speed, seek. Race speeds are 1× / 5× / 10× / 30× / 60× |
| G or the quality button | Cycle Auto, Eco, Balanced and High |
| H, ?, Esc | Toggle the interface, open the control guide, restore the interface |

In race mode, moving the camera leaves playback running. Seeking pauses the API clock. The minimap shows recorded positions, with a white ring around the selected car. Each pane’s speed and gear refer to its assigned driver, including in a fixed view. Telemetry is held only within the API freshness limits. Stale cars turn grey. Missing samples and long gaps hide cars. The follow camera holds its last view if the selected car disappears.

The viewer maps the session’s horizontal coordinates into the same local frame as the Blender survey. Height and heading come from the nearest main road or pit lane segment. Optional estimated offsets apply only to the 3D models and the cameras following them. Recorded points are approximate. Nearby cars can still overlap and buildings or the tunnel roof can obstruct a camera. The cars use the project’s original 2024 designs. For numbers 16 and 55 the native viewer adds a shared detailed SF-24 mesh, individual 4096 × 2048 paint maps and separate surface finishes. Some sponsor marks and race-specific trim remain approximate.

## What to review

Check **Settings** for version 0.5.6 and the configured backend. On the M1 Ultra, start in **Auto**. During playback press **P** and select **Profile for 10 seconds**. After a one-second warmup the viewer measures wall-clock frame intervals and reopens Settings with average FPS, median and 95th percentile frame times. Repeat on the same section at the same resolution with Single, Grid and Focus. To isolate animation cost, choose Balanced, record one run, toggle **N** and repeat. The profile identifies whether motion was enabled. For a steady 60 FPS, look for frame times near 16.7 ms. The free camera can pass through scenery.

The desktop build defaults to Forward+ with Metal on macOS. **High** runs at 100% of the render target size, with 4× MSAA, ambient occlusion, screen-space indirect lighting and reflections. These effects depend on what's visible to each camera. **Balanced** retains ambient occlusion. **Auto** targets a 1080p pixel budget, reduces resolution below 52 FPS and recovers above 56 FPS. It drops ambient occlusion and 2× MSAA below 90% adaptive scale. **Eco** lowers the pixel budget, vegetation range and shadow distance. Use `./godot/Run\ Monaco.command --rendering-method mobile` to try the lighter renderer without the Forward+ effects. The 60 FPS cap is a target. Apple silicon and RTX frame times still need measurement.

## Milestones

| Stage | Review checkpoint |
| --- | --- |
| G1 · Monaco environment | **Reviewed on Mac.** Compare six saved views with the [Blender study](../blender/monaco/README.md), fly freely and scrub the inspection tour. |
| G2 · Historical replay | **Implemented.** Authenticate with the existing API, obtain a single-use stream ticket and render Monaco's field. Check play, pause, seek, reconnect and missing samples against the web client. |
| G3 · Driver cameras | **Implemented.** Compare onboard, chase, trackside and overhead views at matching race timestamps. |
| G4 · Multiple views | **Reviewed on Mac.** One to four synchronized panes, driver selection, telemetry and local preferences. M1 Ultra frame times remain to be measured. |
| G4.5 · Native interface | **Reviewed on Mac.** Browse seasons and circuits, open replay or live timing, inspect settings and run a frame profile. Real upstream live behaviour remains to be checked during a session. |
| G5 · Scenery animation | **Implemented for Monaco.** Check flags, foliage, moorings, water and crowds at rest and during playback. Apple silicon frame times remain to be measured. |
| G5.5 · Fairmont | Reviewed on Mac. Original scanned surfaces, High rendering and profile. |
| G5.6 · Fairmont | Approved Blender study integrated. Check the tracking shot and frame timings on Apple silicon. |
| G6 · Las Vegas | Validate the same asset pipeline at night. |
| G7 · Browser companion | Verify synchronized control of a shared replay view from the browser. |
| G8 · Remaining tracks | Expand after the performance and alignment checks pass. |

The backend remains authoritative for race time, session state and coordinates. The native client follows the same ticket, ACK, epoch, freshness and interpolation rules as the browser.

## Rebuild the art

The [Blender master](../blender/monaco/output/MonteCarlo.blend) and its [source and references](../blender/monaco/README.md) are the editable originals. The other [city studies](../blender/studies/README.md) remain in Blender. Rebuilding the runtime art is only needed after a change to the master or conversion tools.

Run from the repository root with Blender 4.5 LTS and Godot 4.8 on the path. The bake requires a graphics driver. Headless Godot drops instance transforms when saving a MultiMesh.

```sh
work=$(mktemp -d)
node blender/monaco/survey.mjs
python3 blender/monaco/land.py
blender -b --factory-startup --python-exit-code 1 -P blender/monaco/build.py -- --native-base "$work"
blender -b "$work/native.blend" --python-exit-code 1 -P godot/tools/extract.py -- "$work"
blender -b blender/monaco/study/Fairmont.blend --python-exit-code 1 -P godot/tools/canopy.py -- "$work"
blender -b blender/monaco/study/Fairmont.blend --python-exit-code 1 -P godot/tools/study.py -- "$work"
godot --headless --editor --path godot --import
godot --path godot --script tools/bake.gd -- "$work/monaco.bin"
cp "$work/monaco.json" godot/art/
godot --path godot --script tests/smoke.gd -- "$work"
```

Use the [Monaco Python and Node prerequisites](../blender/monaco/README.md#rebuild-from-the-repository-root). The first two commands can be skipped with an up-to-date local land.json. The full native base replaces the original garden props with the approved study assets. The study converter reads the packed textures and local meshes, omitting the baked car animation. It exports the road contact faces to `art/fairmont.json` and a temporary `study.bin` alongside `monaco.bin`. The Godot baker saves the environment and seven SF24 resources. Keep the checked-in texture import metadata for mipmaps.

The extractor converts Blender coordinates to east, up and south in metres. It exports six cameras, the 3,277 camera positions and corner markers. It groups surfaces into 110 m cells, preserves hard edges and encodes the material palette in vertex colours. The baker shares plant meshes across 66 m cells. Blender point attributes store local cloth coordinates, yacht pivots and spectator movement weights. The baker maps them to mesh UVs, then sets matching boundaries at 85 metres for the detailed and distant crowds. Three additional close-ups are defined in the native viewer. The shaders approximate the Blender materials, gallery lighting and water in real time. The scene is an architectural interpretation with simplified buildings, surfaces and lighting. It does not claim survey accuracy.

Commit the packed scene and metadata together. Keep the intermediate triangle stream and test captures outside Git. The same smoke test without capture arguments runs headlessly with `godot --headless --path godot --script tests/smoke.gd`. Use a rendering driver to check all 2,516 instance transforms and capture the nine views and road-level tour.

Run `godot --path godot --script tests/scenery.gd` with a graphics driver to check rendered pixels at identical, changed and rewound animation times, and with motion disabled. The test also renders the same four cameras with both settings and reports draw calls and frame times. The short sample is a regression check. Use the ten-second in-app profile on your own GPU to judge playback performance.

## Test replay and rebuild the cars

Run these from the repository root. The integration test starts a disposable loopback server, uses cached or newly fetched Monaco and Monza data, exercises a test-only live feed, and closes all views. It never contacts the live account or a deployed API. Set `GODOT` to the editor executable for the Node test if it is outside your path.

```sh
godot --headless --path godot --script tests/motion.gd
node godot/tests/replay.mjs
npm test
```

The motion suite checks epoch invalidation, clock synchronization, interpolation, boundary corrections, telemetry freshness and gaps. Integration checks compare REST locations with streamed samples at four timestamps, exercise camera and driver changes, advance the clock at 1×, 10× and 60×, then reconnect with a fresh ticket. They check four separate telemetry streams on one clock, camera preferences across restart, map-only session switching and explicit live connection behaviour.

The original 10 shared team meshes and 20 individual paint maps are checked in. The viewer uses the articulated SF24 parts for Ferrari. Rebuild the study and native art above after changing the Ferrari mesh. To refresh after editing the web model, install the canvas tool in a temporary directory and run the two offline converters.

```sh
work=$(mktemp -d)
mkdir "$work/geometry"
npm install --prefix "$work" @napi-rs/canvas@0.1.80
NODE_PATH="$work/node_modules" node godot/tools/cars.mjs "$work/geometry"
godot --headless --path godot --script tools/cars.gd -- "$work/geometry"
godot --headless --editor --path godot --import
```

### Cycles reference

With the geometry directory from the car conversion above, run the following command from the repository root. To rebuild only the Ferrari, append `Ferrari` to the Node conversion command and use an empty geometry directory.

```sh
blender -b blender/monaco/output/MonteCarlo.blend --python-exit-code 1 -P godot/tools/fairmont_cycles.py -- "$work/geometry/16-55.bin" "$work/Fairmont-Cycles.png"
```

This CPU still puts the shared SF-24 mesh in the captured position of number 16 at 0:42. It uses the same camera and asphalt scan, with the Blender master’s sun and path-traced lighting. It omits the rest of the field, uses a simplified car shader and leaves the master untouched.

## Optional macOS build

With matching Godot 4.8 export templates installed, run the following from the repository root.

```sh
mkdir -p godot/build
godot --headless --editor --path godot --import
godot --headless --path godot --export-release macOS build/Monaco-macOS.zip
```

The local arm64 test build uses ad hoc signing and has no Apple notarization. macOS may block downloaded copies. Running from the installed editor is the simplest review path. Keep exported applications out of Git. Engine and dependency notices are in [THIRD_PARTY.txt](THIRD_PARTY.txt).
