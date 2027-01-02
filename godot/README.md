# F1 Replay in Godot · 0.58.0

The viewer starts offline above Fairmont. Press **O** to browse completed races by season, month and circuit from 2023 through the current year. Press **Z** or click the circuit name to cycle through 26 offline tours. **B** opens the reference race at that venue. Select another year through **Sessions**.

### Start a race

Open a Drive shortcut or press **F3** in the native viewer. [Single Race](DRIVE.md#single-race) offers 479 entries across the [24 rounds of 2024](DRIVE.md#2024-calendar). Try **Circuit → Bahrain**, **Driver → Charles Leclerc** and **Go to grid**. The default ten laps allow a stop on lap 4. Choose **Warm-up** first for an untimed dry practice run in your car. Pause and press **P** to return to the grid.

[Performance](DRIVE.md#car-performance) shows how each team handles that circuit. To feel the difference, try Monza in a McLaren, then a Sauber. **Equal cars** keeps the liveries, drivers, grids and strategies and gives the whole field identical equipment.

[Race weekend](DRIVE.md#race-weekends) lets you set your own grid. For the full Miami sequence choose **Single Race → Miami → Race weekend**, or select **Format → Race weekends** for a saved season. Shanghai, Miami, Spielberg, Austin, Interlagos and Lusail include Sprint Qualifying and a separate Sprint before Grand Prix qualifying.

Choose [**Campaign**](DRIVE.md#campaign) for the 2024 season from Bahrain to Abu Dhabi. Older six-round campaigns remain playable in their original slots. Select a driver, pace, rules, weather and distance. **Create season** opens the overview. Select **Race** to prepare your grid or **Warm-up** to practise first. After the flag, wait for **Round saved** and press **Enter** or the wheel’s mapped **Start / pause**. Select **Drivers** or **Constructors** for standings, or choose a finished race for its classification. Reopen **Start → Campaign** to resume from your last completed round.

[Start](DRIVE.md#start-menu) also offers Practice, Time Trial, Historical Challenge, Replay, Tour and Settings. Use the paddles, Start / pause and Camera to move, select and go back once mapped. **F3** opens Start during a session. The mapped Pit request does the same while paused, except in warm-up where it returns to the grid.

### Visual review

[G51b](REFRESH.md) is the default in Tour, historical replay and Drive. Try **Shift+C** while following a car in a replay or driving any of the 24 courses. The **TV pod** frames the helmet, steering wheel and halo. Press **V** in Drive to adjust the mount or choose **TV pod** for one replay pane in **Cameras**.

Open [Review Visuals.command](Review%20Visuals.command) beside the Mac app or run `godot --path godot -- --visual-study` for the seven matched runs at Monza, Monaco and Singapore. Press **1–7** to choose a run, **F** for the reference frame, **Tab** to switch between Classic and G51b, and **C** to change cameras. The [G51a study](VISUALS.md) documents the reference footage and original measurements. Review settings stay in that window.

### TS-XW wheel and pedals

On the M3 MacBook Air, keep the extracted folder together. Read the [startup precautions](TS-XW.txt) before connecting power. Once the wheel has stopped moving, open [Check Wheel.command](Check%20Wheel.command) to test the base, Ferrari rim and pedals. Use **Open Drive** in the full download or [Drive TS-XW.command](Drive%20TS-XW.command) to start at Monaco. The [wheel guide](DRIVE.md#ts-xw-on-mac) covers calibration, shortcuts, switching to the Copilot and the optional startup helper.

For a TS-XW with the original SF1000, turn off rim Wi-Fi and open [Drive with SF1000 USB.command](Drive%20with%20SF1000%20USB.command). Drive prepares a base in startup mode and opens Start at Monaco. Stay clear until calibration ends. All 24 circuits use the same dashboard. Open [Drive Bahrain with SF1000 USB.command](Drive%20Bahrain%20with%20SF1000%20USB.command) to start at the season opener. In a checkout the shortcut builds the USB helpers with Xcode Command Line Tools and Rust. The full download includes them in `Wheel Tools`.

Open **SF1000** to see the compound, wear, remaining life and temperature. **Check tyres** compares two known sets on the rim while paused. On a calibrated TS-XW in wheel mode, [experimental Mac racing feedback](sf1000/README.md#mac-racing-feedback) starts with **All effects** and **Firm** steering. Adjust **Kerbs** and **Collisions** independently from 1× to 2× under Firm. Select **Standard** for lighter steering or **Collisions** to isolate impacts with barriers and other cars. **Space** pauses the car and force output. **Resume** restores the selection. Choose **Off** for the display alone. After sleep, press **Return** if Drive shows **Reconnect**.

For a Wi-Fi SF1000, open [Drive with SF1000.command](Drive%20with%20SF1000.command) or select **SF1000** while paused. The [display and pause history](sf1000/README.md) live in the regular app alongside your calibration and lap records. The screen shows the first cause of a pause and the last three stops. Display output is opt-in.

Open **Gears** in setup to choose **Automatic**, **Assisted manual** or **Manual**. Assign downshift to the left paddle and upshift to the right. **Z** and **X** work in both manual modes. See the [gearbox guide](DRIVE.md#gearbox-and-paddles) for the limiter, shift cues and time trials.

### Drive Miami

Open [Drive Miami.command](Drive%20Miami.command) for the Copilot or keyboard, [Drive Miami with SF1000 USB.command](Drive%20Miami%20with%20SF1000%20USB.command) for the wired TS-XW and rim, or [Drive Miami with SF1000.command](Drive%20Miami%20with%20SF1000.command) for a paired Wi-Fi dashboard. Keep clear during wheel calibration. From a checkout use `godot --path godot -- --drive Miami`.

Practise **Turnpike** first, then try **Single Race → 3 laps → Club** with a lap-one stop. Watch for the lap change before the Ferrari garage. **Time trial → Leclerc · Lap 56** and **Recorded GP** from P2 use your replay API. The [Miami guide](MIAMI_DRIVE.md) covers the seven sections, pit lane and race checks. The [preparation guide](DRIVE_PREPARATION.md) explains how the courses share one loader and how to draft another circuit without changing the game.

### Drive Baku

Use [Drive Baku with SF1000 USB.command](Drive%20Baku%20with%20SF1000%20USB.command) for the TS-XW and wired rim. Use [Drive Baku with SF1000.command](Drive%20Baku%20with%20SF1000.command) for the Wi-Fi display or [Drive Baku.command](Drive%20Baku.command) for ordinary controls. From the checkout, run `godot --path godot -- --drive Baku`.

Start with **Practice → P → Castle**. Switch to the TV pod with **Shift+C** for the climb. Then try **Single Race → 3 laps → Club** and schedule a lap-one stop. On a second run select **Storm** and compare the reflections on the old city walls and the boulevard. The [Baku guide](BAKU_DRIVE.md) covers the seven sections, Leclerc’s lap 44, both pit starts and the 51-lap race.

### Drive the Las Vegas Strip

On Apple silicon, open [Drive Las Vegas with SF1000.command](Drive%20Las%20Vegas%20with%20SF1000.command) for the paired wheel or [Drive Las Vegas.command](Drive%20Las%20Vegas.command) for regular Drive. From a checkout use `godot --path godot -- --drive Vegas`. **F3** switches from the Las Vegas tour or replay.

Try **Practice → P → Sphere**. Then choose **Single Race → 3 laps → Club** with a stop on lap 1. Look left before the final bend and check the mirrors when you leave the lane. Switch to **Showers** over ten laps for changing conditions. [Las Vegas Drive](LAS_VEGAS_DRIVE.md) covers the seven sections, lap 40 time trial, 2024 grid, weather and pit strategy.

### Drive Singapore at night

On Apple silicon, open [Drive Singapore with SF1000.command](Drive%20Singapore%20with%20SF1000.command) for a paired rim or [Drive Singapore.command](Drive%20Singapore.command) for regular Drive. From a checkout use `godot --path godot -- --drive Singapore`. In a Singapore tour or replay press **F3**.

Try **Practice → P → Anderson Bridge** in the TV pod (**Shift+C**). Then try **Single Race → 10 laps → Club → Showers** with Leclerc from ninth on the 2024 grid. For a dry stop, plan lap 4 and watch the left pit lane before Turn 18. [Singapore Drive](SINGAPORE_DRIVE.md) covers all seven practice sections, the local ghost, Leclerc’s lap 46 and the 62-lap Recorded GP.

### Drive Monaco

Open [Drive Monaco.command](Drive%20Monaco.command) in the extracted Mac folder. Keep the Drive launchers next to the app. From the checkout use `godot --path godot -- --drive Monaco`. Press **F3** from the opening Fairmont tour for the same setup. To switch tracks in setup or while paused, click the circuit name or press **[** or **]**. Confirm **End run?** to leave a run in progress.

Start with **Practice → P → Fairmont**. Try the **TV pod** with **Shift+C**, then the **Tunnel & chicane** section. For an offline [ten-lap race](MONACO_DRIVE.md#interactive), choose **Single Race → Club → 10 laps → Medium → Hard → Plan lap 4**. Try **Rain** for the change in grip and visibility at the tunnel exit.

[Time trial](MONACO_DRIVE.md#time-trial) saves a separate personal best here. With the replay API configured, choose **Leclerc · Lap 71** or [Recorded GP](MONACO_DRIVE.md#recorded-gp). The recording begins on the 16-car restart grid and runs for 1, 3 or 76 laps. Single Race starts all 20 cars and offers 1, 3, 10 or 78 laps.

### Drive Monza

On the Mac Studio, open [Drive Monza.command](Drive%20Monza.command) with the Thrustmaster plugged in. Keep the launcher beside the exported app or use the copy in this directory with Godot 4.8 installed. It sets the Mac joystick options only for this launch. For a standard gamepad, use `./godot/Drive\ Monza.command --standard`. From a Monza tour or replay, click **Drive** or press **F3**. From a terminal use `godot --path godot -- --drive`.

Choose **Practice** in Start with **Twist · Throttle lever · Guided · Early · Smooth**. Move the lever once, return it to idle just above reverse, centre the stick, then press **Enter**. Advance the lever. Let go of the grip to follow the bends or twist to choose a line. Hold **B6** to cut power and brake. Release it to return smoothly to the current lever position. Moving to idle cancels power. The [first-lap guide](DRIVE.md#first-lap) covers **Side to side**, **Push forward**, calibration, keyboard controls, independent assists and recovery.

Press **V** to [set your driving view](DRIVE.md#driver-views), try a braking board or kerb sightline and save up to three shots. **C** switches chase and onboard, **Shift+C** toggles the TV pod, **I** changes mirrors and holding **Q** looks behind.

To [practise a corner](DRIVE.md#corner-practice), press **P** in Solo setup and choose **Rettifilo**. Keep Guided steering and try turning corner braking off. Follow the brake, hold and release cues. Return to idle and press **R** to try again. The results compare braking distance, entry speed, minimum speed and exit speed with your best attempt.

Choose [**Time trial**](DRIVE.md#time-trial) to set a local best in one flying lap, then chase your own ghost offline. Select **Leclerc · Lap 29** to compare with the original 2024 Ferrari through the replay API. **L** toggles the ghost and **R** restarts the trial. Each aid combination has its own record. At the finish, press **Tab** to compare seven sections and practise the one where you lost the most time.

Choose [**Single Race**](DRIVE.md#interactive) for an offline race against 19 simulated rivals. Try **1 lap** and **Club** pace first. Leclerc starts fourth on the 2024 Monza grid. Press **Enter** in neutral and accelerate when the five red lights go out. Watch for amber arrows when a car is alongside. Contact affects both cars. After a heavy impact press **R**, return to neutral and resume. **Shift+R** restarts the race. You can also race for 3, 10 or 53 laps.

To try [pit stops and tyre strategy](DRIVE.md#ten-lap-strategy-race), select **10 laps**, **Medium** and **Hard**, then **Plan lap 4**. This race uses 5.3× wear. Press **P** to call or cancel a stop and **T** to select the next tyres. The pit lane guides you through the stop while you work the accelerator and brake.

To try [changing weather](DRIVE.md#weather-at-monza), choose **Single Race → 10 laps → Club → Showers**. Leave the stop unbooked and start on Medium. Press **B** or click the green suggestion to accept the engineer’s pit lap and tyre choice. Use **Advice +** to assign this action to a spare joystick button. Choose **Storm** for a wet start and a weather suspension.

For a short [race control test](DRIVE.md#flags-and-restarts), choose **Club**, **Standard** rules and **Red flag** under **Flag drill**. About 16 seconds into lap one, look for yellow panels. A red flag stops the field for seven seconds. Hold position behind the safety car and wait for your own green at the stripe. **Off** leaves incident response active. The [tyre rule](DRIVE.md#race-rules-and-penalties) requires two different compounds at 10 and 53 laps on Standard or Strict. **Tab** opens the stewards’ decisions at the finish.

Choose [**Recorded GP**](DRIVE.md#italian-grand-prix) for 1, 3 or 53 laps against the actual recording through the replay API. The other 19 cars follow their original paths without contact. **L** toggles Leclerc’s original run. **Tab** compares the two results after the finish.

### Compare seasons on Mac

Open the [circuit review](../blender/studies/reviews/index.html) from a local checkout. It runs offline. Choose a circuit and a year, then **Compare years**. Select either image to enlarge it. Try the [Las Vegas starts](../blender/studies/reviews/index.html#9644/start/9189), [Hungaroring pits](../blender/studies/reviews/index.html#9928/circuit/9566) and [Mexico City stadium](../blender/studies/reviews/index.html#9181/circuit/9625). A shared circuit image means both races use the same scenery. The two race images come from each session’s own replay.

From the repository root, launch a tour with the checked-out project. Press **P** to confirm **0.58.0** or later and choose **High**. The tour needs no server.

```sh
./godot/Run\ Monaco.command -- --tour Hungaroring --year 2025
./godot/Run\ Monaco.command -- --tour "Mexico City" --year 2023
./godot/Run\ Monaco.command -- --tour Shanghai --year 2026
```

Run one command at a time. The year selects the circuit edition for the tour. With the replay API running, use **O** to pick a specific race. **B** opens the reference race, which can be from a different season. Press **L** during a replay to compare the optional estimated lines with the source coordinates.

### Review Imola on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Imola`. Press **P** to check for **0.35.0** or later. Use **1** for the tower, **2** for Tamburello, **3** for Tosa, **4** for Acque Minerali, **5** for Rivazza and **6** for the whole circuit. Press **I** for the other viewpoints.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Imola/index.html) also works offline. It includes the race start and Russell on lap 54.

### Review Jeddah on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Jeddah`. Press **P** to check for **0.34.0** or later. Use **1** for the straight, **2** for the first chicane, **3** for the wheel, **4** for the marina, **5** for the lagoon and **6** for the entire circuit. Press **I** to see Golden Tower and three other views.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Jeddah/index.html) also works offline. It includes the race start and Leclerc on lap 50.

### Review Bahrain on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Bahrain`. Press **P** to check for **0.33.0** or later. Use **1** for the start, **2** for Sakhir Tower, **3** for University, **4** for the painted esses, **5** for Victory and **6** for the circuit overview. Press **I** for more views.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Bahrain/index.html) also works offline. It includes the race start and Verstappen on lap 39.

### Review Abu Dhabi on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour "Abu Dhabi"`. Press **P** to check for **0.32.0** or later. Use **1** for the start, **2** for Shams Tower, **3** for the North stand, **4** for the West chicane, **5** for the hotel and **6** for an overview. Press **I** for further views. In a replay, compare the start with the same straight an hour later.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/AbuDhabi/index.html) also works offline. It includes the race start and Magnussen on lap 57.

### Review Lusail on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Lusail`. Press **P** to check for **0.31.0** or later. Use **1** for the main straight, **2** for the Paddock Club, **3** for Lusail Hill, **4** for the north loop, **5** for the triple right and **6** for the whole site. Press **I** for more viewpoints, including the pit lane.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Lusail/index.html) also works offline. It includes the race start and Norris on lap 56.

### Review Las Vegas on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour "Las Vegas"`. Press **P** to check for **0.30.0** or later. Use **1** for the Sphere, **2** for Paris, **3** for Grand Prix Plaza, **4** for the High Roller, **5** for Bellagio and **6** for the whole circuit. Press **I** for the additional views, including the pit lane.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/LasVegas/index.html) also works offline. It includes the race start and Norris on lap 50.

### Review Interlagos on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Interlagos`. Press **P** to check for **0.29.0** or later. Use **1** for the start, **2** for the Senna S, **3** for Reta Oposta, **4** for Descida do Lago, **5** for Bico de Pato and **6** for the district. Press **I** for detail views of the S, back straight, lake and Junção.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Interlagos/index.html) also works offline. It includes the race start and Verstappen on lap 67.

### Review Mexico City on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour "Mexico City"`. Press **P** to check for **0.28.0** or later. Use **1** for the grid, **2** for the baseball stadium, **3** for the Esses, **4** for the stadium, **5** for Peraltada and **6** for the park. Press **I** to look back towards the screen and hospitality tower. Compare a 2023 race with 2024 for the change in roof.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Mexico/index.html) also works offline. It includes the race start and Leclerc on lap 71.

### Review Austin on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Austin`. Press **P** to check for **0.27.0** or later. Use **1** for the grid, **2** for the climb, **3** for the Esses, **4** for Grand Plaza, **5** for the observation tower and **6** for Travis County. Press **I** for the plaza, the observation deck, the paddock and Turn 11.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Austin/index.html) also works offline. It includes the race start and Ocon on lap 53.

### Review Singapore on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Singapore`. Press **P** to check for **0.26.0** or later. Use **1** for Anderson Bridge, **2** for the Flyer, **3** for Marina Bay Sands, **4** for the Fullerton, **5** for the Sheares Viaduct and **6** for the bay. Press **I** for the Helix Bridge, ArtScience Museum, SkyPark, capsules and pit lane.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Singapore/index.html) also works offline. It includes the race start and Ricciardo on lap 60.

### Review Kuala Lumpur on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Sepang`. Press **P** to check for **0.25.0** or later. Use **1** for the pit straight, **2** for K1, **3** for Genting, **4** for KLIA, **5** for the umbrella and **6** for the whole circuit. Press **I** for the balconies, hillside, F stand, Penang Straight and pit lane.

With the replay server running, **B** opens the 2026 race. The [comparison viewer](../blender/studies/reviews/Sepang/index.html) also works offline. It includes the standing start and Verstappen on lap 55. For the standing grid in the full replay, seek to **6:28**. The animated spray follows the replay clock and respects the scenery setting. The wet surface fades over an estimated interval.

### Review Baku on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Baku`. Press **P** to check for **0.24.0** or later. Use **1** for the straight, **2** for the castle, **3** for the Double Gates, **4** for Maiden Tower, **5** for the seafront and **6** for the bay. Press **I** for Government House, the Flame Towers, a closer look at the tower and gates, and the pit lane.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Baku/index.html) also works offline. It includes the race start and Norris on lap 42.

### Review Madrid on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Madrid`. Press **P** to check for **0.23.0** or later. Use **1** for the pit straight, **2** for the flag, **3** for Las Cárcavas, **4** for La Monumental, **5** for IFEMA and **6** for the whole circuit. Press **I** for four inspection angles.

With the replay server running, **B** opens the 2026 race. The [comparison viewer](../blender/studies/reviews/Madrid/index.html) also works offline. It includes the race start and Tsunoda on lap 54.

### Review Monza on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Monza`. Press **P** to check for **0.22.0** or later. Use **1** for the pit straight, **2** for the escape lane, **3** for Lesmo, **4** for the bridge, **5** for Parabolica and **6** for the whole park. Press **I** to inspect the hanging podium, Rettifilo, Serraglio and Parabolica.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Monza/index.html) also works offline. It includes the race start and Verstappen on lap 43.

### Review Zandvoort on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Zandvoort`. Press **P** to check for **0.21.0** or later. Use **1** for the straight, **2** for Tarzan, **3** for Hugenholtz, **4** for the dunes, **5** for the Arena and **6** for the coast. Press **I** for closer views of the two banked turns, Tarzan and the dunes. Try the onboard view through Turn 3 and the last bend.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Zandvoort/index.html) also works offline. It includes the race start and Piastri on lap 36.

### Review Hungaroring on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Hungaroring`. Press **P** to check for **0.20.0** or later. Use **1** for the pits, **2** for Turn 1, **3** for the overpass, **4** for the chicane, **5** for the last curve and **6** for the valley. Press **I** for the grandstand, garage row, pit roof and air ambulance. Add `--year 2025` to the same command to open the replacement buildings. Recorded sessions switch automatically at the 2025 rebuild.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Hungaroring/index.html) also works offline. It includes the race start and Russell on lap 55.

### Review Spa-Francorchamps on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Spa`. Press **P** to check for **0.19.0** or later. Use **1** for the pits, **2** for La Source, **3** for Eau Rouge, **4** for Raidillon, **5** for Pouhon and **6** for the valley. Press **I** for closer views.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Spa/index.html) also works offline. It includes the race start and Norris on lap 31.

### Review Silverstone on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Silverstone`. Press **P** to check for **0.18.0** or later. Use **1** for Hamilton Straight, **2** for the Wing, **3** for Village, **4** for the National pits, **5** for Becketts and **6** for the airfield. Press **I** for closer views.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Silverstone/index.html) also works offline. It includes the race start and Sainz on lap 52.

### Review Spielberg on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Spielberg`. Press **P** to check for **0.17.0** or later. Use **1** for Start–Ziel, **2** for Lauda, **3** for the hairpin, **4** for the bull, **5** for the last sector and **6** for the valley. Press **I** for the closer views.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Spielberg/index.html) also works offline. It includes the race start and Verstappen on lap 68.

### Review Barcelona on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Barcelona`. Press **P** to check for **0.16.0** or later. Use **1** for the pit straight, **2** for Elf, **3** for Repsol and Seat, **4** for the Rooftop, **5** for the stadium and **6** for Montmeló. Cycle the extra views with **I**.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Barcelona/index.html) also works offline. It includes the race start and Norris on lap 51.

### Review Monaco on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Monaco`. Press **P** to check for **0.15.0** or later. Press **1** for Fairmont, **2** for the hotel, **3** for the port or **4** for the tunnel. Use **5** to check the hairpin from the road, **6** for the coastline and **I** to cycle through the other eight views.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Monaco/index.html) also works offline. It includes the standing restart and Hamilton on lap 63.

### Review Montréal on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Montreal`. Press **P** to check for **0.14.0** or later. Choose **1** for the paddock, **2** for Senna, **3** for the bridge, **4** for the hairpin, **5** for the Wall of Champions or **6** for the island. Use **I** to inspect the casino, dome and rowing basin.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Montreal/index.html) also works offline. It includes the race start and Hamilton on lap 70.

### Review Miami on Mac

From the repository root, run `./godot/Run\ Monaco.command -- --tour Miami`. Press **P** to check for **0.13.0** or later. Choose **1** for the stadium, **3** for the marina, **4** for the Beach Club, **5** for the chicane and **6** for the complete circuit. **I** cycles through the extra cameras and the pit lane.

With the replay server running, **B** opens the 2024 race. The [comparison viewer](../blender/studies/reviews/Miami/index.html) also works offline. It includes the recorded start and Piastri’s lap 43.

### Review Suzuka on Mac

Run `./godot/Run\ Monaco.command -- --tour Suzuka` from the repository root. **P** should show **0.12.0** or later. Try the underpass lens and watch the wheel from the chicane. The [comparison viewer](../blender/studies/reviews/Suzuka/index.html) works offline.

With the replay server running, press **B**. The 2024 recording opens in the pits after the red flag. Seek to **3:38** for the standing restart. Choose Norris and follow lap **51** to see the lower and upper approaches at speed.

### Review Shanghai on Mac

From the [checked-out project](#try-it-on-a-mac), run `./godot/Run\ Monaco.command -- --tour Shanghai`. Open Settings with **P** and verify **0.11.0** or later. The [comparison viewer](../blender/studies/reviews/Shanghai/index.html) works offline. It includes six matching onboard pairs, six Blender and Godot views and the two race clips.

- Press **1** for the flying bridges, **3** for the paddock, **5** for the lotus stands or **6** for the full circuit. Use **Space** for the track tour.
- Press **B** with the API configured for the 2024 race. Follow car 14 on lap 45, or check the car 2 pit start. **O** also lists 2025 and 2026.
- Use `--tour Shanghai2026` to inspect the other survey. It shares the earlier buildings. Its pit trace is unavailable, and the opening positions are missing. Advance the replay by a minute to see the cars with usable measurements.

### Review Albert Park on Mac

To compare the previous build, current scenery and Blender views offline, run `open blender/studies/reviews/Melbourne/index.html` from the project root. Use **Split** to drag the divider and the arrow keys to switch views. The two clips play without an API connection.

From the [checked-out project](#try-it-on-a-mac), run `./godot/Run\ Monaco.command -- --tour Melbourne`. Press **P** and verify **0.12.0**. Choose High for the visual review. With the default Monaco startup, press **Z** five times to reach Melbourne.

- **1** looks along the grid, **2** covers Jones and Brabham, **3** shows the brick grandstand, **4** follows the palms on Lakeside Drive, **5** overlooks Waite and **6** frames the lake. **I** cycles through additional views, ending in the pit lane. **Space** starts the offline road tour.
- **B** loads Melbourne 2024 from the configured API. Try the opening 36 seconds, including the pit starter and the run through T4. Follow car 16 on lap 56 for a cleaner view. **O** opens the season browser. All four Melbourne races share the 2024 environment.
- Compare the [race start](../blender/studies/reviews/Melbourne/start.mp4) and [Leclerc's lap 56](../blender/studies/reviews/Melbourne/lap.mp4) with the [Blender study and references](../blender/studies/MELBOURNE.md). The [inspection results](../TRACK_PROGRESS.md) and [build guide](../blender/INSPECTION.md) cover native conversion and the full-lap checks.

### Try the new controls

1. Choose **2026 → Monza**. The 22 entries come from the race roster. Pick a driver in the tower, choose a four-pane layout and use **Cameras** to assign each pane. **Orbit** supports drag, zoom and **Pin this orbit view**. Use **Director** for automatic cuts.
2. Switch to **Map**. Inspect the intervals, tyres and lap counts. Toggle sectors and names. Select a turn and choose **Camera at turn**, or choose **Cameras → Place on map** and click a point. To aim that mount at a fixed spot, use **Aim on map**. **Esc** cancels placement.
3. Choose **2024 → Monza**, seek 40 minutes into the replay and open **Notebook → All drivers**. Filter race control, pit stops and radio. Select a timestamp to jump or **Listen** to pause the replay and open a clip. Seeking the race clears the clip.
4. In **Sessions**, set **TV delay** before joining live timing. Each local viewer remembers its own value from 0 to 300 seconds in tenths of a second.

The [coverage and validation plan](PARITY.md) covers all 26 circuits in Blender and Godot. Lighting, buildings and vehicle artwork are approximate. A map and 3D view need a reference lap from the current session.

### Review Singapore, Baku and Miami

From startup, press **Z** twice for Singapore, three times for Baku or four times for Miami. Press **Space** for a road tour or **B** to load that circuit’s 2024 race. You can also select a race through **O**. Press **U** in a replay to follow the active driver from the trackside cameras.

| Circuit | Views to try | 2024 survey | Broadcast shots |
| --- | --- | --- | --- |
| G31 Singapore | **1** Anderson Bridge, **2** Flyer, **3** Marina Bay Sands, **5** Sheares Viaduct | Session 9606, Ricciardo lap 60 | 80 |
| G29 Baku | **1** straight, **2** castle climb, **3** Double Gates, **4** Maiden Tower, **5** seafront | Session 9598, Norris lap 42 | 96 |
| G18 Miami | **1** stadium, **3** marina, **4** Beach Club, **5** Turnpike | Session 9507, Piastri lap 43 | 82 |

**6** shows the full course. **I** cycles through five more views per circuit, ending in the pit lane. In Baku follow Bearman’s #50 Haas at about 1:09 for the climb through the Old City. In Miami try the four-camera grid at 0:12. In Singapore compare the Flyer and the waterfront at two tour times, then rewind to see the capsules return to their original positions.

The [Blender studies and references](../blender/studies/README.md) supply the landmark models and street plans. The native build adds fitted pit lanes, service areas, fencing and local detail. The distant skyline, parking, landscaping and lighting are artistic approximations. The roster includes Colapinto in Singapore and Baku, and Bearman in Baku. Team artwork follows the 2024 designs and does not reproduce every race-specific decal.

### Review Las Vegas in G6.3

1. Press **Z** or click the circuit name to leave Monaco for Las Vegas. **1** opens the Sphere, **2** Paris, **3** Grand Prix Plaza, **4** the High Roller, **5** Bellagio and **6** the aerial view. Press **I** repeatedly for five closer views including the pit lane. **N** freezes scenery motion.
2. Select **High** in settings to see screen-space reflections. Press **Space** to follow the road, then scrub to the Sphere at about 1:20 or Paris at 3:10. Pause and rewind to check the LED patterns, fountains and wheel cabins.
3. Press **B** to open Las Vegas 2024. At about 0:30 compare an onboard and a broadcast camera near the Sphere. At 1:16 inspect the cars under the lights on the Strip. Press **U** to toggle the active pane’s trackside camera. **B** returns to the offline tour. You can also open any supported race directly from **Sessions**.
4. Each circuit remembers its own fixed camera positions. Layout, driver selection, camera mode and quality are shared. A missing driver falls back to the leader. **0**, **F**, **Y** and the Fairmont profile are specific to Monaco.

The Las Vegas survey follows Norris’s lap 50 from OpenF1 session 9644. The pit centreline uses controls fitted to stop traces. The [Blender study and reference videos](../blender/studies/README.md) and [Bellagio grandstand reference](https://www.fox5vegas.com/2022/11/10/grandstands-be-built-lake-bellagio-f1s-las-vegas-grand-prix/) informed the landmarks and trackside decks. The skyline outside the study, building details, lighting, fountains and animated displays are artistic approximations. No footage or photo textures were copied. The 92 camera mounts cover the road and pit lane. No. 43 appears away from the grid in the opening OpenF1 samples. The viewer preserves that position.

### Review the whole Monaco lap

1. Open **P** and check for **0.58.0**. Choose **High** to review the lighting and reflections. Close settings and press **Space** for the offline road tour.
2. For the new close-ups, press **9**, then **I**. Each additional **I** moves from the Casino clock through the tunnel, pool, La Rascasse and pit garages. Drag to orbit or scroll to inspect details.
3. Press **B** to open Monaco 2024. Once the cars load, press **U** and **Space**. The broadcast camera pans and zooms from 58 fixed positions around the circuit and pit lane. The left and right arrows change driver. Press **U** again to return to that pane’s driver camera.
4. To compare views, press **V** for a split and **Tab** to change panes. Leave one on broadcast and choose onboard with **C** in the other. Use **F** to jump to Fairmont, then **U** to follow the assigned driver on the descent toward the tunnel. Each camera meters the light at its own position. **H** hides the interface.

The broadcast cuts use the current road position. The same replay time produces the same shot when paused or rewound. The shot list was generated by checking Blender sightlines across the road every metre. Other cars and offsets outside the checked corridor can still obscure the subject. Camera mounts, lens choices, trackside details and ambient motion are artistic estimates. The source data includes neither TV cuts nor precise building surveys.

### Revisit the G5.6 Fairmont comparison

1. Open **Race replay** for Monaco 2024 with **B**. For the comparison, use the single pane layout. Press **P** and select **High**, then close Settings. Press **0** to pause the field at 0:42 with a trackside view of Leclerc. Press **H** for an unobstructed view.
2. Press **Y** to cue the [Blender study](../blender/monaco/study/README.md) tracking shot, then **Space**. From 0:40 to 0:44 the active camera pans with Leclerc. Afterwards it holds its last direction as the replay continues. This shortcut seeks all panes together and keeps their telemetry assignments. **0** returns to the portrait.
3. Drag to orbit the car. **1** restores the overhead view at the same instant. **F** jumps to 0:44.5. **C** returns to the assigned driver. The fixed camera leaves each pane’s driver and telemetry selection intact.
4. At 1×, open **P** and choose **Fairmont test**. It returns the active lens to the 0:42 bookmark and plays the race. After a one-second warmup it measures ten seconds of frame intervals and shows FPS, median and p95. Playback continues when the report opens. Use the same single pane, window dimensions, quality and scenery motion on both machines. Repeat after shaders have warmed up. Compare frame times against 16.7 ms for 60 FPS. The software renderer used for development cannot predict either GPU’s performance.

The original close-up study covers the hairpin. Hotel room layouts, the garden, temporary track furniture, spectators, lighting and vehicle trim are visual estimates. The [hotel terrace view](https://www.senategrandprix.com/uploads/tickets/1/fairmont13.jpg) and [2024 trackside photograph](https://formula1-data.com/media/53088) informed the reconstruction. No photo pixels are part of the meshes or paint. The hotel guests and marshals have fixed poses. G5 motion still drives the existing animated spectators and vegetation.

The native viewer shares the study's kerb, palm, plants, hotel guests, marshals and surface scans. [Sources and licences](../blender/monaco/study/README.md#sources) cover the Poly Haven and Mint assets. The tree uses nine intersecting slices of its canopy, while smaller plants and people use simplified meshes. The renderer uses the existing daylight environment and real-time shadows.

All ten teams share the study’s articulated wheel assemblies and use separate paint and current tyre compounds. Steering uses local curvature. Wheel phase comes from the projected road distance with an inside/outside correction. Contact height follows the same triangles used to render the selected circuit and pit lane. A wheel beyond the mesh falls back to the fitted road plane. The wheel animation and flattened contact patch are estimates. These details never change the recorded position, lateral hints, or camera target.

### See the scenery move

Choose **Scenery** on the offline screen to cycle through the Fairmont flags (**7**), Port Hercule moorings (**8**) and Tabac grandstand (**9**), followed by the five new close-ups. The fixed viewpoints and free camera have ambient motion as soon as you open them. The palms at Fairmont (**1**) are a good place to see the wind. Toggle motion with **N** or **Settings → Scenery motion**. The preference defaults to on and is saved locally.

During the circuit tour the animation follows the tour timeline. During race replay it follows the server-timed position buffer across all cameras, including at high playback speeds. Pause, change viewpoints or seek back to check that the same timestamp gives the same scenery. Flags, trees, spectators, water and boats are illustrative. They carry no information about the actual race, wind, marshal signals or spectator reactions.

### Try four cameras

1. Choose **Race replay** for Monaco 2024. The replay opens paused at 1×. On first use you follow the leader. The earliest samples already show cars near the pit lane.
2. Choose the fourth layout icon for a grid, or the fifth for one large pane and three smaller panes. Click the fourth pane and press **F**. All four panes jump to 0:44.5, with the selected camera overlooking Fairmont.
3. Click a pane, then a driver in the standings or a dot on the map. Click the pane’s driver badge to cycle chase, onboard and overhead. Press **Space** to play.
4. Double-click a pane or use its corner button to expand it. Repeat to restore the layout. The cameras share the same replay time, world and field. Hidden panes stop rendering. Each pane can also hold a fixed or manually positioned camera.
5. The app saves the layout, driver choices, perspectives, camera poses, map visibility and graphics profile in Godot’s local `user://viewer.cfg`. Playback, live connections and credentials are never restored from this file.

## Try it on a Mac

Install the [standard Godot 4.8 editor](https://godotengine.org/download/archive/4.8-stable/) in Applications. From an existing checkout of the repository, run the following commands.

```sh
git fetch origin
git switch godot-ui
git pull --ff-only
./godot/Run\ Monaco.command
```

You can also double-click **Run Monaco.command** in Finder or import [project.godot](project.godot) into Godot and press **Run Project**. The launcher accepts a `GODOT` environment variable pointing to a custom Godot executable. The packed scenes, road meshes and shot lists are checked in. You only need the editor and this checkout when using the existing server.

Append `-- --tour Melbourne` to start offline at a specific circuit. Use its display name, quoted if it contains spaces, or its reference session ID. This selects the artwork and saved viewpoints without contacting the server. The default remains Monaco.

Race mode defaults to `https://f1.tribecans.com`. It obtains the same application credential as the web client from that origin’s `/ui-config.json`, creates a private view and uses a single-use WebSocket ticket. Historical replay needs no F1 login. Switching sessions or returning to the tour closes only this client’s view. A cold server cache may take several minutes to load.

**Open live view** joins the existing feed, including when it is idle. **Sign in to F1** uses the configured API and leaves the shared connection idle. Only the server retains the F1 token. Follow any verification requirements on formula1.com. **Connect to F1** explicitly starts the shared feed. Leaving the live view keeps the connection running. **Disconnect shared feed** and **Sign out** affect all clients. Live positions require fresh samples. Live 3D becomes available after a complete usable reference lap. The live API does not supply car telemetry or turn markers.

To use the local Node server, start it as described in the [project README](../README.md) and run `F1_API_URL=http://127.0.0.1:3000 ./godot/Run\ Monaco.command`. Custom remote origins require HTTPS. An explicit `F1_API_URL` can be paired with an application token supplied via `F1_API_TOKEN` instead of the UI bootstrap. Keep credentials out of this repository and command history.

| Control | Action |
| --- | --- |
| O / P | Sessions / Settings, including version, server status, GPU, graphics and frame timing |
| Z | Switch offline circuit |
| B | Open the current circuit’s reference race or return to its offline tour |
| F3 | Enter Drive at the current circuit if it has a 2024 driving profile. Other venues open Monza. |
| Ctrl + 2 / Shift + R | Switch between full map and 3D / reset the replay clock |
| V / Tab | Cycle layouts / select next pane |
| X / M | Expand selected pane / toggle map and standings |
| F11 | Toggle application full screen |
| Left or right arrow | Previous or next driver by classification in the race, previous or next viewpoint in the tour |
| Shift+C | Toggle TV pod and onboard for the active replay pane |
| C, or click the camera badge | Chase, onboard and overhead. Returns to chase from a fixed or free view |
| 0 | Pause at the trackside Ferrari portrait, 42 seconds into Monaco 2024 |
| U | Toggle broadcast coverage in the active 3D replay pane |
| I | Cycle scenery close-ups for this circuit |
| Y | Cue the Fairmont pan at 0:40, then press Space |
| F | Pause at Fairmont, 44.5 seconds into the replay |
| J / K | Seek back or forward five race seconds |
| L | Toggle server-estimated 3D lines where supplied |
| 1–6 | Fairmont, Hôtel de Paris, Port Hercule, Galerie, Spélugues and the aerial view |
| 7 / 8 / 9 | Fairmont flags / moored yachts / Tabac spectators |
| N | Toggle scenery motion |
| Drag, Shift + drag | Orbit or pan |
| Pinch, two-finger scroll or wheel | Dolly in or out |
| W A S D, Q E, Shift | Fly, move down or up, increase speed |
| R | Return to the last preset |
| Space, T, drag the timeline | Play or pause, cycle speed, seek. Race speeds are 1× / 5× / 10× / 30× / 60× |
| G or the quality button | Cycle Auto, Eco, Balanced and High |
| H, ?, Esc | Toggle the interface, open the control guide, restore the interface |

In race mode, moving the camera leaves playback running. Seeking pauses the API clock. The minimap shows recorded positions, with a white ring around the selected car. Each pane’s speed and gear refer to its assigned driver, including in a fixed view. Telemetry is held only within the API freshness limits. Stale cars turn grey. Missing samples and long gaps hide cars. The follow camera holds its last view if the selected car disappears.

The viewer maps the session’s horizontal coordinates into the same local frame as the Blender survey. Height and heading come from the nearest main road or pit lane segment. Optional estimated offsets apply only to the 3D models and the cameras following them. Recorded points are approximate. Nearby cars can still overlap and buildings or the tunnel roof can obstruct a camera. The cars use the project’s original season designs. Each team has a shared detailed body, individual 4096 × 2048 paint maps, helmet colors and separate surface finishes. The four seasons include 96 team, year and driver-number combinations. Lawson and Colapinto take the seats of Ricciardo and Sargeant at Las Vegas. The models share suspension and aerodynamic details. The artwork represents season designs with approximate sponsor marks, helmet patterns and event trim.

Where the historical API identifies a standing start, the scene draws the grid boxes on the asphalt under that field. It keeps the original painted grid for offline tours, live timing and uncertain starts. The finish line stays fixed. A service estimate moves a car only toward the marked side within the checked garage strip. The strip ends taper back into the recorded lane. Neither the team’s exact garage nor the lateral path is measured.

If two successive positions cross a modelled pit divider or imply an impossible jump, the 3D car holds its preceding sample until the next one arrives. It can still jump or disappear when the feed does. Timing, classification and map interpolation follow the same API data as before.

## What to review

This pass focuses on appearance. For a later performance check, start in **Auto**. During playback press **P** and select **Profile for 10 seconds**. After a one-second warmup the viewer measures wall-clock frame intervals and reopens Settings with average FPS, median and 95th percentile frame times. Repeat on the same section at the same resolution with Single, Grid and Focus. To isolate animation cost, choose Balanced, record one run, toggle **N** and repeat. The profile identifies whether motion was enabled. For a steady 60 FPS, look for frame times near 16.7 ms. The free camera can pass through scenery.

The desktop build defaults to Forward+ with Metal on macOS. **High** runs at 100% of the render target size, with 4× MSAA, ambient occlusion, screen-space indirect lighting and reflections. These effects depend on what's visible to each camera. **Balanced** retains ambient occlusion. **Auto** targets a 1080p pixel budget, reduces resolution below 52 FPS and recovers above 56 FPS. It drops ambient occlusion and 2× MSAA below 90% adaptive scale. **Eco** lowers the pixel budget, vegetation range and shadow distance. Use `./godot/Run\ Monaco.command --rendering-method mobile` to try the lighter renderer without the Forward+ effects. The 60 FPS cap is a target. Apple silicon and RTX frame times still need measurement.

## Milestones

| Stage | Review checkpoint |
| --- | --- |
| G1 · Monaco environment | **Reviewed on Mac.** Compare six saved views with the [Blender study](../blender/monaco/README.md), fly freely and scrub the inspection tour. |
| G2 · Historical replay | **Implemented.** Authenticate with the existing API, obtain a single-use stream ticket and render Monaco's field. Check play, pause, seek, reconnect and missing samples against the web client. |
| G3 · Driver cameras | **Implemented.** Compare onboard, chase, trackside and overhead views at matching race timestamps. |
| G4 · Multiple views | **Reviewed on Mac.** One to four synchronized panes, driver selection, telemetry and local preferences. M1 Ultra frame times remain to be measured. |
| G4.5 · Native interface | **Reviewed on Mac.** Browse seasons and circuits, open replay or live timing, inspect settings and run a frame profile. Real upstream live behaviour remains to be checked during a session. |
| G5 · Scenery animation | **Implemented for Monaco.** Check flags, foliage, moorings, water and crowds at rest and during playback. Apple silicon frame times remain to be measured. |
| G5.5 · Fairmont | Reviewed on Mac. Original scanned surfaces, High rendering and profile. |
| G5.6 · Fairmont | Reviewed on Mac. Integrated the Blender study and SF-24. |
| G5.7 · Whole circuit | Scanned surfaces, barriers, planting, marshals and wheel contact through the pit lane. |
| G5.8 · Landmarks | Square, climb and descent, Portier, tunnel, harbour, pool, restaurant, start and garages. |
| G5.9 · Presentation | Animated guests, coordinated wind, moorings, gallery lighting, five added viewpoints and broadcast cuts. Ready for Mac visual review. |
| G6 · Shared build | Reuse planting and fencing tools, road export, district baking and sightline checks. |
| G6.1 · Strip | Review Paris, Bellagio, hospitality decks, marquees and floodlights. |
| G6.2 · Full race | Drive the whole lap and pit lane with the 2024 field and 92 broadcast shots. |
| G6.3 · Night presentation | Check LED ribbons, marquees, gondolas, fountains, body reflections and articulated cars on both circuits. |
| G7 · Singapore | Apply the night lighting to Marina Bay, the Flyer, bridges, towers and waterfront. |
| G8 · Baku and Miami | Review historic streets and the stadium circuit in daylight with 2024 replays. |
| G9 · Calendar | Check all 26 venues and four seasons of liveries. |
| G10 · Race workspace | Compare timing, map overlays, camera placement and telemetry. |
| G11 · Notebook | Filter events and listen to radio at the displayed session time. |
| G12 · Live | Check the account controls, explicit connection and per-view TV delay. |
| G13 · Delivery | Validate the arm64 build and review on Apple silicon. |
| G14 · Shared assets and checks | Check scene supports, all director cuts, wheel contact and the reference lap. |
| G15 · Melbourne | Reviewed on Mac. |
| G16 · Shanghai | Check [the dual survey](../blender/studies/SHANGHAI.md) and the [camera comparisons](../blender/studies/reviews/Shanghai/index.html). |
| G17 · Suzuka | Check [the two decks](../blender/studies/SUZUKA.md) and [the standing restart](../blender/studies/reviews/Suzuka/index.html). |
| G18 · Miami | Inspect [the stadium campus](../blender/studies/MIAMI.md) and the [race start](../blender/studies/reviews/Miami/index.html). |
| G19 · Montréal | Inspect [the circuit](../blender/studies/MONTREAL.md) and the [race start](../blender/studies/reviews/Montreal/index.html). |
| G20 · Monaco | Inspect [the circuit](../blender/monaco/README.md) and the [standing restart](../blender/studies/reviews/Monaco/index.html). |
| G21 · Barcelona | Inspect [the circuit](../blender/studies/BARCELONA.md) and the [race start](../blender/studies/reviews/Barcelona/index.html). |
| G22 · Spielberg | Inspect [the circuit](../blender/studies/SPIELBERG.md) and the [race start](../blender/studies/reviews/Spielberg/index.html). |
| G23 · Silverstone | Inspect [the circuit](../blender/studies/SILVERSTONE.md) and the [race start](../blender/studies/reviews/Silverstone/index.html). |
| G24 · Spa-Francorchamps | Inspect [the circuit](../blender/studies/SPA.md) and the [race start](../blender/studies/reviews/Spa/index.html). |
| G25 · Hungaroring | Inspect [the circuit](../blender/studies/HUNGARORING.md) and the [race start](../blender/studies/reviews/Hungaroring/index.html). |
| G26 · Zandvoort | Inspect [the circuit](../blender/studies/ZANDVOORT.md) and the [race start](../blender/studies/reviews/Zandvoort/index.html). |
| G27 · Monza | Inspect [the circuit](../blender/studies/MONZA.md) and the [race start](../blender/studies/reviews/Monza/index.html). |
| G28 · Madrid | Inspect [the circuit](../blender/studies/MADRID.md) and the [race start](../blender/studies/reviews/Madrid/index.html). |
| G29 · Baku | Inspect [the circuit](../blender/studies/BAKU.md) and the [race start](../blender/studies/reviews/Baku/index.html). |
| G30 · Kuala Lumpur | Inspect [the circuit](../blender/studies/SEPANG.md) and the [standing start](../blender/studies/reviews/Sepang/index.html). |
| G31 · Singapore | Inspect [the circuit](../blender/studies/SINGAPORE.md) and the [race start](../blender/studies/reviews/Singapore/index.html). |
| G32 · Austin | Inspect [the circuit](../blender/studies/AUSTIN.md) and the [race start](../blender/studies/reviews/Austin/index.html). |
| G33 · Mexico City | Inspect [the circuit](../blender/studies/MEXICO.md) and the [race start](../blender/studies/reviews/Mexico/index.html). |
| G34 · Interlagos | Inspect [the circuit](../blender/studies/INTERLAGOS.md) and the [race start](../blender/studies/reviews/Interlagos/index.html). |
| G35 · Las Vegas | Inspect [the circuit](../blender/studies/LASVEGAS.md) and the [race start](../blender/studies/reviews/LasVegas/index.html). |
| G36 · Lusail | Inspect [the circuit](../blender/studies/LUSAIL.md) and the [race start](../blender/studies/reviews/Lusail/index.html). |
| G37 · Abu Dhabi | Inspect [the circuit](../blender/studies/ABUDHABI.md) and the [race start](../blender/studies/reviews/AbuDhabi/index.html). |
| G38 · Bahrain | Inspect [the circuit](../blender/studies/BAHRAIN.md) and the [race start](../blender/studies/reviews/Bahrain/index.html). |
| G39 · Jeddah | Inspect [the circuit](../blender/studies/JEDDAH.md) and the [race start](../blender/studies/reviews/Jeddah/index.html). |
| G40 · Imola | Inspect [the circuit](../blender/studies/IMOLA.md) and the [race start](../blender/studies/reviews/Imola/index.html). |
| G41 · All circuits | [Compare 93 races](../blender/studies/reviews/index.html) and check the starting paint, service bays and changes between seasons. |
| G42 · Apple silicon | Deferred profiling and tuning on the target Mac. |
| G43 · First drive | [Drive the Ferrari](DRIVE.md#first-lap) for a timed lap at Monza using the throttle lever, forward travel or keyboard. |
| G44 · Time trial | [Compare a flying lap](DRIVE.md#time-trial) with your own best or the original Ferrari #16 on lap 29. Review all seven corner groups. |
| G45 · Handling | [Choose steering and brake aids](DRIVE.md#driver-aids) and [practise braking](DRIVE.md#corner-practice) on dry Monza. Test grip, kerbs, runoff and wall contact. |
| G46 · Driver views | [Set your lens and camera position](DRIVE.md#driver-views), check the mirrors, look behind and save shots. |
| G47 · Historical Grand Prix | [Take the fourth grid slot](DRIVE.md#italian-grand-prix) and race the 19 other drivers at their actual recorded pace. |
| G48 · Interactive racing | [Race offline](DRIVE.md#interactive) with three pace settings, passing, contact, rival pit stops and a separate simulated result. |
| G49.1 · Player pit stops | [Request a stop](DRIVE.md#ten-lap-strategy-race), enter the guided lane, watch the crew and merge back into traffic. |
| G49.2 · Tyre strategy | [Choose compounds](DRIVE.md#tyres-and-grip), watch their condition and try a ten-lap strategy race. |
| G49.3 · Race rules | [Choose the rules](DRIVE.md#race-rules-and-penalties), serve penalties in the box and review the classification. |
| G49.4 · Race control | [Try a flag drill](DRIVE.md#flags-and-restarts), follow the safety car and practise a rolling restart. |
| G50.1 · Weather | [Drive in rain or fog](DRIVE.md#weather-at-monza) and check spray and visibility across camera views. |
| G50.2 · Wet handling | [Compare braking](DRIVE.md#how-g50-works) as standing water builds and the racing line clears. |
| G50.3 · Wet strategy | [Choose intermediates or full wets](DRIVE.md#tyres-and-grip) and react to rival pit stops. |
| G50.4 · Forecast and flags | [Accept a tyre call](DRIVE.md#weather-at-monza), follow the safety car or wait for a storm to pass. |
| G51a · Visual benchmark | [Compare seven runs](VISUALS.md) at Monza, Monaco and Singapore with fixed viewpoints and weather. |
| G51b · Circuit and car graphics | [Try the TV pod](REFRESH.md) in Drive or replay, inspect each team and season and compare the updated [circuit gallery](../blender/studies/reviews/index.html). |
| G52.1 · Circuit selection | [Switch between Monaco and Monza](MONACO_DRIVE.md#switch-circuits) and keep the controller calibration. |
| G52.2 · Street driving | [Practise seven sections](MONACO_DRIVE.md#practice), recover near the barriers and time a full lap. |
| G52.3 · Historical challenges | [Chase lap 71](MONACO_DRIVE.md#time-trial) or take pole for the [2024 restart](MONACO_DRIVE.md#recorded-gp). |
| G52.4 · Interactive Monaco | [Race a field of 20](MONACO_DRIVE.md#interactive) through traffic, a 60 km/h pit lane and changing weather. |
| G53.1 · SF1000 | [Pair the Wi-Fi display](sf1000/README.md) from the game and retain local calibration and best laps. |
| G53.2 · Pause diagnostics | Check why the car stopped, inspect recent pauses and reconnect without starting the car. |
| G53.3 · Paddle shifting | [Choose a gearbox](DRIVE.md#gearbox-and-paddles) and map both paddles without changing the pedal calibration. |
| G53.4 · Engine response | Feel the change in acceleration and engine braking. Compare the shift lights on the HUD and the rim. |
| G54.1 · Singapore | [Learn seven sections](SINGAPORE_DRIVE.md#solo-practice) and check the asymmetric street walls. |
| G54.2 · Night weather | Compare a dry start with rain, spray, road reflections and fog in all three cameras. |
| G54.3 · Recorded field | Chase Leclerc on lap 46 or [take P9](SINGAPORE_DRIVE.md#recorded-gp) on the 2024 grid. |
| G54.4 · Race strategy | Try a [ten-lap race](SINGAPORE_DRIVE.md#interactive) with a stop on the left, then a full 62 laps. |
| G55.1 · Las Vegas | [Practise 17 corners](LAS_VEGAS_DRIVE.md#solo-practice) with seven sections and separate left and right walls. |
| G55.2 · The Strip | Watch the Sphere from Turn 5 and look for the skyline in wet asphalt. |
| G55.3 · Recorded field | [Chase Leclerc on lap 40](LAS_VEGAS_DRIVE.md#time-trial) or start fourth with Colapinto in the pit lane. |
| G55.4 · Interactive | Choose one, three, ten or 50 laps. Check the 80 km/h limiter and rejoin on the left. |
| G56.1 · Baku | [Learn the 20 turns](BAKU_DRIVE.md#solo-practice) in seven sections, including the Castle climb. |
| G56.2 · Old City and seafront | Compare the balcony shadows, piers and wet boulevard from the TV pod. |
| G56.3 · Recorded field | [Challenge lap 44](BAKU_DRIVE.md#time-trial) or take pole with Hamilton and Ocon in the pit lane. |
| G56.4 · Interactive | Try 1, 3, 10 or 51 laps. Exit the pits between Turns 1 and 2. |
| G57.1 · Miami | [Learn the 19 turns](MIAMI_DRIVE.md#solo-practice) in seven groups. |
| G57.2 · Campus | Inspect the stadium, marina, Beach Club and Turnpike in dry and wet light. |
| G57.3 · Recorded Miami | Compare with [lap 56](MIAMI_DRIVE.md#time-trial) or race from P2. |
| G57.4 · Interactive | Plan the Ferrari stop and rejoin on the right after Turn 2. |
| G58.1 · Shared courses | [Load all six circuits](drive/catalog.gd) with the same measured limits, recovery and timing. |
| G58.2 · Course drafts | Prepare [Melbourne and Bahrain](DRIVE_PREPARATION.md) without adding either to the menu. |
| G58.3 · Verification | Check all layouts and reproduce the reviewed race summaries from the originals. |
| G58.4 · Circuit selection | Switch circuits without recalibrating. Test all three Mac launch paths per course. |
| G59.1 · Start | Open the [menu](DRIVE.md#start-menu), review settings and navigate with a mapped wheel, keyboard or mouse. |
| G59.2 · Drivers | Choose among all 20 event entries and preview the selected team, car, teammate, circuit and starting place. |
| G59.3 · Grid and pits | Start in the correct slot or pit queue and bring the car to its own garage. Check the driver and order on the HUD and in the appropriate dashboard packets. |
| G59.4 · Single Race | Try [four distances](DRIVE.md#single-race), inspect the fastest lap and decisions, then race again or change seats. |
| G60 · Campaign | [Carry a driver through six races](DRIVE.md#campaign), compare the driver and constructor standings, and resume from a local save. |
| G61 · Race weekends | [Set your grid](DRIVE.md#race-weekends) with dry flying laps. Race the Miami Sprint, then qualify again for the Grand Prix. |
| G62 · Car performance | [Compare all ten teams](DRIVE.md#car-performance) in the garage, try the same flying lap with Equal cars, and watch the TOW bar on a straight. |
| G63 · 2024 season | [Start in Bahrain](DRIVE.md#2024-calendar), drive all 24 Grands Prix and six Sprints, and check the final standings at Abu Dhabi. |

The backend remains authoritative for recorded race time, session state and coordinates. The native client follows the same ticket, ACK, epoch, freshness and interpolation rules as the browser. Interactive runs its own local simulation and never supplies positions or results to replay.

The [Drive roadmap](DRIVE.md) covers the joystick checks, weather scenarios, race tests and graphics review.

## Rebuild the art

The [Monaco master](../blender/monaco/output/MonteCarlo.blend) includes the surrounding city and the packed Fairmont planting and visitors. See the [prerequisites](../blender/monaco/README.md#rebuild-from-the-repository-root). The bake requires a graphics driver to preserve instance transforms. From the repository root run the following with Blender 4.5 LTS and Godot 4.8 available.

```sh
work=$(mktemp -d)
python3 blender/produce.py Monaco "$work" --build --stills
godot --path godot --script tests/smoke.gd -- "$work"
```

The native build writes `placements.json` for the study converter. It combines additional planting and visitors with shared meshes and packed textures in `study.bin`. The extractor writes the main geometry to `monaco.bin` and the rendered asphalt triangles to `road.json`. The director traces the main route and pit lane separately. Each entry in `shots.json` gives a station count and camera position in east, up and south coordinates. The Godot baker saves five districts, shared props and seven SF24 resources. Keep the checked-in texture import metadata for mipmaps.

The extractor converts Blender coordinates to east, up and south in metres. It exports six cameras, the 3,277 camera positions and corner markers. It groups surfaces into 110 m cells, preserves hard edges and encodes the material palette in vertex colours. The baker shares plant meshes across 66 m cells. Blender point attributes store local cloth coordinates, yacht pivots and spectator movement weights. The baker maps them to mesh UVs, then sets matching boundaries at 85 metres for the detailed and distant crowds. Eight additional close-ups are defined in the native viewer. The shaders approximate the Blender materials, gallery lighting and water in real time. The scene is an architectural interpretation with simplified buildings, surfaces and lighting. It does not claim survey accuracy.

Commit the packed scenes and metadata together. Keep the intermediate triangle stream and test captures outside Git. The same smoke test without capture arguments runs headlessly with `godot --headless --path godot --script tests/smoke.gd`. Use a rendering driver to check all instance transforms and capture the fourteen views and road-level tour.

Run `godot --path godot --script tests/scenery.gd` with a graphics driver to check rendered pixels at identical, changed and rewound animation times, and with motion disabled. The test also renders the same four cameras with both settings and reports draw calls and frame times. The short sample is a regression check. Use the ten-second in-app profile on your own GPU to judge playback performance.

### Rebuild a city circuit

See [Building and reviewing a circuit](../blender/INSPECTION.md) and the [Las Vegas instructions](../blender/studies/LASVEGAS.md) for the Blender and Godot toolchain. The packed art runs offline. Rebuild a venue in a fresh working directory and run the graphical tests from the repository root.

```sh
work=$(mktemp -d)
node blender/studies/boards.mjs LasVegas
python3 blender/produce.py LasVegas "$work" --build
godot --path godot --script tests/vegas.gd
godot --path godot --script tests/cities.gd
godot --path godot --script tests/scenery.gd
```

## Test replay and rebuild the cars

Run these from the repository root. The integration test starts a disposable loopback server, loads historical data for all 26 Blender scenes, adds three more seasons each for Melbourne, Monza, the Hungaroring and Zandvoort plus Shanghai 2025 and 2026 with `F1_TEST_SEASONS=1`, exercises camera placement, radio with silent fixture audio, and a test-only account and live feed, and closes all views. It never contacts the live account or a deployed API. Set `GODOT` to the editor executable for the Node test if it is outside your path.

```sh
godot --headless --path godot --script tests/motion.gd
godot --headless --path godot --script tests/grid.gd
godot --headless --path godot --script tests/boards.gd
godot --headless --path godot --script tests/finishes.gd
godot --headless --path godot --script tests/cockpits.gd
godot --headless --path godot --script tests/drive_inputs.gd
godot --headless --path godot --script tests/drive.gd
godot --headless --path godot --script tests/handling.gd -- --extended
godot --headless --path godot --script tests/drive_stick.gd -- --drive
godot --headless --path godot --script tests/wheel_inputs.gd
godot --headless --path godot --script tests/drive_wheel.gd -- --drive monaco --wheel
python3 godot/tests/wheel_launchers.py
python3 godot/tests/sf1000_launchers.py
godot --headless --path godot --script tests/gearbox.gd
godot --headless --path godot --script tests/drive_gears.gd -- --drive monaco --race
godot --headless --path godot --script tests/sf1000.gd -- --drive monaco
python3 godot/tests/sf1000_native.py
godot --headless --path godot --script tests/sf1000_usb.gd -- --drive monaco
godot --headless --path godot --script tests/sf1000_race.gd -- --drive monaco
godot --headless --path godot --script sf1000/tools/check_usb.gd -- --drive monaco
godot --headless --path godot --script sf1000/tools/check_steering.gd -- --drive monaco --wheel
cargo test --locked --manifest-path godot/tools/tsxw/Cargo.toml
godot --headless --path godot --script tests/driver_views.gd -- --drive
godot --headless --path godot --script tests/racing.gd
godot --headless --path godot --script tests/interactive.gd -- --drive --pit
godot --headless --path godot --script tests/time_trial.gd -- --drive
godot --headless --path godot --script tests/drive_session.gd
F1_TEST_SEASONS=1 node godot/tests/replay.mjs
node godot/tests/registration.mjs
godot --path godot --script tests/calendar.gd
npm test
```

The motion suite checks epoch invalidation, clock synchronization, interpolation, boundary corrections, telemetry freshness and gaps. Integration checks compare REST locations with streamed samples at four timestamps, exercise camera and driver changes, advance the clock at 1×, 10× and 60×, then reconnect with a fresh ticket. They check four separate telemetry streams on one clock, camera preferences across restart, map-only session switching and explicit live connection behaviour.

The grid and lettering tests use only local assets. To audit the entire historical catalogue, run `node godot/tests/seasons.mjs`. It uses the historical cache, downloads missing data from OpenF1 and deletes its temporary sample files at the end. The [review guide](../blender/INSPECTION.md#compare-all-seasons) covers the aggregate report and stills.

All calendar assets and 96 paint maps are checked in. The registration test downloads a reference lap and checks the entries at every completed race. The calendar test uses a graphics driver and local assets. The viewer uses the SF24 wheel and guard resources across the grid. The Ferrari chassis comes from the Cycles study. The converter detaches the same wheel groups from the other chassis. Rebuild the study and native art above after changing the Ferrari mesh. To refresh after editing the web model, install the canvas tool in a temporary directory and run the two offline converters.

```sh
work=$(mktemp -d)
mkdir "$work/geometry"
npm install --prefix "$work" @napi-rs/canvas@0.1.80
NODE_PATH="$work/node_modules" node godot/tools/cars.mjs "$work/geometry"
node godot/tools/entries.mjs
NODE_PATH="$work/node_modules" node godot/tools/cars.mjs "$work/geometry" --seasons
NODE_PATH="$work/node_modules" node godot/tools/calendar.mjs
godot --headless --path godot --script tools/cars.gd -- "$work/geometry"
godot --headless --editor --path godot --import
```

### Cycles reference

With the geometry directory from the car conversion above, run the following command from the repository root. To rebuild only the Ferrari, append `Ferrari` to the Node conversion command and use an empty geometry directory.

```sh
blender -b blender/monaco/output/MonteCarlo.blend --python-exit-code 1 -P godot/tools/fairmont_cycles.py -- "$work/geometry/16-55.bin" "$work/Fairmont-Cycles.png"
```

This CPU still puts the shared SF-24 mesh in the captured position of number 16 at 0:42. It uses the same camera and asphalt scan, with the Blender master’s sun and path-traced lighting. It omits the rest of the field, uses a simplified car shader and leaves the master untouched.

## Optional macOS build

The downloads already include the executables. To rebuild the complete set on Apple silicon, install Godot 4.8 with the matching macOS export templates, Python 3, Xcode command line tools and Rust 1.85 or later with its standard documentation. Set `GODOT` to the editor executable if it is outside your path. Run this from the repository root.

```sh
python3 godot/tools/package_mac.py
```

This produces the arm64 game and a smaller, standalone USB input check in `godot/build`. The full package includes the USB launcher. It builds the display and feedback helpers with Xcode Command Line Tools, matching the minimum macOS version of the exported game. Keep the extracted folder together. Both include the [startup helper](tools/tsxw/src/main.rs) built with the locked Cargo dependencies. Add `--check-only` for just the smaller download. Packaging and automated tests never run the USB mode request. For a source checkout on an Apple silicon Mac, `cargo build --locked --release --manifest-path godot/tools/tsxw/Cargo.toml` puts the helper where its separate launcher expects it.

For a game-only export without the checker or the helper, use Godot alone.

```sh
mkdir -p godot/build
godot --headless --editor --path godot --import
godot --headless --path godot --export-release macOS build/Monaco-macOS.zip
zip -j godot/build/Monaco-macOS.zip godot/Drive\ *.command 'godot/Review Visuals.command' -x '* with SF1000*.command'
```

The local arm64 test build uses ad hoc signing and has no Apple notarization. macOS may block downloaded copies. Running from the installed editor is the simplest review path. Keep exported applications out of Git. Engine and dependency notices are in [THIRD_PARTY.txt](THIRD_PARTY.txt).
