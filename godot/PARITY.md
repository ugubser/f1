# Native replay and live parity

Scope follows the web application. The historical API lists completed grands prix from 2023 through the current year. On 15 December 2026 it listed 22, 24, 24 and 23 races in those four seasons. Live timing can also cover other session types. Historical replays require no F1 sign-in. Live timing uses the existing shared account.

| Stage | Implementation | Review |
| --- | --- | --- |
| G9 · Calendar and field | Convert the web terrain, landmarks and season liveries into local Godot resources. Keep the five Blender studies. Register each new session against its own reference geometry and use its own driver list. | Open a race from each season. Check substitutions, night venues, pit lanes and the 2026 field. |
| G10 · Race workspace | Full map and timing, sector and turn controls, telemetry, movable cameras and a director alongside the existing layouts. | Switch from map to four panes and place a camera at a turn without moving the clock. |
| G11 · Notebook | Use the view’s events, selection and filters. Play authenticated MP3s in memory and synchronize clip controls through the API. | Seek to a pit message. Play, pause and scrub a clip. Rewind before it and verify it closes. |
| G12 · Sessions and live timing | Filter by month and circuit. Keep F1 sign-in separate from connecting. Apply TV delay to the individual API view. | Test with a disposable live fixture. Confirm disconnect clears the screen and never reconnects automatically. |
| G13 · Delivery | Run historical integration, offline geometry checks, graphics checks and an arm64 export. | Review the new version in Settings on a Mac. |

The API owns timing, classification, tire age, availability and delayed state. Godot owns camera transforms, lighting, geometry and audio playback. Circuit scenery is approximate. All 26 venues now use their Blender scenes. The web calendar still supplies venue names and survey identifiers.

## How the implementation works

1. [The offline converter](tools/calendar.mjs) reads the same venue definitions and landscape builders as the web viewer. It pairs them with an OpenF1 reference lap and looks for a continuous pit-stop trace in that race. It writes compressed indexed meshes, textures and road coordinates. Only the active circuit is loaded. The [roster converter](tools/entries.mjs) collects the actual entries for each team and season. [The car converter](tools/cars.mjs) produces 96 numbered liveries across 41 team and season combinations. Unknown entries use the supplied team color.
2. [The calendar](calendar.gd) uses 27 surveys for 26 venues. For other sessions, it compares 512 samples around the lap, searches for the position of the timing line and solves for rotation, scale and translation. Incompatible laps get a plain surface built from the session geometry. Without a usable lap, the client keeps the standings and waits for geometry. [The road](replay/road.gd) supplies orientation and height. It preserves recorded horizontal coordinates and applies only the API’s optional lateral offsets in 3D.
3. [The dashboard](dashboard.gd) draws timing, map layers and telemetry. [The workspace](workspace.gd) assigns drivers, lenses and trackside mounts, and filters the event list. [Camera panes](replay/screens.gd) share one field, API view, WebSocket and clock. Changing a lens leaves the selected radio clip playing.
4. [The radio player](replay/radio.gd) waits for the API to select a clip. It fetches the audio from the same authenticated origin with redirects disabled. Audio stays in memory. The server owns selection and playback controls. Rewind, disconnect and stream replacement discard the clip.
5. [Sessions](sessions.gd) uses a separate HTTP client for browsing and account actions. The app discards the sign-in fields and editing history on submission or cancellation. [The view client](replay/client.gd) applies the local TV delay before requesting the WebSocket ticket. Closing a view never stops the shared upstream connection.

## Cross-season review in 0.36.0

The [calendar review](../blender/studies/reviews/index.html) pairs two Godot replay views for each of 93 races with its offline circuit inspection. It works from the checkout without a server. The [season test](tests/seasons.mjs) runs real positions and the API line plan through the client. It checks car meshes, numbered liveries, session grids, wheel contact during service and abrupt transitions near pit walls.

