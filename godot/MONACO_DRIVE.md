# Monaco Drive · G52

**Drive 0.57.0 · 2024**   ·   [Compare the ten teams or select Equal cars](DRIVE.md#car-performance)

Choose [**Single Race**](DRIVE.md#single-race) in Start to select any of the 20 drivers and their car. Try Charles Leclerc from pole or Oscar Piastri alongside him. The original 20-car grid is separate from the 16-car restart in Recorded GP. Practice, Time Trial and Historical Challenge use Ferrari #16.

On Apple silicon, extract the zip and keep the whole folder together. For the [TS-XW wheel with pedals](DRIVE.md#ts-xw-on-mac), read [TS-XW.txt](TS-XW.txt) before connecting the base and start with [Check Wheel.command](Check%20Wheel.command). For the T.A320 Copilot, open [Drive Monaco.command](Drive%20Monaco.command) with the joystick connected. This launcher enables the Mac joystick driver for that process. The app opened directly in Finder may miss the Copilot. Check the version above the car number.

For an already calibrated TS-XW, open **Drive with SF1000.command** to [pair the Wi-Fi display](sf1000/README.md). Choose **Gears → Assisted manual** to [assign your paddles](DRIVE.md#gearbox-and-paddles). Use the harbour straight to practise upshifts and let the car downshift into Sainte Dévote. The pit lane takes over gear changes until you merge.

**First run** — choose **Practice → P → Fairmont**. Leave **Guided · Early · Smooth** on. Move the throttle once, return it to idle above the reverse detent, centre the grip and press **Enter**. Advance the lever during the countdown. Twist to adjust the line. Hold **B6** to brake and cut power. Release it to restore the current lever setting. With a keyboard use **WASD** or the arrows.

| Mode | Starting point | Opponents | Network |
| --- | --- | --- | --- |
| Solo practice | Rolling approach or one of seven sections | None | Offline |
| Time trial | Flying lap | Your best or Leclerc’s lap 71 | Only for Leclerc |
| Recorded GP | Pole on the restart grid | 15 recorded cars, no contact | Replay API |
| Single Race | Your selected grid slot | 19 simulated rivals with contact | Offline |

## Switch circuits

**F3** opens Start at any of the six supported venues. Other venues open Monza. In setup or while paused, use the circuit tabs or press **[** or **]**. Repeat the selection at **End run?** to abandon a run. Resume to keep it.

Calibration, driver aids and the active camera carry across. Saved camera slots and personal bests belong to each circuit. Switching from Single Race gives you a fresh grid. Time trial opens on your local best. Switching from Recorded GP closes the recording and returns to Solo. Only an explicit choice of a recorded challenge opens another private view.

## Practice

The front row starts before the timing line. Crossing it at the launch starts the first sector. The lap counter advances only after the full route. The clock includes the launch.

| Section | Turns | What to try |
| --- | --- | --- |
| Sainte Dévote | 1 | Look past the inside wall towards the climb. |
| Casino | 2–4 | Change direction over the crest. |
| Fairmont | 5–6 | Let Guided steer through the hairpin, then add a little twist. |
| Portier | 7–8 | Accelerate as the street opens towards the tunnel. |
| Tunnel & chicane | 9–11 | Try Light braking and compare the approach to Nouvelle. |
| Swimming Pool | 12–16 | Use the TV pod to judge the gaps at the kerbs. |
| La Rascasse | 17–19 | Follow the final right-handers past the pit entry. |

**P** opens the section picker in Solo setup. **R** retries a section or recovers the car on a full lap. Recovery invalidates that lap. **Space** pauses. **C** changes the camera, **Shift+C** selects the TV pod, **Q** looks back and **V** opens [Driver views](DRIVE.md#driver-views).

## Time trial

Choose **My best** and complete a clean flying lap. The approach starts at 145 km/h. Try it again with the same aids to see your ghost. **L** hides the ghost without hiding the comparison. **Tab** at the finish opens the section review.

With the [replay API](README.md#try-it-on-a-mac), select **Leclerc · Lap 71**. The recorded time is **1:15.162**. The sectors took 19.719, 35.501 and 19.942 seconds. The time comes from the recording. The running gap and the car’s location between samples are approximate. A server that reports different splits blocks the challenge.

## Recorded GP

Choose **1**, **3** or **Full · 76**. Start in neutral and accelerate at lights out. **L** toggles the recorded Ferrari. **Tab** at the finish compares your result with the recording.

[The race resumed with 76 laps remaining](https://www.formula1.com/en/latest/article/leclerc-clinches-long-awaited-home-win-in-monaco-ahead-of-piastri-and-sainz.4EmeQeb2P27aS8yGIVMOEO). The playable recording starts with lap 3. It skips the opening accident and red flag. Of the 16 returning cars you replace #16, on Hard tyres. The full historical results retain all 20 original entrants, including the four withdrawals. The official elapsed time includes the suspension. The challenge clock starts at the restart.

The field follows recorded positions, timing and [seven subsequent pit visits](https://press.pirelli.com/all-the-2024-season-stats-from-the-earth-to-the-moon-almost-with-formula-1s-pirelli-tyres/). The **Estimated lines** label means the server estimates sideways placement, including the staggered restart grid. Older servers can show a narrower grid. Your car cannot hit the recording or make a pit stop.

The short challenges run for the selected distance. In the full race a lapped player finishes at the next crossing after the leader. Losing the stream pauses both clocks.

<a id="interactive"></a>

## Single Race

Try **10 laps → Club → Standard → Medium → Hard → Plan lap 4**. Watch the mirrors. Guided and Early help with bends, and you still need to brake for traffic. The rivals queue through the hairpin and look for passing room on the straights. If you catch a slower car at the tunnel entrance, hold **B6** until you have room. A quick tap can still leave you close enough to hit it.

- **1 or 3 laps** use normal wear. Try a stop on lap 1 of a three-lap race.
- **10 laps** compress tyre wear by 7.8×. **Full** runs 78 laps at normal wear. On Standard or Strict use two different slick compounds unless you use intermediates or wets. Rain alone does not waive the rule. See [race rules](DRIVE.md#race-rules-and-penalties).
- **P** calls or cancels a stop before commitment. **T** selects the next set. Keep the throttle open to reach the garage and leave after release. The car steers through the lane, applies the [60 km/h event limit](https://www.fia.com/sites/default/files/decision-document/2024%20Monaco%20Grand%20Prix%20-%20Infringement%20-%20Car%2018%20-%20Pit%20Lane%20Speeding.pdf#page=1), stops on the left, crosses the timing line after service and rejoins beyond Sainte Dévote.
- Try **Showers** and accept a tyre call with **B**, or select **Rain** to compare Portier, the dry tunnel and its wet exit. **Storm** can suspend the race. The [flag drills](DRIVE.md#flags-and-restarts) also work here.
- If a yellow or red flag appears in a bend, automatic braking leaves grip for steering. Under red the car comes to a stop before the race clock freezes. You can always brake harder with **B6**. Give slower cars room through Fairmont, especially when lapping them.

## Verification

The [Monaco profile](art/monaco/course.json) uses 3,277 road stations, 19 gates, 16 recovery points and 672 pit samples. These are indices in the model. The [pit route](drive/pit_path.gd) measures travel along the lane separately from progress along the race lap. Its timing crossing is the intersection with the start-line plane. The safety car, limiter and contact solver share the route.

The [data builder](tools/monaco_race.mjs) checks OpenF1 session 9523. The restart anchor is the last stationary pole-car sample at 13:47:04.470 UTC on 26 May 2024. It estimates lights out to the resolution of the feed. The [recorded targets](art/monaco/grand_prix.json) store timings and results. Driver positions still come from the authenticated historical view. No missing positions are filled in.

The [Interactive grid](art/monaco/opponents.json) uses the original starting order and opening compounds. Classic seasons retain the older pace estimates, including fallbacks for the four drivers without usable race laps. Their participation, the AI strategies, garage positions, stop lengths and weather are game choices. Barriers, sector locations and pit control lines are approximations tied to the model.

### What we measured

Godot 4.8 ran the exported game data on Linux. The controller tests replayed the [measured Mac Studio inputs](DRIVE.md#mac-studio-joystick-test). The owner confirmed the [TS-XW wheel setup](DRIVE.md#ts-xw-on-mac) worked on the M3 MacBook Air with 0.48.0. The physical Copilot and Metal performance on this build have no separate measurements.

- A centred stick at full throttle with Guided steering took **1:38.947** on Early and **1:22.927** on Light. Both times repeated at 30, 60 and 144 Hz. The slowest speeds through Fairmont were 35.0 and 44.7 km/h.
- The [field check](tests/grand_prix_field.gd) scanned 60,230 frames. All 16 returning cars reached the finish. Of 47,861 position comparisons with the timing feed, 47,541 agreed exactly and 47,851 agreed within one place. Live rankings use projected road progress. Finish times come from the recorded lap crossings.
- In the full [normal-speed recording test](tests/grand_prix.gd) the leader completed 76 laps from the restart. The lapped test driver took the flag at the next crossing, **P16 after 61 laps in 1:40:39.042**. The original 78-lap classification stayed separate and leaving the event closed the private view.
- All **15 full-distance Interactive races** reached classification for 20 cars, across three rival paces and five weather settings. The test driver used Guided steering with Light braking for Sport and Early braking for Club and GP. The runs included 29 player stops. Peak speed in the regulated part of the pit lane was 60.0 km/h.
- We tested five grip levels at 61 places in the tunnel bend. All **305 yellow flags** let the car continue clear of the wall. All **305 red flags** brought it to a stop clear of the wall. The [race tests](tests/monaco_racing.gd) also check the brake button, pit limiter and emergency braking for a blocked lane. The test driver brakes for traffic at Fairmont and when closing quickly on a blocked straight.
- Both cars separated in all six pit-entry squeeze tests without pushing the player forward. Repeating the 78-lap Sport race in Rain with the inputs that exposed the problem reduced the largest overlap after contact from 44 cm to under 0.1 mm.
- At the tunnel entrance we put a car doing 144.6 km/h 18 m ahead of the test driver at 190.6 km/h. Keeping the throttle open ended the run. A brief brake input reduced the impact speed. Holding **B6** for 0.6 seconds avoided contact.

### Reproduce the checks

Run from the repository root with Godot 4.8 and Node 22 or later. The Node checks use the local history cache or fetch the historical data. The recording tests start a disposable loopback server.

```sh
godot --headless --editor --path godot --import
godot --path godot -- --drive Monaco
godot --headless --path godot --script tests/monaco_drive.gd -- --drive Monaco --matrix
godot --headless --path godot --script tests/monaco_session.gd -- --drive Monaco
godot --headless --path godot --script tests/drive_stick.gd -- --drive
godot --headless --path godot --script tests/monaco_racing.gd
godot --headless --path godot --script tests/monaco_racing.gd -- --matrix
for pace in 0 1 2; do
    for weather in 0 1 2 3 4; do
        godot --headless --path godot --script tests/monaco_racing.gd -- --full "$pace" --weather "$weather" || exit 1
    done
done
node godot/tools/monaco_race.mjs --check
node godot/tests/grand_prix.mjs --monaco --trial
node godot/tests/grand_prix.mjs --monaco --field
node godot/tests/grand_prix.mjs --monaco --transitions
node godot/tests/grand_prix.mjs --monaco
F1_GP_LAPS=76 node godot/tests/grand_prix.mjs --monaco
```

The last command runs at normal playback speed. The field check scans the entire recording in bounded windows and finishes much faster.
