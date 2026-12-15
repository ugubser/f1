# Drive at Monza

**G47 · Godot 0.38.0 · 15 December 2026.** Take Ferrari #16 around dry Monza in offline [solo practice](#first-lap) or race the [2024 Italian Grand Prix field](#italian-grand-prix). Entering Drive closes this client’s previous replay view. It leaves any shared live connection running. Your inputs and results stay on this machine.

## Italian Grand Prix

1. Plug in the flight stick and open [Drive Monza.command](Drive%20Monza.command) on the Mac. Keep the launcher beside the app. Check the device, steering, throttle and brake as described under [First lap](#first-lap). Select **Italian Grand Prix** at the top left. The game opens a private view on the [configured replay API](README.md#try-it-on-a-mac). It needs a network connection to that API and no F1 subscription.
2. Try **1 lap** first. **3 laps** gives you two more laps to compare pace. **Full · 53 laps** follows the entire event at 1× and takes about 75 minutes. All three start from P4. Return to idle, centre the grip, release the brake and choose **Start race** or press **Enter**.
3. Watch the gantry. Accelerate when all five red columns go dark. The first lap starts with the lights. It ends at the timing stripe before the grid. **C** changes between chase and onboard. **L** toggles the blue ghost of the original #16 once the cars start moving. **M** mutes your engine, the wind and nearby cars.
4. **Space** pauses both clocks. **R** returns you to a safe point and pauses the race. Resume in neutral. Recovery invalidates the lap and keeps elapsed time. **Shift+R** takes you back to the starting grid. Changing to **Solo practice**, **Race replay** or **Tour** leaves the current run.
5. The finish screen opens on **Your result**. Press **Tab** for the original field with Leclerc in #16. Short challenges show the recorded crossings for that lap. The full event shows the original classification. **Enter** returns to the grid.

**What the cars do.** The 19 opponents follow the historical recording, including pit visits and retirements. They cannot react to your line. Close overlaps fade and do not cause contact. The optional reference never takes a place, makes a sound or affects the flag. The tower shows approximate on-track progress and marks pit visits, finishers and retirements. The map uses the same projected road poses. A gap in the recording hides the affected car and suspends the estimated place.

**What counts.** For one or three laps, drive the selected distance. For the full event, complete 53 laps or cross the finish line after the first remaining rival has taken the flag. A slower driver may finish a lap or more down. You must pass the gates in order. The result reports recoveries, invalid laps and interruptions. This is a local comparison. The player pit lane is closed, tyre wear and compulsory stops are still pending and the game does not enforce sporting regulations.

**If the connection drops**, the game pauses and attempts to restore the same instant. Wait for the field, return the controls to neutral and press **Enter**. If an API error remains, choose **Retry recording**. You can always choose **Solo practice** offline. There is no save across application restarts.

## First lap

1. Plug the joystick into the Mac Studio. Open [Drive Monza.command](Drive%20Monza.command) from the checkout or next to the exported app. With a standard controller use the normal viewer and select **Drive** or press **F3**. You can also run `godot --path godot -- --drive` from the repository root. No server or sign-in is needed.
2. Check the device name and use **Switch** if needed. On the Mac Studio with the T.A320 Copilot, **Throttle lever** uses the measured preset unless you have a saved calibration. Move the lever once, return to the idle stop just above reverse, centre the grip and release the buttons. You should see **Twist A2 · Throttle A3 · Brake B6**. To remap a control or set up another device choose **Calibrate**. Twist fully left and release, then fully right and release. Move the lever all the way forward and back to idle. Finally press and release your brake button.
3. Test the bars before starting. With full throttle, twist both ways and press the brake. Steering should still work. Brake should cut throttle. If you prefer **Push forward**, select it and check or calibrate that profile separately. Pulling back gives no power. You can change the steering dead zone, steering response and brake ramp on this screen. Settings are saved locally per platform and controller in `user://viewer-drive.cfg`.
4. Return to idle, centre the grip and release the brake. Choose **Start driving** or press **Enter**. A short run down the straight takes you across the timing stripe. Gears are automatic. Look for the directional arrow, distance and suggested entry speed. Amber prepares you to brake. Red **BRAKE** means apply the brake. For the first chicane, slow to roughly 60 km/h and turn right, then left. The prompts are estimates. No steering or braking is applied for you.
5. Use **R** to return to the preceding safe point or **Shift+R** for another start. Recovering, leaving the road or going the wrong way invalidates the lap. A wider excursion pauses practice before the scenery. Return the controls to neutral to resume. Complete a full lap through the ordered gates to see your time.

| Control | Action |
| --- | --- |
| W / ↑, S / ↓, A / ←, D / → | Accelerate, brake, steer left or right with Keyboard selected |
| Enter or Space | Calibrate, start, pause, resume or recover according to the current screen |
| C / H / M | Switch chase and onboard, hide instruments, mute engine and wind |
| G / F11 | Cycle graphics quality or toggle full screen |
| Esc | Cancel calibration, pause while driving, or return from setup to the Monza tour |
| Race replay in setup | Open a new 2024 Monza replay through the configured API |

Losing focus or unplugging the selected joystick pauses driving and clears the car inputs. A reconnect never starts the car by itself. If you selected **Keyboard**, connecting a stick leaves that choice in place. Use **Switch** to change devices. If the Mac shows only Keyboard, close the viewer and use the flight-stick launcher. If idle is incorrectly reported on startup, move the lever once and return it to idle.

Both modes use the same automatic eight-speed gearbox, simplified grip, advisory corner speeds and recovery boundaries. The historical race was moved ahead of G44–G46. Detailed impacts, tyre strategy, weather, best times and interactive opponents remain future work. G42 remains reserved for native Apple silicon profiling.

## What to build and how to judge it

| Stage | Deliverable | Review |
| --- | --- | --- |
| G43 · First drive | **Implemented.** One Ferrari on dry Monza with controller calibration, automatic gears, throttle, braking, steering, an existing chase or onboard view and a reset. | Drive through the first chicane, recover from an overshoot and complete a timed lap offline. Check that twisting while accelerating works. |
| G44 · Time trial | Add a flying start, personal best, sector splits and a translucent, non-contact opponent from session 9590. | Cross the timing line to start the challenge. Compare each split with Ferrari #16 on lap 29. Store local records by layout, handling version and assist settings. |
| G45 · Handling | Add grip limits under simultaneous braking and steering, speed-dependent downforce, kerbs, runoff, track limits and collision barriers. | Try late braking at Rettifilo, cornering at Lesmo and a cut through Ascari. Check a legal lap, an invalid lap and a glancing barrier contact. |
| G46 · Driver views | Set the driver's eye position and field of view. Add rear look, mirrors and a stabilised chase camera. | Find braking boards, see a car in the mirrors and judge the kerbs. Save repeatable camera positions for the visual review. |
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

## How G43 works

- [Input](drive/controls.gd) samples only the selected device. [Calibration](drive/calibration.gd) measures the neutral position, both steering limits, accelerator travel and a button press and release. It rejects ambiguous or overlapping bindings. [Profiles](drive/bindings.gd) support reversed axes and asymmetric ranges. The digital brake ramps over 80–320 ms and takes priority over throttle.
- [The car](drive/car.gd) advances its world position and heading in fixed 1/120 s steps. Steering, speed, drag and the available lateral acceleration determine the path. [The Monza survey](drive/monza.gd) provides the four wheel heights and a continuous position along the main road. [The clock](drive/lap.gd) counts a forward crossing of the timing stripe and requires 14 ordered gates. Sector markers are approximate practice boundaries. The grid is a separate marking 269 stations later.
- [Session](drive/session.gd) owns the car, input, HUD, cameras and synthesized audio. It reuses [the native car art and wheel contact](replay/vehicle.gd). The session ends when the player leaves Drive. The historical API receives no player data.
- [Monza's Blender source](../blender/studies/monza.py) supplies the surveyed geometry. The native road has 5,761 main stations, 944 pit stations and 24,742 contact triangles. [The boundary baker](tools/drive_limits.py) checks that the landscape and native paths match, accounts for the pit divider and stores conservative wall clearance for each 10-station interval. After rebuilding the [Monza landscape](../blender/studies/MONZA.md), run `python3 godot/tools/drive_limits.py` with Python 3.10+ and inspect the diff to [drive.json](art/monza/drive.json).

## Verification

From the repository root, run the offline checks. The last two commands need a graphics driver. The optional movie records the automated test driver, which is excluded from the release build.

```sh
godot --headless --path godot --script tests/drive_inputs.gd
godot --headless --path godot --script tests/drive.gd
godot --headless --path godot --script tests/drive_session.gd
work=$(mktemp -d)
godot --path godot --script tests/drive_session.gd -- "$work"
godot --path godot --write-movie "$work/Monza.avi" --fixed-fps 30 --script tests/drive.gd -- --drive --film
```

The test driver sends steering, throttle and brake commands. It drove a **1:39.820** lap on the development machine. Replaying the inputs at 30, 60 and 120 frames per second must keep the same sector order, timing within one physics tick and position within 10 cm. This is a repeatability check. It gives no estimate of competitive pace. The integration test in [the native README](README.md#test-replay-and-rebuild-the-cars) also checks entry from historical and fixture live views, disposal of the player and restoration of the recorded field.

The separate Linux virtual joystick check exercised the exported game data through the graphical client. A temporary USB input device provided independent twist, forward travel, lever and brake signals. After calibration the test driver completed the same lap in **1:39.820** through the controller input path. It tested steering under power, braking with the lever still open, half throttle, forward-stick isolation and unplug while moving. A separate automated lap passed with digital steering, throttle and brake commands only. The [Mac hardware check](#mac-studio-joystick-test) supplied the separate physical measurements used in the input regression tests.

## How G47 works

- [The race clock](drive/race_clock.gd) checks the session, entrants, start, duration and speed. It switches the private view to 1×, waits for coverage and starts the recording after the countdown. The 120 Hz physics steps consume only covered time. A lost connection, stale buffer or unexpected timing change pauses play. Resume seeks to the last physics tick and waits for a fresh stream window. Once the last recorded car finishes, a trailing player can complete the lap locally.
- [The field](drive/opponents.gd) uses the existing WebSocket motion sampler, grid paint, pit survey, discontinuity filter and lateral estimates. Cars fade in the player's footprint and near the camera. Their synthesised sound follows direction and speed estimated from contiguous samples. The game reads no server cache files.
- [The scoreboard](drive/standings.gd) keeps two separate orders. During play, it estimates progress in road stations and maps pit progress onto the straight. Only the finish screen compares elapsed times. [The event table](art/monza/grand_prix.json) contains timing targets derived from OpenF1 laps and [session results](https://openf1.org/docs/#session-result) for session 9590. Run `node godot/tools/monza_race.mjs` to regenerate it. Positions, paints, tyres and driver details still come from the current recording and car art.
- Short challenges use the first or third lap’s start timestamp plus its duration, relative to the common standing start. Full-distance scoring uses the classified duration including time penalties. For a lapped rival without a classified duration, the game uses the last timed crossing to break a lap-count tie with the player. A retirement ranks behind finishers. At equal elapsed milliseconds the recording wins the tie. Changing the player’s time never modifies the original results.

### Test the Grand Prix

Run the first command offline. The other commands require the historical data, either already cached on the development server or available through OpenF1. The integration checks start a disposable loopback server with a random application token. They use the real historical recording and leave the configured service and F1 account untouched. Set `GODOT` to the Godot 4.8 executable if needed.

```sh
godot --headless --path godot --script tests/grand_prix_rules.gd
node godot/tools/monza_race.mjs --check
node godot/tests/grand_prix.mjs --field
node godot/tests/grand_prix.mjs --transitions
node godot/tests/grand_prix.mjs
F1_GP_LAPS=3 node godot/tests/grand_prix.mjs
F1_GP_LAPS=53 node godot/tests/grand_prix.mjs
F1_GP_PUSH=1 F1_GP_LAPS=53 node godot/tests/grand_prix.mjs
```

The fast `--field` check steps an isolated copy of the replay service through the entire race. It sends two-second windows directly to the Godot test over standard input. Every 100 ms the test projects all active cars, including the original #16. Every two seconds it checks the estimated running order and lap counts against recorded timing. It also checks the final crossing of each car. This test exercises the field without driving a player car.

The `--transitions` test drives the keyboard, pauses the lights, closes the socket and also stops reading an open socket until the buffer empties. It checks recovery after an unexpected seek and speed change, then verifies retirement, pit service, pit exit and the end of the recording.

The race test drives with steering, throttle and brake commands at 1×. Allow about 76 minutes for each full event. The conservative test driver exercises a lapped finish. `F1_GP_PUSH=1` exercises a leading finish with the same car physics. Both test drivers are excluded from the release. Use `F1_GP_CAPTURE="$(mktemp -d)"` on a machine with graphics to exercise the buttons and capture the grid, race and result screens. Set `F1_GP_PACK` to an exported PCK file to exercise the packaged game data.

### What we measured in 0.38.0

The packaged game data ran in Godot 4.8 on Linux. The field check found a pose for every active car at all 45,626 instants. Of 864,862 poses, 770 held the previous position across a discontinuity. A car can jump when the recording resumes, particularly at pit exit. Across 43,250 comparisons the estimated order matched the timing position exactly 98.3% of the time and came within one place 99.8% of the time. All twenty last crossings were within 37 m of the modelled stripe. Use the recorded times for close finishes.

The one-lap and three-lap challenges passed at 1×. In the full event the slower test driver took the flag in P19 after 46 valid laps. The faster driver finished first with 53 valid laps in a separate test using a stepped clock. The real-time repeat of that leading run stopped after lap 46, so its final seven laps remain unverified at 1×. Both real-time runs saw the two McLaren services and the retirement. The 92 transition checks passed locally and with 39–120 ms of added delay in each direction.

The Linux virtual joystick test used the Mac lever readings and checked twist under power, brake priority, reverse lockout, disconnect while moving and neutral resume. The Mac Studio hardware measurements above were taken before the Grand Prix build. The exported Mac app still needs a native play test.

## Follow-up work

- The current [API contract](../openapi.mjs) supplies positions, current laps and sector geometry. G44 needs a history-only way to request the selected lap's timing boundaries and splits. Use the server's lap records and the existing authenticated position stream. Expose comparisons as the player completes sectors. Preserve gaps, holds, retirements and original results. Never access the server cache directly from the game.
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
