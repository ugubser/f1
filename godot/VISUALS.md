# G51a · Visual review

**G51a baseline · Godot 0.45.0 · 21 December 2026**

The G51a study was approved. In [0.46.0 and later](REFRESH.md), **A** shows Classic and **B** shows the shared G51b finish. The measurements, performance and original G51a companion files below document the 0.45.0 trial.

Open **[Review Visuals.command](Review%20Visuals.command)** beside the Mac app or in a checkout with Godot 4.8. Both views render locally. The normal [Drive launcher](Drive%20Monza.command) still starts the game with its joystick settings. No API, account or controller is needed for the review.

1. Press **F** to freeze at the 100 m boards and **Tab** to compare the same frame. **A** shows Classic and **B** shows G51b.
2. Press **2** to see rain at the same point. Press **1** to return to daylight. Check the braking markers from the **Drive** camera with **C**.
3. Try **4** in Drive for the Fairmont balconies, **5** for the tunnel exit and **6** for Anderson Bridge. Press **Space** for motion and **H** to hide the controls.
4. Use **G** to compare High and Balanced if the GPU struggles. This choice and the review camera stay local to this window. Exit with **Esc**.

| Control | Action |
|---|---|
| 1–7 or bracket keys | Select a run or move to its neighbour. Each loops at 1×. |
| Space, F | Play or pause, jump to the marked reference frame |
| Left, Right | Pause and step 20 ms. Hold Shift for 0.5 s. Drag the bar to scrub. |
| Tab, A, B | Toggle, select Classic, select G51b |
| C | TV pod, Drive, chase |
| H, F11, Esc | Hide or show the strip, toggle full screen, exit |

The companion **G51a-Review.html** works offline and includes all 21 paired views. Drag the divider, switch cameras or use **A**, **S**, **B** for current, split and trial. Only the reference links need a connection. **G51a-Comparison.mp4** puts the two renders side by side at real speed with seven chapters. Neither contains broadcast frames or audio.

## Reference shots

The source times below refer to the linked edits. The onscreen clock follows the 2024 edit. The rain pass reuses the dry path and clock. It is a controlled lighting comparison, so the older wet clip has a different timestamp, speed, cockpit and driving line.

