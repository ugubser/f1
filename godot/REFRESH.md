# G51b · Circuit and car graphics

**Godot app 0.46.1 · 21 December 2026**

The revised artwork loads automatically in Tour, replay and Drive. It covers the 26 installed circuits, including the Shanghai 2026 survey and the two eras of the Hungaroring grandstand and Mexico City stadium. There are 41 team designs across 2023–2026, with 96 team, season and car-number combinations. Driving remains available at Monza.

## Try it

- **Drive** — Start [Drive Monza.command](Drive%20Monza.command) beside the unzipped app so the Mac joystick settings take effect. Confirm **0.46.1**. Press **V**, select **TV pod** and try **Boards**. Adjust field of view, height, forward offset and tilt. Return to **Your car** and press **V**. Use **Shift+C** while driving to switch back and forth. **C** keeps the existing chase and onboard controls. Hold **Q** for rear look or use **I** for the mirrors.
- **Replay** — Open the app directly. Use **O** for a historical race and choose a driver. Press **Shift+C** or select **TV pod** in **Cameras**. Use **V** for a split and **Tab** to change the active pane. Keep one on TV pod and the other on chase or broadcast. Each pane can have a different field of view. Switching the mount leaves the API's onboard mode and race clock intact.
- **Comparison** — Start [Review Visuals.command](Review%20Visuals.command) for the seven offline [reference runs](VISUALS.md). **A** shows Classic, **B** shows G51b and **Tab** switches between them at the displayed time. **F** jumps to the comparison frame. Try **2** for rain, **5** for tunnel lighting and **6** for Anderson Bridge.
- **All seasons** — Open the [circuit review](../blender/studies/reviews/index.html) directly from a checkout. The race images use saved camera instructions and real historical samples. The circuit image and inspection report use the matching survey. Earlier per-circuit studies retain their original comparisons.

For a quick tour, compare Monaco 2024 #16 at the hairpin with the same car under the tunnel lights. At Monza and Singapore, compare 2024 #4 with #81. Try the gap between the track and the rear wing in chase view, then watch the steering wheel and the inner front tyre rings from the TV pod. Use the [Interactive showers scenario](DRIVE.md#weather-at-monza) to see the rain, surface water and changing tread together.

## Review files

The local 0.46.1 build comes with separate review files. Open **G51b-Review.html** offline to drag the divider between two images of the same frame, browse all 96 cars and compare the seven reference runs. The page embeds its 930 images.

Choose **Circuits → Scenery** and use the location menu or keys **1–6** to visit the six surveyed viewpoints for each edition. In Mexico City and at the Hungaroring, choose **Compare years** to keep the same camera and G51b lighting on both sides of the divider. Try Mexico's stadium roof at **4** and the Hungaroring's pit straight at **1**. **Compare finishes** returns to Classic and G51b for the selected year.

For a short sample, play **G51b-Quicklook.mp4** (43 seconds). **G51b-Comparison.mp4** shows the transition from Classic to G51b. **G51b-Circuits.mp4** keeps the new view throughout. Both full films have 30 four-second chapters and a credit screen. They use the same [historical race windows](tools/refresh-cuts.json), including two visits to Monaco. The films are silent and use a fixed 50 frames per second. Playback speed does not measure how fast the app can draw a live frame.

## What carries across the catalogue

