# SF1000 display and pause history

**Drive 0.51.1 for Apple silicon** includes the dashboard. The game, display launcher and TS-XW launcher use the same saved controls, lap records and shader cache. The full download runs without a separate Godot editor. The dashboard needs a Wi-Fi SF1000. The SF1000 Edition-WO can still use the USB controls.

## Pair the Wi-Fi edition

1. Set up the [TS-XW and pedals](../DRIVE.md#ts-xw-on-mac) in Drive. The display uses Wi-Fi independently of the USB steering, pedals and [paddle assignments](../DRIVE.md#gearbox-and-paddles).
2. Connect the rim and the Mac to the same local network. On the rim enable UDP and select the F1 2020-compatible option if prompted. Note the IP and MAC addresses on its Wi-Fi page. See Thrustmaster's [telemetry modes](https://support.thrustmaster.com/en/kb/1899-en/) and [UDP settings](https://support.thrustmaster.com/en/kb/1786-en/).
3. Open [Drive Las Vegas with SF1000.command](../Drive%20Las%20Vegas%20with%20SF1000.command) for the Strip, [Drive Singapore with SF1000.command](../Drive%20Singapore%20with%20SF1000.command) for Marina Bay or [Drive with SF1000.command](../Drive%20with%20SF1000.command) for Monaco. Keep the shortcuts beside the app. For an existing game, pause and click **SF1000** under the controls. Enter the two addresses and click **Pair & enable**. Allow Local Network access if macOS asks. Close the wheel menu to view telemetry.
4. Look for **Matched**. Click **Done**, centre the wheel, release the pedals and press **Enter**. Drive a straight in Solo practice. Compare the speed, gear and rev lights on the dashboard with the HUD. Then try **Gears → Assisted manual**.

Both display launchers recheck a saved pairing at startup. All other launchers begin with output off. **Turn off** retains the addresses. **Forget** clears the saved pairing and prevents reimport from an older file. Switching circuits keeps an enabled dashboard selected and checks the address again. Leaving Drive closes the sender.

### Moving from 0.48.0

A checkout can read the companion's private `godot/sf1000/tools/wheel.local`. The exported game looks for `sf1000/tools/wheel.local` beside the app. If you kept the companion elsewhere, enter the two values in setup once. Drive saves a successful match in `user://viewer-sf1000.cfg`. The ordinary `viewer-drive.cfg` and existing Automatic ghosts work as before. An older temporary companion session could discard its own changes on exit.

## Status and recovery

- **Checking** means the game is checking the specified private IPv4 address against the rim's MAC in the Mac's local ARP table. Both must be on the same network segment. Guest Wi-Fi can isolate devices.
- **Matched** means the addresses matched. UDP has no acknowledgement from the display. If the screen stays blank, check UDP mode, the selected dashboard and the Mac's Local Network permission.
- **SF1000 off** while driving means the match expired and failed, or a send failed. Driving continues. Pause and open **SF1000**. If the router changed the rim's IP, enter the new address and pair again. **Reconnect** retries an active sender.
- The sender targets only that address on UDP port 20777, at up to 20 Hz. It skips missed frames, holds through address checks and stops queuing data on pause or disconnect. The wheel may keep the last reading. Drive checks again after 60 seconds when driving. The game never starts the base helper, sends force effects or updates firmware.

The [F1 2020 packets](https://f1-2020-telemetry.readthedocs.io/en/stable/telemetry-specification.html) carry speed, gear, RPM, rev lights, a suggested gear when available, inputs, timing, sectors and race position. Interactive adds tyre compound, wear, temperature, pit status, penalties and flags. The tyre model repeats one temperature and wear value per set across all four tyres. Unmodelled values such as fuel and ERS may show zero. Which fields appear depends on the selected dashboard.

## Read a stop

The first stop reason stays above setup while the pedal prompt changes. The three most recent stops are available under **SF1000** with or without a paired rim. **Copy recent** copies only those summaries. The local `user://viewer-pauses.log` records time, reason, circuit, mode, lap, elapsed seconds and speed. It starts over at 128 KiB. It excludes raw keys, device identifiers, addresses and credentials.

- **Window lost focus**. Return to Drive, centre the wheel and release all pedals before pressing Return.
- **Controller disconnected**. Reconnect, check the bars and resume explicitly. You can also switch to the keyboard.
- **Barrier impact**, **Outside track limits** or **Car contact**. Choose **Recover on track** or press **R**. A recovery invalidates the lap. Time trials restart at the flying start.
- Recorded challenges can pause if a recording is interrupted. Finishes have their own entry. Solo and Interactive racing work offline.

## Verification

From the repository root with Godot 4.8 installed, run the following checks. They use mock network lookups, an actual UDP receiver on loopback and simulated controller inputs. No live account or paired rim is required.

```sh
python3 godot/tests/wheel_launchers.py
python3 godot/tests/sf1000_launchers.py
godot --headless --path godot --script tests/sf1000.gd -- --drive monaco
godot --headless --path godot --script tests/gearbox.gd
godot --headless --path godot --script tests/drive_gears.gd -- --drive monaco --race
```

The owner verified speed, gear and rev lights on a physical Wi-Fi SF1000, TS-XW and M3 MacBook Air with the 0.48.0 companion. The integrated 0.49.0, 0.50.0 and 0.51.1 apps have been checked in software on Linux. [Singapore](../SINGAPORE_DRIVE.md) uses [track ID 12](https://f1-2020-telemetry.readthedocs.io/en/stable/telemetry-specification.html#track-ids). The sender and packet checks cover all four circuits. The [F1 2020 track list](https://f1-2020-telemetry.readthedocs.io/en/stable/telemetry-specification.html#track-ids) predates [Las Vegas](../LAS_VEGAS_DRIVE.md). Drive sends the specified unknown value (−1) with the 6,155 m model length and 80 km/h pit limit. The rim may leave the venue name blank. Real macOS permission prompts, paddle assignments and rim behaviour need a Mac run.

## Standalone 0.48.0 companion

The old launchers in this folder forward to regular Drive when the integrated launchers are present. A standalone copy of this folder, or an explicit `DRIVE_PACK` pointing to a 0.48.0 game pack, still runs the isolated observer. Keep the extracted `F1-Drive-0.48.0-macOS` folder in Downloads or put this folder beside that app. Use the [Godot 4.8 editor](https://godotengine.org/download/archive/4.8-stable/) in Applications, in the companion's `tools` folder or set `GODOT` to its executable.

For that older observer only, put the rim's IP and MAC on one line separated by a space in `tools/wheel.local`. Keep the file private. [Trace Drive.command](Trace%20Drive.command) runs diagnostics alone. [Drive with SF1000.command](Drive%20with%20SF1000.command) requests display output. The temporary profile copies only the usual calibration. Its settings and lap records expire on exit. The companion retains `Drive pauses.log` and its own `Cache` folder. Its frame-based observer can report **Unclassified pause**.

Run `sh godot/sf1000/tools/check.sh` with the old pack to verify the standalone observer. Its scripts, local pairing file and cache are excluded from new exports. See the [firmware findings](FIRMWARE.md) for the limits of display control.