| Run | Film time and public reference | What to look for |
|---|---|---|
| 1 · Monza, Rettifilo | [Norris, 2024](https://www.formula1.com/en/video/onboard-lando-norris-2024-pirelli-pole-position-award-lap-at-the-italian-grand-prix.1808919989852209304) · 0:09.60–0:19.20 · [still at 0:14](https://www.youtube.com/watch?v=pr1kXumP3dk&t=14s) | Cooler resurfaced asphalt. Paired 150 and 100 m signs. A single 50 on the left with a black panel opposite. |
| 2 · Monza, rain | [Hamilton, 2017](https://www.formula1.com/en/video/onboard-pole-position-lap-lewis-hamilton-italy-2017.6060954060001) · 0:04–0:12 · wet light at 0:09 | Reflected grey sky, darker tracks in the water, green intermediate stripes, tread, droplets and wheel spray. |
| 3 · Monza, Serraglio | [Norris, 2024](https://www.youtube.com/watch?v=pr1kXumP3dk&t=50s) · 0:50–1:01.60 · still at 0:56.50 | The white edge line, folded rails, dark recess under the old banking and return to daylight. |
| 4 · Monaco, Fairmont | [Leclerc, 2024](https://www.formula1.com/en/video/onboard-charles-leclercs-2024-pirelli-pole-position-award-lap-at-the-monaco-grand-prix.1800043316490664475) · 0:24.40–0:33.60 · [still at 0:29](https://www.youtube.com/watch?v=TmJFVfU1RuI&t=29s) | Pedestrian crossing, green markings, balcony fascias, blinds and planted edges. Check the front wheels and steering grip around the hairpin. |
| 5 · Monaco, tunnel | [Leclerc, 2024](https://www.youtube.com/watch?v=TmJFVfU1RuI&t=37s) · 0:37–0:45.80 · still at 0:43 | Amber light on the car, red harbour-side panels and daylight at the portal. The white line should remain visible. |
| 6 · Singapore, bridge | [Norris, 2024](https://www.formula1.com/en/video/onboard-lando-norriss-2024-pirelli-pole-position-award-lap-at-the-singapore-grand-prix.1810819547530088057) · 0:50.60–0:59.40 · [still at 0:56](https://www.youtube.com/watch?v=3fbDRMmLtbA&t=56s) | White trusses above the river, dark right-hand screen, overhead light on the halo, braking marks towards Turn 13. |
| 7 · Singapore, grid | [Norris, 2024](https://www.youtube.com/watch?v=3fbDRMmLtbA&t=84s) · 1:24–1:30.80 · still at 1:30.40 | Staggered grid marks, relative brightness of the straight and floodlight reflections. |

The [Fairmont photograph](https://www.senategrandprix.com/uploads/tickets/1/fairmont13.jpg) helped locate the projecting terraces. The [2024 Singapore photo report](https://www.straitstimes.com/multimedia/photos/in-pictures-singapore-airlines-singapore-grand-prix-2024-day-3) helped check the stagger and tyre marks at the grid. They are visual references only. Event signs and small architectural details vary between years.

## How the comparison works

- [Camera paths](benchmark/takes.gd) start from the station tables for [Monza](../blender/studies/output/Monza/reference.csv), [Monaco](../blender/monaco/output/reference.csv) and [Singapore](../blender/studies/output/Singapore/reference.csv). The 2024 lap clocks begin about 5.22, 5.20 and 1.54 seconds into those edits. I aligned the near-field landmarks by eye, interpolated station over time with continuous slopes, then adjusted lateral position for the filmed approach. These short paths are estimates for comparing artwork. They never enter the replay API, lap times or opponent logic.
- The TV pod uses the halo centre, mirrors, helmet and horizon as landmarks in a 16:9 image. The mounts below are fitted to the local meshes. **Drive** and **Chase** use the actual [driving rig](drive/driver_camera.gd) at factory settings. Chase damping is zero so a seek always returns to the same pose.
- [The viewer](benchmark/study.gd) plays one camera and clock. Each cut preserves car pose, perspective, near plane, exposure, time of day, weather and quality. The rain pass samples the [Interactive rain effects](drive/racing/weather_view.gd) at a fixed water state with one car. Speed, steering, helmet lean and LEDs illustrate movement. There is no simulated race, saved ghost or broadcast telemetry in these shots.
- [The trial](benchmark/finish.gd) swaps private meshes and material overrides. The [close-up kit](tools/cockpit.mjs) draws its own atlases, letterforms using local fonts, helmet motifs, mirror housings, instrument panel and grips. The wheel deflectors follow the existing suspension. The shot uses the 2024 McLaren #4 in Italy and Singapore and Ferrari #16 in Monaco. The mirror inserts suggest reflected bodywork. The normal Drive mirror viewports are separate.
- [Road paint and barriers](visuals/roadside.gd), [terraces](visuals/loggias.gd) and [lights](visuals/lighting.gd) attach to the existing circuit geometry. The asphalt shader uses the road UVs for rubber and world metres for aggregate. The tunnel has local scattering on Forward+. Overhead highlights approximate the light banks. None of these changes replace the shared Blender exports.

| TV pod | Local X, metres forward | Height in metres | Pitch down | Vertical FOV |
|---|---:|---:|---:|---:|
| Monza | −0.404 | 1.205 | 20.95° | 50.53° |
| Monaco | −0.536 | 1.217 | 18.80° | 46.62° |
| Singapore | −0.449 | 1.219 | 20.90° | 49.49° |

## What the measurements say

The table gives median 8-bit **R/G/B** values in a central road patch of each TV-pod still. The patch spans 37.5–62.1% of the image width and 19.1–30% of the height, measured from the top left. The source is a decoded video frame. A and B use the exported game assets. Different optics, grading, shadows and paint in the crop limit what colour alone can establish.

| Road patch | Source | A · Current | B · Trial |
|---|---:|---:|---:|
| Monza dry | 81/102/123 | 127/120/116 | 88/108/127 |
| Monza wet, different year | 143/157/160 | 127/133/140 | 150/157/165 |
| Serraglio | 132/131/129 | 136/129/123 | 128/129/127 |
| Fairmont | 101/109/138 | 114/110/109 | 90/104/132 |
| Tunnel | 83/84/48 | 71/57/42 | 89/88/55 |
| Anderson Bridge exit | 107/110/109 | 158/152/150 | 112/111/110 |
| Singapore grid | 142/144/146 | 151/149/150 | 144/149/153 |

The trial gets closer to the cooler Monza road and the much darker braking area in Singapore. Fairmont still looks a little dark and the Monaco tunnel runs a little bright. The real onboard also shows more fine variation, especially in the wet. The [G51b review](REFRESH.md) covers the shared finish and its limits.

## Validation

On Linux with Godot 4.8, the [in-engine test](tests/visual_study.gd) swept **3,227 poses** at 20 ms intervals, including the end of each path. It checked contact at all four wheel hubs, travel, orientation, keyboard shortcuts, loop boundaries, lighting, rain cleanup and repeatable seeks. The largest body rotation between samples was 2.12°. Every measured tyre contact was within 1 cm of the surveyed road.

With a GPU, the same test exercises the timeline and buttons, renders all seven runs in three views and checks the images after A → B → A. It passed **6,849 checks** at 1920 × 1080 and again at 1440 × 900. At 1080p, all 42 PNGs and the control panel from the exported data matched those from the checkout byte for byte on the same machine.

At 0:13.40 and 0:14.00 the trial's right-side 150 and 100 m signs measured 20 and 17 pixels high respectively from Drive at 1080p. Their sampled luminance ranges were 0.73 and 0.73 in the dry, 0.57 and 0.56 in rain on a scale from 0 to 1. This checks size and contrast. Use the video to judge whether there is time to read the numerals.

Frame intervals below are in milliseconds, measured during a single pass on a Linux RTX 4090 with Vulkan Forward+, High, 1920 × 1080, no frame limit or VSync. The tool skips 20 warm-up frames after each camera cut and excludes image readback and encoding. These are local frame delivery times and include the scene update. The recorded 50 fps video uses a fixed timestep even if a machine renders more slowly.

| Run | A median | B median | A 95th percentile | B 95th percentile |
|---|---:|---:|---:|---:|
| Monza dry | 14.37 | 13.41 | 17.84 | 17.11 |
| Monza rain | 11.68 | 11.51 | 14.51 | 13.84 |
| Serraglio | 21.06 | 21.00 | 24.45 | 23.91 |
| Fairmont | 6.80 | 6.97 | 8.40 | 8.56 |
| Tunnel | 7.88 | 8.24 | 9.08 | 9.16 |
| Anderson Bridge | 7.54 | 7.62 | 13.35 | 13.35 |
| Singapore grid | 7.92 | 7.77 | 10.64 | 11.09 |

Serraglio took the longest in both passes. The two versions were within 1 ms of each other at the median on every run. Camera cuts, first-load shader compilation and native Apple Metal performance need a separate hands-on check.

The macOS zip contains the arm64 executable, version 0.45.0 (build 450), and both executable launchers. The Linux engine loaded its exported resource pack. Both launchers passed an argument and startup check against that pack, and the review preserved a test profile. The Drive input, simulation, driver views, weather, 448-check Interactive weather session and city tests all passed. The Mac binary itself and the physical joystick were not exercised in this pass.

## Reproduce the review

Use Godot 4.8 from the repository root. The first two commands prepare the checkout and run the headless test. The other commands require a graphics device. Set the resolution to 1920 × 1080 for the original crop.

```sh
godot --headless --editor --path godot --import
godot --headless --path godot --script tests/visual_study.gd -- --visual-study
godot --path godot --resolution 1920x1080 -- --visual-study
work="$(mktemp -d)"
F1_GP_CAPTURE="$work" godot --path godot --resolution 1920x1080 \
  --script tests/visual_study.gd -- --visual-study
godot --path godot --disable-vsync --resolution 1920x1080 \
  --script tools/visual_reel.gd -- --visual-study --profile-study
```

Use the [recorder](tools/visual_reel.gd) to repeat the camera cuts or choose a fixed view. The first command writes the 14 original sequences, about 5 GB at 1080p. For one short example, use only the second command. Each pass requires a fresh output directory. The final command joins a pair at 50 fps with A on the left.

```sh
F1_GP_CAPTURE="$work" godot --path godot --disable-vsync --resolution 1920x1080 \
  --script tools/visual_reel.gd -- --visual-study
F1_GP_CAPTURE="$work/bridge" godot --path godot --disable-vsync --resolution 1920x1080 \
  --script tools/visual_reel.gd -- --visual-study --take=6 --rig=drive
ffmpeg -framerate 50 -i "$work/bridge/take06-A/%05d.jpg" \
  -framerate 50 -i "$work/bridge/take06-B/%05d.jpg" \
  -filter_complex '[0:v]scale=1280:720[a];[1:v]scale=1280:720[b];[a][b]hstack' \
  -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart "$work/bridge.mp4"
```

The game includes the finished artwork. Only regenerate it after changing the cockpit generator. Use the repository's pinned Three.js installation, the DejaVu fonts and an isolated drawing dependency. The generator writes three reference sheets and all team sheets. Keep the mesh output in its own cockpit directory to preserve the car catalogue.

```sh
npm ci
kit="$(mktemp -d)"
mkdir "$kit/mesh"
npm install --prefix "$kit" --no-audit --no-fund @napi-rs/canvas@0.1.80
NODE_PATH="$kit/node_modules" node godot/tools/cockpit.mjs "$kit/mesh"
godot --headless --path godot --script tools/cars.gd -- "$kit/mesh" res://art/cockpit
godot --headless --editor --path godot --import
```

## Decision for G51b

[G51b](REFRESH.md) applies the approved cockpit and surface work to the catalogue. The detailed braking signs, Fairmont ledges, tunnel lights and bridge screen remain local to their surveyed positions.
