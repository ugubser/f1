# Miami Drive · 2024

**Drive 0.57.0 · 2024**   ·   [Compare the ten teams or select Equal cars](DRIVE.md#car-performance)

Choose [**Single Race**](DRIVE.md#single-race) in Start to select any of the 20 drivers and their car. Try Lando Norris in McLaren #4 from P5. With ten laps, Mediums and Standard rules, select Hard and plan a lap-four stop. Practice, Time Trial and Historical Challenge use Ferrari #16.

For a first run, try **Practice → P → Turnpike**, then **Single Race → 3 laps → Club** with a stop on lap 1. Try the TV pod with **Shift+C**. These runs and **Time trial → My best** work offline.

Unzip the Apple silicon package and keep the folder together. The launcher opens Start with Miami selected. Your wheel, joystick and paddle settings carry over from the other circuits.

| Controls | Mac shortcut |
| --- | --- |
| TS-XW with the original SF1000 wired to the base | [Drive Miami with SF1000 USB.command](Drive%20Miami%20with%20SF1000%20USB.command) |
| Paired Wi-Fi dashboard | [Drive Miami with SF1000.command](Drive%20Miami%20with%20SF1000.command) |
| Copilot joystick, keyboard, gamepad or wheel input only | [Drive Miami.command](Drive%20Miami.command) |

**The wheel can turn during calibration.** Secure the base, stay clear of the rim and pedals and follow the [wheel instructions](TS-XW.txt) and [Thrustmaster manual](https://ts.thrustmaster.com/download/accessories/Manuals/TSXWRacer/TSXWRacer_User_Manual.pdf). Turn off the rim’s Wi-Fi for wired mode. The [F1 2020 protocol](https://f1-2020-telemetry.readthedocs.io/en/stable/telemetry-specification.html#track-ids) has no Miami code. The Wi-Fi sender uses the unknown value, so the track name may be blank.

From the repository root run `godot --path godot -- --drive Miami` with Godot 4.8. You can also press **F3** in a Miami tour or replay, or select **Miami** in Drive. Use **[** or **]** to step through the circuits. Switching during a run requires confirmation.

## Solo practice

Choose **Guided** steering, **Early** braking and **Smooth** power return while you learn the route. Release the pedals before starting. Press **P** to choose a section, **Enter** to launch and **R** to retry. The speeds below are the rolling starts for practice.

| Section | Turns | Entry | Cue |
| --- | --- | ---: | --- |
| Fountain | 1–3 | 255 km/h | Leave room for the left exit after the first right. Watch for the pit merge. |
| Marina | 4–6 | 265 km/h | Look through the fast left and right, then hold the long left beside the water. |
| Yacht Club | 7–8 | 175 km/h | Keep some steering in reserve as the second left tightens. |
| South Beach | 9–10 | 215 km/h | Use the long open bends to build speed for the run down to the Beach Club. |
| Beach Club | 11–12 | 280 km/h | Brake straight before the left, then rotate back towards the stage. |
| Turnpike | 13–16 | 135 km/h | Keep the first kerb low under the car. Straighten between the ramps before powering out of T16. |
| West Campus | 17–19 | 290 km/h | Slow for the hairpin. Watch for the right-hand pit fork after T18. |

Press **V** to frame the marina, Beach Club and Turnpike from a stationary car. **C** switches views and **Q** looks back. Camera bookmarks belong to Miami. The [Blender notes](../blender/studies/MIAMI.md#miami-drive--g57) cover the structures, their references and the limits of the reconstruction.

The [course](art/miami/course.json) follows 5,350 samples from Piastri’s lap 43, with 40 kerb strips and a separate 730-point pit road. Numbers on the driving model refer to this measured path. Actual racing lines vary. The sector gates are at samples 1,775 and 3,642, the median crossings from 940 quick laps clear of pit visits.

## Time trial

**My best** starts at 245 km/h on the stadium approach. Cross the stripe to start the clock. Complete a clean lap to save a local ghost. At the finish press **Tab** to compare the seven sections and **Enter** on a section to practise it.

For **Leclerc · Lap 56**, [connect the replay API](README.md#try-it-on-a-mac). The [2024 reference](https://www.formula1.com/en/results/2024/races/1234/miami/fastest-laps) is **1:31.084**. The three recorded sectors took 30.383, 35.017 and 25.684 seconds. Press **L** to hide the ghost while keeping the comparison. The running gap and practice splits use measured position samples. The official sector comparison comes from timing data.

## Recorded GP

Choose **1**, **3** or **Full · 57**. You replace Leclerc beside Verstappen on the [front row](https://www.formula1.com/en/results/2024/races/1234/miami/starting-grid). Your box is beyond the stripe. The lights start your clock and the next crossing completes lap one. **L** toggles Leclerc’s own run as a comparison. Only the other 19 drivers count as opponents.

This mode uses an independent, authenticated 1× replay. The other cars follow their actual samples, including 28 pit visits. They cannot collide with you. A lapped driver takes the flag on the next crossing after the winner. Compare against the [result](https://www.formula1.com/en/results/2024/races/1234/miami/race-result). The model preserves Sargeant’s retirement after 27 completed laps.

In session 9507 the winner has an empty lap 58 timing row. The API now confirms the winner’s completed distance before discarding an empty trailing row. A legacy server reporting 58 works only for the matching session and exact recording boundaries. Actual partial laps remain available. The game stores the [timing targets](art/miami/grand_prix.json) locally and obtains the positions from the API.

<a id="interactive"></a>

## Single Race

Race the local field with contact over **1, 3, 10 or 57 laps**. Club, Sport and GP set rival pace. Use Dry to learn the service route, Showers to practise a change of tyre and Storm to see spray and overpass reflections. The local weather, rivals and stewarding are simulation choices. See [Drive](DRIVE.md) for the controls and rules.

1. Set a lap-one stop in a three-lap race. Try Medium to Hard. You can also call for service with **P** before T17.
2. Follow the right fork after T18. The guided lane observes the [80 km/h limit](https://www.fia.com/sites/default/files/decision-document/2024%20Miami%20Grand%20Prix%20-%20Infringement%20-%20Car%2018%20-%20Pit%20Lane%20Speeding.pdf#page=1). The stripe is about 18 m before Ferrari’s box. The counter advances while you are still in the pit lane.
3. Watch the crew on the right. Follow the lane past T2 and check traffic to your left as you rejoin.

Longer dry races under Standard or Strict rules require two different dry compounds unless rain tyres are used. The [strategy data](art/miami/opponents.json) contains 27 tyre changes. The [stewards’ report for car 20](https://www.fia.com/sites/default/files/decision-document/2024%20Miami%20Grand%20Prix%20-%20Infringement%20-%20Car%2020%20-%20Entering%20pit%20lane%20under%20Safety%20Car%20conditions.pdf#page=1) and tyre ages distinguish Magnussen’s lap 31 penalty visit from a tyre change.

## Verification

Run from the project root. The first checks use Python with NumPy, Node 22+ and Godot 4.8. The recording checks use cached or public historical data. They start a private loopback server and test credentials without opening a live session. The windowed tests need a graphics driver.

```bash
export GODOT="${GODOT:-godot}"
python3 godot/tools/miami_limits.py --check
node godot/tools/miami_race.mjs --check
"$GODOT" --headless --path godot --script tests/monaco_drive.gd -- --drive Miami --matrix
"$GODOT" --headless --path godot --script tests/time_trial.gd -- --drive Miami
"$GODOT" --headless --path godot --script tests/miami_racing.gd
"$GODOT" --path godot --script tests/miami_session.gd -- --drive Miami
"$GODOT" --path godot --script tests/driver_views.gd -- --drive Miami
"$GODOT" --headless --path godot --script tests/drive_wheel.gd -- --drive Miami --wheel --sf1000
"$GODOT" --headless --path godot --script tests/sf1000.gd -- --drive Miami --sf1000
"$GODOT" --headless --path godot --script tests/sf1000_usb.gd -- --drive Monaco
"$GODOT" --headless --path godot --script tests/sf1000_race.gd -- --drive Miami
"$GODOT" --headless --path godot --script tests/drive_stick.gd -- --drive Monza
"$GODOT" --headless --path godot --script tests/drive_gears.gd -- --drive Monaco --race --miami
node godot/tests/grand_prix.mjs --miami --trial
node godot/tests/grand_prix.mjs --miami --trial --legacy
node godot/tests/grand_prix.mjs --miami --trial --mismatch
node godot/tests/grand_prix.mjs --miami --transitions
node godot/tests/grand_prix.mjs --miami --field
F1_GP_LAPS=3 node godot/tests/grand_prix.mjs --miami
F1_GP_LAPS=57 node godot/tests/grand_prix.mjs --miami
```

The field check reads all 55,266 time steps, covers all 20 final crossings and compares reconstructed order with position reports. It found 52,721 exact matches in 53,412 comparisons and 53,343 within one place. The 367 held poses are reported separately. The interactive checks cover 60 combinations of four distances, three rival paces and five weather settings.

```bash
for laps in 1 3 10 57; do
  for pace in 0 1 2; do
    for sky in 0 1 2 3 4; do
      "$GODOT" --headless --path godot --script tests/miami_racing.gd -- \
        --full "$pace" --weather "$sky" --laps "$laps" || exit 1
    done
  done
done
```

The exported game data was exercised with Godot 4.8 on Linux, including windowed Vulkan tests at 1280×800, 1470×956 and 1920×1080. The TS-XW and SF1000 checks used simulated input, captured USB reports and local receivers. The Apple silicon app still needs a physical wheel, display and Metal check. See the [preparation guide](DRIVE_PREPARATION.md) for the cross-circuit tests.
