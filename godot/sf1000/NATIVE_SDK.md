# What can Drive put on the SF1000 display?

*Wi-Fi SF1000 on a TS-XW, Apple silicon Mac, 27 December 2026*

**Keep using [Drive with SF1000](README.md) over Wi-Fi.** Thrustmaster's native mode can feed more telemetry through the base. I found no public interface for drawing a circuit, moving a map marker or streaming frames to the factory LCD. The Windows driver includes a runtime and diagnostics. I couldn't find the developer package needed to integrate them into Drive on macOS.

## Try the built-in pages now

With telemetry active and the wheel menu closed, turn **E5**, the small dial to the left of the centre dial below the LCD. Select **Advanced / Circuit Car** for racing or **Developer Mode** to inspect individual values. Turn **E6**, the matching right dial, to change pages. Press E6 to switch brightness modes.

The [wheel manual](https://ts.thrustmaster.com/download/accessories/Manuals/SF1000/FWheel_Add-On_Ferrari_SF1000Edition_User_Manual.pdf#page=14) marks all six example Developer Mode pages as available over UDP and native. They display diagnostics. The illustrated F1 tyre and component diagrams are native-only examples. Actual pages depend on firmware, game and data supplied. Only speed, gear and rev lights have been verified on this rim with Drive.

## What the native path would add

The [native connection](https://support.thrustmaster.com/en/kb/1899-en/) runs from a compatible game through the wheel base to the rim, with rim Wi-Fi off. On PC, Thrustmaster specifies Windows 10 or 11 and the TTRS driver for the TS-XW. The F5 test exercises the screen and LEDs with sample data. A successful test would establish that the native connection works on that PC.

The [current Drive sender](tools/display.gd) already has speed, gear, revs, inputs, lap times, sectors, race position and distance. Interactive adds tyre condition, flags, pit status and penalties. Here is what the native tester suggests investigating if Thrustmaster grants SDK access.

| Goal | Evidence and remaining question |
| --- | --- |
| Racing dashboard | Test pages include personal best delta, gaps to the cars ahead and behind, and sector status. Confirm which fields the rim renders. Supply only values available in the active Drive mode. |
| Map and nearby cars | The newer tester has coordinates, turn instructions and a proximity indicator. These are generic SDK fields shared across products. No SF1000 page or interface for uploading a track outline, placing markers or rotating a layer was documented. |
| Whole game | A video or bitmap interface and a known update rate would be needed. Neither appears in the public material. [Counter-rotation](FIRMWARE.md#what-drive-could-supply) would be possible on the Mac if the wheel could receive the result. |

For an initial integration, verify the units and sign of the SDK's personal best delta against [Time Trial](../drive/trial.gd#L236). Drive has a finite millisecond value when the player's local best crosses the same station. A recorded opponent is a different reference. The [race standings](../drive/race_hud.gd#L102) give gaps in metres or laps. A timed gap requires valid passage times at the same point. Similarly, the [minimap](../drive/hud.gd#L619) uses local circuit coordinates. They cannot be sent as latitude and longitude.

## What was checked

On this Mac the active base appeared as USB `044f:b692`, a joystick with a 64-byte maximum HID output report. Its descriptor declares vendor-specific output. macOS did not present a separate monitor. Report size alone establishes neither the protocol nor its bandwidth.

I inspected both [official TTRS packages](https://support.thrustmaster.com/en/product/ferrarisf1000addon-en/) as files. Neither installer nor any Windows program was run. The Mac check read the I/O Registry only. No USB output, wheel settings or firmware changes were involved.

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
python3 godot/tests/sf1000_native.py
```

The [inspector](tools/inspect_native.py) reads known file names, named exports and fixed-width tester labels. Changes to names, formats or translations may cause omissions. The [tests](../tests/sf1000_native.py) use fixtures. Both sets of real export tables were also cross-checked independently with Python's `pefile`.

## Question for Thrustmaster

Draft for [technical support](https://support.thrustmaster.com/en/contact-en/) to route to the game integration team.

> We develop a Godot racing game on Apple silicon. Our original Wi-Fi Ferrari SF1000 on a TS-XW already receives F1 2020 telemetry. Can independent developers obtain the native telemetry SDK, headers, a sample and integration terms? Is there a macOS arm64 library or a documented USB interface for this base? Which v2 navigation and gap fields does this rim display? Can a game supply a custom page, circuit polyline, marker positions or bitmap frames on the factory firmware? If so, which formats and update rates are supported?