| Detail | How it works |
| --- | --- |
| Cockpit and front wheels | The [close model](visuals/cockpit.gd) replaces the original halo, visor, dashboard and mirror housings near the camera. The steering wheel follows the front axle. The guards follow suspension and steering without spinning with the tyre. The original exterior and all four wheel contacts stay in place. |
| Distance | The base car is the distant model, with a 55 m transition to the close shell and trim. Godot evaluates visibility per camera, including the mirrors. Cars sharing a chassis reuse the same cut mesh. Unknown entries keep the neutral model. |
| Team and year | [Original team artwork](tools/cockpit-art.mjs) uses the existing [catalogue](art/cars/catalog.json) and [helmet palette](art/cars/helmets.json). Each 2048 × 2048 sheet includes separate numbered panels for the seats. The three fitted 2024 sheets stay specific to Ferrari #16 in Monaco and McLaren #4 in Italy and Singapore. |
| Camera | The [TV pod](visuals/tv_pod.gd) uses the three reference fits and a common mount elsewhere. The remaining circuits use a 49° vertical field of view, 1.214 m height and 19.85° downward pitch. Replay maps this local viewpoint to the existing API onboard camera. |
| Road | A [table of road positions and bends](visuals/surface.gd) supplies the [asphalt shader](visuals/asphalt.gdshaderinc) with a decorative line and braking load. It reads the actual cross-section width, applies wear to tagged asphalt and leaves kerbs, boards and grid paint separate. The Shanghai 2026 timing survey uses 5,448 stations. Its shared physical asphalt still uses 5,375. |
| Lighting and planting | [Lighting](visuals/lighting.gd) keeps each venue's sky, sun, weather and twilight. [Foliage](visuals/foliage.gdshaderinc) shades leaves by orientation and clump. [Grass](visuals/verge.gdshader) keeps the local turf tint outside Monza. Local tunnel scattering requires Forward+ and Balanced or High. |
| Wet scenes | Interactive uses its existing water grid. In the supported São Paulo 2024 and Sepang 2026 historical races the authored water level also controls the paint and trim on seek and rewind. A dry race at the same circuit starts dry. |

The centre line and road wear are independent of replay interpolation and the optional estimated lines. Rubber marks, helmet movement and the steering wheel LEDs are visual cues. They cannot establish the exact trajectory, hand movement, engine RPM or helmet artwork of a real driver. Physical mirrors in Drive still use their own rear cameras. The small model inserts are painted.

The local [Monza panels, Monaco terraces and Singapore bridge](visuals/roadside.gd) use their surveyed positions. New buildings or changes to an event's signage still need a local reference and inspection. The existing [asset credits](THIRD_PARTY.txt) and [source footage notes](VISUALS.md#reference-shots) apply. The artwork uses original meshes and drawings with the project's existing textures. The app contains no embedded onboard footage.

## What was verified

Godot 4.8 on Linux with Vulkan Forward+ and an RTX 4090 rendered the review. Checks covered the arm64 binary, both command launchers and the game data extracted from the Apple silicon ZIP. Native Metal rendering and joystick input still need a Mac playtest.

- **Clean build.** A fresh import reproduced all 203 circuit captures and all 21 reference viewpoints from the Mac package byte for byte. Regenerating the cockpit art produced the same 44 sheets and identical vertex, index, colour, normal and UV data for all three meshes.
- **Circuit inspection.** Across 29 editions each of the onboard, TV pod and chase cameras covered 148,031 road stations. Pit, director, corner and preset views brought the total to 472,108 frames at 1280 × 720 on High. The [reports](../blender/studies/reviews/index.html) contain no image flags or wheel defects in 1,943,484 contact checks. The largest contact residual was 0.082 mm at Jeddah. This measures a wheel against the modelled road mesh. It does not measure real-world survey accuracy.
- **Replay.** The season check read 40,965,559 position samples in 93 races. Six early 2023 races still have no pit feed available in the reviewed dataset. Shanghai 2026 lacks opening positions and a separate pit trace. Its camera test seeks into the race before following a driver.
- **Season gallery.** Each race has two replay images captured at 2560 × 1440 and reduced to 1440 × 810. Checks covered all 279 race and camera selections, 260 ordered year comparisons, the 215 local images and all 29 inspection links.
- **Matched footage.** Both versions used the same TV pod placement for the comparison. All 6,000 pairs of camera poses and 121,400 visible car positions and orientations matched. The new build reproduced all 6,000 frames from the checkout byte for byte on the same GPU.
- **Four panes.** Eleven paused replay scenes covered four TV pods together, mixed camera types, driver changes, all four quality profiles, lens adjustments and expanding a single pane. The 946 checks included the API clock, saved settings and driver assignments.
- **Drive.** The camera test covered the TV pod, its four adjustments, rear look, mirrors and saved views. Weather, stops, traffic and the three-lap historical Grand Prix passed. Version 0.46.1 also waits for a pending replay view to close when quitting immediately after a restart. The existing 1.5 second shutdown limit still applies if the server stops responding.
- **Weather.** The rendered test passed 521 checks, including tyre changes, rain on the TV pod, the paint and cockpit coating, and a return to dry driving. All 36 captures matched the exported game data. The headless test checks water sampling and UVs. A graphics device is required to read the updated water texture.

