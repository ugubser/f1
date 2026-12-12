# Monaco in Godot

This first review covers the 2024 Monte Carlo environment. The client opens above the Fairmont hairpin. Press **Space** for a continuous road-level inspection, or try **3** for Port Hercule and **4** for the tunnel. The camera tour takes about 137 seconds at 1×. It follows the Blender path at a steady inspection speed. No cars, session clock or network connection are involved yet.

## Try it on a Mac

Install the [standard Godot 4.8 editor](https://godotengine.org/download/archive/4.8-stable/) in Applications. From an existing checkout of the repository, run the following commands.

```sh
git fetch origin
git switch godot-ui
./godot/Run\ Monaco.command
```

You can also double-click **Run Monaco.command** in Finder or import [project.godot](project.godot) into Godot and press **Run Project**. The launcher accepts a `GODOT` environment variable pointing to a custom Godot executable. The packed scene is checked in. Blender, Node, API credentials and export templates are unnecessary for this review.

| Control | Action |
| --- | --- |
| 1–6, left or right arrows | Fairmont, Hôtel de Paris, Port Hercule, Galerie, Spélugues and the aerial view |
| Drag, Shift + drag | Orbit or pan |
| Pinch, two-finger scroll or wheel | Dolly in or out |
| W A S D, Q E, Shift | Fly, move down or up, increase speed |
| R | Return to the last preset |
| Space, T, drag the timeline | Play or pause the tour, cycle ½× / 1× / 2×, scrub |
| G or the quality button | Cycle Auto, Eco, Balanced and High |
| H, ?, Esc | Toggle the interface, open the control guide, restore the interface |

The minimap follows the camera. Manual camera input pauses the tour. Space returns to the last tour position. The timeline shows time at 1× throughout.

## What to review

Start in **Auto** with the window at its default size. Try the hairpin, harbour and aerial view, then switch to full screen and repeat. Use the FPS indicator to compare those views after a few seconds. The most useful feedback is the chip, display resolution, frame rate and a location where motion or geometry looks wrong. The free camera can pass through scenery.

The Mobile renderer targets Metal on macOS. Auto budgets roughly 1080p for the 3D scene while leaving controls sharp. It samples frame rate every 2.5 seconds and reduces resolution below 43 FPS, then recovers above 56 FPS. It can also drop 2× MSAA. Eco lowers the pixel budget, vegetation range and shadow distance. High allows a larger render target, 4× MSAA and distant vegetation. The 60 FPS cap is a target. Physical Mac performance and trackpad behaviour still need verification.

## Milestones

| Stage | Review checkpoint |
| --- | --- |
| G1 · Monaco environment | **Ready for review.** Compare six saved views with the [Blender study](../blender/monaco/README.md), fly freely and scrub the inspection tour. |
| G2 · Historical replay | Authenticate with the existing API, obtain a single-use stream ticket and render Monaco's field. Check play, pause, seek, reconnect and missing samples against the web client. |
| G3 · Driver cameras | Compare onboard, chase, trackside and overhead views at matching race timestamps. |
| G4 · Multiple views | Profile up to four synchronized windows on Apple silicon. |
| G5 · Scenery animation | Add local visual motion and check its cost and behaviour during pauses. |
| G6 · Las Vegas | Validate the same asset pipeline at night. |
| G7 · Browser companion | Verify synchronized control of a shared replay view from the browser. |
| G8 · Remaining tracks | Expand after the performance and alignment checks pass. |

The backend remains authoritative for race time, session state and coordinates. The native client will follow the same ticket, ACK, epoch, freshness and interpolation rules as the browser.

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

## Optional macOS build

With matching Godot 4.8 export templates installed, run the following from the repository root.

```sh
mkdir -p godot/build
godot --headless --editor --path godot --import
godot --headless --path godot --export-release macOS build/Monaco-macOS.zip
```

The local arm64 test build uses ad hoc signing and has no Apple notarization. macOS may block downloaded copies. Running from the installed editor is the simplest review path. Keep exported applications out of Git. Engine and dependency notices are in [THIRD_PARTY.txt](THIRD_PARTY.txt).
