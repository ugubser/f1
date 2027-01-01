# Baku Drive · Azerbaijan 2024

**Drive 0.57.0 · 2024**   ·   [Compare the ten teams or select Equal cars](DRIVE.md#car-performance)

Choose [**Single Race**](DRIVE.md#single-race) in Start to select any of the 20 drivers and their car. Try Oliver Bearman in Haas #50, or queue with Hamilton #44 and Ocon #31 in the pit lane. Wait for the release prompt before accelerating. Practice, Time Trial and Historical Challenge use Ferrari #16.

Unzip the Apple silicon download and keep the folder together. The app still has Monaco in its name. Use the shortcut for your controls to open **Baku** paused.

| Controls | Open |
| --- | --- |
| TS-XW with the original SF1000 over USB | [Drive Baku with SF1000 USB.command](Drive%20Baku%20with%20SF1000%20USB.command) |
| Paired SF1000 over Wi-Fi | [Drive Baku with SF1000.command](Drive%20Baku%20with%20SF1000.command) |
| T.A320 Copilot, keyboard, gamepad or wheel input only | [Drive Baku.command](Drive%20Baku.command) |

**The USB launcher can start calibration and the rim can rotate.** Secure the base, turn off Wi-Fi on the rim for USB, and stay clear of the wheel and pedals until all motion stops. Follow the [startup guide](TS-XW.txt) and [wheel manual](https://ts.thrustmaster.com/download/accessories/Manuals/TSXWRacer/TSXWRacer_User_Manual.pdf). Drive reuses your calibration, paddle assignments and [dashboard settings](sf1000/README.md#race-on-a-mac-with-usb). If the Mac has just woken up, follow the **Reconnect** prompt. The separate **Check Wheel** utility is for testing input.

From a checkout with Godot 4.8, run `godot --path godot -- --drive Baku` from the repository root. **F3** opens Drive from the Baku tour or replay. From another Drive circuit click **Baku** or use **[** and **]**. Switching during a run asks you to confirm **End run?**.

## Solo practice

Try **Practice → P → Castle** with **Guided** steering, **Early** corner braking and **Smooth** power return. Start in neutral with **Enter**, then accelerate during the countdown. You approach Turn 8 at 135 km/h. The road narrows beside the stone tower and rises through the next four turns. Use **Shift+C** to see the gap to the inside wall from the TV pod. Press **R** to retry or **P** to change section.

| Section | Turns | What to practise |
| --- | --- | --- |
| Azadlıq | 1–2 | Brake for the left at the end of the main straight. Look for cars rejoining from the pits. |
| Bülbül | 3–4 | Use the long approach to pick a braking point. Set up for the right turn that follows. |
| Sahil | 5–7 | Keep your speed through the chicane and slow down for the tight right onto the approach to the castle. |
| Castle | 8–12 | Avoid the inside wall at Turn 8 and leave room to turn right at the Double Gates. |
| Hillcrest | 13–15 | Build speed over the crest and brake early for the downhill left. |
| Azneft | 16–17 | Get a clean exit from the left onto the seafront. |
| Boulevard | 18–20 | Follow the sweep past the park and the section of track running the other way across the divider. |

**C** changes between chase and cockpit. **Q** looks back while held. **I** changes mirrors. **V** opens the [view controls](DRIVE.md#driver-views) with Castle, Downhill and Boulevard presets. Practice records, saved viewpoints and lap ghosts stay separate for each circuit.

The [course](art/baku/course.json) uses [the same city and elevation profile as the replay](../blender/studies/BAKU.md). Its 5,962 road stations follow Norris’s lap 42. Each side has its own road edge and wall clearance. The car body determines impacts and the four tyres determine track limits. There are 32 kerbs, 24 timing gates and 31 recovery points. The wall spacing at the tower tapers to [7.6 metres](https://www.youtube.com/watch?v=MAgRg4crMCI). The course gains over 25 metres from Turn 7 to the crest. The route, kerb sizes, wall positions and approaches are estimates based on the study and the timing feed.

## Old City and waterfront

Use **High** quality to see afternoon shadows from the railings, cornices and window frames. Look for the cut stone arches, lamps and flag above the Double Gates. In Tour, **2** frames the climb, **3** the gates and **5** the seafront. The [Blender scene](../blender/studies/baku_streets.py) includes the planting along the promenade and the open approaches to the piers.

In **Single Race**, repeat the climb in **Storm**. The wet road blends [512 views of the circuit](tools/baku_reflections.gd) according to the camera angle and the amount of water on the road. These reflections can include buildings behind the driver. They approximate the static city. Water depth, spray, moving tyre tracks and lens drops come from the local weather simulation. **G** changes quality. On the lightest profile the wet skyline remains available with fewer shadow cascades.

## Time trial

**My best** works offline. The rolling approach starts at **245 km/h**. You start the clock when you cross the line. Finish a clean lap to set your own ghost. Keep the gearbox and assists the same to compare runs. At the result, **Tab** compares the seven sections. Select one and press **Enter** to practise it.

For **Leclerc · Lap 44**, [configure access to the replay API](README.md#try-it-on-a-mac). The [recorded reference](art/baku/grand_prix.json) is **1:47.067** with splits of **38.405**, **43.521** and **25.141** seconds. See the [2024 fastest laps](https://www.formula1.com/en/results/2024/races/1245/azerbaijan/fastest-laps). The replay uses the original positions at 1×. **L** hides the reference while keeping the comparison. The running gap and section estimates use available position samples. The sector comparison uses the recorded splits.

## Recorded GP

Choose **1**, **3** or **Full · 51**. You take Leclerc’s place on pole in an independent replay of session **9598**. The grid box is beyond the timing stripe. The lights start the race and the first return to the stripe completes lap one. Press **L** to compare with Leclerc. He never counts twice.

The [starting grid](https://www.formula1.com/en/results/2024/races/1245/azerbaijan/starting-grid) has 18 cars on track. Hamilton (#44) and Ocon (#31) start in the pit lane. The [data check](tools/baku_race.mjs) verifies their positions and the 22 tyre services. Colapinto is in the #43 Williams and Bearman is in the #50 Haas.

There is no player contact in Recorded GP. Opponents follow the original positions and fade on overlap. Pause holds both clocks. If the stream loses sync, Drive waits for a fresh buffer. A lapped player finishes at the first crossing after the winner. The [actual race result](https://www.formula1.com/en/results/2024/races/1245/azerbaijan/race-result) stays separate from your result.

<a id="interactive"></a>

## Single Race

Race 19 local opponents with contact, overtaking, tyre wear and race control. The [starting order and planned stops](art/baku/opponents.json) come from 2024. The rivals then respond to you and to each other. Hamilton and Ocon start in separate positions along the pit exit. Their last stationary sample is **10.900 s** after the start. The local queue releases from that point and keeps the cars separated as they merge. Neither driver earns a lap or a tyre stop for the pit start.

| Laps | Wear | Suggested run |
| --- | --- | --- |
| 1 | 1× | Start on pole with Leclerc and defend into Turn 1. The aids slow you for corners. You brake for traffic. |
| 3 | 1× | Try Club pace and schedule a lap-one stop to see the crew. |
| 10 | 5.1× | Start on Medium and take Hard around lap 4. In Showers try **B** to accept a pit suggestion. |
| 51 | 1× | Try Leclerc’s recorded Medium to Hard change on lap 16 or plan a longer first stint. |

Standard and Strict rules require two different dry compounds over 10 or 51 laps unless you use intermediates or wets. Short dry races have no scheduled rival stops. In longer dry races a lapped rival can bring its mandatory stop forward if the leader has only three laps left.

**T** selects the next set. **P** books or cancels a stop. Call by Turn 20 to take the left fork on the pit straight. A late call moves to the next available lap. Stay on the throttle for the guided approach and [80 km/h limiter](https://www.fia.com/sites/default/files/decision-document/2024%20Azerbaijan%20Grand%20Prix%20-%20Infringement%20-%20Car%2022%20-%20Pit%20Lane%20Speeding.pdf#page=1). The brake still overrides power. The Ferrari crew works **before** you cross the timing stripe. Wait for green. Follow the lane inside Turn 1 and check for traffic on the right before the merge. You regain steering on the way to Turn 2.

## Verification

- Blender passed 219,140 geometry checks on the buildings, barriers, paving, fixtures and cameras. The final scene has 8,698 objects and 1,348,460 mesh faces. The route, pit, grid and replay camera coordinates match the previous Baku survey.
- Godot's full inspection covered 5,962 stations each in onboard, chase and TV-pod views, 824 pit samples, 96 director shots, 20 corners and 11 presets. It reported zero flagged frames and zero wheel defects in 77,544 contact checks.
- The exported data passed 18,211 [practice checks](tests/monaco_drive.gd). The same hands-off Guided and Early lap took **2:14.752** at 30, 60 and 144 Hz. The offline trial stored 4,044 samples over **2:14.759**. The [trial test](tests/time_trial.gd) also checks different assist settings, invalid laps, restart and saved ghosts across five circuits.
- The full [recorded field test](tests/grand_prix_field.gd) stepped through 57,274 frames and 1,076,809 car positions, including 7,117 in the pits. Of 53,846 comparisons with the supplied timing order, 53,163 matched exactly and 53,596 were within one place. The order can differ at close passes or pit transitions. The largest final crossing offset was 40.4 metres. The recorded lap supplied 6,358 of 6,358 sampled poses and time deltas. Stream recovery, older API responses and deliberately incorrect splits were tested separately.
- The [real-time replay test](tests/grand_prix.gd) finished all three challenge distances at 1×. In the 51-lap race the guided Ferrari was lapped and took the flag in P19 after 42 laps (1:34:17.942). The recorded result kept Piastri first (1:32:58.007) and Leclerc second (1:33:08.917). The two pit starters finished ninth and fifteenth. The private replay closed at the finish.
- All 60 [Interactive races](tests/baku_racing.gd) finished across four distances, three paces and five weather settings. Each run classified all 20 drivers. No driver was disqualified for missing a tyre change. Over 51 laps the automated driver made one stop in Dry, Fog and Rain, two in Storm and three in Showers. Peak speed inside the regulated lane was 80.000 km/h. Different inputs can change the outcome.
- The Apple silicon package uses the three native helpers built on the Mac Studio from the merged 0.51.8 sources. All three passed signature and checksum verification. The app, wheel checker and both SF1000 helpers target macOS 13.0 on arm64. The startup helper targets 11.0. The [packager](tools/package_mac.py) takes the SF1000 deployment target from the exported app. The game and checker are ad hoc signed, without Apple notarization. The exported game data ran in Godot 4.8 on Linux with Vulkan. The [session test](tests/baku_session.gd) passed 608 checks at each of 1280 × 800, 1470 × 956 and 1920 × 1080. Tests used a simulated wheel, a Copilot input fixture, a Wi-Fi loopback receiver and inert USB helpers. A physical Mac run is still needed for Metal rendering, startup and wake, real pedals, the SF1000 screen and forces.

### Reproduce the checks

Use the repository root with Godot 4.8 and Node.js 22 or later. The wall check requires NumPy, SciPy and Shapely. The recording checks use local historical data and can fetch it on first use. Each replay test starts its own authenticated server. No live login is needed.

```sh
export GODOT="${GODOT:-godot}"
"$GODOT" --headless --editor --path godot --import
python3 godot/tools/baku_limits.py --check
node godot/tools/baku_race.mjs --check
"$GODOT" --headless --path godot --script tests/monaco_drive.gd -- --drive Baku --matrix
"$GODOT" --headless --path godot --script tests/time_trial.gd -- --drive Baku
"$GODOT" --headless --path godot --script tests/baku_racing.gd
"$GODOT" --headless --path godot --script tests/baku_racing.gd -- --matrix
"$GODOT" --path godot --script tests/baku_session.gd -- --drive Baku
"$GODOT" --headless --path godot --script tests/drive_wheel.gd -- --drive Baku --wheel --sf1000
"$GODOT" --headless --path godot --script tests/sf1000.gd -- --drive Baku --sf1000
"$GODOT" --headless --path godot --script tests/sf1000_usb.gd -- --drive Monaco
"$GODOT" --headless --path godot --script tests/sf1000_race.gd -- --drive Baku
"$GODOT" --headless --path godot --script tests/drive_stick.gd -- --drive Monza
"$GODOT" --headless --path godot --script tests/drive_gears.gd -- --drive Monaco --race --baku
node godot/tests/grand_prix.mjs --baku --trial
node godot/tests/grand_prix.mjs --baku --trial --legacy
node godot/tests/grand_prix.mjs --baku --trial --mismatch
node godot/tests/grand_prix.mjs --baku --field
node godot/tests/grand_prix.mjs --baku --transitions
node godot/tests/grand_prix.mjs --baku
F1_GP_LAPS=3 node godot/tests/grand_prix.mjs --baku
```

For a quick strategy check, run a ten-lap race in changing weather. The test driver accepts tyre advice. The checks include all 20 classifications, the pit limiter, the merge and the number of tyre stops.

```sh
"$GODOT" --headless --path godot --script tests/baku_racing.gd -- --full 1 --weather 1 --laps 10
```

To reproduce the 60 Interactive races, vary the distance, pace and weather. The pace numbers select Club, Sport and GP. Weather follows the order Dry, Showers, Rain, Storm and Fog. Omitting `--laps` runs 51 laps. The recorded test at the end runs at real speed.

```sh
for laps in 1 3 10 51; do
    for pace in 0 1 2; do
        for weather in 0 1 2 3 4; do
            "$GODOT" --headless --path godot --script tests/baku_racing.gd -- \
                --full "$pace" --weather "$weather" --laps "$laps" || exit 1
        done
    done
done
F1_GP_LAPS=51 node godot/tests/grand_prix.mjs --baku
```

See [Rebuild Baku](../blender/INSPECTION.md#rebuild-baku) for the geometry, reflections and camera checks.
