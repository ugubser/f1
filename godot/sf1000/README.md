# SF1000 display and pause recorder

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
the pedals and press Enter. Choose Interactive for race position and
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

For tyre data, start **Interactive**. With the wheel menu closed, use E5
to select a circuit or Developer layout and E6 to change pages. Compare
the compound, temperature and remaining life with Drive. A fresh Medium
set starts near 94 degrees Celsius. Temperature changes much sooner than
the rounded wear percentage. Drive models a single set, so all four
positions and both temperature readings use the same simulation value.
Solo has no tyre stint. No fuel, ERS, DRS, component damage, pressure
or brake temperature model is available to this sender.

The additional fields include pedals, peak speed, distances, race size,
last valid lap, sector comparisons, adjacent gaps, pit and finish status.
A timed gap needs both drivers to cross the same timing line. Local Time
Trial provides the personal best delta. Field availability and scaling
still need confirmation on the different factory layouts.

### Identifying the tyre percentage

With Drive closed, run `python godot/sf1000/tools/check_tyres.py` from
the checkout root after building the helper. This 60-second display-only
fixture changes every 10 seconds. It sends no steering effects.

| Speed marker | Compound | Temperature | Wear | Life remaining |
| --- | --- | ---: | ---: | ---: |
| 20 km/h | Medium | 80 C | 20% | 80% |
| 70 km/h | Soft | 105 C | 70% | 30% |

The two percentages travel in separate fields. Check the actual page
against both columns before interpreting a zero on a fresh set.

## Optional steering feedback

Use **Drive with SF1000 Force.cmd** on Windows or **Drive with SF1000
Force.command** on Mac to request both USB and feedback. Secure the base,
keep the rim clear during startup, then begin at low speed with room to
pause. Stop if the wheel pulls away from centre, oscillates, or interferes
with steering. Test pause and focus loss before driving a lap. The normal
USB shortcuts never request an effect.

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

Use a checkout, Godot 4.8 and Xcode Command Line Tools. First put the
TS-XW into its working wheel mode and turn rim Wi-Fi off. From the repo
root, build and run the read-only probe with

```sh
sh "godot/sf1000/Drive with SF1000 USB.command" --probe
```

Then run the same command without `--probe` to try Monaco. Set `GODOT`
if the editor is outside `/Applications/Godot.app`. Verify steering and
pedals, gear, LEDs, tyres, pause, resume and exit before trying feedback.
If USB fails, keep the probe output and check the Godot console. The
existing Wi-Fi launcher below remains available separately.

