# Drive at Monza

**Godot 0.40.0 · 17 December 2026**

Drive Ferrari #16 on dry Monza. Start with [Solo practice](#first-lap), chase a ghost in [Time trial](#time-trial) or take P4 on the [2024 Italian Grand Prix grid](#italian-grand-prix). All three use the same car, controls and driver aids. The player’s inputs, laps and results stay on this machine. Entering Drive releases this client’s previous replay view and leaves any shared live connection running.

## First lap

1. On the Mac Studio, plug in the Thrustmaster T.A320 Copilot. Open [Drive Monza.command](Drive%20Monza.command) in the unzipped folder beside the app. Look for **v0.40.0** and the joystick name. With a keyboard or standard gamepad you can also open **Drive** from Tour or Race with **F3**. Solo practice works offline.
2. Choose **Twist**, **Throttle lever**, **Guided**, **Early** and **Smooth**. Move the lever once, leave it at the idle stop just above reverse and centre the grip. The Mac preset uses **Steer A2 · Throttle A3 · Brake B6**. Your existing twist calibration takes priority. Use **Switch** if another device is selected.
3. Press **Enter** with the controls at rest. Advance the lever. With **Guided** the car follows the bends when the grip is centred. Twist to choose a different line. With **Early** the car slows for corners even if you leave the lever fully forward. You can practise one control at a time.
4. On the straight, **hold B6**. The green throttle bar drops to zero as the red brake bar rises. The lever percentage still shows what you are requesting. **Release B6** to restore power progressively to the lever’s current setting. Try moving the lever halfway back while braking. Move to idle at any time to cancel power.
5. Cross the timing stripe to begin a lap. The corner card shows direction, distance and an approximate speed. Amber **AUTO** means corner braking is active. With corner braking off, red **BRAKE** is your cue to slow down. The car shifts through eight gears automatically. **C** changes the camera, **Space** pauses, and **R** recovers the car.

### Driver aids

| Setting | Start here | Next step | Further control |
| --- | --- | --- | --- |
| Steering | **Guided** follows the road and lets you choose a line | **Stability** damps small heading errors and helps near the verge | **Off** gives you steering control through every bend |
| Corner braking | **Early** leaves room to adjust your line | **Light** slows later and carries more speed | **Off** leaves braking to you |
| Power return | **Smooth** takes about 0.65 s at full demand | **Gentle** takes about 1.05 s | **Quick** takes about 0.20 s |

The times are for a straight once brake pressure has cleared. Lifting reduces power immediately. When the car is using most of its grip to turn, power comes back more slowly. In a tight turn, Guided and corner braking can keep power down until the car is following the line you asked for. The aids never add throttle above your request. Brake priority and the reverse interlock are always active.

**To practise braking**, leave steering on Guided and switch corner braking off. **To practise steering**, keep Early braking and try Stability. The three aid choices lock during a time trial or timed corner. Restart from setup to change them.

### Controller setup

**Side to side** gives the stick’s horizontal movement its own calibration. The Mac preset suggests A0. Move the stick left and right and check the on-screen bars before driving. That axis has not been measured on the physical Mac stick. **Push forward** is a separate throttle option. Pulling back supplies no power.

Use **Calibrate** to measure the resting position, turn fully left then right with a return to centre each time, move the accelerator over its full forward range and back to idle, then press and release your brake button. Test all three together at full throttle. The dead zone, steering response, brake response (80–320 ms) and power return are saved per device. Each of the four steering and throttle combinations keeps its own bindings. Steering and braking help apply across devices. Settings live in `user://viewer-drive.cfg`.

Losing focus or unplugging the selected device pauses the car and clears power. Reconnecting never starts the car on its own. Resume with the steering centred, the accelerator idle and the brake released. If the device row shows only Keyboard on the Mac, close the viewer and reopen it through the flight-stick launcher.

