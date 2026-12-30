# SF1000 and TS-XW Windows reference

Use these files offline on the Mac. They contain measurements from the original SF1000 and a TS-XW in Windows advanced mode (044f:b696). Keep the SDK, raw USBPcap files, driver logs and machine settings local. The offline tests need none of them.

## What the display receives

[Classic catalogue](classic.csv) lists every ID seen during the two SDK F5 demos on 29 December 2026. Both sent IDs 5 through 82. The 1.39 sample contained 2,363 fields in 148 updates and the 2.71 sample contained 3,246 fields in 112 updates. Counts measure occurrences in these recordings. They do not specify refresh rates.

- The ID, tag, observed payload lengths in bytes and counts come directly from checksum-verified USB messages. Multiple lengths are separated by a slash. IDs are decimal and tags are hexadecimal.
- The 77 basic UI names occur in both x64 testers. Spelling is preserved. A verified mapping has independent encoder comparisons or a physical display test. An inferred mapping uses UI order, type, sample values and grouping. Similar adjacent fields can be swapped. ID 5 has no established label.
- The drive_usb column marks the 35 properties that the current sender can emit. It makes no claim about which page shows a value or whether each simulated quantity has been calibrated. See the [session and tyre experiments](../NATIVE_SDK.md).
- [Extended labels](v2.txt) lists all 125 distinct lower-case labels visible in the 2.71 tester in file order. The older tester had none in that format. A trailing dot marks one of 18 shortened labels. The other 107 fit the UI format without an explicit truncation mark. These names have no verified one-to-one correspondence with classic IDs. For example, tyre_pressure is a UI label, not evidence of working SF1000 pressure telemetry.
- A tester can expose more properties than a particular wheel subscribes to. Neither the UI nor the F5 samples enumerate every possible firmware feature. A missing field needs a game data source, a known encoding and a page that displays it.

### Wire format

Each line in [1.39](sdk-1.39.hex) and [2.71](sdk-2.71.hex) is one complete inner message from the synthetic demo, in hex. The first four classic updates of each demo cover all 78 IDs. No session identifiers, input reports, host timestamps or device descriptors are included. Keep these as offline decoder examples.

Multi-byte numbers are little-endian. The inner header is D0 63, total size (u16) and checksum (u16). See [the inspector](../tools/inspect_native.py) for checksum and HID reassembly. The body contains consecutive records.

| Tag | Record layout following the tag |
| --- | --- |
| 43, 54, 46 | One-byte ID followed by 1, 2 or 4 bytes respectively |
| 40 | Total record size (u16), payload length (u32), ID (u16), payload |
| 50 | Total record size (u16), observed capacity (u16), ID (u16), text without a trailing NUL |

The size includes the tag. A tag gives the storage width. Units and signedness depend on the property. Tag 40 includes four-element arrays and the five-byte rev LED payload of ID 75. The three vertical LEDs use 70, 71 and 72 for yellow, red and blue. For the tyre page, treat 36 and 77 as provisional. One of four percentage observations disagreed with the wear hypothesis. Drive has one temperature and one wear estimate per set.

To recount a local wheel-only capture, use its original USB bus and device address. This prints counts without exposing field values.

```sh
python3 godot/sf1000/tools/inspect_native.py --usbpcap SAMPLE.pcap --bus 1 --device 9 --fields
```

## Isolated force feedback

[force.csv](force.csv) contains all 263 64-byte interrupt OUT submissions to endpoint 1 from one wheel-only recording. Each row keeps the elapsed microseconds since the first submission, a phase label and the full report including zero padding. The phase labels come from the stationary test log and the gaps between acquisitions. The five startup and two exit reports belong to the overall session. Host timing includes driver latency. Treat this file as evidence for offline comparison only. Sending a recording back to the base would bypass the current foreground, strength, timeout and stop controls.

The [stationary test](../tools/check_force.gd) uses a separate two-second Space hold per stage, with an 800 ms ramp and a release interval long enough to free the previous effect. The [DirectInput helper](../native/force_windows.c) skips allocating unused zero-strength conditions in isolated mode. The dashboard stayed off. The helper recorded three acquisitions and 22 sine cycles. No force sensor was used.

| Phase | DirectInput request at plateau | Reports | Observed effect traffic | Peak absolute steering offset |
| --- | --- | ---: | --- | ---: |
| Spring | 4000 coefficient, 800 saturation, 90 ms | 103 | 1 definition, 28 changes, 70 starts, 2 stops, 2 session reports | 0.009 |
| Damper | 200 coefficient and saturation, 90 ms | 106 | 1 definition, 29 changes, 72 starts, 2 stops, 2 session reports | 0.015 |
| Kerb | 800 magnitude, 70 ms period and duration | 47 | 1 definition, 7 changes, 21 explicit starts, 16 stops, 2 session reports | 0.060 |

Only the rumble was felt in this run. The earlier spring check with deliberate steering confirmed resistance. Damping still needs a moving-rim check. The samples show what the driver sent. They cannot measure physical torque or prove that the firmware honoured each duration.

### Report observations

Offsets are decimal from the report ID at byte zero. Byte values below are hexadecimal. Interpretations are limited to this run on B696. The [offline inspector](../tools/inspect_native.py) recognises these forms and leaves other layouts unclassified.