The [Mac adapter](native/macos.m) uses shared IOKit HID access. The probe
recognises one B692 or B696 controller. It cannot establish that macOS
will accept the 64-byte output with report ID `0x60`. The previous B692
descriptor listed `0x0A`. The adapter never rewrites the ID or changes
base mode. Feedback also needs an [Apple Force Feedback](https://developer.apple.com/documentation/forcefeedback)
interface with a steering axis, spring, damper and sine support. If the probe reports
`unavailable`, this backend cannot produce feedback on that configuration.
Mac compilation and hardware behaviour are unverified.

## Drive on macOS over Wi-Fi

These optional Mac launchers run the **Drive 0.48.0** game pack with a temporary copy of your wheel calibration. The usual Drive shortcuts and the downloaded app are unchanged. Neither launcher prepares the TS-XW base, sends force effects or updates firmware.

## Start a session

1. Set up the [TS-XW and pedals](../DRIVE.md#ts-xw-on-mac) in regular Drive first. Keep the extracted `F1-Drive-0.48.0-macOS` folder in Downloads. You can also place this companion folder beside the game app.
2. Use the standard [Godot 4.8 editor](https://godotengine.org/download/archive/4.8-stable/) in Applications or place `Godot.app` inside this folder's `tools` directory. The standalone editor executable can run the observer script with the downloaded game data.
3. For pause diagnostics alone, open [Trace Drive.command](Trace%20Drive.command). It skips wheel networking. For the dashboard, pair the rim as described below and open [Drive with SF1000.command](Drive%20with%20SF1000.command).
4. Leave Terminal open. Start in Monaco or switch to Monza. In Interactive, choose your race distance after selecting the circuit. Centre the wheel, release the pedals and press Return.

Both launchers read only the regular profile's `viewer-drive.cfg`. Settings and records created in this session expire on exit. The pause history and a private `Cache` folder for compiled shaders remain beside these shortcuts. Use the regular launcher to save new records or calibration.

## Pair the Wi-Fi edition

On the rim, connect to the Mac's local network, enable UDP and select the F1 2020-compatible option if prompted. See [Thrustmaster's telemetry modes](https://support.thrustmaster.com/en/kb/1899-en/) and [UDP settings](https://support.thrustmaster.com/en/kb/1786-en/). The SF1000 Edition-WO lacks Wi-Fi.

Copy the IP and MAC shown on the wheel's Wi-Fi page into a plain text file called `tools/wheel.local` in this folder. Use one line with a space between the two values. Replace both example values below with those on the rim.

```text
192.168.1.50 02:00:00:01:0a:fe
```

Close the wheel menu and launch **Drive with SF1000.command**. Allow Local Network access if macOS asks. The launcher checks a single private IPv4 address and matches its local ARP entry against the rim's MAC address. The wheel must be on the same local network segment. A missing file or mismatch leaves diagnostics running with output disabled. If the router changes the rim's address, update the IP and relaunch. Keep the pairing file private.

**Telemetry starts when you drive** confirms the address match. UDP provides no acknowledgement from the display. A separate thread sends the latest available data to port 20777 at up to 20 Hz. It skips missed frames and stops queuing data during pauses or after leaving Drive. The display may keep its last reading.

The [F1 2020 packets](https://f1-2020-telemetry.readthedocs.io/en/stable/telemetry-specification.html) carry player speed, gear, RPM, rev lights, inputs, timing, sectors and race position where available. Interactive adds tyre compound, wear, temperature, pit status, penalties and flags. The tyre model estimates one temperature and wear value per set, repeated for all four tyres. Unmodelled fields such as fuel and ERS may show zero. The selected dashboard determines which fields appear. Speed, gear and rev lights were confirmed on a physical Wi-Fi SF1000 with a TS-XW and Apple M3. Other fields were checked in software.

### See more data on the wheel

Once the wheel shows live speed or gear, close its settings. Turn the **left dial (E5)** below the screen to select **Advanced / Circuit Car** or **Developer Mode**. Turn the **right dial (E6)** to cycle through the pages. Both are available over Wi-Fi. The [native SDK investigation](NATIVE_SDK.md) includes an offline macOS and Linux encoder and explains what still needs verification over USB. The launcher continues to use Wi-Fi.

## Read a stop

Look above the setup panel. The observer preserves the first detected cause while the pedal prompt changes. It appends local time, circuit, mode, lap, elapsed seconds, speed immediately before the pause and the reason to `Drive pauses.log`. It records no raw keys, device identifiers or credentials.

- **Window lost focus** means the app or window lost focus. Return to Drive, centre the wheel, release the pedals and press Return.
- **Controller disconnected** means Godot reported the selected controller missing. Wait for the device to return and check the input bars before resuming.
- **Barrier impact**, **Off track** or **Car contact** means the simulation stopped the car. Choose **Recover on track** or press R, then resume if prompted. Recovery may invalidate the lap.
- Recorded challenges can pause on a recording interruption. Solo and Interactive run locally. Finishes are logged separately.

The observer samples at frame boundaries. Simultaneous events can be ambiguous. **Unclassified pause** means there was insufficient evidence to infer the cause.

## Reproduce the checks

From the repository root, run the launcher tests and the game-pack check. They use mock network commands and a UDP receiver bound only to loopback. No paired rim or live account is required.

```sh
python3 godot/tests/sf1000_launchers.py
sh godot/sf1000/tools/check.sh
```

Set `GODOT` to an absolute editor executable path and `DRIVE_PACK` to an absolute game pack path to override discovery. To test a freshly exported pack with Godot 4.8 on your path, run the following commands from the repository root.

```sh
mkdir -p godot/build
godot --headless --editor --path godot --import
godot --headless --path godot --export-pack macOS "$PWD/godot/build/Drive.pck"
DRIVE_PACK="$PWD/godot/build/Drive.pck" sh godot/sf1000/tools/check.sh
```

The companion is excluded from the game's resources. The [firmware findings](FIRMWARE.md) explain which parts of the display we can control.
