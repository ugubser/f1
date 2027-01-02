# Singapore Drive · Marina Bay 2024

**Drive 0.58.0 · 2024**   ·   [Compare the ten teams or select Equal cars](DRIVE.md#car-performance)

Choose [**Single Race**](DRIVE.md#single-race) in Start to select any of the 20 drivers and their car. Try Lando Norris from pole or Charles Leclerc from ninth. The grid includes Daniel Ricciardo in RB #3. Practice, Time Trial and Historical Challenge use Ferrari #16.

On Apple silicon, unzip the complete **F1-Drive** download and keep its contents together. For a paired Wi-Fi rim, open [Drive Singapore with SF1000.command](Drive%20Singapore%20with%20SF1000.command). For a joystick, keyboard or USB controls alone, use [Drive Singapore.command](Drive%20Singapore.command). The [wheel guide](DRIVE.md#ts-xw-on-mac) covers first connection, calibration and button assignments. Both shortcuts use your existing Drive settings.

From a checkout with Godot 4.8, run `godot --path godot -- --drive Singapore`. **F3** enters Drive from the Singapore tour or replay. In setup or while paused, click **Singapore** or press **[** or **]**. Confirm **End run?** only if you want to abandon an active run.

For a quick introduction, practise Anderson Bridge in the TV pod. Then start a three-lap Single Race race, plan a stop for lap 1 and look left as you approach the Flyer. Try the same run in the rain to see where light reflects off the water and how the braking points change.

## Solo practice

Press **P** in Solo setup and choose a section. Start with **Guided** steering, **Early** braking and **Smooth** power return. Centre the steering and release both pedals before pressing **Enter**. Accelerate during the countdown. On the Copilot, first move the throttle lever and return it to idle. The brake cuts power until released. **R** retries a section.

| Section | Turns | What to try |
| --- | --- | --- |
| Sheares | 1–3 | Leave room for the change of direction across the second apex. |
| Republic | 4–6 | Unwind out of Turn 5 onto Raffles Boulevard. |
| Stamford | 7–9 | Compare your braking point at the end of the long straight. |
| Anderson Bridge | 10–12 | Keep the car straight through the bridge opening. |
| Fullerton | 13–14 | Slow early for the hairpin and compare exit speeds. |
| Bayfront | 15–17 | Save room for the change of direction under the bridge. |
| Flyer | 18–19 | Stay on the main track for a clean run to the stripe. |

**C** switches chase and onboard. **Shift+C** toggles the TV pod. **I** changes mirrors and holding **Q** looks behind. Use **V** for the **Bridge**, **Hairpin** and **Flyer** viewpoints. The [camera slots](DRIVE.md#driver-views), section bests and lap records are separate for each circuit.

The [driving profile](art/singapore/course.json) uses the [Marina Bay survey](../blender/studies/SINGAPORE.md). Each of the 4,864 stations has its own left and right road edges and walls. Car contact uses the nose, sides and tail. Tyre positions determine when the whole car has left the track. Survey stations are local distances along the modelled line. Expect differences from a surveyed race circuit, particularly on corner exits.

## Night conditions

In **Single Race**, compare Dry with Rain, Showers, Storm and Fog. The latter changes visibility on a dry road. Watch the front tyres, the wet strip under the floodlights and the spray from traffic. Onboard and TV pod have lens droplets. Check the mirrors before changing lanes. If the frame rate is low, try **Balanced** or **Eco** with **G**.

The road shader uses the local water grid and a [map of 1,624 light banks](visuals/street_lights.gd) from the Blender trusses. Even when the lamps are above the camera, their highlights follow the wet road. Look for the break in the overhead lights at Anderson Bridge. These are approximations of light reflected by the water. The weather scenarios are local driving exercises. Replay and the historical challenges keep their own conditions.

## Time trial

**My best** works offline. The rolling approach starts at **185 km/h**. Timing starts at the stripe. Complete a clean lap, then race your own ghost using the same assists and gearbox setting. Press **Tab** at the result to compare the seven sections and **Enter** to practise one.

With the [replay API configured](README.md#try-it-on-a-mac), choose **Leclerc · Lap 46**. The [recorded reference](art/singapore/grand_prix.json) is **1:35.371**. The three sectors took **28.214**, **40.369** and **26.788** seconds. The ghost follows the session samples at 1×. The moving gap and the seven intermediate times are estimates. The timed sectors use the recorded splits. **L** shows or hides the ghost.

## Recorded GP

Choose **1**, **3** or **Full · 62 laps**. The game connects to the replay API for the 2024 Singapore Grand Prix, session 9606. You replace Leclerc in ninth place. Eight grid positions are ahead of the timing stripe. The first crossing from your grid box starts lap one. The 19 opponents follow the original race, including pit visits and retirements. **L** can show Leclerc as a separate reference without scoring him twice.

The grid comes from recorded fixes with estimated lateral placement. Nearby recorded cars can fade through you. Contact, strategy changes and player pit entry belong to Single Race. If the recorded feed runs out, the clock pauses until a fresh buffer is available. In the full race, a lapped player finishes at the first crossing after the winner. The results retain the [2024 classification](https://www.fia.com/events/fia-formula-one-world-championship/season-2024/singapore-grand-prix/race-classification) for comparison.

<a id="interactive"></a>

## Single Race

The full field runs locally, including overtaking, contact, tyres, pit service and race control. The [starting order and strategies](art/singapore/opponents.json) use the 2024 field. Rivals react to the current race. You still need to brake for traffic with Guided and Early enabled.

| Laps | Tyre wear | Suggested run |
| --- | --- | --- |
| 1 | 1× | Start from P9 with Club opponents. |
| 3 | 1× | Book a practice stop on lap 1 or 2. |
| 10 | 6.2× | Choose Medium → Hard and plan lap 4. In Showers, leave the plan open and use **B** to accept a pit suggestion. |
| 62 | 1× | Try the full strategy. The recorded Ferrari stopped on lap 36. |

On Standard or Strict, the 10- and 62-lap races require two dry compounds unless you use intermediates or wets. **T** cycles the next set. **P** calls or cancels a stop. Book before Bayfront to leave time for commitment. A late request moves to the next available lap.

1. Approach the **left** branch just before Turn 18. Keep applying throttle and let the lane guidance take over. The [event speed limit](https://www.fia.com/sites/default/files/decision-document/2024%20Singapore%20Grand%20Prix%20-%20Race%20Director%27s%20Event%20Notes.pdf#page=4) is **60 km/h** between the limiter lines.
2. The car pulls left to the Ferrari bay. Chase view shows the crew. Onboard shows the release light. Wait for green and leave the accelerator open to resume. The timing stripe is just **after** service. The [garage layout](https://www.fia.com/sites/default/files/decision-document/2024%20Singapore%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20Drawing%20and%20Red%20Zones.pdf#page=2) and the local model determine the team marks. Service times and release gaps are simulated.
3. Check the mirrors. Stay left as the limiter ends and traffic passes on the right. Steering returns between Turns 2 and 3. Give the cold tyres time to warm up.

## Verification

The [practice test](tests/monaco_drive.gd) checks all three street courses. Singapore covers every wall on both sides, resets, all 19 turns, all seven sections, rolling laps and switching circuits. Guided laps at 30, 60 and 144 Hz took **1:56.859** on Early and **1:39.248** on Light. These are repeatability checks with a centred input.

The [race test](tests/singapore_racing.gd) samples the car through all 763 pit points from three entry lines and checks clearance against the divider and the two exterior fences. The [rendered session](tests/singapore_session.gd) checks the lights, cameras, pit service, rain, spray, fog and cleanup when switching to a daytime venue. The [gearbox test](tests/drive_gears.gd) runs a ten-lap manual race with simulated paddles. SF1000 tests send to a loopback receiver.

All **15 full-distance Interactive races** completed on the exported game data, with all 20 cars classified each time. The matrix combines Club, Sport and GP with five weather presets. The test driver used Guided steering, Light corner braking for Sport and Early for Club and GP. It made one stop in the dry and three in Showers. The highest speed inside the regulated pit zone was 60.000 km/h across the matrix. The shorter races also tested a virtual safety car, a safety car, a red flag, a rolling restart and strategy changes.

The [recorded field test](tests/grand_prix_field.gd) scans 61,492 frames in bounded windows. It covered 1,170,756 opponent poses and 8,641 pit samples. Among 58,547 position comparisons, 57,588 matched exactly and 58,404 were within one place. Projection onto a shared line can differ from recorded order around close passes and pit exits. The [reconnection test](tests/grand_prix_transitions.gd) checks each of the 23 recorded stops, stream interruptions, the optional reference and retirement.

The [Recorded GP test](tests/grand_prix.gd) completed the one-lap, three-lap and full challenges at 1×. In the full run, the recorded winner completed 62 laps. The automated Ferrari took the flag at its next crossing, finishing P19 after 52 laps in **1:41:19.592**. The test checked that pausing held both clocks, that the original classification remained available and that restarting restored the grid. Returning to Solo cleared the field.

With the Singapore wheel shortcut, a simulated TS-XW completed a clean lap in 1:56.859. The test also checks a disconnected wheel, pedal priority and returning power. Separate Copilot tests switch circuits with the lever open, then check brake priority after an idle start. These are software input events.

The build uses Godot 4.8. Rendering was checked on Linux with Vulkan, including the data pack extracted from the Apple silicon ZIP. The app has an ad hoc signature and no Apple notarization. Metal performance, macOS permission prompts and the physical TS-XW, SF1000 and Copilot still require a Mac test of this version.

### Reproduce the checks

Run from the repository root. The data checks use the local historical cache and can require access to the historical provider on a fresh checkout. The driving tests use isolated local views. No subscription or live session is needed. Set `GODOT` to the Godot 4.8 executable if it is outside your path.

```sh
export GODOT="${GODOT:-godot}"
"$GODOT" --headless --editor --path godot --import
python3 godot/tools/singapore_limits.py --check  # NumPy, SciPy and Shapely
node godot/tools/singapore_race.mjs --check
"$GODOT" --headless --path godot --script tests/monaco_drive.gd -- --drive Singapore --matrix
"$GODOT" --headless --path godot --script tests/singapore_racing.gd
"$GODOT" --headless --path godot --script tests/singapore_racing.gd -- --matrix
"$GODOT" --path godot --script tests/singapore_session.gd -- --drive Singapore
"$GODOT" --headless --path godot --script tests/drive_wheel.gd -- --drive Singapore --wheel --sf1000
"$GODOT" --headless --path godot --script tests/sf1000.gd -- --drive Singapore --wheel --sf1000
"$GODOT" --headless --path godot --script tests/drive_stick.gd -- --drive Monza
"$GODOT" --headless --path godot --script tests/drive_gears.gd -- --drive Monaco --race --singapore
node godot/tests/grand_prix.mjs --singapore --trial
node godot/tests/grand_prix.mjs --singapore --field
node godot/tests/grand_prix.mjs --singapore --transitions
node godot/tests/grand_prix.mjs --singapore
```

For the longer checks, pace 0–2 means Club, Sport and GP. Weather 0–4 means Dry, Showers, Rain, Storm and Fog. The final command plays the historical race at real speed.

```sh
for pace in 0 1 2; do
    for weather in 0 1 2 3 4; do
        "$GODOT" --headless --path godot --script tests/singapore_racing.gd -- --full "$pace" --weather "$weather" || exit 1
    done
done
F1_GP_LAPS=62 node godot/tests/grand_prix.mjs --singapore
```