- Session reports begin with `60 01`. Byte 2 was `04` at startup, `05` around each acquisition and release, and `00` at exit. Their exact functions remain unverified.
- Effect reports begin with `60 00 01`. All three effects used the same apparent slot in separate acquisitions. The capture does not establish multi-slot addressing, mixing or coexistence with dashboard fragments.
- `E4` at byte 3 introduces a condition. Byte 28 was `06` for spring and `07` for damper. Bytes 30–31 matched the requested 90 ms. At offsets 4 and 12 there were two pairs of equal little-endian 16-bit words.
- `8E 73` at offset 3 changed those pairs at offsets 5 and 9. Final pairs were 12974 and 2182 for spring, 654 and 655 for damper. These are measured integers. Do not assume a simple linear conversion from DirectInput conditions.
- `EB` at byte 3 introduced the sine. Byte 22 was `03`. The words at 10 and 24 both read 70. The period and duration were equal, so their locations cannot be distinguished from this sample. The initial magnitude at offset 4 was 108. Changes used `8E 01` at offset 3 and a word at 5. All eight observed values match truncating the requested magnitude multiplied by 32767 and divided by 10000. Other waveforms, signs and scales remain untested.
- `89 01` and `89 00` at offset 3 correlate with start and stop. The first sine definition and 21 explicit starts line up with 22 logged cycles. Some changes replace a stop/start pair with an update/start pair. All three phases end with two stops and a session report, consistent with immediate cancellation and later release.

To repeat on Windows, close other wheel clients, rebuild the helpers and use the commands below from a Command Prompt at the repo root. Start USBPcap for the wheel address only before launching the check. Keep the base secured, centre the rim and hold Space only when ready. Release to stop. Wait for Ready and press again for each stage. Esc exits. Never use a stale USB address after reconnecting.

```bat
call "godot\sf1000\Build USB.cmd"
call "godot\sf1000\Check SF1000 spring.cmd" --series
python godot\sf1000\tools\inspect_native.py --usbpcap SAMPLE.pcap --bus 1 --device 9 --effects
```

### Offline force model

The [C encoder](../native/tsxw_effects.c) reproduces the 263 reports from
the isolated recording, including padding. Run `python3 godot/tests/sf1000_native.py`
from the repository root to compare every byte without opening a device.
The [fixtures](../../tests/sf1000_effects.c) reconstruct the intermediate
levels from the ramps and use the recorded command order. The CSV does
not include the corresponding DirectInput request at each instant. This
is a fit to one recording. It needs independent paired observations.

For a nominal strength `s`, the two equal left/right pairs are consistent
with the following integer model. Each division discards the remainder.

| Effect | Slope input `c` | Level input `t` |
| --- | --- | --- |
| Spring | `(5 * s * 99 + 50) / 100` | `5 * s / 6` |
| Damper | `s` | `s` |

The first pair is `(c + 10000) * 65535 / 20001 - 32767`. The second is
`t * 32768 / 10001`. These values match both plateaus and all 57
condition changes. Sine magnitude follows the separate rule above. Other
scales can agree at the sampled points. No physical torque follows from
these conversion factors.

The [single-cycle check](../native/bench_test.h) uses only the recorded
sine definition at 33, the first magnitude update to 333, and one start.
It also issues session and stop commands. It has no capture reader and
never loads a spring or damper. Drive does not start this experiment.
The [physical Mac check](../NATIVE_SDK.md#ts-xw-force-feedback-on-mac)
confirmed a vibration on B692 using this sequence with the display closed.

The [Mac steering check](../README.md#spring-and-damping-on-mac) selects
one condition per paddle hold. It follows all 29 spring or 30 damping
levels from the corresponding PC ramp. The Mac schedules renewals using
live steering and paddle input for up to five seconds. The helper never
loads the recording or mixes effects. Drive suspends dashboard output
during the test. The offline tests compare both ramps against the recording
and exercise cancellation with a simulated clock.

## Continue on the Mac

For the combined G55 game and USB dashboard, start with the [Mac launch guide](../README.md#race-on-a-mac-with-usb). For diagnostics, use the following checks on the same checkout.

1. From the repo root, run `python3 godot/tests/sf1000_native.py` with Xcode Command Line Tools installed. These tests use the committed samples without a connected wheel.
2. Prepare the TS-XW in [wheel mode](../../DRIVE.md#ts-xw-on-mac), switch off rim Wi-Fi and run `sh "godot/sf1000/Drive with SF1000 USB.command" --probe`. Save the product ID, output size and ForceFeedback status. This step sends no display or motor commands.
3. Follow the [macOS USB checklist](../README.md#experimental-macos-usb-port). With Drive closed, use `--demo` for a 15-second display test. On the [tested M3 Mac](../NATIVE_SDK.md#physical-mac-results-29-december-2026), B692 advertised output ID `0A` and the unchanged Windows `60` reports produced visible gear, speed and rev lights. Use the launcher without arguments for the in-game check.
4. The standalone Mac kerb check worked without Apple's ForceFeedback interface. See the [Mac findings](../NATIVE_SDK.md#ts-xw-force-feedback-on-mac), [kerb check](../README.md#one-kerb-vibration-on-mac) and [separate spring and damper checks](../README.md#spring-and-damping-on-mac). The [0.51.8 racing helper](../NATIVE_SDK.md#mac-racing-feedback) shares the display connection across three effect slots. The single-slot capture validates the standard individual encodings. Firm changes the spring slope and rumble strength. Kerbs and impacts share the third slot. Separate addressing is based on the Linux implementation. The driver felt kerbs and hits on both slots in isolation and a slight kerb vibration while driving. The 1.5× and 2× sine updates extrapolate above the recording. Their physical effect remains unverified.
