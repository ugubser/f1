# What can Drive put on the SF1000 display?

*Wi-Fi SF1000 on a TS-XW, Windows 11 x64 and Apple silicon Mac, December 2026*

[Drive on Windows](README.md#drive-on-windows-over-usb) and the
[standalone test](native/windows.c) use the TS-XW HID interface with the
installed driver. Neither requires the SDK DLL or tester. The [macOS game](README.md#race-on-a-mac-with-usb) offers USB and Wi-Fi
in the same setup panel. Both use the built-in dashboard layouts.

See the [Windows reference](reference/README.md) for the full observed
field catalogue, synthetic SDK examples, force report layouts and Mac handoff.

## Live Drive telemetry

The [dashboard](dashboard.gd) owns a single output worker. The game samples
the current Drive session on the main thread at up to 20 Hz. A circuit
switch reuses the connection and starts a new lap and timing history.
The [checkout launcher](tools/live.gd) attaches the optional steering
checks to this same session. The
[USB sender](usb.gd) shares the Wi-Fi sender's pause, focus, controller
and personal-best handling. A worker sends the latest snapshot through the
child process's stdin. There is no network listener. The native helper
accepts typed telemetry only, discards superseded snapshots and starts a
display session on demand. It sends the end command on pipe closure or after
500 ms without fresh data.

The current pipe record is 80 bytes, little-endian. Only the offline
encoder still accepts the earlier `DRV1` vectors. Rebuild the helper after
updating a checkout.

| Bytes | DRV2 content |
| --- | --- |
| 0-7 | ASCII `DRV2`, gear, lit LED count, flag, rotating group 0-3 |
| 8-19 | Six u16 values for tenths of km/h, RPM, tenths of RPM percent, lap, position and field size |
| 20-27 | Elapsed and best times in ms (u32) |
| 28-39 | Race laps and peak speed (u16), total and lap distance in metres (u32) |
| 40-55 | Last valid lap (u32), gaps ahead and behind and local trial delta (i32 ms) |
| 56-59 | Throttle and brake from 0 to 10000 (u16) |
| 60-67 | Compound, flags (pit, finished, brake assist), wear from 0 to 10000 (u16), temperature in thousandths of a degree Celsius (i32) |
| 68-77 | Sector count, three comparison codes, three sector differences in ms (i16) |
| 78-79 | Session marker for restarting the display when Drive resets |

Every update carries speed, gear, RPM, available lap and position data,
rev lights and explicit marshal lights. Up to four fragments carry one
message. The extra groups rotate between pedals and race data, compound
and remaining life, temperature and game ID, then sectors and gaps. The CLI reports
completed updates by group on exit. Both USB helpers advance the group
when the complete message is written, so dropping outdated game frames
cannot starve the tyre fields. Successful writes establish driver
acceptance only. Missing gaps use -1 and unavailable trial delta uses
INT32_MIN. Both are omitted on the wire. The gap sampler interpolates
crossings every 25 metres and discards discontinuities and lapped pairs.

Windows and legacy Apple API feedback use a separate process and pipe. Rebuild both helpers before
updating a checkout. Each 12-byte FFB2 record has a four-byte ASCII tag
and four little-endian unsigned 16-bit values for spring, damping, sine
magnitude and period in ms. The limits are 800, 200 and 800 respectively.
A zero sine magnitude requires a zero period. Active periods range from
50 to 80 ms. The helper reserves the playing magnitude from the spring
budget until the cycle ends. A short kerb contact is held for 360 ms in
the Godot sender. The helper explicitly stops all effects on a zero
sample or 80 ms of stale input. It retains stopped effects until 500 ms
of inactivity to avoid repeatedly allocating them on a slow driver.
Rearming requires a second fresh nonzero sample. Focus loss and EOF
release the device immediately.

The stationary Windows kerb test uses the live kerb profile at 16 m/s
with no spring or damper. Two operator-controlled holds produced 42
cycles with a 70 ms period and peak magnitude 800. Repeated bumps were
felt at the rim. The automated checks use a fake device and clock for
positive forces, including renewal and cancellation of cycles.

In the first Monaco session, 249 game samples requesting vibration led
to only ten cycle starts, with 45 acquisitions overall. One sample is
not one cycle. With the revised helper, the operator felt both paused
comparisons in Monaco, with and without the display stream. The first
pair logged 20 and 21 cycle starts. The operator then confirmed the bumps
while driving Monaco with the standard profile. A live kerb contact at
184 km/h logged six consecutive 70 ms cycles at magnitude 800. This is
a perceived response on the Windows TS-XW, not a measurement of torque
or verification on other platforms.

### Tyre percentage calibration

The original 65-second exercise used less than 0.6% of a Medium set.
A separate test kept the compound and temperature fixed while independently
varying the four identical slots in each property.

| Speed marker | Raw property 36 | Raw property 77 | Reported page |
| --- | ---: | ---: | ---: |
| 10 | 8000 | 2000 | 10% |
| 20 | 3000 | 2000 | 10% |
| 30 | 3000 | 7000 | 15% |
| 40 | 8000 | 7000 | 35% |

All four readings match the smaller property divided by 200. The
0.51.3 Mac check sent complementary percentages. With 20% wear the
rim showed **20% left** instead of 80%. With 70% wear it correctly
showed **30% left**. This also explains a new set showing 1%.

Since 0.51.4 Drive sends the same remaining life to properties 36 and 77 on
all four corners. The wire value is `20000 - 2 * wear_basis_points`.
The [encoder test](../tests/sf1000_telemetry.c) checks both fields at
every basis point from fresh to exhausted. The minimum rule is inferred
from this particular page.

A later report of 98% in Drive and 93 on the SF1000 exceeds the one
point difference possible from rounding. In assisted three-lap tests,
Monza and Las Vegas both produced 98% life at 93°C. The unit on the
physical rim is unknown. In 0.51.5 Drive takes the HUD's whole percent
from the player's current stint for the USB packet. At 98% remaining,
DRV2 contains 200 basis points of wear and each corner of properties
36 and 77 contains 19600. Simulation and Wi-Fi retain their own precision.
[Check tyres](README.md#identifying-the-tyre-percentage) holds life at
98% and changes only the temperature from 93°C to 105°C in the final
two steps. The pause panel reports each value after the last successful
fragment of its display group. This records transport completion only.

### Windows feedback diagnostics

The TS-XW probe reported support for condition saturation, DirectInput
gain 10000/10000 and flags 0x813 before playback. During a brief test it
returned 0x811 and marked both effects as playing. Both values include
ACTUATORSON and USERFFSWITCHOFF. The latter normally indicates disabled
feedback according to the [DirectInput state flags](https://learn.microsoft.com/windows/win32/api/dinputd/ns-dinputd-didevicestate).
A small single pulse produced no visible response. The manufacturer's
[Test Forces procedure](https://support.thrustmaster.com/en/kb/1800-en/)
worked. In the [stationary spring check](tools/check_force.gd) the driver
felt centring resistance both with and without native dashboard output.
No switch override or gain change was needed. On this setup the flag
alone cannot establish whether the wheel produces resistance. The check
ramps the same DirectInput spring used in Drive while requesting zero
damper. It does not measure the strength of the damper or validate macOS.

### Marshal flags

| Drive warning | Pipe flag | Classic property | Physical side lights |
| --- | ---: | ---: | --- |
| Local yellow, safety car, VSC or restart | 1 | 70 | Yellow |
| Stopping or red | 2 | 71 | Red |
| Blue | 3 | 72 | Blue |

Each color was confirmed on the physical rim with an isolated test. An earlier DRV1
headless Godot 4.8 Monaco run used scripted throttle input and the real
Drive simulation. Two driving intervals produced 82 checked dashboard
messages across gears 1-5 and all 15 rev-light counts. The USB capture
showed session shutdown at pause and exit, and a fresh activation on resume.
Test the game-to-pipe mapping offline from the repository root with
`godot --headless --path godot --script res://sf1000/tools/check_usb.gd -- --drive monaco`.
This test also exercises Interactive flag priority and clearing without
opening a controller for output.

## Run the standalone display test

On macOS use the [USB launcher with `--demo`](README.md#experimental-macos-usb-port).
It uses the same [15-second diagnostic](native/display_test.h) as Windows.

### Windows

Tested on one original SF1000 with a TS-XW in Advanced Mode (`044f:b696`).
That device ID is shared by other wheels. The probe checks the HID interface
and cannot identify the attached rim. Use only the tested combination.
Close other wheel clients and both SDK testers. Turn off rim Wi-Fi for native
telemetry and restore it afterwards for the Wi-Fi launcher.

Build from the repository root in an x64 Visual Studio Developer Command
Prompt with the C++ workload and Windows SDK installed.

```bat
if not exist godot\build mkdir godot\build
pushd godot\build
cl /nologo /std:c11 /W4 /WX /O2 ..\sf1000\native\windows.c ..\sf1000\native\telemetry.c /Fe:sf1000.exe hid.lib cfgmgr32.lib bcrypt.lib
sf1000.exe --probe
sf1000.exe --demo
sf1000.exe --show 4 164 10800 72 9
popd
```

- `--probe` checks the interface without writing to the wheel.
- `--demo` alternates 3rd gear at 123 km/h and 5th gear at 205 km/h. The LED row fills and empties independently.
- `--show` takes gear (R, N or 1–8), integer km/h (0–999), RPM (0–65535), RPM percentage (0–100) and LED count (0–15).

Both display tests use diagnostic values for 15 seconds. Ctrl+C requests
early shutdown. The program sends display reports only. A successful exit
confirms writes to the driver. Check the physical display for acceptance.

### Session observations

A lone telemetry report left the wheel idle. The successful prototype sent
the same 21-byte startup message twice with an independently generated
four-byte value per session, followed by command `21` (hex). It omitted
the tester's preceding non-display report and clock message. The tester's
fixed profile bytes and short delays are empirical. Their individual
meanings and portability to different drivers or firmware remain unknown.

Gear and speed appeared on the LCD. RPM percentage alone left the rev
lights off. Adding classic property 75 with a count of 15 and a 32-bit
little-endian mask produced the full visible sweep. The low 15 bits select
the lights. The compiled demo's USB capture contained 155 complete
dashboard messages, all 15 LED counts, and the `11` end command. The wheel
returned to its original idle status afterwards. The driver filters the
status bytes seen in USBPcap, so the current sender relies on timing and
does not acknowledge a session from HID input.

## Try the built-in pages now

Once Drive is unpaused and the wheel shows live speed or gear, close the wheel menu. Turn **E5**, the small dial to the left of the centre dial below the LCD. Select **Advanced / Circuit Car** for racing or **Developer Mode** to inspect individual values. Turn **E6**, the matching right dial, to change pages. Press E6 to switch brightness modes.

The [wheel manual](https://ts.thrustmaster.com/download/accessories/Manuals/SF1000/FWheel_Add-On_Ferrari_SF1000Edition_User_Manual.pdf#page=14) marks all six example Developer Mode pages as available over UDP and native. They display diagnostics. The illustrated F1 tyre and component diagrams are native-only examples. Actual pages depend on firmware, game and data supplied. Speed, gear, rev lights and access to the diagnostics were confirmed on this rim with Drive.

## Built-in dashboard coverage

The [native connection](https://support.thrustmaster.com/en/kb/1899-en/) runs from a compatible game through the wheel base to the rim, with rim Wi-Fi off. On PC, Thrustmaster specifies Windows 10 or 11 and the TTRS driver for the TS-XW. The F5 test exercises the screen and LEDs with sample data. Both local testers drove the LCD and LEDs in the manual F5 tests.

The [Wi-Fi Drive sender](display.gd) already has speed, gear, revs, inputs, lap times, sectors, race position and distance. Interactive adds tyre condition, flags, pit status and penalties.

The native sender now supplies the personal best delta in local Time
Trial, timed intervals between adjacent cars, and sector comparisons
when a reference exists. The temperature and wear scales, comparison
colours and delta signs still need verification against the wheel.
The underlying SDK samples establish field IDs and widths. They do
not establish which pages render every property.

## Portable encoder

Compile [telemetry.c](native/telemetry.c) as C99 and include [telemetry.h](native/telemetry.h) in a C or C++ client. Call `sf_encode` with a zero-initialised `struct sf_sample`, a presence mask and either `SF_CLASSIC` or `SF_COMPACT`. Use a buffer of `SF_FRAME_MAX` bytes. Omission and an explicit zero produce different messages. Invalid inputs or insufficient capacity return zero and leave the destination untouched.

| Property IDs | Values accepted |
| --- | --- |
| 6–9 | ASCII gear, engine RPM, tenths of a percent of RPM, tenths of a km/h |
| 10–11 | Personal best and current lap time in ms |
| 49–52 | Position, number of drivers, current lap and race distance in laps |
| 59–61 | Signed personal best delta and unsigned gaps ahead and behind in ms |

Each call encodes a fresh snapshot of the selected fields. In a real session the SDK also tracks device subscriptions, changes and update schedules. The two names here describe observed formats. An application supplying v2 properties can produce either format depending on the device profile.

Both messages start with `D0 63`, a little-endian total length and a two-byte checksum. The classic body uses typed field IDs and little-endian values. The compact body groups fields by width and packs ID differences. For instance, speed is a scaled integer in the classic body and a binary32 value in km/h in the compact body. The full 13-field classic example is 67 bytes. Never treat an inner message as a 64-byte HID report or truncate it to fit.

### Reproduce the checks

Run the offline suite from the repository root with Python 3 and a C99 compiler on macOS or Linux. On Windows use an x64 Visual Studio Developer shell with MSVC and the Windows SDK, substituting `python` for `python3`.

```sh
python3 godot/tests/sf1000_native.py
```

The [tests](../tests/sf1000_telemetry.c) compile into a temporary directory. They check individual reference messages, invalid inputs, short buffers and the aggregate Adler-32 of all 8,192 subsets of a fixed sample in each format. They need no Windows binaries or hardware.

For independent verification I ran only the numeric conversion and message formatting routines of the x64 2.66 DLL in an isolated x86 emulator. It had memory buffers and a synthetic profile requesting the test fields, with no host APIs, USB or network. No installer, test app or Windows driver ran. The original package was [2026_TTRS_2](https://support.thrustmaster.com/en/product/ferrarisf1000addon-en/). Vendor files and emulation tooling are outside this repository.

- On Apple silicon, all 16,384 fixed-sample messages and 4,096 additional messages with varied inputs matched byte for byte.
- A headless Drive 0.48.0 run produced 140 Monaco Solo and 140 Monza Interactive samples on the M3 Mac. Both encodings of all 280 matched there and in isolated ARM64 and x86-64 Linux guests. The guests ran the C tests using the Mac's samples. These runs used fresh snapshots and did not test USB or the additional gap fields on hardware.
- The classic encoder reproduced all 17 display messages in an independent [T248 recording](https://github.com/firreram/t248-simhub-plugin/blob/bee7caa509cec5692dbd42d9f34ee0debc3b95a7/General_Info.txt). That recording concerns another wheel model.

## Native USB test

The Windows runtime uses Windows HID, DirectInput and the TTRS driver. The Mac helper uses IOKit and shares the encoder, display session and diagnostic with Windows.

The Mac's cached HID descriptor for `044f:b692` declares output report ID `0x0A` with 63 data bytes. The [community Linux TS-XW driver](https://github.com/Kimplul/hid-tmff2/blob/431d0b63e2b7bbd51251f07a5a65adb67b980564/src/tmtsxw/hid-tmtsxw.c) substitutes `0x60` in its descriptor. A Windows display path and the T248 recording also use `0x60`. The Windows driver handles the two models differently. Some reports can carry force feedback alongside telemetry.

### Physical Mac results, 29 December 2026

The M3 Mac detected a TS-XW in wheel mode (`044F:B692`) with 64-byte
maximum output and advertised output ID `0x0A`. The original SF1000 had
Wi-Fi switched off. The [Mac helper](native/macos.m) opened shared HID
access and sent the Windows display format (`60 00 42`) unchanged.
Both 15-second runs completed including the end command. On the repeat,
the operator confirmed changing gear and speed on the LCD and changing
rev lights above it. The owner subsequently confirmed all three in Drive.
Numeric RPM was sent but its visibility was not checked. The earlier Solo and Time Trial builds
omitted the Interactive tyre data. Neither display test requested motor effects.

In a separate offline check, Godot 4.8 drove Monaco Solo and Interactive
with scripted input. The Mac helper read the real Godot pipe and a test
sink recorded its output in place of HID writes. The decoder verified 136
reports carrying 40 dashboard updates and eight session messages. Both
driving intervals started a fresh session and ended on pause. All four
telemetry groups appeared. The tyre and marshal light pages still need a
physical Mac check in Interactive.

### G55 integration check

On Apple silicon, the 0.51.1 game pack completed a three-lap manual
Interactive race at each of Monaco, Monza, Singapore and Las Vegas with
one pit stop in each race. A local test receiver read the game's pipe
and used `sf_drive_reports` in [telemetry.c](native/telemetry.c) to encode
28,630 samples. All four rotating groups and all eight gears appeared,
including 2,873 pit-lane samples. No records failed validation. This
check used automated inputs and did not send output to a physical rim.

The packaged launcher opened one display helper with a B692 attached and
closed it on exit. The ordinary launcher left the display off. The
[USB integration test](../tests/sf1000_usb.gd) also exercises loss of
focus, a failed helper, retries and switching back to Wi-Fi.

### Mac racing feedback

The [USB launcher](README.md#race-on-a-mac-with-usb)
starts Drive paused. The [startup helper](../tools/tsxw/src/main.rs)
recognises `044F:B691` as startup mode. On a USB launch or a reconnect,
[Drive](base.gd) answers a single startup request on the child pipe.
The helper rechecks the same port and registry entry, makes one mode
request and looks for a wheel on the same port. An active B692 or B696
opens the dashboard directly. B693 can supply controls only. The
standalone `--status` operation reads the mode without changing it.
A returning controller can have a new SDL ID. Drive restores the saved
calibration and drops any display handle that belonged to the old device.

On resume, [Drive](race_usb.gd) uses **All effects** by default for a
calibrated B692. The [SF1000 panel](README.md#mac-racing-feedback) can
select an individual effect or disable feedback. The game closes the
display-only writer and waits for its exit before opening
[tsxw-race](native/race_macos.m). This helper owns both locks and
requires one B692 and a local, foreground Drive or Godot parent. It does
not change device gain. The display encoder keeps best laps, sector
references, peak speed and timing lines across both writer changes.

A 0.51.3 All effects session reported 2,580 effect writes and a peak
request of 600. The driver felt little resistance. That counter included
parameter changes. A changing target could repeatedly update a condition
without starting it. The helper now tracks the last explicit START for
each condition and renews it independently of changes in load. A pending
definition yields to an older active condition approaching its deadline.

Each helper question requests one fresh 96-byte response. The 16-byte
`RAC4` header holds the signature, little-endian u32 sequence, three u16
requests (spring, damper and pulse), a profile byte (1 spring, 2 damper,
3 kerb, 4 all, 5 collisions) and flags (1 moving, 2 impact, 4 crash,
8 firm). As of 0.51.8, bits 4–5 select kerb strength and bits 6–7
select collision strength. Codes 0, 1 and 2 request 1×, 1.5× and 2×.
The helper rejects code 3, changes within a run and nonzero settings
outside Firm or outside the selected effects. The remaining 80 bytes
are a `DRV2` snapshot. A question reports
the sequence, peak request, effect writes and activity (0 idle, 1 steering,
2 kerb, 3 impact, 4 waiting for fresh data). Active effects indicate
completed START writes. The final
response gives the reason, peak, writes, completed display frames and
four counts in spring, damper, kerb and collision order. These are
followed by sine STARTs, late game samples, missed steering renewals,
sent life in basis points and sent temperature in thousandths of a
degree Celsius. An unavailable tyre field is -1. The 0.51.7 helper
appends the number of steering input interruptions and the number
of delayed input reports. Several delayed reports can cause one gap.

The [scheduler](native/race_feedback.h) requires two fresh moving samples,
forward gear and at least 28.8 km/h for steering and kerbs. Grip, slip
and lateral load inform the spring. Damping responds to speed, grip
and kerbs. Firm scales the request by 1.4 for spring and 2 for damping,
within 800 and 200 respectively. It doubles the spring coefficient for
shorter steering travel without raising the captured saturation ceiling.

A 0.51.4 Mac run reported one kerb and three collision starts, but no
perceptible rumble. Two other sessions ended on a missed 80 ms deadline.
The old diagnostic could not distinguish delayed game data from a
missed steering renewal. A single late frame ended feedback until Resume.

Since 0.51.5, Drive counts kerb entries at the physics rate so a contact
can begin and end between renders. The driver felt all five standalone
tests on the Mac. The kerbs at 416 on slots 1 and 3 and the original
single cycle at 333 felt weaker than the hits at 800. Both slots work
in isolation. The test omits simultaneous steering and display traffic.

Drive has used these base requests since 0.51.6. Each cycle lasts 70 ms.
The helper repeats the captured STOP and START sequence between cycles
and counts the event on the first START. The impact flag distinguishes
a medium Firm hit from a Firm kerb even though both request 733.

| Event | Standard level × cycles | Firm level × cycles |
| --- | --- | --- |
| Kerb | 333 × 3 | 733 × 3 |
| Contact below 3 m/s | 500 × 3 | 650 × 3 |
| Contact from 3 to below 8.5 m/s | 650 × 3 | 733 × 4 |
| Contact at 8.5 m/s or more, or final crash | 800 × 3 | 800 × 5 |

The driver reported a slight kerb vibration in 0.51.7. In 0.51.8 the
per-wheel Firm controls multiply only the sine magnitude UPDATE, rounded
to the nearest command unit. A kerb requests 733, 1100 or 1466 and a
hard impact requests 800, 1200 or 1600. Values above 800 extrapolate the
[isolated conversion](reference/README.md#isolated-force-feedback).
The base request still controls the cycle count. Standard, the standalone
checks and the Windows helper keep their previous limits. Actual torque
and the feel of the higher settings still need a physical check.

In Firm the minimum time from the first kerb START to the next entry
is 320 ms. Standard keeps 400 ms. A separate Firm entry can still count
if its 70 ms contact signal overlaps the end of that interval. An entry
that has already expired is discarded. A tyre still touching a kerb when
the helper first asks for data can trigger the initial burst.

A new player contact with a wall or rival takes priority over the kerb.
The game preserves the strongest contact between samples for up to
80 ms. Impacts can occur at low speed. If a crash pauses Drive, the
final hit can finish while the game responds with fresh idle frames.
The helper then stops and exits. Manual pause and focus loss still
cancel immediately.

The [Windows capture](reference/README.md#isolated-force-feedback)
establishes slot 1 for single effects. The experimental combined profile
uses slots 1 and 2 for steering. Kerbs and collisions share slot 3. The
[Linux TS-XW adapter](https://github.com/Kimplul/hid-tmff2/blob/431d0b63e2b7bbd51251f07a5a65adb67b980564/src/tmtsxw/hid-tmtsxw.c#L263-L297)
uses the [shared one-based report addressing](https://github.com/Kimplul/hid-tmff2/blob/431d0b63e2b7bbd51251f07a5a65adb67b980564/src/tmt300rs/hid-tmt300rs.c#L477-L523).
Only effect operations change their slot byte. Session commands and
dashboard addressing stay unchanged. Standard reserves up to 600 for
spring and 200 for damping, then reduces those ceilings to 333 and 133
before a kerb. Firm permits 800 for spring and 200 for damping.
The levels are requests out of 10000. Actual torque is unknown.

The Mac log for one run recorded 21 sine starts across four kerbs and
three collisions. The latest run ended with an input fault after 34
display updates, before any sine start. The previous input error
covered delayed reports, silence, unexpected data and I/O failures.
The log cannot identify which one occurred.

In 0.51.7 Firm finishes any partial display packet and stops both
steering conditions before a burst. The portable test checks the
uninterrupted reports on slot 3 from STOP through DEFINE, UPDATE,
each START and STOP and the final second STOP against the standalone
kerb and hard impact settings. Drive keeps its existing session open.
The latest display frame replaces any pending older frame while the
burst plays. Both steering conditions ramp back up from current targets.
Standard retains the combined schedule. Whether overlapping writes or
damping masked the physical vibration is still unconfirmed.

Stale game data or a missed renewal (80 ms) triggers two stops per slot.
Only after all stops succeed can the same helper wait up to 450 ms for
a fresh exchange. It discards any outstanding answer and pending
impacts, asks again and requires two fresh moving samples for steering.
Recovery preserves the profile, session, controller and display order.

During racing, a late steering report (over 80 ms old) or silence over
325 ms also stops the effects. This path allows 750 ms for two new
timestamped reports on the same USB handle and a fresh game exchange.
A stationary wheel can report only every 250 ms. The pipe stays active
while the helper waits. No pending hit survives recovery. A stalled
crash, expired recovery, malformed report, read or write failure,
focus loss, cancellation or EOF ends the run.
The helper attempts two stops per slot plus session cleanup even after
a failed write. An unconfirmed stop on a connected device locks output.
A confirmed USB removal discards the old handle and allows reconnection.
Space stops the current effects and preserves the selection for Resume.

The [portable tests](../tests/sf1000_race.c) simulate time, steering
requests, display traffic, changing grip, timing jitter and USB failures.
The [startup](../tests/sf1000_base.gd) and [racing](../tests/sf1000_race.gd)
tests use inert processes. In the exported app, a simulated B691 produced
one mode request. An active B692, a missing wheel and the ordinary
Monaco launcher produced none.

In 0.51.5 the assisted ten-lap Monaco test and three-lap runs at the
other three venues included one pit stop each. Replaying 384,885
game samples through the native scheduler and a simulated endpoint
checked 93,507 sets of both life fields. All six player contacts
produced three STARTs each in All effects at both strengths and in
Collisions. The assisted line stayed off the kerbs. A separate test
sampled Sainte Dévote across a single render interval. A pipe test
using the game and a simulated USB writer inserted a 135 ms stall,
dropped the stale impact, recovered steering and completed the next
contact and barrier crash. Physical feel and the wheel layout still
need verification.

The exported 0.51.4 game completed ten assisted laps at Monaco and
three each at Monza, Singapore and Las Vegas. Replaying the five modes
and both strengths where applicable through a simulated USB endpoint
accepted 330,416 samples. All 5,368 pit-lane samples carried zero force.
All effects and Collisions each produced six pulses for the six player
contacts. The longest steering renewal interval in this run was 58 ms.
Both life properties matched the game on 82,123 tyre updates, including
a change from 72.97% wear to fresh tyres. The assisted line stayed off
kerbs, which the separate contact tests exercise. The physical feel,
the updated tyre page and recovery from real Mac sleep still need
an operator check.

### TS-XW force feedback on Mac

The TS-XW base drives the motor. The SF1000 display and the USB steering
axis work independently of Apple's [ForceFeedback interface](https://developer.apple.com/documentation/forcefeedback/ffisforcefeedback%28_%3A%29).
On the tested Mac the HID Manager and I/O Registry identified the same
IOHIDDevice service. Both queries returned `FFERR_INVALIDPARAM`
(`0x80000003`). The service did not list the force plug-in UUID in
`IOCFPlugInTypes`. GameController reported zero racing wheels. The exact
cause of the Apple error is unknown. The probe now reports the API result
and the plug-in registration separately. The Apple backend requires `FF_OK`.

[Thrustmaster lists Windows and Xbox](https://support.thrustmaster.com/en/kb/1801-en/)
for the TS-XW. The independent [Linux TS-XW implementation](https://github.com/Kimplul/hid-tmff2/blob/431d0b63e2b7bbd51251f07a5a65adb67b980564/src/tmtsxw/hid-tmtsxw.c)
supports condition and periodic effects experimentally. It includes setup
traffic absent from our PC recording. No Linux initialization, gain,
rotation, firmware or auto-centre changes are part of this test.

The [portable encoder](native/tsxw_effects.c) models our own
[isolated Windows recording](reference/README.md#offline-force-model).
The [Mac helper](native/bench_macos.m) uses it for the standalone
[kerb check](README.md#one-kerb-vibration-on-mac) and the
[steering checks](README.md#spring-and-damping-on-mac) in paused Drive or
Apple Terminal. It requires one USB B692 and confirms the same device is
still present after local input. It holds both the display and force locks.

B692 input report 7 carried the steering axis. At rest the interval sometimes
reached 250 ms. The first reported kerb attempt stopped at the steering
check before any output. The original error grouped multiple causes together,
so its exact cause is unknown. The revised kerb helper checks stability
before and after local confirmation and preserves the first steering failure.

**Physical kerb check, 29 December 2026.** The operator felt a vibration
on the TS-XW in B692 mode with the SF1000 fitted. The Mac requested one
70 ms sine cycle at 333/10000 in driver units. All ten USB writes
completed successfully, including one start and both subsequent stops.
The helper received 49 steering samples after start, with a peak change
of five axis counts. These are position readings. They cannot establish
torque, actual pulse duration or whether either stop cut the effect short.
The check used direct HID output with the USB dashboard closed.

**First physical steering checks, 29 December 2026.** The operator was
unsure about spring and felt something during damping on the original
1.6 s tests. The spring run stopped after eight ramp writes, 162 ms from
definition to first stop, before any explicit start refresh. Its stale
input warning could mean a gap between reports or a delayed HID timestamp.
Damping reached its old limit of 150/10000 with 18 ramp writes and 34
refreshes over 1,564 ms. macOS accepted 15/15 and 59/59 writes respectively,
including two stops per run. These observations leave direction and
strength unverified.

**Revised steering checks.** The [Drive panel](tools/steering.gd) pauses
the dashboard, waits for the previous helper to exit and launches the
test helper only on **Prepare**. The [pipe](native/bench_pipe.h) accepts a
single effect selection repeated as a heartbeat. It cancels on EOF, a
change of selection, invalid input or 160 ms of silence. The helper also
checks the foreground application and parent PID. A missing or failed stop
confirmation blocks further effects and display output for the session.

The 15-byte B692 steering report has 13 digital button bits at offsets 11
and 12, counting the report ID as byte zero. The
[steering test](native/condition_test.h) learns a single switch from a tap
and release. The same switch must be held across fresh reports spanning at
least 180 ms within 3,276 counts of centre. Turning during preparation is
allowed. A press outside the band requires a fresh release and hold.
During playback a release, another button, a jump over 4,096 counts or
travel beyond 8,192 counts from centre ends the test. A gap over 325 ms
and a delayed HID timestamp have distinct diagnostics.

One request follows the full isolated ramp of 29 spring levels up to
800/10000 or 30 damping levels up to 200/10000. The helper paces updates
at 20 ms and renewals at 32 ms, reserving the last 90 ms request inside
a five-second window. A missed 80 ms renewal deadline aborts the run.
The helper never catches up with a burst. It attempts two stops and closes
the session even after a failed write. A logged release-to-stop interval
measures host timing only.

Offline checks cover every ramp level, release at each millisecond with
several write delays, failure at each write and the paused Godot panel
with a simulated child. The simulated dashboard released the device before
the check and restarted when the operator returned to setup.

**Physical Drive panel, 29 December 2026.** The first five runs reached
the last level in their respective ramps. macOS accepted both stops in
each run. The interval below runs from definition to the first stop request.

| Effect | Peak request | Ramp writes | Refreshes | Accepted writes | Interval | Steering samples | Peak offset from centre |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Spring | 8% | 29 | 130 | 166/166 | 4,963 ms | 1,760 | 2,713 counts |
| Damping | 2% | 30 | 126 | 163/163 | 4,965 ms | 1,941 | 2,325 counts |
| Spring repeat | 8% | 29 | 128 | 164/164 | 4,965 ms | 2,107 | 3,386 counts |
| Spring | 8% | 29 | 129 | 165/165 | 4,967 ms | 772 | 1,127 counts |
| Damping | 2% | 30 | 130 | 167/167 | 4,965 ms | 1,193 | 2,183 counts |

The first spring repeat passed the original 3,276-count steering limit
without interrupting the test. The operator felt resistance in both modes
but initially found little additional centring with spring and suspected
some with damping.

The revised panel adds a [baseline and matched movement cues](README.md#spring-and-damping-on-mac).
Baseline runs a local timer without creating a helper or changing any base
settings. It retains normal mechanical resistance and any firmware centring.
When holding the rim still, slightly off centre, **the operator felt more
pull with Spring than with Baseline**. This supports physical centring on
the Mac. Damping still needs confirmation of extra drag in both directions
that fades at rest. The steering sensor measures position. It cannot
determine torque.

| Guided run | Ramp writes | Refreshes | Accepted writes | Definition to first stop | Peak offset from centre |
| --- | ---: | ---: | ---: | ---: | ---: |
| Spring | 29 | 131 | 167/167 | 4,964 ms | 1,454 counts |
| Damping, input interruption | 27 | 0 | 34/34 | 590 ms | 8 counts |
| Damping, repeat | 30 | 131 | 168/168 | 4,963 ms | 1,325 counts |

Both stops were accepted in each run. Exclude the interrupted run from
the comparison. The old diagnostic combined a gap longer than 325 ms and
an out-of-order report. A subsequent 16-second read-only check at rest
received 64 reports with a maximum interval of 250.1 ms. It did not
reproduce the fault. The helper now logs the longest interval between
reports and distinguishes silence at cancellation from a report that
arrived late or with an invalid timestamp. The 325 ms cutoff is unchanged.

**Why spring can feel subtle.** The DirectInput spring request used an
8% [saturation limit](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/ee416335%28v%3Dvs.85%29)
and a 40% slope at the top of the ramp. At displacement `x` counts the
nominal full-ramp magnitude is `min(8, 40 × abs(x) / 32768)` percent.
The guided run peaked at 4.44% of travel to one side. That corresponds
to about 1.8% in this model, even at full ramp. The peak displacement
and peak request may occur at different times. The Mac uses the captured
reports directly and the B692 response curve remains unmeasured.
[Thrustmaster's guide](https://support.thrustmaster.com/en/kb/107-en/)
explains why a steady offset isolates the spring and movement tests damping.

Physical dashboard handoff, direct steering output during a race,
simultaneous effects and concurrent dashboard traffic still need verification.
A bounded request and explicit stops cannot guarantee a physical cutoff if
the OS, USB link or firmware fails.

### Physical Windows results, 29 December 2026

The installed TTRS 1.2024 driver (2.11.57.0) exposed Advanced Mode Racer
`044f:b696`. After a reboot the same base appeared in minimal mode
`044f:b65d`. The first two recordings contained repeating 8-byte OUT reports.
Reconnecting the base restored Advanced Mode and assigned a new USB address.
Check the active mode and address before each recording.

With the wheel in Advanced Mode, each tester ran for about seven seconds
after F5. Counts include startup and exit. Each recording also contained
one non-display OUT report, excluded from the message counts below.

| SDK | Checked messages | Classic telemetry | Idle | Other display | Telemetry reports |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1.39 | 164 | 148 | 11 | 5 | 581 |
| 2.71 | 130 | 112 | 13 | 5 | 686 |

Every message passed its length and checksum checks. Each 64-byte interrupt
OUT report on endpoint 1 containing only display data began with
`60 00 42`, a one-byte fragment length, that many message bytes, then zeros.
The first two 21-byte startup messages each used 8, 8 and 5 bytes.
Classic telemetry used consecutive chunks of 32 bytes with a possibly
shorter final chunk. The longest observed message was 233 bytes. No compact
prefix appeared in these two sessions.

Given the reassembled classic messages, `sf_pack_classic` reproduced all
1,267 corresponding reports byte for byte. Separately, for each message we
read consecutive numeric fields up to the first unsupported type and
selected the IDs handled by `sf_encode`. All 1,630 selected field encodings
matched. This checks a subset of the payload. It does not imply that the
encoder generates the entire F5 demo or that the rim renders each field.

A separate short 2.71 capture included wheel replies on endpoint 0x82.
The first non-display OUT report preceded a report with ID 0x14, then
display setup began. Input report 0x07 changed during setup and returned to
its previous state after exit. The standalone test above reproduced these display state changes without
sending the non-display report. The exact negotiation remains undocumented.

### Inspect a Windows recording

Keep raw files outside the checkout. Select only the wheel in USBPcap and
record in classic PCAP format (link type 249). Substitute the recorded bus
and device address, which can change on reconnection. The USB port number
and the USB device address can differ.

```powershell
python godot/sf1000/tools/inspect_native.py --usbpcap wheel.pcap --bus 1 --device 9
```

The inspector ignores input, completions and other devices. It reassembles
pure display fragments and prints counts by first tag. It rejects mixed,
truncated or corrupt messages. Use a recording that starts and ends between
messages. The older hex and QEMU modes still classify individual reports.

### Repeating the test on a Windows PC

Use a physical x64 Windows 11 PC with the [TS-XW driver](https://support.thrustmaster.com/en/product/ts-xw-racer-en/). Follow the installer's connection prompt and restart Windows after setup. Secure the base and keep clear of the rim and pedals during automatic calibration. Connect the base directly to the PC and leave the rim's firmware port unused.

Run these read-only [PnPUtil checks](https://learn.microsoft.com/en-us/windows-hardware/drivers/devtest/pnputil-command-syntax#enum-devices) in PowerShell. The first lists connected Thrustmaster devices. The second shows the driver for the wheel-mode ID seen in this test, including any disconnected instances.

```powershell
pnputil /enum-devices /connected /bus USB | Select-String 'VID_044F'
pnputil /enum-devices /deviceid "USB\VID_044F&PID_B692" /services /drivers
```

Check for a connected device with status **Started** and service `tmhidusb`. Substitute the detected product ID if it differs. Confirm that the wheel shows **OK** in `joy.cpl`, then close the control panel. Run the [F5 display test](https://support.thrustmaster.com/en/kb/1899-en/) on the Windows desktop with rim Wi-Fi off. Check for changing telemetry and LEDs on the physical rim. Restore Wi-Fi for Drive afterwards.

### Windows VM results on Apple silicon

Windows 11 x64 ran under UTM 5.0.9 on the M3 Mac. The 64-bit tester opened and reported **SDK STATUS: OK** with the base disconnected. Its window showed 2.67 and the executable's file version was 2.66. The device list was empty and the display test was unavailable.

UTM reported a fatal USB I/O error in both GIP startup mode (`044f:b691`) and wheel mode (`044f:b692`). Preparing the base on the Mac switched it to wheel mode. Windows recognised the TS-XW and selected Thrustmaster's `tmffbwheel.inf` version 2.11.57.0 and `tmhidusb` service. After the disconnect, PnPUtil showed **Best Ranked / Installed** for the driver and **Disconnected** for the device.

After UTM quit, the Mac's I/O Registry still listed the wheel, but both UTM's and Homebrew's libusb libraries enumerated zero devices. [UTM documents USB reset limitations](https://docs.getutm.app/guest-support/sharing/usb/) on macOS. The exact cause of this failure remains unknown. We stopped before trying direct QEMU attachment with guest resets disabled. We have no verified F5 output or TS-XW USB recording from this run.

#### Reproducing the VM setup

The [TS-XW driver package](https://support.thrustmaster.com/en/product/ts-xw-racer-en/) `2026_TTRS_2` contains x86 and AMD64 builds of `tmHidUsb.sys` and no Arm64 build. [Windows on Arm emulates apps only in user mode](https://learn.microsoft.com/en-us/windows/arm/apps-on-arm-x86-emulation). We used [UTM's Intel emulation](https://docs.getutm.app/settings-qemu/system/) to run an x64 Windows kernel.

1. Create a new **Emulate → Windows** guest with QEMU, **x86_64** architecture and a [Windows 11 x64 ISO](https://www.microsoft.com/en-us/software-download/windows11). A starting configuration for this 16 GB Mac is 2 virtual CPUs, 6 GB of RAM and an 80 GB dynamically allocated disk. Enable [UEFI, TPM 2.0 and Secure Boot support](https://docs.getutm.app/settings-qemu/qemu/). Use licensed media or Microsoft's [Enterprise evaluation](https://www.microsoft.com/en-us/evalcenter/evaluate-windows-11-enterprise) if applicable.
2. Select the USB 3.0 controller and enable [USB sharing](https://docs.getutm.app/guest-support/sharing/usb/) with **one** shared USB slot. Install the official TS-XW TTRS package inside Windows with the base detached from the guest. Follow the installer prompts. Skip firmware updates. Close Drive and keep the wheel clear for automatic calibration when connecting the base to Windows.
3. Use UTM's USB menu to attach the **Thrustmaster base**. In Windows Device Manager check the hardware IDs for `VID_044F&PID_B692`, the model seen by this Mac, and confirm that the Thrustmaster driver loaded. A generic virtual gamepad alone cannot verify the display path. UTM warns that USB reset on macOS differs from a physical connection. If the base disappears during setup, check the USB menu again.
4. Once Windows recognises the base, close the Thrustmaster control panel. Temporarily disable rim Wi-Fi and run the [SDK test](https://support.thrustmaster.com/en/kb/1899-en/) with **F5**. The 2.66 tester is `tm_sdk_win_testapp_x64.exe` in the installed `tmsdk` folder. Look for live telemetry on the rim and flashing LEDs. A changing window inside Windows alone does not establish success. No game is needed.
5. After testing, close the tester, release the device from the VM and restore rim Wi-Fi for Drive.

### Optional recording for the native port

First confirm that the F5 test actually drives the rim. For a second short test, power down the VM and check its generated QEMU arguments. [UTM 5.0.9](https://github.com/utmapp/UTM/blob/v5.0.9/Configuration/UTMQemuConfiguration%2BArguments.swift) calls its first USB redirection slot `usbredirdev0`. If that exact ID is present, the following additional QEMU arguments should record just that slot. Substitute a **new absolute file path** in a private directory writable by UTM. Use the slot only for the wheel. QEMU opens the file at startup and can overwrite it at the next boot.

```text
-set device.usbredirdev0.pcap=/absolute/private/path/wheel.pcap
```

Repeat the native test from attachment through tester exit, shut down Windows and remove the extra arguments before restarting. Keep the recording local. If UTM cannot open the file or rejects the option, remove it. A working native test is independently useful.

```sh
python3 godot/sf1000/tools/inspect_native.py --qemu-pcap /absolute/private/path/wheel.pcap
```

The [read-only inspector](tools/inspect_native.py) accepts [QEMU's little-endian USB PCAP](https://github.com/qemu/qemu/blob/v10.2.0/hw/usb/pcap.c) and counts only 64-byte interrupt OUT submissions. Input reports, control transfers and completions are excluded. It does not validate device identity or interpret a successful transfer as proof of a working display.

**Recording check on the Mac** — standalone QEMU 10.2.0 booted x86-64 UEFI with two virtual CPUs, 6 GB of RAM and the `nec-usb-xhci` controller. With two emulated USB devices, `-set` recorded only the selected one. The inspector ignored unrelated traffic, recognised both formats in added test fixtures and rejected a truncated capture. We verified the USB slot name in the running UTM guest. Recording from that slot remains untested.

### Inspect an existing hex export

For a first check, export **only** the wheel base's 64-byte interrupt OUT payloads including the report ID, one hex string per line. [Wireshark's HID Data field](https://www.wireshark.org/docs/dfref/u/usbhid.html) is one possible source. Keep full USB traces local because they may contain unrelated input. The command consumes a pre-filtered text export on standard input.

```sh
python3 godot/sf1000/tools/inspect_native.py --reports < wheel-output.hex
```

The [inspector](tools/inspect_native.py) prints counts only. It looks for the candidate `60 00` prefix and a length-delimited display message with a valid checksum. It separates idle, classic, compact and mixed reports. It cannot identify a rim from the bytes, decode startup or rule out another format. The T248 example yielded 11 classic, 5 idle, 1 mixed and 20 other reports.

## What was checked

The initial Mac inspection read the I/O Registry only. macOS did not present a separate monitor. I also compared two [official TTRS packages](https://support.thrustmaster.com/en/product/ferrarisf1000addon-en/).

| Package | API DLL file version | 64-bit diagnostic | Recognised tester labels |
| --- | --- | --- | --- |
| `2026_TTRS_1.exe` | 2.57.0.0 | `tm_sdk_api_lib_testapp_x64.exe` | 77 basic |
| `2026_TTRS_2.exe` | 2.66.0.0 | `tm_sdk_win_testapp_x64.exe` | Same 77 basic, plus 107 complete v2 names |

The support article uses the earlier filename for the TS-XW. Both packages contain 32-bit and 64-bit Windows libraries, test apps and multi-device tools. The newer diagnostic also has 18 shortened v2 labels, excluded from the count. The two lists overlap in meaning. Counting labels cannot establish how many values the rim supports.

For both versions and architectures, the API DLL exports only `talk`. The 22 named functions in each diagnostic executable include device management, input, properties and force feedback. They are exports of those programs. The DLL depends on Windows HID and DirectInput. I found no public calling convention for the dispatcher, developer headers, sample integration or macOS library. A single entry point could support more operations than its name suggests. Native LCD graphics remain unverified.

### Repeat the inspection on macOS

Run from the repository root with Python 3. The optional second command uses Xcode's LLVM tools on a local copy of the folder containing the SDK files. Keep vendor binaries outside the checkout.

```sh
python3 godot/sf1000/tools/inspect_native.py
python3 godot/sf1000/tools/inspect_native.py --sdk-dir /path/to/tmsdk
```

The [inspector](tools/inspect_native.py) reads known file names, named exports and fixed-width tester labels. Changes to names, formats or translations may cause omissions. The [tests](../tests/sf1000_native.py) use fixtures. Both sets of real export tables were also cross-checked independently with Python's `pefile`.

## Question for Thrustmaster

Draft for [technical support](https://support.thrustmaster.com/en/contact-en/) to route to the game integration team.

> We develop a Godot racing game on Apple silicon. Our original Wi-Fi Ferrari SF1000 on a TS-XW already receives F1 2020 telemetry. Can independent developers obtain the native telemetry SDK, headers, a sample and integration terms? Is there a macOS arm64 library or a documented USB interface for this base? Which v2 navigation and gap fields does this rim display? Can a game supply a custom page, circuit polyline, marker positions or bitmap frames on the factory firmware? If so, which formats and update rates are supported?