## Frame times on the test workstation

The [offline study](tools/visual_reel.gd) ran twice against the 0.46.1 game data, once with Classic first at each location and once with G51b first. Each cell shows the range of those two measurements in milliseconds per frame. Both runs used High at 1920 × 1080 on the Linux RTX 4090. VSync and the frame cap were off. The timer includes scene updates and skips 20 warm-up frames after each cut. These runs exclude image capture, API streaming and video encoding.

| Location | Classic median | G51b median | Classic 95th percentile | G51b 95th percentile |
| --- | ---: | ---: | ---: | ---: |
| Rettifilo, dry | 12.23–12.50 | 12.10–12.95 | 15.18–15.42 | 14.70–15.75 |
| Rettifilo, wet | 11.91–12.07 | 12.02–13.12 | 14.65–15.60 | 15.31–15.68 |
| Serraglio | 20.61–21.44 | 20.48–21.61 | 25.18–25.68 | 23.96–25.55 |
| Fairmont | 6.54–6.58 | 6.98–7.09 | 8.07–9.48 | 8.33–8.94 |
| Monaco tunnel | 7.43–7.80 | 8.07–8.24 | 8.85–8.86 | 9.20–9.88 |
| Anderson Bridge | 7.70 | 7.70–7.93 | 14.13–14.26 | 13.63–14.89 |
| Singapore pit straight | 7.88–7.96 | 8.23–8.62 | 10.96–11.95 | 10.91–11.37 |

Across the 14 pairs the median change was +0.31 ms per frame. Serraglio had the longest frame times. Both finishes exceeded the 16.67 ms budget for 60 fps there. Apple silicon, four-pane replays and first-load shader compilation can give different results.

## Repeat the checks

Run from the repository root with Godot 4.8. The first three tests run headless. A graphics device adds texture readback, saves all 96 cockpit frames and checks the near and far models in two simultaneous panes.

```sh
godot --headless --editor --path godot --import
godot --headless --path godot --script tests/finishes.gd
godot --headless --path godot --script tests/cockpits.gd
godot --headless --path godot --script tests/view_cleanup.gd
work="$(mktemp -d)"
mkdir "$work/cars" "$work/pairs" "$work/drive" "$work/weather"
godot --path godot --script tests/finishes.gd
F1_GP_CAPTURE="$work/cars" godot --path godot --resolution 1600x900 --script tests/cockpits.gd
F1_GP_CAPTURE="$work/pairs" godot --path godot --resolution 1920x1080 \
  --script tests/visual_study.gd -- --visual-study
F1_GP_CAPTURE="$work/drive" godot --path godot --script tests/driver_views.gd -- --drive
F1_GP_CAPTURE="$work/weather" godot --path godot --script tests/weather_session.gd -- --drive
F1_TEST_SEASONS=1 node godot/tests/replay.mjs
F1_GP_LAPS=3 node godot/tests/grand_prix.mjs
node godot/tools/record.mjs 9590 "$work/lap" --driver 4 --lap 3 --camera pod --fps 50
```

To reproduce the first four seconds of the full films, run these commands with a fresh output folder. They render the G51b images before titles or transitions. Change the zero-based index and session number together to repeat another chapter.

```sh
node -p 'JSON.stringify(require("./godot/tools/refresh-cuts.json")[0])' > "$work/monza.json"
node godot/tools/record.mjs 9590 "$work/intro" --shotlist "$work/monza.json" --fps 50
```

Use the [G41 procedure](../blender/INSPECTION.md#compare-all-seasons) for the full calendar and [rebuild instructions](VISUALS.md#reproduce-the-review) after editing the cockpit art. The graphics check renders the full length of the survey in three driving views and checks pit, director, corner and preset views separately. Wheel contacts are counted once per edition across the survey's offsets. Image checks flag exposure, loss of detail, frozen frames and abrupt jumps. They cannot certify that a landmark matches a photograph.
