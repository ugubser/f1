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
