# What can Drive put on the SF1000 display?

*Wi-Fi SF1000 on a TS-XW, Windows 11 x64 and Apple silicon Mac, December 2026*

[Drive on Windows](README.md#drive-on-windows-over-usb) and the
[standalone test](native/windows.c) use the TS-XW HID interface with the
installed driver. Neither requires the SDK DLL or tester. The macOS launcher
uses Wi-Fi. Custom graphics remain unverified.

## Live Drive telemetry

The opt-in [launcher script](tools/live.gd) loads the regular game and
samples its current Drive session on the main thread at up to 20 Hz. The
[USB sender](tools/usb.gd) shares the Wi-Fi sender's pause, focus, controller
and personal-best handling. A worker sends the latest snapshot through the
child process's stdin. There is no network listener. The Windows helper
accepts typed telemetry only, discards superseded snapshots and starts a
display session on demand. It sends the end command on pipe closure or after
500 ms without fresh data.

A record is 28 bytes, little-endian. Bytes 0-3 are ASCII `DRV1`. Bytes
4-7 hold ASCII gear, LED count, marshal flag and a reserved zero. Six
unsigned 16-bit values follow for speed in tenths of km/h, RPM, tenths of
RPM percent, lap number, race position and a reserved zero. Two unsigned
32-bit values give elapsed and best lap time in milliseconds. Missing lap,
position and best values are zero and omitted on USB. The helper explicitly
clears inactive flag fields on every sample.

| Drive warning | Pipe flag | Classic property | Physical side lights |
| --- | ---: | ---: | --- |
| Local yellow, safety car, VSC or restart | 1 | 70 | Yellow |
| Stopping or red | 2 | 71 | Red |
| Blue | 3 | 72 | Blue |

Each color was confirmed on the physical rim with an isolated test. A
headless Godot 4.8 Monaco run used scripted throttle input and the real
Drive simulation. Two driving intervals produced 82 checked dashboard
messages across gears 1-5 and all 15 rev-light counts. The USB capture
showed session shutdown at pause and exit, and a fresh activation on resume.
Test the game-to-pipe mapping offline from the repository root with
`godot --headless --path godot --script res://sf1000/tools/check_usb.gd -- --drive monaco`.
This test also exercises Interactive flag priority and clearing without
opening a controller for output.

## Run the standalone display test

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

## What the native path would add

The [native connection](https://support.thrustmaster.com/en/kb/1899-en/) runs from a compatible game through the wheel base to the rim, with rim Wi-Fi off. On PC, Thrustmaster specifies Windows 10 or 11 and the TTRS driver for the TS-XW. The F5 test exercises the screen and LEDs with sample data. Both local testers drove the LCD and LEDs in the manual F5 tests.

The [Wi-Fi Drive sender](tools/display.gd) already has speed, gear, revs, inputs, lap times, sectors, race position and distance. Interactive adds tyre condition, flags, pit status and penalties.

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

The Windows runtime uses Windows HID, DirectInput and the TTRS driver. [CrossOver's USB guidance](https://support.codeweavers.com/using-usb-devices-with-crossover) gives no assurance for this device-specific path. A port can share the encoder and later use [HIDAPI](https://github.com/libusb/hidapi) or [Linux hidraw](https://docs.kernel.org/hid/hidraw.html) once we know the reports that the base accepts.

The Mac's cached HID descriptor for `044f:b692` declares output report ID `0x0A` with 63 data bytes. The [community Linux TS-XW driver](https://github.com/Kimplul/hid-tmff2/blob/431d0b63e2b7bbd51251f07a5a65adb67b980564/src/tmtsxw/hid-tmtsxw.c) substitutes `0x60` in its descriptor. A Windows display path and the T248 recording also use `0x60`. The Windows driver handles the two models differently. Some reports can carry force feedback alongside telemetry.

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
