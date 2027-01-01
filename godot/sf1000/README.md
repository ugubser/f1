# SF1000 display and pause history

## Race on a Mac with USB

1. Secure the [TS-XW and pedals](../DRIVE.md#ts-xw-on-mac), leave the original SF1000 on the base, turn off rim Wi-Fi and close other wheel tools.
2. Open [Drive with SF1000 USB.command](../Drive%20with%20SF1000%20USB.command) in the extracted **Drive 0.57.0** folder. For Miami use [Drive Miami with SF1000 USB.command](../Drive%20Miami%20with%20SF1000%20USB.command). For Azerbaijan use [Drive Baku with SF1000 USB.command](../Drive%20Baku%20with%20SF1000%20USB.command). Keep clear of the rim and pedals until calibration finishes. Drive automatically switches a single base from startup mode (`044F:B691`) and waits for wheel mode. An already active base skips this step. No Terminal input is needed.
3. Open [Single Race](../DRIVE.md#single-race) and pick [Miami](../MIAMI_DRIVE.md), Monza, Monaco, Singapore, Las Vegas or [Baku](../BAKU_DRIVE.md). Choose your driver and **Go to grid**. **Gears** opens the [paddle assignments](../DRIVE.md#gearbox-and-paddles). Release the pedals and press **Return**. The [dashboard](#checking-the-native-dashboard) starts when you drive.
4. **Space** pauses. Open **SF1000** for feedback, tyres and [recent pauses](#read-a-stop). If **Reconnect** appears after sleep, press **Return** and wait for the wheel to settle. Drive checks the mode, reconnects the controls and reloads calibration. Resume when ready. If only the display went offline, **Retry USB** checks the connection again.

**Start menu and results.** Open **Settings → Controls, cameras and calibration** for wheel setup. Once assigned, use the paddles to move, Start / pause to select and Camera to go back. The Pit request button opens Start when paused and requests a stop on track. In a paused warm-up it returns to the grid. At the finish, upshift shows best laps and downshift shows stewards’ decisions.

**Driver selection in 0.54.0.** Wi-Fi participant packets send the selected name, race number and [2020 team slot](https://f1-2020-telemetry.readthedocs.io/en/stable/telemetry-specification.html#team-ids). Aston Martin, Alpine, RB and Kick Sauber use the Racing Point, Renault, AlphaTauri and Alfa Romeo slots. The wired DRV2 report supplies running order, field size, laps, pit status and tyre data. It has no field for a driver name. The [seat test](../tests/single_race.gd) checks both encoders. The 0.54.0 Mac app and physical rim still need a test together.

**[Performance](../DRIVE.md#car-performance) in 0.57.0.** Use the paddles to highlight Performance in Single Race or New season. Press **Start / pause**, choose **2024 teams** or **Equal cars** and confirm. The setup keeps your existing calibration and feedback settings.

**Campaign in 0.56.0.** Use [Start → Campaign](../DRIVE.md#campaign) for all six races. After **Round saved**, the mapped **Start / pause** button opens the overview. Paddles move through the actions, **Start / pause** selects and **Camera** goes back. The next round carries the same controller and SF1000 session. Opening a new circuit still pauses feedback until you start. The season standings appear in Drive. The rim shows the active car and race.

You can also select **SF1000 → Use USB** while paused. The full Apple silicon download includes the three USB helpers in `Wheel Tools`. The checkout launcher uses Xcode Command Line Tools and Rust. [Native diagnostics](#experimental-macos-usb-port) and [steering checks](#spring-and-damping-on-mac) are separate checkout tools.

**[Race weekends](../DRIVE.md#race-weekends).** The mapped **Pit request** opens the weekend schedule when paused. After each result use **Start / pause** to return to it. Select **My laps** for all recorded runs. A fresh timed session clears the previous time and rank. The USB display uses the run number and personal best, with deltas at the sector gates. Wi-Fi sends the session clock and uses the 2020 format’s qualifying and race types for both qualifying sequences and races. Drive distinguishes Sprint sessions on screen. The countdown and results keep steering effects idle.

USB and Wi-Fi are alternative display routes. **Turn off USB** returns to Wi-Fi setup. Both routes share calibration, best laps and the shader cache. Circuit changes keep the selected route. Ordinary launches start with display output off.

## Mac racing feedback

With a calibrated TS-XW in wheel mode (`044F:B692`), the USB launcher
selects **All effects** and **Firm**. Open **SF1000** while
paused. Select **Standard** for lighter steering and rumble, **Off** for just the
display, or one of the four effects to feel it on its own.

- **Spring** pulls toward centre as the front tyres load up. Hold a small steering angle to feel it. Firm builds the pull with less travel.
- **Damping** resists turning while the rim is moving. Firm increases the resistance.
- **Kerbs** request three 70 ms vibration cycles as you cross onto one.
- **Collisions** give a burst for each new contact with a barrier or another car in Single Race or Campaign. Firm uses three cycles for light contact, four for medium and five for hard hits. Standard uses three cycles at all speeds. A continuing scrape does not repeat on every frame. Walls also work in practice and Time Trial. Recorded GP opponents are ghosts.

To raise vibration, pause and open **SF1000 → All effects → Firm**.
Select **1×**, **1.5×** or **2×** separately for **Kerbs** and
**Collisions**. Both start at 1×, the 0.51.7 setting. Drive saves the
choices for the calibrated wheel and applies them on Resume. Each
multiplier scales the requested vibration amplitude. Spring, damping,
cycle count and overall wheel gain stay unchanged. The higher levels
are experimental. Actual force at the grips can vary.

In **Firm**, spring, damping and dashboard updates briefly pause while
the wheel vibrates. The display catches up with the latest values
and steering resistance builds again. **Standard** keeps the display
updating during vibration and allows steering effects to overlap.

Steering and kerbs start around 29 km/h. Collisions can register below
that speed. If a crash stops the race, the final burst can complete
while the car stays paused. Pits, start lights and red flags stay quiet.
Switching windows or losing the controller pauses Drive. Release the
pedals to resume with your selection at the current steering angle.

**FFB ready** means the helper is connected. Green indicates a successful
USB start command. Open **SF1000** after pausing to see the last run's
counts. Spring and damping are renewed many times per second. **Kerbs**
and **Collisions** count events that began playing. **Cycles** counts
the individual vibration starts. For example, a full kerb burst adds
one kerb and three cycles. A collision takes priority over a kerb.
These counts confirm what the Mac sent. Only the driver can confirm
what the rim felt like.

**Gaps** counts missed feedback deadlines and steering interruptions.
**FFB waiting** means Drive has stopped the effects while it waits for
fresh wheel and game data. A delayed hit gets dropped.
If **FFB off** stays visible, pause and open **SF1000** for the cause.
After a clean stop, Resume starts a new run. If the counters increase
but you feel nothing, try **Kerbs** or **Collisions** on its own. These
use the same effect slot as the standalone Mac vibration check.

Combined output is experimental. Keep both hands on the grips while
driving and the power plug within reach. **Space** pauses the car and
feedback. If the rim pulls away from centre, oscillates or keeps moving
unexpectedly, disconnect base power. An unconfirmed stop on a connected
wheel locks output until you quit. The [driver notes](NATIVE_SDK.md#mac-racing-feedback)
distinguish physical results from simulated checks.

## Pair the Wi-Fi edition

1. Set up the [TS-XW and pedals](../DRIVE.md#ts-xw-on-mac) in Drive. The display uses Wi-Fi independently of the USB steering, pedals and [paddle assignments](../DRIVE.md#gearbox-and-paddles).
2. Connect the rim and the Mac to the same local network. On the rim enable UDP and select the F1 2020-compatible option if prompted. Note the IP and MAC addresses on its Wi-Fi page. See Thrustmaster's [telemetry modes](https://support.thrustmaster.com/en/kb/1899-en/) and [UDP settings](https://support.thrustmaster.com/en/kb/1786-en/).
3. Open [Drive Miami with SF1000.command](../Drive%20Miami%20with%20SF1000.command) for Miami, [Drive Baku with SF1000.command](../Drive%20Baku%20with%20SF1000.command) for Azerbaijan, [Drive Las Vegas with SF1000.command](../Drive%20Las%20Vegas%20with%20SF1000.command) for the Strip, [Drive Singapore with SF1000.command](../Drive%20Singapore%20with%20SF1000.command) for Marina Bay or [Drive with SF1000.command](../Drive%20with%20SF1000.command) for Monaco. Keep the shortcuts beside the app. For an existing game, pause and click **SF1000** under the controls. Enter the two addresses and click **Pair & enable**. Allow Local Network access if macOS asks. Close the wheel menu to view telemetry.
4. Look for **Matched**. Click **Done**, centre the wheel, release the pedals and press **Enter**. Drive a straight in Solo practice. Compare the speed, gear and rev lights on the dashboard with the HUD. Then try **Gears → Assisted manual**.

The Wi-Fi shortcuts recheck a saved pairing at startup. **Turn off** retains the addresses. **Forget** clears the saved pairing and prevents reimport from an older file. Switching circuits keeps an enabled dashboard selected and checks the address again. Leaving Drive closes the sender.

### Moving from 0.48.0

A checkout can read the companion's private `godot/sf1000/tools/wheel.local`. The exported game looks for `sf1000/tools/wheel.local` beside the app. If you kept the companion elsewhere, enter the two values in setup once. Drive saves a successful match in `user://viewer-sf1000.cfg`. The ordinary `viewer-drive.cfg` and existing Automatic ghosts work as before. An older temporary companion session could discard its own changes on exit.

## Status and recovery

- **Checking** means the game is checking the specified private IPv4 address against the rim's MAC in the Mac's local ARP table. Both must be on the same network segment. Guest Wi-Fi can isolate devices.
- **Matched** means the addresses matched. UDP has no acknowledgement from the display. If the screen stays blank, check UDP mode, the selected dashboard and the Mac's Local Network permission.
- **SF1000 off** while driving means the match expired and failed, or a send failed. Driving continues. Pause and open **SF1000**. If the router changed the rim's IP, enter the new address and pair again. **Reconnect** retries an active sender.
- The sender targets only that address on UDP port 20777, at up to 20 Hz. It skips missed frames, holds through address checks and stops queuing data on pause or disconnect. The wheel may keep the last reading. Drive checks again after 60 seconds when driving. The game never starts the base helper, sends force effects or updates firmware.

The [F1 2020 packets](https://f1-2020-telemetry.readthedocs.io/en/stable/telemetry-specification.html) carry speed, gear, RPM, rev lights, a suggested gear when available, inputs, timing, sectors and race position. Single Race adds pit status, penalties and flags. Baku uses circuit ID 20 and starts Ferrari #16 on pole. Miami starts from P2. The [course registry](../art/circuits.json) leaves Miami and Las Vegas unassigned in the older format. Drive sends −1 (byte 255) for those two tracks. The game sends compound, wear and temperature when a tyre set is available. The tyre model repeats one temperature and wear value per set across all four tyres. Unmodelled values such as fuel and ERS may show zero. Which fields appear depends on the selected dashboard.

## Read a stop

The first stop reason stays above setup while the pedal prompt changes. The three most recent stops are available under **SF1000** with or without a paired rim. **Copy recent** copies only those summaries. The local `user://viewer-pauses.log` records time, reason, circuit, mode, lap, elapsed seconds and speed. It starts over at 128 KiB. It excludes raw keys, device identifiers, addresses and credentials.

- **Window lost focus**. Return to Drive, centre the wheel and release all pedals before pressing Return.
- **Controller disconnected**. Reconnect, check the bars and resume explicitly. You can also switch to the keyboard.
- **Barrier impact**, **Outside track limits** or **Car contact**. Choose **Recover on track** or press **R**. A recovery invalidates the lap. Time trials restart at the flying start.
- Recorded challenges can pause if a recording is interrupted. Finishes have their own entry. Solo, Single Race and Campaign work offline.

## Drive on Windows over USB

Use [Drive with SF1000 USB.cmd](Drive%20with%20SF1000%20USB.cmd) from a
checkout with a TS-XW and the original SF1000 in Advanced Mode. Close both
SDK testers and other wheel clients. Turn rim Wi-Fi off. Leave the USB base
connected. If the read-only probe reports no suitable wheel, check the
[Windows mode notes](NATIVE_SDK.md#physical-windows-results-29-december-2026).

The launcher uses Godot 4.8 from
`%LOCALAPPDATA%\Programs\Godot-4.8\Godot_v4.8-stable_win64.exe`.
Set `GODOT` to a different full executable path if needed. The first build
requires Visual Studio Build Tools with Desktop development with C++ and
a Windows SDK. Run [Build USB.cmd](Build%20USB.cmd) after native code changes
with the game closed. The executable stays in the ignored Godot build directory.

Monaco opens paused. Select and calibrate the wheel if prompted, release
the pedals and press Enter. Choose Single Race for race position and
[marshal flag lights](https://www.thrustmaster.com/news/own-the-race/).
Yellow indicates a local caution, safety car, VSC or restart. Red indicates
a stoppage. Blue comes from the game's blue flag warning. The vertical
lights clear when there is no flag. The 15 rev lights follow engine speed
in every mode. The dashboard stops after half a second without fresh data,
including when paused or unfocused. Resume to reconnect.

For the diagnostic commands and implementation notes see
[Native Windows display](NATIVE_SDK.md). The normal game launcher does not
start a USB display session.

## Checking the native dashboard

For tyre data, start **Single Race**. With the wheel menu closed, use E5
to select a circuit or Developer layout and E6 to change pages. Compare
the compound, temperature and remaining life with Drive. A fresh Medium
set starts near 94 degrees Celsius. Temperature changes much sooner than
the rounded wear percentage. Drive models a single set, so all four
positions and both temperature readings use the same simulation value.
Pause and open **SF1000** for the values in Drive. Single Race and
Campaign use the set that determines grip. Solo, corner practice and Time Trial show a
Medium estimate at normal wear rates. These estimates cannot change
grip or lap times. Recorded GP has no wear reading for your car. The
sender has no fuel, ERS, DRS, damage, pressure or brake temperature data.

The additional fields include pedals, peak speed, distances, race size,
last valid lap, sector comparisons, adjacent gaps, pit and finish status.
A timed gap needs both drivers to cross the same timing line. Local Time
Trial provides the personal best delta. Field availability and scaling
still need confirmation on the different factory layouts.

### Identifying the tyre percentage

A reading of 1% worn means 99% life left. In a three-lap Monaco check
the Medium set had 1.12% wear after 50 seconds. The ten-lap format
accelerates wear for strategy and showed 8.70% at the same point.

With USB on, choose **SF1000 → Check tyres** while
paused. Compare the tyre page against the four rows below. Each step
lasts eight seconds. **Stop check** or
closing the panel ends it early. This only changes the dashboard. It
sends no steering effects and leaves the race and lap records alone.

From a checkout with Drive closed, `python godot/sf1000/tools/check_tyres.py`
runs the same sequence.

| Speed marker | Compound | Temperature | Drive wear | Expected SF1000 life |
| --- | --- | ---: | ---: | ---: |
| 20 km/h | Medium | 80 C | 20% | 80% |
| 70 km/h | Soft | 105 C | 70% | 30% |
| 2 km/h | Medium | 93 C | 2% | 98% |
| 2 km/h | Medium | 105 C | 2% | 98% |

At 2 km/h only the temperature changes. Look for the field that stays
at 98%. On a Mac with racing feedback, pause and open **SF1000** before
starting a check to compare Drive with **Last USB**. The latter shows
the most recent completed writes for life and temperature. Each value
travels in a separate display update. The wheel does not report what
it rendered back to Drive.

The USB encoder sends the HUD's whole percentage in both tyre properties. A new
set should start near 100% and count down as wear increases. The
[calibration results](NATIVE_SDK.md#tyre-percentage-calibration)
explain why a fresh set previously appeared almost empty.

## Optional steering feedback

On the TS-XW in wheel mode use [Mac racing feedback](#mac-racing-feedback).
The following settings describe the Windows DirectInput driver. From
Windows, open **Drive with SF1000 Force.cmd** to request both USB and
feedback. Secure the base and keep the rim clear during startup. Begin
at low speed. Stop if the rim pulls away from centre or oscillates.
Check pause and focus loss before driving a lap.

The centring spring follows speed, cornering load and grip. Drive uses
the roughest contact under the four tyres to add individual sine cycles.
A single tyre on a kerb can trigger the effect. Paved runoff, grass and
gravel have distinct strengths and periods. A kerb strike starts a 70 ms
waveform with a minimum 360 ms burst for very short contacts. The burst
can finish on smooth road, but stops at or below 2 m/s, on pause, lost
focus or stale input. No handling parameters change.

The standard setting shares an 8% limit between the spring and vibration,
plus up to 2% damping. [Drive with SF1000 Firm.cmd](Drive%20with%20SF1000%20Firm.cmd)
doubles the Windows spring and vibration budget to 16%, keeping the 2%
damping cap. Both profiles start paused. These numbers are driver requests,
not measured torque. For a circuit with more runoff use
[Drive Monza with SF1000 Force.cmd](Drive%20Monza%20with%20SF1000%20Force.cmd).

On Windows, a driver that supports spring saturation reaches the cap
at one fifth of the distance from centre to lock. The helper explicitly
stops all effects after 80 ms without a fresh request. Physical torque
still needs a hands-on check.

[Check SF1000 bumps.cmd](Check%20SF1000%20bumps.cmd) runs a stationary
kerb test on Windows. Close Drive and the Thrustmaster panel first. Centre
the rim, then hold Space for a simulated kerb at about 58 km/h. Release it
to stop. Each hold lasts at most two seconds and uses the standard profile.
Esc exits. The same safety conditions apply to the spring test below.

On Windows, use [Check SF1000 spring.cmd](Check%20SF1000%20spring.cmd)
with Drive and the Thrustmaster Control Panel closed. It uses Drive's
saved steering calibration. Start near centre and hold Space to ramp
the spring to the same 8% limit over 0.8 seconds. Gently turn the rim
a little to compare resistance. Release Space to stop. The test cuts
off after five seconds, on loss of focus or input, or if the steering
offset exceeds 42% of one side of the input range. Re-centre and press
Space again to repeat. Press D while released to compare with the USB
dashboard running. Esc exits. The window shows requests, not measured
torque.

[Check SF1000 in Monaco.cmd](Check%20SF1000%20in%20Monaco.cmd) starts
a special diagnostic session with the standard profile. While paused
with a calibrated and centred wheel, hold F8 to replay the stationary
kerb check, then release. Allow a second for the display to settle. Hold
F9 to repeat with dashboard telemetry. Each hold ends on release or after
two seconds. Enter resumes driving and disables the test keys. Ordinary
launchers leave motor output off while paused.

With Drive closed, `godot/build/sf-force.exe --probe` on Windows checks
device acquisition, driver gain, switch flags, and creation of zero-strength
spring, damper and sine effects. It never starts playback. During an opt-in drive, the
Godot log records whether a calibrated wheel is selected at first motion
and the number of nonzero requests. The Windows helper writes its own
diagnostics beside the binary in `godot/build/sf-force.log`. A playback
flag only tells us what the driver reports. Check the Thrustmaster Control
Panel's Test Forces tab separately if there is no resistance. Close the
panel before starting Drive again.

## Experimental macOS USB port

Start with the [Mac handoff](reference/README.md#continue-on-the-mac).
The [Windows reference](reference/README.md) includes decoded field layouts,
both SDK samples and isolated spring, damper and sine observations.

On an M3 Mac with the original SF1000 and a TS-XW in wheel mode
(`044F:B692`), the standalone USB test showed **gear, speed and rev lights**
with rim Wi-Fi off. No VM, SDK DLL or firmware change was used.

Close other wheel clients, follow the [TS-XW setup](../DRIVE.md#ts-xw-on-mac)
and turn off rim Wi-Fi. From the checkout root, run the read-only probe.
It builds the helper with Xcode Command Line Tools. The probe can identify
the base but cannot tell which rim is attached.

```sh
sh "godot/sf1000/Drive with SF1000 USB.command" --probe
```

To check just the display, close the wheel menu and run the following
command. Watch for **3 / 123** and **5 / 205** alternating every three
seconds, with the rev lights sweeping above the LCD. It stops after
15 seconds or on Ctrl+C. Both checks work without Godot.

```sh
sh "godot/sf1000/Drive with SF1000 USB.command" --demo
```

For checkout diagnostics, open [sf1000/Drive with SF1000 USB.command](Drive%20with%20SF1000%20USB.command)
without arguments. It uses the current checkout and regular Drive settings.
The launcher looks for Godot 4.8 in `sf1000/tools`, Applications, the local
`build/TS-XW/tools` companion and PATH. Set `GODOT` to override discovery.
Monaco starts paused. Check the wheel and pedals, release the pedals and
press Return. Use Single Race for position, flags and tyre data. Pause for
at least half a second and resume to check the dashboard reconnects.
Gear, speed and rev lights were also confirmed in-game on this Mac.
The Single Race tyre page, flags and pause behaviour need a physical check.

The [Mac adapter](native/macos.m) shares HID access with Drive and never
changes base mode. It accepts one B692 or B696 controller. The tested
B692 advertised output ID `0x0A` and accepted the same 64-byte `0x60`
display reports as Windows. **Apple ForceFeedback was unavailable** on that Mac.
Only the legacy `--ffb` option requires an [Apple Force Feedback](https://developer.apple.com/documentation/forcefeedback)
interface. The [Mac racing driver](#mac-racing-feedback) uses the verified
B692 report format. The checkout USB shortcut also offers separate
[Force tests](#spring-and-damping-on-mac) while paused. The [physical test notes](NATIVE_SDK.md#physical-mac-results-29-december-2026)
separate the visible results from the offline tests.

### Compare kerb and collision rumble on Mac

Close Drive and open [Check TS-XW rumble.command](Check%20TS-XW%20rumble.command)
in Apple Terminal with the TS-XW in wheel mode. Secure the base, wait for
calibration and keep clear of the spokes. Press **Enter** once per row.
To repeat a specific test, type its number and press **Enter**.

| Test | Effect | Slot |
| --- | --- | --- |
| 1 | Firm kerb | 1 · Individual |
| 2 | Hard collision | 1 · Individual |
| 3 | Firm kerb | 3 · All effects |
| 4 | Hard collision | 3 · All effects |
| 5 | Original single kerb vibration | 1 · Reference |

Enter cycles through 1–4. Tests 1 and 3 request three 70 ms cycles
at 733. Tests 2 and 4 request five at 800. Test 5 keeps one cycle at
333 for comparison. These are driver settings in units of 1/10000.
There is no spring, damping or display traffic. Compare 3 with 4 for
the two Firm effects on the slot used in All effects.
**Q** then **Enter** quits. **Ctrl+C** interrupts.
Disconnect base power for abnormal or continuing movement. The latest
session's USB results and steering changes are saved in
`godot/build/tsxw-rumble.log`. The sensor measures movement, not torque.

### One kerb vibration on Mac

The operator [confirmed a vibration on the M3 Mac](NATIVE_SDK.md#ts-xw-force-feedback-on-mac)
using this standalone check. Simultaneous dashboard and motor output
remain unverified on macOS.

[Check TS-XW kerb.command](Check%20TS-XW%20kerb.command) is a separate,
experimental check for the original SF1000 mounted on the TS-XW Racer in
USB wheel mode (`044F:B692`). It uses Xcode Command Line Tools and bypasses
the unavailable Apple ForceFeedback interface. **The wheel could move
unexpectedly.** Read the [manufacturer's precautions](https://ts.thrustmaster.com/download/accessories/Manuals/TSXWRacer/TSXWRacer_User_Manual.pdf#page=5)
before testing. The actual torque and duration on this base are unknown.

1. Close Drive and other wheel apps. Leave the rim fitted, secure the base
   and wait for calibration to finish. Centre the rim. Keep people, hands,
   feet and cables clear of the rim and pedals. Keep the mains plug accessible.
2. Open **Check TS-XW kerb.command** in Apple Terminal. The first check
   only reads steering. Leave the rim untouched. Wait for **Ready** and
   type **KERB** and press Return within 60 seconds if the area is clear.
   Anything else cancels. Keep Terminal in front. Ctrl+C requests
   cancellation. The helper requires fresh stable readings again before
   sending the first command.
3. Watch and listen for one brief vibration. Keep clear until all movement
   stops. **If motion continues or seems abnormal, disconnect mains power
   immediately.** If the helper reports failed cleanup, disconnect power.

The helper checks that steering is stable near centre. It requests a single
70 ms sine cycle at 333/10000 in driver units, then attempts two stops and
closes the session. There is no automatic retry or adjustable intensity.
A successful exit confirms the Mac accepted the commands. Record whether
there was movement and whether it stopped. No movement is also useful
evidence. This shortcut does not enable in-game feedback.

If you see **No commands sent**, the motor test never started. The helper
reports off-centre or moving steering, unexpected reports, timing gaps
and stale or missing data separately. Each launch requires a new local
confirmation. The last local result is saved in `godot/build/tsxw-kerb.log`
with the write counts, start and stop outcome and a summary of steering
changes where available. A small steering change can be sensor noise.
The read-only probe leaves that file intact.

For the steering and device checks alone, run this from the repository root.
It sends no output.

```sh
sh "godot/sf1000/Check TS-XW kerb.command" --probe
```

### Spring and damping on Mac

Open [Check TS-XW steering.command](Check%20TS-XW%20steering.command) to
go straight to **Steering feedback** in paused Drive. If you used the checkout diagnostic launcher
**sf1000/Drive with SF1000 USB.command**, pause, select **Wheel + pedals** and click
**Force tests**. Both routes use the same experimental panel for a TS-XW
Racer in USB wheel mode (`044F:B692`) with the original SF1000 fitted.

**The wheel can move unexpectedly.** Follow the
[TS-XW safety instructions](https://ts.thrustmaster.com/download/accessories/Manuals/TSXWRacer/TSXWRacer_User_Manual.pdf#page=5).
Secure the base, keep the mains plug accessible and keep others clear.
Wait clear of the rim and pedals until calibration finishes. Close other
wheel apps and leave rim Wi-Fi off.

1. Start with **Baseline → Start baseline**. Drive suspends the dashboard.
   Put both hands on the grips during the two-second lead-in. No paddle is
   needed. Turn gently to one side, hold slightly off centre, then guide
   the wheel back. This five-second guide sends no force commands. Notice
   how much the wheel resists and how much it helps you return.
2. Select **Centring spring** and click **Prepare spring**. Keep Drive
   in front. With both hands on the grips, tap and release one digital
   gear paddle when prompted. This first tap identifies the switch without force.
3. Bring the wheel into the green centre band and **hold the same paddle**
   when asked. If you turn too far before starting, release the paddle,
   ease back towards centre and follow the prompts. You can move the rim
   during preparation without restarting the test.
4. Follow the same cues as Baseline. A spring should continue pulling
   towards centre **while you hold still** and help you return. **Release the
   paddle to stop**, or use **Stop test**, **Esc** or **Space**. Each hold
   lasts at most five seconds by the host clock. Check that force ends.
5. If the first test ended normally, choose **Damping**, click **Prepare
   damping** and repeat. Damping should resist **both directions** and
   ease while you hold still. **Back to setup** leaves Drive paused. The
   dashboard can resume when you drive.

Use a similar small turn and pace each time. The cues are guidance and
never trigger force or require a target angle. Both effects may resist
the outward turn. The hold and return are more useful for telling them
apart. If all three feel the same, treat the result as inconclusive.

**If the wheel pulls away from centre, oscillates, continues to exert force
or shows an unconfirmed stop, release the paddle and disconnect mains power
immediately.** Stop testing. A software stop cannot guarantee a physical
cutoff.

The gauge shows wheel position, the requested level and elapsed time.
Spring ramps to an 8% limit and damping to 2% in driver units. Spring
can feel subtle near centre because the pull depends on displacement.
Neither the level nor the USB stop count measures torque.
Each powered test requires a fresh tap, release and hold. Losing focus,
disconnection, a different button during playback, excessive movement or
stale input stops the test. A gap of 250 ms at rest is normal on this base.

On the M3 Mac, [the operator felt extra centring with Spring](NATIVE_SDK.md#ts-xw-force-feedback-on-mac)
while holding the rim still off centre. Both full tests ran for about
4.96 seconds. The distinct feel of damping remains unconfirmed.
Each powered test replaces its local summary in `godot/build/tsxw-spring.log` or
`godot/build/tsxw-damper.log`. Early failures can use `tsxw-steering.log`.
For a read-only input check, run the following from the repository root.

```sh
sh "godot/sf1000/Check TS-XW steering.command" --probe
```

For the standalone version, close Drive and pass `--terminal` in place of
`--probe` in a local Apple Terminal. Follow the same precautions. Enter
`SPRING` or `DAMPER` at **Ready**, then follow the paddle prompts. Release
the paddle or press Ctrl+C to stop.

## Verification

From the repository root with Godot 4.8 installed, run the following checks. They use mock network lookups, an actual UDP receiver on loopback and simulated controller inputs. No live account or paired rim is required.

```sh
python3 godot/tests/wheel_launchers.py
python3 godot/tests/sf1000_launchers.py
python3 godot/tests/sf1000_native.py
godot --headless --path godot --script tests/sf1000_usb.gd -- --drive monaco
godot --headless --path godot --script tests/sf1000_base.gd -- --drive monaco
godot --headless --path godot --script tests/sf1000_race.gd -- --drive monaco
godot --headless --path godot --script sf1000/tools/check_usb.gd -- --drive monaco
godot --headless --path godot --script sf1000/tools/check_steering.gd -- --drive monaco --wheel
godot --headless --path godot --script tests/sf1000.gd -- --drive monaco
godot --headless --path godot --script tests/gearbox.gd
godot --headless --path godot --script tests/drive_gears.gd -- --drive monaco --race
```

The native tests compare generated reports with the Windows reference. The USB and steering panel tests use inert child processes on macOS. The USB test deliberately ends its receiver to verify the game keeps racing when the display drops out. The logged warning in that test is expected.

The owner verified speed, gear and rev lights on a physical Wi-Fi SF1000, TS-XW and M3 MacBook Air with the 0.48.0 companion. The integrated 0.49.0, 0.50.0 and 0.51.1 apps have been checked in software on Linux. [Singapore](../SINGAPORE_DRIVE.md) uses [track ID 12](https://f1-2020-telemetry.readthedocs.io/en/stable/telemetry-specification.html#track-ids). The sender and packet checks cover all six circuits. The 0.54.0 USB test switches to [Miami](../MIAMI_DRIVE.md), checks P2 and the 57-lap distance and keeps the same connection. The 0.52.0 USB fixture also checks that switching to Baku keeps the display session open, updates the grid to P1 and reports 51 laps. The [F1 2020 track list](https://f1-2020-telemetry.readthedocs.io/en/stable/telemetry-specification.html#track-ids) predates [Las Vegas](../LAS_VEGAS_DRIVE.md) and Miami. Drive sends the specified unknown value (−1), the model length (6,155 m or 5,350 m respectively) and the 80 km/h pit limit. The rim may leave the venue name blank. The [integrated Mac run](NATIVE_SDK.md#g55-integration-check) checked all four circuits with the exported game and a local USB receiver. Confirm the display pages and assign both paddles on the actual wheel.

## Standalone 0.48.0 companion

The old launchers in this folder forward to regular Drive when the integrated launchers are present. A standalone copy of this folder, or an explicit `DRIVE_PACK` pointing to a 0.48.0 game pack, still runs the isolated observer. Keep the extracted `F1-Drive-0.48.0-macOS` folder in Downloads or put this folder beside that app. Use the [Godot 4.8 editor](https://godotengine.org/download/archive/4.8-stable/) in Applications, in the companion's `tools` folder or set `GODOT` to its executable.

For that older observer only, put the rim's IP and MAC on one line separated by a space in `tools/wheel.local`. Keep the file private. [Trace Drive.command](Trace%20Drive.command) runs diagnostics alone. [Drive with SF1000.command](Drive%20with%20SF1000.command) requests display output. The temporary profile copies only the usual calibration. Its settings and lap records expire on exit. The companion retains `Drive pauses.log` and its own `Cache` folder. Its frame-based observer can report **Unclassified pause**.

Run `sh godot/sf1000/tools/check.sh` with the old pack to verify the standalone observer. Its scripts, local pairing file and cache are excluded from new exports. See the [firmware findings](FIRMWARE.md) for the limits of display control.
