# What can Drive put on the SF1000 display?

*Wi-Fi SF1000 on a TS-XW, Apple silicon Mac, 27 December 2026*

**Keep using [Drive with SF1000](README.md) over Wi-Fi.** The [portable C99 prototype](native/telemetry.h) reproduces two telemetry formats from Thrustmaster's Windows SDK 2.66 on macOS and Linux. It produces bytes in memory. It does not talk to USB, change wheel settings or replace the working Wi-Fi sender.

The missing step is to verify the conversation between the TS-XW and its Windows driver. Even with a working transport, a custom map would require a drawing interface. I found no public interface for sending a circuit, placing markers or streaming frames to the factory LCD.

## Try the built-in pages now

Once Drive is unpaused and the wheel shows live speed or gear, close the wheel menu. Turn **E5**, the small dial to the left of the centre dial below the LCD. Select **Advanced / Circuit Car** for racing or **Developer Mode** to inspect individual values. Turn **E6**, the matching right dial, to change pages. Press E6 to switch brightness modes.

The [wheel manual](https://ts.thrustmaster.com/download/accessories/Manuals/SF1000/FWheel_Add-On_Ferrari_SF1000Edition_User_Manual.pdf#page=14) marks all six example Developer Mode pages as available over UDP and native. They display diagnostics. The illustrated F1 tyre and component diagrams are native-only examples. Actual pages depend on firmware, game and data supplied. Speed, gear, rev lights and access to the diagnostics were confirmed on this rim with Drive.

## What the native path would add

The [native connection](https://support.thrustmaster.com/en/kb/1899-en/) runs from a compatible game through the wheel base to the rim, with rim Wi-Fi off. On PC, Thrustmaster specifies Windows 10 or 11 and the TTRS driver for the TS-XW. The F5 test exercises the screen and LEDs with sample data. A successful test would establish that the native connection works on that PC.

The [current Drive sender](tools/display.gd) already has speed, gear, revs, inputs, lap times, sectors, race position and distance. Interactive adds tyre condition, flags, pit status and penalties.

| Goal | Evidence and remaining question |
| --- | --- |
| Racing dashboard | Test pages include personal best delta, gaps to the cars ahead and behind, and sector status. Confirm which fields the rim renders. Supply only values available in the active Drive mode. |
| Map and nearby cars | The newer tester has coordinates, turn instructions and a proximity indicator. These are generic SDK fields shared across products. No SF1000 page or interface for uploading a track outline, placing markers or rotating a layer was documented. |
| Whole game | A video or bitmap interface and a known update rate would be needed. Neither appears in the public material. [Counter-rotation](FIRMWARE.md#what-drive-could-supply) would be possible on the Mac if the wheel could receive the result. |

The SDK tester formats the three deltas in milliseconds. [Time Trial](../drive/trial.gd#L236) calculates elapsed time minus the player's best passage time at the same station. Check the sign convention on the rim before using it. Omit the field if the reference is a recorded opponent or the delta is unavailable. The [race standings](../drive/race_hud.gd#L102) give gaps in metres or laps. Timed gaps need passage times at the same point. Similarly, the [minimap](../drive/hud.gd#L619) uses local circuit coordinates. They cannot be sent as latitude and longitude.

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

The offline suite runs from the repository root on macOS or Linux with Python 3 and a C99 compiler.

```sh
python3 godot/tests/sf1000_native.py
```

The [tests](../tests/sf1000_telemetry.c) compile into a temporary directory. They check individual reference messages, invalid inputs, short buffers and the aggregate Adler-32 of all 8,192 subsets of a fixed sample in each format. They need no Windows binaries or hardware.

For independent verification I ran only the numeric conversion and message formatting routines of the x64 2.66 DLL in an isolated x86 emulator. It had memory buffers and a synthetic profile requesting the test fields, with no host APIs, USB or network. No installer, test app or Windows driver ran. The original package was [2026_TTRS_2](https://support.thrustmaster.com/en/product/ferrarisf1000addon-en/). Vendor files and emulation tooling are outside this repository.

- On Apple silicon, all 16,384 fixed-sample messages and 4,096 additional messages with varied inputs matched byte for byte.
- A headless Drive 0.48.0 run produced 140 Monaco Solo and 140 Monza Interactive samples on the M3 Mac. Both encodings of all 280 matched there and in isolated ARM64 and x86-64 Linux guests. The guests ran the C tests using the Mac's samples. These runs used fresh snapshots and did not test USB or the additional gap fields on hardware.
- The classic encoder reproduced all 17 display messages in an independent [T248 recording](https://github.com/firreram/t248-simhub-plugin/blob/bee7caa509cec5692dbd42d9f34ee0debc3b95a7/General_Info.txt). That recording concerns another wheel model.

## What remains before a USB test

The Windows runtime uses Windows HID, DirectInput and the TTRS driver. [CrossOver's USB guidance](https://support.codeweavers.com/using-usb-devices-with-crossover) gives no assurance for this device-specific path. A port can share the encoder and later use [HIDAPI](https://github.com/libusb/hidapi) or [Linux hidraw](https://docs.kernel.org/hid/hidraw.html) once we know the reports that the base accepts.

The Mac's cached HID descriptor for `044f:b692` declares output report ID `0x0A` with 63 data bytes. The [community Linux TS-XW driver](https://github.com/Kimplul/hid-tmff2/blob/431d0b63e2b7bbd51251f07a5a65adb67b980564/src/tmtsxw/hid-tmtsxw.c) substitutes `0x60` in its descriptor. A Windows display path and the T248 recording also use `0x60`. The Windows driver handles the two models differently. Some reports can carry force feedback alongside telemetry.

The best next evidence would be a device-specific, bidirectional trace of the [official Windows F5 test](https://support.thrustmaster.com/en/kb/1899-en/) on a TS-XW with this model of rim, from application startup to exit. The native test requires rim Wi-Fi off. Leave it on for the working Drive launcher. Check device identification, requested fields, format selection, update intervals, fragmentation and shutdown before considering an output transport. Official protocol documentation would also resolve these questions.

For a first check, export **only** the wheel base's 64-byte interrupt OUT payloads including the report ID, one hex string per line. [Wireshark's HID Data field](https://www.wireshark.org/docs/dfref/u/usbhid.html) is one possible source. Keep full USB traces local because they may contain unrelated input. The command consumes a pre-filtered text export on standard input.

```sh
python3 godot/sf1000/tools/inspect_native.py --reports < wheel-output.hex
```

The [inspector](tools/inspect_native.py) prints counts only. It looks for the candidate `60 00` prefix and a length-delimited display message with a valid checksum. It separates idle, classic, compact and mixed reports. It cannot identify a rim from the bytes, decode startup or rule out another format. The T248 example yielded 11 classic, 5 idle, 1 mixed and 20 other reports.

## What was checked

The Mac inspection read the I/O Registry only. macOS did not present a separate monitor. I also compared two [official TTRS packages](https://support.thrustmaster.com/en/product/ferrarisf1000addon-en/).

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