The [starting grid](replay/starting_grid.gd) replaces only verified strokes in 86 races. The other seven retain the original paint. The [Blender calibration](../blender/pitwall.py) supplies a usable apron and divider traces for each pit lane. The 2026 Shanghai survey has no pit trace. Mexico City changes stadium in 2024 and the Hungaroring changes pit buildings in 2025. Most trackside art is shared between seasons. The [progress report](../TRACK_PROGRESS.md#g41--across-seasons) records measured coverage and missing data.

## Imola in 0.35.0

[Autodromo Internazionale Enzo e Dino Ferrari](../blender/studies/IMOLA.md) includes the Santerno, the park and hillside stands, a rotating observation wheel, the stepped timing tower and the villas above Rivazza. The [pit stop](../blender/studies/reviews/Imola/pit.mp4) follows Verstappen into the Red Bull box. The [viewer](../blender/studies/reviews/Imola/index.html) shows the race start and Russell on lap 54.

## Jeddah in 0.34.0

[Jeddah Corniche Circuit](../blender/studies/JEDDAH.md) includes the banked Turn 13, Yacht Club, Al-Rahma, four Central stands, rotating wheel and the green lights around the lagoon. The [pit stop](../blender/studies/reviews/Jeddah/pit.mp4) follows Leclerc through the Ferrari service area. The [viewer](../blender/studies/reviews/Jeddah/index.html) shows the race start and Leclerc on lap 50.

## Bahrain in 0.33.0

[Bahrain International Circuit](../blender/studies/BAHRAIN.md) includes the ring-lit Sakhir Tower, University and Victory stands, the double galleries, a working Ferris wheel and the painted esses. The [pit lane](../blender/studies/reviews/Bahrain/pit.mp4) shows the calibrated service offset. The [viewer](../blender/studies/reviews/Bahrain/index.html) shows the race start and Verstappen on lap 39.

## Abu Dhabi in 0.32.0

[Yas Marina Circuit](../blender/studies/ABUDHABI.md) includes the pit underpass, Shams Tower, five canopy stands, Abu Dhabi Hill and the W hotel over the water. The light follows the replay clock, including pauses and seeks. The [pit exit](../blender/studies/reviews/AbuDhabi/pit.mp4) follows car 20 through the tunnel. The [viewer](../blender/studies/reviews/AbuDhabi/index.html) shows the race start and Magnussen on lap 57.

## Lusail in 0.31.0

[Lusail International Circuit](../blender/studies/LUSAIL.md) includes the white pit galleries, corner stands, Lusail Hill, the karting circuit, patterned runoff and the illuminated city to the south. The [viewer](../blender/studies/reviews/Lusail/index.html) shows the race start and Norris on lap 56.

## Las Vegas in 0.30.0

[Las Vegas Strip Circuit](../blender/studies/LASVEGAS.md) includes Grand Prix Plaza, the Koval grandstands, the illuminated Sphere, the High Roller and the hotel frontage along Las Vegas Boulevard. The wheel, fountain jets and light patterns follow replay time. The [viewer](../blender/studies/reviews/LasVegas/index.html) shows the race start and Norris on lap 50.

## Interlagos in 0.29.0

[Autódromo José Carlos Pace](../blender/studies/INTERLAGOS.md) includes the fall through the Senna S, the canopy over the garages, the wooded back straight and the climb past the hillside suites. The wet 2024 replay varies surface sheen and tyre spray with the race clock. The [viewer](../blender/studies/reviews/Interlagos/index.html) shows the race start and Verstappen on lap 67.

## Mexico City in 0.28.0

[Autódromo Hermanos Rodríguez](../blender/studies/MEXICO.md) includes the split stadium, changing roof, Tridente, copper dome, sports park and the white hospitality tower above Peraltada. The open-air 2023 crest changes to the orange canopy in 2024. The [viewer](../blender/studies/reviews/Mexico/index.html) shows the race start and Leclerc on lap 71.

## Austin in 0.27.0

[Circuit of The Americas](../blender/studies/AUSTIN.md) includes the climb to Big Red, the saddle roof over the main stand, the Texas flag at Turn 12 and the observation tower above the amphitheater. The [viewer](../blender/studies/reviews/Austin/index.html) shows the race start and Ocon on lap 53.

## Singapore in 0.26.0

[Marina Bay](../blender/studies/SINGAPORE.md) includes the two river crossings, the illuminated civic district, the layered viaducts, the Flyer and the Bayfront skyline. The [viewer](../blender/studies/reviews/Singapore/index.html) shows the race start and Ricciardo on lap 60.

## Kuala Lumpur in 0.25.0

[Sepang International Circuit](../blender/studies/SEPANG.md) includes the twin galleries, Bunga Raya roof, K1 and F stands, both paddocks and the oil palms on the spectator banks. The Sepang race opens behind the safety car. The animated tyre spray follows the replay clock. The wet surface fades over an estimated interval. The [viewer](../blender/studies/reviews/Sepang/index.html) shows the standing start and Verstappen on lap 55.

## Baku in 0.24.0

[Baku City Circuit](../blender/studies/BAKU.md) includes the castle climb, the Double Gates, Government House, the divided boulevard and the shore of the Caspian. The [viewer](../blender/studies/reviews/Baku/index.html) shows the race start and Norris on lap 42.

## Madrid in 0.23.0

[Circuito de Madrid · IFEMA](../blender/studies/MADRID.md) includes the exhibition halls and elevated walkway, both M-11 crossings, the flag plaza and the 24 percent banking at La Monumental. There are now seventeen detailed environments and 9 converted venues. The [viewer](../blender/studies/reviews/Madrid/index.html) shows the race start and Tsunoda on lap 54.

## Monza in 0.22.0

[Autodromo Nazionale Monza](../blender/studies/MONZA.md) includes the 1955 high-speed ring and its concrete ribs, the bridge over Serraglio, woodland and golf clearings, the podium, the numbered pit workshops and the red stands. There are now sixteen detailed environments and 10 converted venues. The [viewer](../blender/studies/reviews/Monza/index.html) shows the race start and Verstappen on lap 43.

## Zandvoort in 0.21.0

[Circuit Zandvoort](../blender/studies/ZANDVOORT.md) includes the progressive bank at Hugenholtz, the long tilt through Arie Luyendyk, the dunes, lakes, pit balconies, orange grandstands and the North Sea. There are now fifteen detailed environments and 11 converted venues. The [viewer](../blender/studies/reviews/Zandvoort/index.html) shows the race start and Piastri on lap 36.

## Hungaroring in 0.20.0

[Hungaroring](../blender/studies/HUNGARORING.md) includes two eras of the main grandstand and pit buildings, the Turn 2 service bridge, the chicane, spectator hills and the rescue centre. There are now fourteen detailed environments and 12 converted venues. The [viewer](../blender/studies/reviews/Hungaroring/index.html) shows the race start and Russell on lap 55.

## Spa-Francorchamps in 0.19.0

[Circuit de Spa-Francorchamps](../blender/studies/SPA.md) includes two pit complexes, La Source, the animated fan-zone wheel, the cantilevered grandstand at Raidillon and the wooded hillsides at Pouhon and Blanchimont. There are now thirteen detailed environments and 13 converted venues. The [viewer](../blender/studies/reviews/Spa/index.html) shows the race start and Norris on lap 31.

## Silverstone in 0.18.0

[Silverstone Circuit](../blender/studies/SILVERSTONE.md) includes the folded Wing, hotel and pedestrian bridge, both pit complexes, the training circuits and the residences between Copse and Maggotts. There are now twelve detailed environments and 14 converted venues. The [viewer](../blender/studies/reviews/Silverstone/index.html) shows the race start and Sainz on lap 52.

## Spielberg in 0.17.0

[Red Bull Ring](../blender/studies/SPIELBERG.md) includes the Wing, the motorcycle chicane, the steel bull, the split pit approach and mixed woodland across the Murtal. There are now eleven detailed environments and 15 converted venues. The [viewer](../blender/studies/reviews/Spielberg/index.html) shows the race start and Verstappen on lap 68.

## Barcelona in 0.16.0

[Circuit de Barcelona-Catalunya](../blender/studies/BARCELONA.md) includes the solar roof over the two main tiers, the Rooftop crossing, the stadium terraces and the fast final sector. There are now ten detailed environments and 16 converted venues. The [viewer](../blender/studies/reviews/Barcelona/index.html) shows the race start and Norris on lap 51.

## Monaco in 0.15.0

[Circuit de Monaco](../blender/monaco/README.md) includes the chapel ravine, Beau Rivage galleries, Casino gardens, Fairmont, the tunnel and Port Hercule. The [viewer](../blender/studies/reviews/Monaco/index.html) shows the standing restart and Hamilton on lap 63.

## Montréal in 0.14.0

[Circuit Gilles-Villeneuve](../blender/studies/MONTREAL.md) includes the timber paddock roof, Olympic Basin, Expo pavilions, bridge crossings and 14 turns. There are now nine detailed environments and 17 converted venues. The [viewer](../blender/studies/reviews/Montreal/index.html) shows the race start and Hamilton on lap 70.

## Miami in 0.13.0

[Miami Gardens](../blender/studies/MIAMI.md) replaces the earlier stadium study. It adds the 19 named turns, an observed pit route, 37 garage bays, the yacht basin, Beach Club and three levels of ramp crossings. The 2024 layout is shared across the four replay seasons. The [viewer](../blender/studies/reviews/Miami/index.html) shows the grid launch and lap 43.

## Suzuka in 0.12.0

[Suzuka](../blender/studies/SUZUKA.md) brings the total to eight Blender environments and 18 converted venues. The four reference laps cross both decks without changing level. Session 9496 starts with cars leaving the pits. The later standing restart uses the official restart order and measured stops for its optional grid offsets. A seek checks nine starters per side and excludes the two retired drivers.

## Shanghai in 0.11.0

The [Shanghai scene](../blender/studies/SHANGHAI.md) covers sessions 9673, 9998 and 11245. One physical environment and two registered surveys replace both old conversions. Seven of 26 environments now come from Blender. The season integration opens 16 historical races and checks the 2024 Shanghai pit starter as well as the 2026 opening gap. The [review](../blender/studies/reviews/Shanghai/index.html) provides matched camera views and the in-engine race clips.

## Melbourne in 0.10.0

G15 replaces the converted Melbourne scene with the sixth Blender environment. Twenty venues still use converted web art, including two layouts for Shanghai. The replay integration covers 14 historical races. The additional sessions are Melbourne 2023 through 2026. See [circuit progress](../TRACK_PROGRESS.md) for the inspection reports. The original G13 results follow.

## Verification for 0.9.0

| Check | Coverage |
| --- | --- |
| Calendar | 93 race rosters and reference laps checked. The largest root mean square discrepancy between sampled lap shapes was 1.69 m. This measures alignment between traces, not absolute geographic accuracy. |
| Historical playback | Ten races opened across four seasons. The five Blender races, Monza 2023–2026 and Shanghai 2026 exercise different rosters, substitutions, maps and recorded positions. |
| Graphics | Godot 4.8 Forward+ on Linux with an RTX 4090. Checked the five Blender environments, the additional venues, pit and road contact, and scenery pause and rewind. |
| Audio | Decoded real Monza and Singapore 2024 clips in memory with the dummy output driver. The repeatable integration test uses silent MP3 frames. Speaker output still needs a listening check. |
| Account and live timing | A disposable loopback fixture exercises login, joining an idle feed, explicit connect, delay, leaving, disconnect and logout. Real F1 credentials and an upstream session were not used. |
| macOS | Exported an ad hoc signed arm64 build and exercised the packaged resources on Linux. Native Metal rendering and performance need a Mac review. |

**Shanghai 2026** has a separate survey. Using the older survey gave an 8 m discrepancy. At the opening timestamp, the field shares an off-circuit coordinate. At one minute 18 of 22 entries have usable positions. The pit samples jump hundreds of metres on exit, so there is no continuous pit road for this variant. The older Shanghai survey has a recorded pit path.

**Scope of the artwork** is one environment per venue plus the Shanghai variant. Circuit furniture, buildings, temporary advertising, liveries and lighting are approximations. At G13, 21 venues used the web artwork and five had individual Blender animation passes. The catalog follows the backend’s completed races. Historical practice and qualifying would require broader API support.
