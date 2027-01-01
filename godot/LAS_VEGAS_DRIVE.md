# Las Vegas Drive · The Strip 2024

**Drive 0.57.0 · 2024**   ·   [Compare the ten teams or select Equal cars](DRIVE.md#car-performance)

Choose [**Single Race**](DRIVE.md#single-race) in Start to select any of the 20 drivers and their car. Try George Russell from pole or Franco Colapinto from the pit lane. The RB lineup includes Liam Lawson. Practice, Time Trial and Historical Challenge use Ferrari #16.

On Apple silicon, unzip **F1-Drive** and keep the contents together. Open [Drive Las Vegas with SF1000.command](Drive%20Las%20Vegas%20with%20SF1000.command) for a paired Wi-Fi rim or [Drive Las Vegas.command](Drive%20Las%20Vegas.command) for the keyboard, Copilot or USB controls. The shortcuts reuse your existing settings. See the [wheel setup guide](DRIVE.md#ts-xw-on-mac) for calibration and the [rim guide](sf1000/README.md) for telemetry.

From a checkout, run `godot --path godot -- --drive Vegas` with Godot 4.8. Press **F3** from the Las Vegas tour or replay. From another Drive circuit, click **Las Vegas** in setup or use **[** and **]**. If a run is active, pause and confirm **End run?** to change circuit.

**First run** — Try **Practice → Choose corner → Sphere** from the TV pod. Next, start **Single Race** with three laps and Club pace. Plan a stop on lap one. Switch to chase for the pit crew and watch for traffic as you rejoin. Repeat in Storm to see the animated Sphere reflected in the road.

## Solo practice

Press **P** in Solo setup to choose a section. Try **Guided** steering, **Early** braking and **Smooth** power return. Centre the wheel and release both pedals before pressing **Enter**. On the Copilot, move the lever and bring it back to idle first. Accelerate during the countdown. Braking cuts the power until you release the brake. Press **R** to retry.

| Section | Turns | What to practise |
| --- | --- | --- |
| Grand Prix Plaza | 1–2 | Brake for the long left and watch the pit exit. |
| East Harmon | 3–4 | Settle the car through the change of direction before the long straight. |
| Koval | 5 | Judge the braking distance into the right-hander at Westchester. |
| Sphere | 6–9 | Keep space for the tight sequence onto Sands. |
| Sands | 10–12 | Get a clean exit from the left at the Palazzo. |
| The Strip | 13–16 | Build speed on the boulevard, then brake in a straight line for Harmon. |
| Pit straight | 17 | Stay on the racing surface past the left-hand pit fork. |

**C** switches chase and onboard, **Shift+C** toggles the TV pod, **I** changes mirrors and **Q** looks back while held. Use **V** for the Sphere, Strip and Harmon views. [Camera settings](DRIVE.md#driver-views), lap records and practice bests stay separate by circuit.

The [driving profile](art/vegas/course.json) uses the [Las Vegas model](../blender/studies/LASVEGAS.md). The profile follows the banked road mesh with separate road edges and wall distances at 6,155 positions. The car's body determines wall contact and its tyres determine track limits. There are 20 timing gates and 23 recovery points. Distances follow the modelled driving line. Wall positions, grid offsets and the fitted line are estimates. The [FIA circuit map](https://www.fia.com/sites/default/files/decision-document/2024%20Las%20Vegas%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%20and%20Red%20Zones.pdf#page=2) shows the race layout.

## Night conditions

Select Dry, Showers, Rain, Storm or Fog in **Single Race**. Fog affects visibility on a dry road. Onboard and TV pod add lens droplets in rain. Watch for spray behind the field, pools of light under bridges and the moving colours on the approach to the Sphere. Try **G** for Balanced or Eco if the frame rate drops.

The road uses the local water depth, 1,800 [light banks](visuals/street_lights.gd) and [256 panoramas](tools/vegas_reflections.gd) rendered from the road. Each panorama combines an image of the hotels and bridges with a second exposure that records which parts of the Sphere are visible. The [wet road](visuals/night_water.gdshaderinc) and [LED display](art/vegas/night.gdshader) share an animation clock. Pausing freezes both. The animation and weather scenarios are original simulations. Reflections approximate the skyline between capture locations.

## Time trial

**My best** works offline. Start the rolling approach at **205 km/h** and cross the stripe to begin timing. Complete a clean lap to set a ghost. Keep the same assists and gearbox to compare runs. At the result, press **Tab** to compare the seven sections and **Enter** to practise one.

With the [replay API configured](README.md#try-it-on-a-mac), choose **Leclerc · Lap 40**. The [recorded lap](art/vegas/grand_prix.json) takes **1:35.674**, split into **27.381**, **32.254** and **36.039** seconds. The ghost uses the 2024 session at 1×. The rolling gap and section times interpolate the position samples. Sector comparisons use the recorded splits. **L** toggles the reference car.

## Recorded GP

Choose **1**, **3** or **Full · 50 laps**. Drive opens a private replay of session 9644. You replace Leclerc in **P4**, ahead of the timing stripe. The race starts at lights out. Your first return to the stripe completes lap one. **L** shows Leclerc separately for comparison. He is only counted once.

The [final starting grid](https://www.fia.com/sites/default/files/decision-document/2024%20Las%20Vegas%20Grand%20Prix%20-%20Final%20Starting%20Grid.pdf#page=2) has 19 cars on the track. Franco Colapinto (#43) started in the pit lane. The location feed briefly places him on Sands. Drive waits for his first valid pit position **0.951 s** after the start. His opening lap has no recorded duration, so the start of lap two supplies that crossing. Ocon's lap 11 pit transit has no timed service. The [race data builder](tools/vegas_race.mjs) keeps it separate from the 38 tyre stops.

The 19 opponents follow their recorded race, including retirements. Nearby cars fade through you when paths overlap. If the recording loses sync, Drive pauses for a fresh buffer. In the full race, a lapped player finishes at the first crossing after the winner. The original [2024 classification](https://www.fia.com/events/fia-formula-one-world-championship/season-2024/las-vegas-grand-prix/race-classification) remains available alongside your result.

<a id="interactive"></a>

## Single Race

All 20 cars run locally with contact, overtaking, tyre wear, pit crews and race control. Rivals start from the [2024 grid and tyre data](art/vegas/opponents.json) and react to events. Colapinto waits at the pit release until **12.491 s**. His start costs no pit stop and earns no lap. The driving aids help with corners. You still need to brake for slower traffic.

| Laps | Tyre wear | Suggested run |
| --- | --- | --- |
| 1 | 1× | Try a standing start in P4 and defend into Turn 1. |
| 3 | 1× | Schedule a practice stop on lap 1 or 2. |
| 10 | 5× | Start Medium and switch to Hard around lap 4. In Showers, use **B** to accept a pit suggestion. |
| 50 | 1× | Try the full strategy. Leclerc stopped on laps 9 and 31 in the 2024 race. |

Under Standard or Strict rules, the 10- and 50-lap races require two different dry compounds unless you use intermediates or wets. **T** cycles the next set. **P** books or cancels a stop. Request it by Harmon to leave enough time. A late call moves to the next available lap.

1. Take the **left** fork before Turn 17. Maintain throttle and let lane guidance take over. AI rivals move toward pit entry before slowing. The [race pit limit](https://www.fia.com/sites/default/files/decision-document/2024%20Las%20Vegas%20Grand%20Prix%20-%20Infringement%20-%20Car%2014%20-%20Pit%20lane%20speeding.pdf#page=1) is **80 km/h** between the limiter lines.
2. You cross the stripe **before** the Ferrari box. On a lap-one stop the HUD reads lap two during service. Chase shows the crew, onboard shows the release light. Keep the throttle open to leave when released. Service times and release gaps are simulated.
3. Check the mirrors for cars passing on the right. Steering returns between Turns 2 and 3. Leave margin while the new tyres warm up.

The SF1000 receives speed, gear, revs, lap and pit information. The [F1 2020 protocol](https://f1-2020-telemetry.readthedocs.io/en/stable/telemetry-specification.html#track-ids) predates the circuit. Drive sends the unknown track value (−1) and the model length. The rim may show a blank venue name.

## Verification

The [practice matrix](tests/monaco_drive.gd) drives the lap at 30, 60 and 144 Hz. The [race tests](tests/vegas_racing.gd) cover pit launch, lane clearance, overtaking, weather, pit strategy, the virtual safety car, safety car, suspension and restart. The [rendered session](tests/vegas_session.gd) drives through the pit stop, the return to the track and wet conditions using the normal controls.

The [field test](tests/grand_prix_field.gd) advances a private service clock in two-second windows and samples the field every 100 ms. It checks positions, pit passages, retirements and the final order. The [transition test](tests/grand_prix_transitions.gd) covers the opening fixes, interruption handling, stops, transits, exits and the difference between recorded overlap and contact in Interactive.

### Results for 0.51.1

- The exported game data passed 18,698 practice checks. With Guided steering, Early braking and no steering input, the flying lap took 1:58.260 at all three frame rates. The seven sections covered all 17 turns.
- All 15 full-distance Interactive races classified all 20 cars. The test driver used Guided steering, Light corner braking for Sport and Early for Club and GP. Across all three paces it made one stop in Dry, Fog and Rain, two in Storm and three in Showers. The highest speed inside the regulated lane was 80.000 km/h. The stop counts describe the automated runs. Other strategies are possible.
- Rain and Storm exposed a pit-entry issue during testing. Rivals in this build start moving left up to 365 m before the fork if they have space. The [automated driver](tests/street_racing.gd) checks for slower traffic as passing zones end. A player still controls braking for traffic.
- The stepped recording checked 50,177 frames and 935,525 car positions. Of 46,785 position comparisons, 45,511 matched exactly and 46,621 were within one place. Samples can differ near the pit lane and in close battles. All 20 final crossings were detected. The largest offset from the stripe was 38 m. The time trial also passed the older API and mismatched timing checks.
- The [real-time Recorded GP test](tests/grand_prix.gd) completed the one-lap, three-lap and full challenges with 1× playback. In the full race Russell completed 50 laps in **1:22:05.969**. The automated Ferrari took the flag at its next crossing, finishing **P18 after 42 laps** with the game clock at **1:22:49.092**. Both clocks held during pause. There were no invalid laps or interruptions. Restart restored the starting order and exiting to Solo cleared the recorded field.
- A simulated TS-XW ran a 1:58.259 lap. The [gearbox test](tests/drive_gears.gd) covered automatic, assisted and manual shifting plus a ten-lap manual race with a tyre stop. The [Copilot test](tests/drive_stick.gd) checked changing circuits with the lever open. The [rim tests](tests/sf1000.gd) used a loopback receiver.
- The game data was extracted from the Apple silicon ZIP and tested with Godot 4.8 on Linux. Vulkan captures include the cockpit, TV pod, mirrors, pit crew, rain and return to a dry circuit. The app has an ad hoc signature and no Apple notarization. Mac performance, macOS permissions and the physical TS-XW, SF1000 and Copilot still need a Mac run of this version.

### Reproduce the checks

Run from the repository root with Godot 4.8 and Node.js 22 or later. The wall check uses Python with NumPy, SciPy and Shapely. Data checks read the local race cache and may contact the historical provider on first use. The replay tests create their own local servers. No live login is needed.

```sh
export GODOT="${GODOT:-godot}"
"$GODOT" --headless --editor --path godot --import
python3 godot/tools/vegas_limits.py --check
node godot/tools/vegas_race.mjs --check
"$GODOT" --headless --path godot --script tests/monaco_drive.gd -- --drive Vegas --matrix
"$GODOT" --headless --path godot --script tests/vegas_racing.gd
"$GODOT" --headless --path godot --script tests/vegas_racing.gd -- --matrix
"$GODOT" --path godot --script tests/vegas_session.gd -- --drive Vegas
"$GODOT" --headless --path godot --script tests/drive_wheel.gd -- --drive Vegas --wheel --sf1000
"$GODOT" --headless --path godot --script tests/sf1000.gd -- --drive Vegas --sf1000
"$GODOT" --headless --path godot --script tests/drive_stick.gd -- --drive Monza
"$GODOT" --headless --path godot --script tests/drive_gears.gd -- --drive Monaco --race --vegas
node godot/tests/grand_prix.mjs --vegas --trial
node godot/tests/grand_prix.mjs --vegas --trial --mismatch
node godot/tests/grand_prix.mjs --vegas --trial --legacy
node godot/tests/grand_prix.mjs --vegas --field
node godot/tests/grand_prix.mjs --vegas --transitions
node godot/tests/grand_prix.mjs --vegas
F1_GP_LAPS=3 node godot/tests/grand_prix.mjs --vegas
```

For full races, pace 0–2 selects Club, Sport or GP. Weather 0–4 selects Dry, Showers, Rain, Storm or Fog. The last command plays the recording at real speed.

```sh
for pace in 0 1 2; do
    for weather in 0 1 2 3 4; do
        "$GODOT" --headless --path godot --script tests/vegas_racing.gd -- --full "$pace" --weather "$weather" || exit 1
    done
done
F1_GP_LAPS=50 node godot/tests/grand_prix.mjs --vegas
```

After changing the Blender scene, run `"$GODOT" --path godot --script res://tools/vegas_reflections.gd` with a graphics driver to replace [skyline.png](art/vegas/skyline.png), then reimport the project. A normal build uses the checked-in atlas.
