# Monaco in Godot

Open **Race replay** or press **B** for the 2024 Monaco Grand Prix. The race opens paused at 1× with the camera behind the leader. Press **F** to jump to the Fairmont hairpin at 0:44.5. Press the right arrow to follow Piastri, **C** for his onboard camera and **Space** to start. The first positions in this session are already in and around the pit lane. The start of the API timeline does not show the original lights-out sequence.

The viewer starts offline above Fairmont. The separate circuit tour lasts about 137 seconds at 1×. It never moves a race car.

## Try it on a Mac

Install the [standard Godot 4.8 editor](https://godotengine.org/download/archive/4.8-stable/) in Applications. From an existing checkout of the repository, run the following commands.

```sh
git fetch origin
git switch godot-ui
git pull --ff-only
./godot/Run\ Monaco.command
```

You can also double-click **Run Monaco.command** in Finder or import [project.godot](project.godot) into Godot and press **Run Project**. The launcher accepts a `GODOT` environment variable pointing to a custom Godot executable. The packed scene is checked in. You only need the editor and this checkout when using the existing server.

Race mode defaults to `https://f1.tribecans.com`. It obtains the same application credential as the web client from that origin’s `/ui-config.json`, creates its own historical view and uses a single-use WebSocket ticket. No F1 login is involved. Switching back to the tour closes the view. A cold server cache may take several minutes to load.

To use the local Node server, start it as described in the [project README](../README.md) and run `F1_API_URL=http://127.0.0.1:3000 ./godot/Run\ Monaco.command`. Custom remote origins require HTTPS. An explicit `F1_API_URL` can be paired with an application token supplied via `F1_API_TOKEN` instead of the UI bootstrap. Keep credentials out of this repository and command history.

| Control | Action |
| --- | --- |
| B | Open the race or return to the offline tour |
| Left or right arrow | Previous or next driver by classification in the race, previous or next viewpoint in the tour |
| C, or click the driver name | Chase, onboard and overhead. Returns to chase from a fixed or free view |
| F | Pause at Fairmont, 44.5 seconds into the replay |
| J / K | Seek back or forward five race seconds |
| L | Toggle server-estimated 3D lines where supplied |
| 1–6 | Fairmont, Hôtel de Paris, Port Hercule, Galerie, Spélugues and the aerial view |
| Drag, Shift + drag | Orbit or pan |
| Pinch, two-finger scroll or wheel | Dolly in or out |
| W A S D, Q E, Shift | Fly, move down or up, increase speed |
| R | Return to the last preset |
| Space, T, drag the timeline | Play or pause, cycle speed, seek. Race speeds are 1× / 5× / 10× / 30× / 60× |
| G or the quality button | Cycle Auto, Eco, Balanced and High |
| H, ?, Esc | Toggle the interface, open the control guide, restore the interface |

In race mode, moving the camera leaves playback running. Seeking pauses the API clock. The minimap shows recorded positions, with a red marker for the target. The counter shows displayed cars out of the field. Telemetry is held only within the API freshness limits. Stale cars turn grey. Missing samples and long gaps hide cars. The follow camera holds its last view if the selected car disappears.

The viewer maps the session’s horizontal coordinates into the same local frame as the Blender survey. Height and heading come from the nearest main road or pit lane segment. Optional estimated offsets apply only to the 3D models and the cameras following them. Recorded points are approximate. Nearby cars can still overlap and buildings or the tunnel roof can obstruct a camera. The car meshes and paint use the browser client’s standard 2024 designs, including individual numbers. They do not cover every special event livery.

## What to review

Start in **Auto** with the window at its default size. Try the hairpin, harbour and aerial view, then switch to full screen and repeat. Use the FPS indicator to compare those views after a few seconds. The most useful feedback is the chip, display resolution, frame rate and a location where motion or geometry looks wrong. The free camera can pass through scenery.

The Mobile renderer targets Metal on macOS. Auto budgets roughly 1080p for the 3D scene while leaving controls sharp. It samples frame rate every 2.5 seconds and reduces resolution below 43 FPS, then recovers above 56 FPS. It can also drop 2× MSAA. Eco lowers the pixel budget, vegetation range and shadow distance. High allows a larger render target, 4× MSAA and distant vegetation. The 60 FPS cap is a target. The original tour was reviewed on Apple silicon. Replay performance still needs a Mac check.

## Milestones

| Stage | Review checkpoint |
| --- | --- |
| G1 · Monaco environment | **Reviewed on Mac.** Compare six saved views with the [Blender study](../blender/monaco/README.md), fly freely and scrub the inspection tour. |
| G2 · Historical replay | **Implemented.** Authenticate with the existing API, obtain a single-use stream ticket and render Monaco's field. Check play, pause, seek, reconnect and missing samples against the web client. |
| G3 · Driver cameras | **Implemented for a single view.** Compare onboard, chase, trackside and overhead views at matching race timestamps. |
| G4 · Multiple views | Profile up to four synchronized windows on Apple silicon. |
| G5 · Scenery animation | Add local visual motion and check its cost and behaviour during pauses. |
| G6 · Las Vegas | Validate the same asset pipeline at night. |
| G7 · Browser companion | Verify synchronized control of a shared replay view from the browser. |
| G8 · Remaining tracks | Expand after the performance and alignment checks pass. |

The backend remains authoritative for race time, session state and coordinates. The native client follows the same ticket, ACK, epoch, freshness and interpolation rules as the browser.

## Rebuild the art

The [Blender master](../blender/monaco/output/MonteCarlo.blend) and its [source and references](../blender/monaco/README.md) are the editable originals. The other [city studies](../blender/studies/README.md) remain in Blender. Rebuilding the runtime art is only needed after a change to the master or conversion tools.

Run from the repository root with Blender 4.5 LTS and Godot 4.8 on the path. The bake requires a graphics driver. Headless Godot drops instance transforms when saving a MultiMesh.

```sh
work=$(mktemp -d)
blender -b blender/monaco/output/MonteCarlo.blend --python-exit-code 1 -P godot/tools/extract.py -- "$work"
godot --headless --editor --path godot --import
godot --path godot --script tools/bake.gd -- "$work/monaco.bin"
cp "$work/monaco.json" godot/art/
godot --path godot --script tests/smoke.gd -- "$work"
```

The extractor converts Blender coordinates to east, up and south in metres. It exports six cameras, the 3,277 camera positions and corner markers. It groups surfaces into 110 m cells, preserves hard edges and encodes the material palette in vertex colours. The baker shares plant meshes across 66 m cells. The two shaders approximate the Blender materials, gallery lighting and water in real time. The scene is an architectural interpretation with simplified buildings, surfaces and lighting. It does not claim survey accuracy.

Commit the packed scene and metadata together. Keep the intermediate triangle stream and test captures outside Git. The same smoke test without capture arguments runs headlessly with `godot --headless --path godot --script tests/smoke.gd`. Use a rendering driver to check all 969 instance transforms and capture the six views and road-level tour.

## Test replay and rebuild the cars

Run these from the repository root. The integration test starts a disposable loopback server, uses the existing cache or fetches real historical data, and closes the view. It never contacts the live account or a deployed API. Set `GODOT` to the editor executable for the Node test if it is outside your path.

```sh
godot --headless --path godot --script tests/motion.gd
node godot/tests/replay.mjs
npm test
```

The motion suite checks epoch invalidation, clock synchronization, interpolation, boundary corrections, telemetry freshness and gaps. Integration checks compare REST locations with streamed samples at four timestamps, exercise camera and driver changes, advance the clock at 1×, 10× and 60×, then reconnect with a fresh ticket.

The 10 shared team meshes and 20 individual paint maps are checked in. To refresh after editing the web model, install the canvas tool in a temporary directory and run the two offline converters.

```sh
work=$(mktemp -d)
mkdir "$work/geometry"
npm install --prefix "$work" @napi-rs/canvas@0.1.80
NODE_PATH="$work/node_modules" node godot/tools/cars.mjs "$work/geometry"
godot --headless --path godot --script tools/cars.gd -- "$work/geometry"
godot --headless --editor --path godot --import
```

## Optional macOS build

With matching Godot 4.8 export templates installed, run the following from the repository root.

```sh
mkdir -p godot/build
godot --headless --editor --path godot --import
godot --headless --path godot --export-release macOS build/Monaco-macOS.zip
```

The local arm64 test build uses ad hoc signing and has no Apple notarization. macOS may block downloaded copies. Running from the installed editor is the simplest review path. Keep exported applications out of Git. Engine and dependency notices are in [THIRD_PARTY.txt](THIRD_PARTY.txt).