| Control | Action |
| --- | --- |
| W / ↑, S / ↓, A / ←, D / → | Accelerate, brake, steer left or right. Hold W and use S like the brake button |
| Enter or Space | Calibrate, start, pause, resume or recover according to the current screen |
| V | Pause to adjust and save [driver views](#driver-views). Press V again to return to setup |
| Q / I | Hold Q for a rear look. Press I to cycle wide, split and off for the mirrors |
| C / H / M | Switch chase and onboard, hide instruments, mute driving sounds |
| R / Shift+R | Recover or start a new run. In Time trial both restart from setup |
| P | Choose a section in Solo setup, on corner results or after an invalid trial. Use ↑ / ↓ and Enter to select, Esc to go back |
| Tab | Review the seven sections after a time trial or switch classifications after a Grand Prix |
| L | Toggle the comparison ghost in Time trial or the Grand Prix |
| G / F11 | Cycle graphics quality or toggle full screen |
| Esc | Cancel calibration, pause while driving, or return from setup to the Monza tour |
| Race replay in setup | Open a new 2024 Monza replay through the configured API |

## Driver views

Press **V** in setup or while driving. The lap pauses. Choose **Onboard** to adjust eye height, forward position, tilt and vertical field of view. Choose **Chase** to adjust the lens, height, distance and stabilisation. Zero stabilisation locks the camera to the car. Use the plus and minus buttons or select a row with ↑ and ↓ and adjust with ← and →. **Reset camera** resets just that mount. **C** switches mounts during a run.

Choose **Boards** to check the 150 m sign, **T1–2** to see the chicane or **Ascari** to judge the kerbs. **Your car** returns to your paused position. **H** hides the interface for a still and brings it back. Save the position, heading, both camera settings and mirror choice in **A**, **B** or **C**. Use **Shift+1–3** to save and **1–3** to recall. A saved shot freezes only the framing. Traffic and time stay with your current run. Press **Done** or **V**, return to neutral and press **Enter** to drive from where you paused.

The wide mirror and split mirrors both reflect the rear view so a car to your left appears on your left. The split view leaves the start gantry visible at lights out. Press **I** to switch layout or turn mirrors off. Hold **Q** to turn the main camera around. With a calibrated stick, **Assign rear look** accepts an unused button on that device. The current brake and the Copilot reverse detent stay reserved. Camera settings live alongside the driving preferences and do not affect your lap records.

## Corner practice

1. In **Solo practice** press **P** or click **Choose corner**. Select **Rettifilo** for the first chicane. The green line shows the timed section, from the green dot to the white square. All seven sections work offline.
2. Try **Guided · Early · Smooth** first. Centre the stick, release B6 and return the lever to idle. Press **Enter**, then advance the lever during the countdown. Each attempt starts at the same speed and position. The upper left shows the time and remaining distance.
3. At the result press **Esc** for setup. Keep Guided steering, switch **Corner braking** to **Off** and start again. Leave the lever forward. **READY** means get ready to brake. Press **B6** on **BRAKE**, keep it down on **HOLD** and let go on **RELEASE**. With a keyboard, hold **W** and use **S** to brake. The prompts follow your configured brake button. Watch your line and adjust your speed if needed.
4. After the last bend a chequered marker shows how far you have to the finish. On a retry the upper left compares your time with your session best at the same point on the road. Minus is faster. At the finish, compare the brake point and speeds through the turn. A brake point of **124 m before** means 124 m before the first turn marker in the simulation, independent of the numbers on the roadside boards.
5. Return to neutral and press **R** to repeat immediately. With the throttle still open, **R** takes you to setup and waits for neutral. **Shift+R** always takes you to setup. Use **P** to change corners or **Full circuit** in setup to return to continuous laps.

The seven sections cover all eleven turns. Each session best belongs to one section and the current steering, corner braking and power return settings. Leaving Drive clears these practice records. Your saved lap and ghost are unaffected. Contact, track limits and wrong-way driving disqualify the attempt. A heavy impact ends it immediately.

## Time trial

Choose **Time trial → My best** for a completely offline challenge. Press **Enter** in neutral, then advance the lever during the three-second countdown. The car starts at 235 km/h. Timing begins at the stripe. Drive through all three sectors and cross the stripe again. Your first valid lap becomes your local ghost.

On the next run, the blue car follows your saved lap. The live gap compares passage times at matching points on the circuit. Negative is faster. The sector rows show each completed split and the finish panel compares all three sectors and the lap. Press **L** to hide the car while keeping the clocks. **Enter** returns to setup. **R** discards an unfinished attempt.

Choose **Leclerc · Lap 29** to compare with the real #16 from the 2024 race. This uses the [configured replay API](README.md#try-it-on-a-mac) at 1×. The reference is **1:23.229** with sectors of **27.336**, **28.301** and **27.592** seconds. Timing uses the recorded splits. The visible car and the running gap are approximate because the coordinates and the practice sector gates are approximate. When the reference finishes, you can finish your lap offline. A pause or interruption before then freezes both clocks until the recording is ready and you resume.

Each layout, handling revision and combination of steering help, corner braking and power return has a separate record. A faster valid lap against either reference can replace that record. Changing the ghost, camera or controller does not switch records if the aids stay the same. Records are local `.lap` files alongside the viewer preferences. A saved lap contains times and poses sampled at about 30 Hz.

### Review a lap

Press **Tab** after the finish. The review compares the time between each pair of practice markers with your prior best or Leclerc’s lap. The largest time loss is selected. Use **Enter** to open that section in offline practice or **Esc** to return to the result. On the first local lap the reference column stays blank. A new personal best still compares with the lap it replaced.

Leclerc’s corner times are estimates from his recorded track positions. A dash means either marker lacked timing coverage. These sections omit parts of the straights, so their times do not add up to the lap. The results screen uses the recorded lap and sector times. A rolling practice start can differ from the speed you carried into the same section on a full lap.

If the lap becomes invalid, **P** pauses the attempt and suggests the section where the first mistake occurred. Accepting a section leaves the time trial. Backing out keeps it paused. An invalid lap never contributes a corner time.

### What invalidates a lap

Keep at least one tyre touching the track edge and pass each gate in order. Driving completely outside the edge, going the wrong way, touching a barrier or recovering invalidates the lap. A glancing hit costs speed. A heavy impact or a long excursion stops the car. In Solo practice use **R** to return before the corner or **Shift+R** to start over. In Time trial restart from the flying approach. An invalid lap cannot overwrite a best.

Recorded cars and ghosts still pass through the player and fade when close. Only the barriers affect the car on contact. Responsive opponents are planned for G48.

## Italian Grand Prix

1. Plug in the flight stick and open [Drive Monza.command](Drive%20Monza.command) on the Mac. Keep the launcher beside the app. Check the device, steering, throttle and brake as described under [First lap](#first-lap). Select **Italian Grand Prix** at the top left. The game opens a private view on the [configured replay API](README.md#try-it-on-a-mac). It needs a network connection to that API and no F1 subscription.
2. Try **1 lap** first. **3 laps** gives you two more laps to compare pace. **Full · 53 laps** follows the entire event at 1× and takes about 75 minutes. All three start from P4. Return to idle, centre the grip, release the brake and choose **Start race** or press **Enter**.
3. Watch the gantry. Accelerate when all five red columns go dark. The first lap starts with the lights. It ends at the timing stripe before the grid. **C** changes between chase and onboard. **L** toggles the blue ghost of the original #16 once the cars start moving. **M** mutes your engine, the wind and nearby cars.
4. **Space** pauses both clocks. **R** returns you to a safe point and pauses the race. Resume in neutral. Recovery invalidates the lap and keeps elapsed time. **Shift+R** takes you back to the starting grid. Changing to **Solo practice**, **Race replay** or **Tour** leaves the current run.
5. The finish screen opens on **Your result**. Press **Tab** for the original field with Leclerc in #16. Short challenges show the recorded crossings for that lap. The full event shows the original classification. **Enter** returns to the grid.

**What the cars do.** The 19 opponents follow the historical recording, including pit visits and retirements. They cannot react to your line. Close overlaps fade and do not cause contact. The optional reference never takes a place, makes a sound or affects the flag. The tower shows approximate on-track progress and marks pit visits, finishers and retirements. The map uses the same projected road poses. A gap in the recording hides the affected car and suspends the estimated place.

**What counts.** For one or three laps, drive the selected distance. For the full event, complete 53 laps or cross the finish line after the first remaining rival has taken the flag. A slower driver may finish a lap or more down. You must pass the gates in order. The result reports recoveries, invalid laps and interruptions. This is a local comparison. The player pit lane is closed, tyre wear and compulsory stops are still pending and the game does not enforce sporting regulations.

**If the connection drops**, the game pauses and attempts to restore the same instant. Wait for the field, return the controls to neutral and press **Enter**. If an API error remains, choose **Retry recording**. You can always choose **Solo practice** offline. There is no save across application restarts.

## What to build and how to judge it

| Stage | Deliverable | Review |
| --- | --- | --- |
| G43 · First drive | **Implemented.** One Ferrari on dry Monza with controller calibration, automatic gears, throttle, braking, steering, an existing chase or onboard view and a reset. | Drive through the first chicane, recover from an overshoot and complete a timed lap offline. Check that twisting while accelerating works. |
| G44 · Time trial | **Implemented.** One flying lap with local bests, sectors, corner review and a choice of your ghost or Ferrari #16 from session 9590. | Cross the timing stripe. Compare your lap with Leclerc’s lap 29. Press Tab to find the section with the largest time loss. |
| G45 · Handling | **Implemented.** Shared tyre grip, downforce, kerbs, runoff, track limits, barriers, independent aids and timed corner practice. | Retry Rettifilo, change your braking point and compare exit speeds. Test the track limits at Ascari. |
| G46 · Driver views | **Implemented.** Adjust the onboard lens and eye position, look back, use wide or split mirrors and tune the stabilised chase camera. | Find braking boards, see a car in the mirrors and judge the kerbs. Save repeatable camera positions for the visual review. |
| G47 · Historical Grand Prix | **Implemented.** Take the #16 seat on the 2024 Monza grid. Race the remaining recorded field at its original pace, with an optional reference trace for the replaced driver. | Start with one player and 19 recorded opponents. Check the opening lap, a pit cycle, a pause and the finish. Compare with the original classification in a separate results view. |
| G48 · Interactive racing | Give simulated opponents a pace and pit strategy informed by the same event. They choose lines, yield, defend and respond to contact. | Run the start sequence, repeat a close pass in both modes and check the finish order. Recorded cars retain their trajectories. Simulated opponents can change theirs. Show which mode is active throughout. |
| G49 · Pit strategy and rules | Add wear, temperature, compound selection, pit entry, a speed limiter, service, race distance and penalties. Follow with flags, safety cars and restarts. | Finish races with legal and illegal compound histories. Check pit-speed violations, a wet race and a suspended finish. Label shortened races and accelerated wear as game settings. |
| G50 · Weather | Extend wet surfaces and spray to changing rain, fog, standing water, grip and a drying line. | Drive the same corner on slicks and intermediates as water accumulates and recedes. Check visibility from the cockpit and from behind another car. |
| G51a · Visual benchmark | Match a supplied reference from the finished driving cameras. Compare Monza in daylight, Monaco in dense streets and Singapore at night. | Show matched stills and short moving clips at the same speed, lens, exposure and weather. Review readability under braking as well as likeness. |
| G51b · Visual refresh | Apply approved shared materials, light, foliage and car changes across all 26 circuits and the car catalogue, then address local landmarks separately. | Re-run the [G41 inspections](../blender/INSPECTION.md#compare-all-seasons) and check driving views in every season-specific edition. |

The reference image can be collected at any time. Waiting for the driving view fixes the eye height, lens, speed and sightlines that determine whether a change helps the driver. A single still cannot establish the visibility of a braking marker at speed.

## Mac Studio joystick test

**Passed on 15 December 2026.** Two standalone Godot 4.8 probes on the Mac Studio measured a Thrustmaster T.A320 Copilot. Indices start at zero.

| Action | Measured input | Behaviour |
| --- | --- | --- |
| Turn left or right | Axis 2, −1.0 left to +1.0 right | Scale around the calibrated centre |
| Dedicated lever | Axis 3, decreasing to −1.0 at full throttle | Default accelerator, independent of forward travel |
| Push forward | Axis 1, −1.0 fully forward | Optional accelerator, ignore pullback |
| Brake | Button 6, pressed and released | Build pressure while held and cut throttle |
| Reverse stop | Axis 3 at +1.0 with button 16 held | Cut power, block resume and exclude the reverse switch from brake calibration |

With the lever fully open, both twist extremes, full forward travel and a brake press and release registered while axis 3 stayed at −1. Moving the lever alone caused no observed twist, forward or brake input. The physical test measured the control signals. Driving feel still needs evaluation in the game.

**Idle behaviour.** Initial idle averaged +0.6627, the first return +0.6640, the return from reverse +0.7492 and the final idle +0.7490. Observed idle extremes spanned +0.6627 to +0.7647 with up to 0.0314 peak-to-peak variation during one hold. The hand-estimated halfway position measured −0.0351. The precise point at which button 16 switches on was not measured.

The first build could reject a valid idle on resume or leave about 1.5% throttle when calibrated at the other stop. In 0.37.1 the matching Mac lever profile treats +0.63 through +0.80 as idle and −0.96 or lower as full power. These are software margins around the measured stops. The game reads the reverse switch separately. An assigned brake still cuts power immediately. Saved steering, brake and alternative axis assignments remain in effect. Push-forward mode and other controllers retain their own calibration.

Godot's default launch detected no controllers on this Mac. The successful test used [`SDL_JOYSTICK_IOKIT=1`](https://wiki.libsdl.org/SDL3/SDL_HINT_JOYSTICK_IOKIT), [`SDL_JOYSTICK_MFI=0`](https://wiki.libsdl.org/SDL3/SDL_HINT_JOYSTICK_MFI) and [`SDL_JOYSTICK_HIDAPI=0`](https://wiki.libsdl.org/SDL3/SDL_HINT_JOYSTICK_HIDAPI) for the Godot process only. Godot had no predefined mapping for this stick.

The flight-stick launcher applies these settings for a single launch. Its optional `--standard` flag skips them. Test the bars before driving. If **Start driving** remains disabled, release the buttons and move the lever forward out of reverse to the idle stop.

## How the car and time trial work

- [Input](drive/controls.gd) samples only the selected device. [Calibration](drive/calibration.gd) measures the neutral position, both steering limits, accelerator travel and a button press and release. It rejects ambiguous or overlapping bindings. [Profiles](drive/bindings.gd) support reversed axes and asymmetric ranges. The digital brake ramps over 80–320 ms and takes priority over throttle.
- [The car](drive/car.gd) advances its world position and heading in fixed 1/120 s steps. Steering, speed, drag and the available lateral acceleration determine the path. [The Monza survey](drive/monza.gd) provides the four wheel heights and a continuous position along the main road. [The clock](drive/lap.gd) counts a forward crossing of the timing stripe and requires 14 ordered gates. Sector markers are approximate practice boundaries. The grid is a separate marking 269 stations later.
- [Session](drive/session.gd) owns the car, input, HUD, cameras and synthesized audio. It reuses [the native car art and wheel contact](replay/vehicle.gd). The session ends when the player leaves Drive. The historical API receives no player data.
- [Monza's Blender source](../blender/studies/monza.py) supplies the surveyed geometry. The native road has 5,761 main stations, 944 pit stations and 24,742 contact triangles. [The boundary baker](tools/drive_limits.py) checks that the landscape and native paths match, accounts for the pit divider and stores two wall distances, paved runoff, gravel bands and kerb profiles along the full lap. After rebuilding the [Monza landscape](../blender/studies/MONZA.md), run `python3 godot/tools/drive_limits.py` with Python 3.10+ and inspect the diff to [drive.json](art/monza/drive.json).
- [Driver aids](drive/assistance.gd) derive a speed profile from changes of direction in the survey and work backwards from the bends to plan braking. Guided steering aims at a point ahead on the chosen line. The aids send steering and pedal commands through the same simulation as manual driving. They cannot move the car directly.
- [Tyre loads](drive/tyres.gd) share a simplified grip ellipse. Heavy braking opens the steering line, and hard acceleration under steering load can produce rear slip. Four wheel samples determine grip, rolling resistance and track limits. [Surface profiles](drive/surface.gd) and [road audio](drive/road_sound.gd) give kerbs, grass and gravel distinct responses. The contact test uses the outer corners of a body footprint against the two surveyed wall profiles. Pit entry and deep runoff still have recovery limits. The simulation models neither damage nor real tyre telemetry.
- [Time trials](drive/trial.gd) store only valid [local traces](drive/lap_trace.gd) of up to 20 minutes. The reference option opens its own authenticated view of session 9590. It verifies a completed lap via [lap timing](../docs/API.md#completed-lap-timing), then seeks back and starts the original position stream at the timing line with estimated offsets disabled. A v1 server without the timing capability uses the checked splits bundled for this single lap. A server advertising timing must return a matching result. No positions are bundled. The running comparison uses only the path covered by both cars and goes blank across unsupported gaps.
- [Brake cues](drive/brake_cue.gd) use the closing speed, brake response and distance to the turn. A turn change cannot cancel a fresh request before the driver reacts. A release cue includes time for the button response and pressure to fall. The prompts never change the car’s inputs. A sampled brake press that arrives between physics updates cuts power on that frame and reaches the next simulation step. Pause and reset clear it.
- [Corner practice](drive/corner_practice.gd) measures each metre on the 120 Hz simulation clock, including the fraction of the tick at the finish. Only the first forward crossing counts. Lap review uses the same station pairs in the player and reference traces. The driver gets no comparison across a missing crossing, and no historical motion is needed to retry offline.

## Verification

Run these checks from the repository root with Godot 4.8. The capture and movie commands require graphics. All test drivers and movie controls stay outside the exported app.

```sh
godot --headless --path godot --script tests/drive_inputs.gd
godot --headless --path godot --script tests/drive.gd
godot --headless --path godot --script tests/drive_session.gd
godot --headless --path godot --script tests/driver_views.gd -- --drive
godot --headless --path godot --script tests/drive_stick.gd -- --drive
godot --headless --path godot --script tests/handling.gd -- --extended --stress
godot --headless --path godot --script tests/corner_practice.gd -- --matrix --stress
godot --headless --path godot --script tests/time_trial.gd -- --drive
work=$(mktemp -d)
F1_GP_CAPTURE="$work" godot --path godot --script tests/driver_views.gd -- --drive
F1_GP_CAPTURE="$work" godot --path godot --script tests/time_trial.gd -- --drive
F1_GP_CAPTURE="$work" godot --path godot --script tests/drive_stick.gd -- --drive
godot --path godot --write-movie "$work/Corners.avi" --fixed-fps 60 --script tests/drive_stick.gd -- --drive --film-corners
godot --path godot --write-movie "$work/Monza.avi" --fixed-fps 60 --script tests/drive_stick.gd -- --drive --film
```

The [handling tests](tests/handling.gd) verify brake priority, power return on a straight and under cornering load, grip, wheel contact, track limits and both types of impact. `--extended` repeats laps across brake and power settings with varied frame rates. `--stress` adds 960 seeded laps with abrupt steering changes, irregular frame times, partial throttle and brake taps.

The manual test driver completed a lap in **1:39.950**. Replaying its inputs at 30, 60 and 120 frames per second must keep the same sector order, timing within one physics tick and position within 10 cm. The [input test](tests/drive_stick.gd) injects Godot joypad events using the measured Mac preset. It checks throttle, twist, braking, reverse, idle and disconnect through the running game. At Rettifilo it takes over from automatic braking, stops with the lever fully advanced, presses B6 again during power return and drives out of the chicane. It cannot test OS enumeration, the unmeasured side axis or how the controls feel on the Mac.

A centred stick at full throttle with Guided steering and Smooth power return set **1:40.753** on Early and **1:28.810** on Light from a flying start. These are repeatability checks for the simulated car. The [native replay tests](README.md#test-replay-and-rebuild-the-cars) also check entry from historical and fixture live views, disposal of the player and restoration of the recorded field.

## How G47 works

- [The race clock](drive/race_clock.gd) checks the session, entrants, start, duration and speed. It switches the private view to 1×, waits for coverage and starts the recording after the countdown. The 120 Hz physics steps consume only covered time. A lost connection, stale buffer or unexpected timing change pauses play. Resume seeks to the last physics tick and waits for a fresh stream window. Once the last recorded car finishes, a trailing player can complete the lap locally.
- [The field](drive/opponents.gd) uses the existing WebSocket motion sampler, grid paint, pit survey, discontinuity filter and lateral estimates. Cars fade in the player's footprint and near the camera. Their synthesised sound follows direction and speed estimated from contiguous samples. The game reads no server cache files.
- [The scoreboard](drive/standings.gd) keeps two separate orders. During play, it estimates progress in road stations and maps pit progress onto the straight. Only the finish screen compares elapsed times. [The event table](art/monza/grand_prix.json) contains timing targets derived from OpenF1 laps and [session results](https://openf1.org/docs/#session-result) for session 9590. Run `node godot/tools/monza_race.mjs` to regenerate it. Positions, paints, tyres and driver details still come from the current recording and car art.
- Short challenges use the first or third lap’s start timestamp plus its duration, relative to the common standing start. Full-distance scoring uses the classified duration including time penalties. For a lapped rival without a classified duration, the game uses the last timed crossing to break a lap-count tie with the player. A retirement ranks behind finishers. At equal elapsed milliseconds the recording wins the tie. Changing the player’s time never modifies the original results.

### Test the recorded challenges

Run the first command offline. The other commands require the historical data, either already cached on the development server or available through OpenF1. The integration checks start a disposable loopback server with a random application token. They use the real historical recording and leave the configured service and F1 account untouched. Set `GODOT` to the Godot 4.8 executable if needed.

```sh
godot --headless --path godot --script tests/grand_prix_rules.gd
node godot/tools/monza_race.mjs --check
node godot/tests/grand_prix.mjs --trial
node godot/tests/grand_prix.mjs --trial --legacy
node godot/tests/grand_prix.mjs --trial --mismatch
node godot/tests/grand_prix.mjs --field
node godot/tests/grand_prix.mjs --transitions
node godot/tests/grand_prix.mjs
F1_GP_LAPS=3 node godot/tests/grand_prix.mjs
F1_GP_GUIDED=1 F1_GP_LAPS=53 node godot/tests/grand_prix.mjs
F1_GP_PUSH=1 F1_GP_LAPS=53 node godot/tests/grand_prix.mjs
```

The `--trial` check hides and restores the ghost, drops the socket with the accelerator held, rejoins the same view in neutral and rewinds a partial lap. It then runs a full lap against #16, pauses both clocks, tests the finish after the reference disappears and switches back to the saved best. `--legacy` runs the recorded lap without the timing capability. `--mismatch` checks refusal of a discrepant sector total.

The fast `--field` check steps an isolated copy of the replay service through the entire race. It sends two-second windows directly to the Godot test over standard input. Every 100 ms the test projects all active cars, including the original #16. Every two seconds it checks the estimated running order and lap counts against recorded timing. It also checks the final crossing of each car. This test exercises the field without driving a player car.

The `--transitions` test drives the keyboard, pauses the lights, closes the socket and also stops reading an open socket until the buffer empties. It checks recovery after an unexpected seek and speed change, then verifies retirement, pit service, pit exit and the end of the recording.

The race test drives with steering, throttle and brake commands at 1×. Allow about 76 minutes for each full event. `F1_GP_GUIDED=1` exercises a lapped finish using the default assistance and a held accelerator. `F1_GP_PUSH=1` exercises a leading finish with the same car physics. Both test drivers are excluded from the release. Use `F1_GP_CAPTURE="$(mktemp -d)"` on a machine with graphics to exercise the buttons and capture the grid, race and result screens. Set `F1_GP_PACK` to an exported PCK file to exercise the packaged game data.

### Driver views in 0.40.0

The Vulkan run on the Linux workstation passed 304 checks on the camera sheet, input routing, framing and saved views. It compared the reflected pixels with the rear viewport and checked that a paused mirror stopped rendering. The Monza 2024 recording put 16 cars behind the P4 start in the mirror frustum. One complete Guided lap, a mid-lap pause, the results, restart and exit all passed. Joystick button routing here uses injected events. Physical rear look and Metal rendering on the Mac are unverified.

### What we measured in 0.39.1

The [corner tests](tests/corner_practice.gd) ran against the data from the Apple silicon export in Godot 4.8 on Linux. All seven sections finished at 30, 60, 120 and 144 frames per second with both Early and Light braking. Matching inputs gave identical times to the millisecond. With Guided steering, corner braking off and Smooth power return, an automated driver responding to the cues completed 240 valid laps across four frame rates, four button response settings and fifteen fixed reaction delays from 80 to 500 ms. This tests a repeatable driver on the centre line. A human driver can still miss a corner.

The corner stress test varied steering, lever position, manual brake presses and frame intervals over 1,008 rolling starts with Guided steering and Early or Light braking. Each run checked track limits, brake priority and the final comparison when a best was available.

Injected T.A320 inputs kept the lever fully forward and used B6 twice through Rettifilo. The retry moved the first brake point from 124 m to 119 m before the marker, changed exit speed from 185 to 182 km/h and reduced the time from 12.669 s to 12.530 s. A separate recorded trial provided both crossings for all seven sections on Leclerc’s lap 29. A physical Mac Studio play test of this version is still outstanding.

### What we measured in 0.39.0

The packaged game data ran in Godot 4.8 on Linux. The field check found a pose for every active car at all 45,626 instants. Of 864,862 poses, 770 held the previous position across a discontinuity. A car can jump when the recording resumes, particularly at pit exit. Across 43,250 comparisons the estimated order matched the timing position exactly 98.3% of the time and came within one place 99.8% of the time. All twenty last crossings were within 37 m of the modelled stripe. Use the recorded times for close finishes.

The packaged one-lap and three-lap challenges passed at 1×. The 92 transition checks passed locally and with 39–120 ms of added delay in each direction. The time trial against Leclerc ran with both the new API and a local copy of the previous release’s API (`f9b6e85`). Both worked with the same added delay. Changing a single millisecond in the server’s timing response blocked the challenge and left offline play available.

Two automated runs from source completed the full event at 1×. The test driver using manual steering and braking finished first after 53 valid laps. With Guided steering, Early braking and a held accelerator, the other driver took the flag in P19 after 45 valid laps. Both picked up Tsunoda’s retirement and both of Piastri’s pit stops. These runs check race scoring and synchronisation. The player still has no tyre wear or pit-stop requirement.

The packaged handling tests passed all 960 randomised laps, including repeated changes of steering direction at the chicanes. Injected joystick events using the Mac lever readings completed a lap in **1:41.617** with a manual brake press and line changes. The test covered the reverse interlock and unplugging the controller as power returned. These runs used Godot 4.8 on Linux. The exported Apple silicon app still needs a native play test with the physical stick.

## Follow-up work

- Extend the [wet surface renderer](replay/wet_surface.gd) through a separate weather input for Drive. Historical surface estimates stay tied to their own session. Tour and Drive can share time-of-day and weather controls without changing a recorded event.

## Historical feasibility check

The local Monza 2024 cache covered 20 entrants and 53 laps. A read-only Godot 4.8 check passed cached positions through the existing motion and road code at 60 samples per second with no lateral estimates. Ferrari #16's lap 29 had 320 recorded positions inside the lap and 4,994 sampled poses. None were missing, stale, held or outside the road lookup. Its three sector times were 27.336, 28.301 and 27.592 seconds, totalling **1:23.229**. Lap 33 was three milliseconds quicker, but the discontinuity filter held nine sampled poses.

The [Monza survey](../blender/studies/MONZA.md) places the grid front about 269 stations after the timing line. Use a flying approach for the time trial and a separate standing start for the Grand Prix. Across the four laps checked, the interpolated car crossed the model's timing line between 216 ms early and 93 ms late. Use recorded lap and sector times for the opponent's score. Do not move the recorded car to force the image to agree with the clock.

The full-field check covered each driver's race start through their last available lap timing, including the early retirement. It used 333,520 in-race location records to sample 5,189,126 poses. No sample was missing, stale or outside the road lookup. The existing filter held 4,570 poses at discontinuities (0.088%), with a longest hold of 31 frames, about half a second. The opening 90 seconds accounted for 156 holds in 108,000 poses. These are offline checks of recorded movement. Opponents can follow the recording as non-contact ghosts. Reacting to the player requires a separate simulation.

**First strategy challenge.** Ferrari #16 ran mediums for laps 1–15 and hards for laps 16–53. McLaren #81 stopped on laps 16 and 38. In G49, offer the player Ferrari's seat and a choice of running long or stopping twice. Compare the player's total time, pit loss and final gap to the recorded McLaren. Retain the one-stop Ferrari as a separate reference. The player should be able to change strategy without rewriting either driver's history.

**Scoring check.** The [FIA final classification](https://www.fia.com/sites/default/files/decision-document/2024%20Italian%20Grand%20Prix%20-%20Final%20Race%20Classification%20.pdf#page=2) gives #16 a time of 1:14:40.727 and #81 a gap of 2.664 s. The final recorded interval also shows 2.664 s. Adding the final lap durations to the feed's lap start timestamps gives a 2.582 s gap. Summing all the lap durations gives 2.778 s. Use the classified result for the post-race comparison. If the API lacks a verified result, label the comparison provisional. Keep the player's simulated finish order separate.

## Rules and expansion

Keep competition rules keyed by season and event. Under [2024 FIA Sporting Regulations, Article 30.5(m)](https://www.fia.com/sites/default/files/fia_2024_formula_1_sporting_regulations_-_issue_7_-_2024-07-31.pdf#page=37), a dry race requires two different dry specifications, including at least one nominated race specification, unless the driver used intermediates or wets. [Monza's 2024 event sheet](https://www.fia.com/sites/default/files/decision-document/2024%20Italian%20Grand%20Prix%20-%20Event%20Notes%20-%20Pirelli%20Preview.pdf#page=2) nominated C3 and C4 and also offered C5. A second set of the same compound alone fails the dry-race test. Check the exception for a suspension without restart separately. Apply [2026 Article B6.3.6](https://www.fia.com/system/files/documents/fia_2026_f1_regulations_-_section_b_sporting_-_iss_09_-_2026-10-01.pdf#page=59) to 2026 races. Preserve the recorded outcome in Race.

After Monza, qualify other circuits for Drive in small groups. Test a tight street course, a banked turn, a crossover, a night race and a wet venue before extending the checklist to the remaining tracks. Require verified start and finish gates, track limits, collision geometry and reset locations. Enable pit strategy only where the pit route and service area are usable. Tour and Race keep their existing coverage.
