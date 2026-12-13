# Decisions: 3D track and camera views

Recorded 20 November 2026. These decisions cover the 3D track and camera feature (branch `feature/3d-cameras`). Where this file and the existing [AGENT.md](AGENT.md) both apply, both hold. Nothing here relaxes AGENT.md's data, authentication or API-first rules.

## Data feasibility (measured against the free OpenF1 API)

Measured on Monza 2024 (session 9590), with Interlagos 2026 (session 11412) as a spot check. The free historical API serves both.

| Need | Finding | Consequence |
| --- | --- | --- |
| Car position | `location` x/y/z in approximately **decimetres**. Median sampling is 240 ms, p95 420 ms, max 800 ms. One LEC lap traces 5,734 m against Monza's official 5,793 m. | We can render at a real-world scale of 0.1 m per unit. This is approximate, not GPS. |
| Elevation | z varies by about 12.5 m across a Monza lap. | The 3D track and cars use the recorded z. |
| Heading | Not supplied. | Heading is derived for presentation only, from supplied samples around the presentation time. It is never extrapolated. |
| Track surface | Only a centerline exists. There is no width, kerbs, barriers or scenery. | A nominal-width ribbon is drawn around the recorded centerline (see D2). |
| Pit lane | Pit-stop traces leave the racing line by 12–19 m on a distinct path. | Pit-lane geometry comes from an actual pit-stop trace of the same session. |
| Lateral position | **All cars are snapped to a single line.** VER's lap is within 0.05 m (median, max 0.58 m) of LEC's. The front row on the grid is 9 m apart, almost entirely longitudinally. | Side-by-side cars overlap in 3D (see D1). |
| Telemetry | `car_data` gives speed, gear, rpm, throttle, brake and DRS at about 240 ms. | Used for the onboard HUD (M5). |
| Existing sampling | `compactLocations()` thinned samples to 800 ms (about 67 m apart at 300 km/h). | Full-rate samples are required (M0). The location cache is versioned, so old thinned files are not reused. |

## Owner decisions

- **D1 Overlapping cars: faithful, with ghosting.** Cars are drawn exactly on their recorded line. When cars overlap, they become semi-transparent so both stay visible. There is no invented lateral separation.
- **D2 Track dressing: ribbon, kerbs and pit lane.** This means a nominal 12 m asphalt ribbon following the elevated recorded centerline, red/white kerbs at aligned turn markers, the pit lane from a recorded pit trace, a start/finish line and a ground plane. The UI labels this as approximate. There is no generic scenery, barriers or run-off.
- **D3 Telemetry HUD: yes, as M5.** OpenF1 `car_data` loads as an optional source. A failure or delay never blocks the replay, and availability stays explicit. Values are sample-and-hold, the latest sample at or before presentation time, with no interpolation and no future values.
- **D4 Camera state lives on the server.** Window count, each window's mode, target driver and placed viewpoints are view settings, changed through `PATCH /views/{id}` and returned in snapshots, so native clients get the same contract. A drag stays local while it is in progress and is committed through REST when released. Tile maximize/layout is local presentation.
- **D5 three.js: exact-pinned npm dependency, served locally.** The server exposes only the three.js module build at `/vendor/three.module.min.js`, from `node_modules`. There is no CDN, and the CSP stays `script-src 'self'`. This is the project's second runtime dependency, after `ws`.
- **D6 Layout: tiled grid inside the map panel.** The grid shows the 2D map plus 1–4 camera tiles, auto-laid out (1, 2, or 2×2 plus the map). Any tile can be maximized. The driver tracker and notebook keep their places.
- **D7 Live mode: same code, verified only against history.** The 3D views use the same API stream, so they work live once a reference lap exists. Live 3D behaviour is documented as unverified.
- **D8 Git: feature branch, one verified commit per milestone.** Work happens on `feature/3d-cameras`. Nothing is pushed and no PR is opened unless the owner asks.

- **D9 Live TV delay (26 November 2026).** Live timing runs ahead of the TV picture (about 30 s on F1 TV, measured by the owner in a qualifying and a race). A live view can be shown up to 300 s behind live timing, set in seconds by hand to match the TV. The whole view shifts (positions, timing, events and status), so nothing appears before the TV shows it. The delay is a per-view setting changed through REST (`liveDelayMs`), like every other setting; the browser only remembers the viewer's last value. Explicit connect/disconnect requests apply immediately.

- **D10 Monza visual pilot (12 December 2026).** Start with the 2024 Italian GP replay, Ferrari and McLaren. Use public references and freely reusable assets only. Keep camera controls and isolate car geometry, liveries and scenery in their own modules. D2 and E5 remain the default outside the pilot. See [artwork notes](docs/ARTWORK.md).
- **D11 Live disconnect and performance (12 December 2026).** An explicit disconnect clears the shared live session immediately, including delayed views. Pause the map and camera render loop when idle. Support a different cached TV delay for every open view.
- **D12 Review scope (12 December 2026).** Fix reproduced bugs and make small tested changes. The owner also approved measuring and improving race-cache compression and separating login, stream handling, team radio and map rendering in the browser.
- **D13 Optional estimated lines (12 December 2026).** The owner approved an exception to D1 for 3D cameras in the 2024 Monza race (9590) only. Default to the recorded line. Offer a per-view switch and label every camera when estimates are on. Preserve raw positions, sample gaps, the map, timing and classification. Derive staggered grid sides from pre-start order, pit moves from stationary traces and passes from proximity. A shared plan keeps seeks and different camera views consistent. Use oriented car footprints for residual ghosting. Physics impulses would change recorded progress. No garage position is inferred from absent samples.
- **D14 World circuits and teams.** Retain the committed Monza artwork. Cover all replay seasons 2023–2026 with seasonal team designs and higher detail scenery, using public references and reusable assets. Expand D13 to loaded historical races where the recorded samples support estimates. Keep it off by default. Neither the live feed nor the map uses those hints.
- **D15 Street circuit review.** Start with Monaco, Las Vegas and Singapore. Use race photographs for visual reference and create original geometry and textures. Keep the three-city changes available for review before applying this technique elsewhere. See the [method, photo links and replay times](docs/STREET-CIRCUITS.md).
- **D16 Compact header and replay default.** Keep the F1 Replay title and source controls in one row. This supersedes the default in D13 and D14. Enable estimated 3D lines whenever a loaded historical race supports them. A viewer can switch them off until changing race or source. Live timing and the 2D map keep the original positions.

- **D17 Native scenery and replay (12 December 2026).** Keep the API, WebSocket server and browser client. Develop a separate Godot 4 client and version the five editable Blender studies on `godot-ui`. Leave the branch unmerged for review. Start with Monaco on a standard Apple silicon Mac. Review the native environment and camera controls first. The inspection camera can follow the Blender path without a server. Race playback uses authenticated, server-timed data under the existing motion policy. See the [native client milestones](godot/README.md#milestones).

## Engineering decisions (made autonomously)

- **Native Monaco replay.** After Mac review of the tour, add one race view with the existing API and driver cameras on `godot-ui`. Explicit replay and session browsing actions connect to the configured origin, defaulting to the existing HTTPS tunnel. Use the UI bootstrap unless an explicit custom origin and token are provided. Start at 1× paused. Use the server’s recorded positions and optional lateral hints, with local height and orientation from the rebuilt road and pit lane. Keep browser and server code unchanged. See the [native client guide](godot/README.md).
- **G4 and G4.5 (12 December 2026).** Share one API view, stream, clock, 3D world and field between up to four Godot cameras. Persist local presentation preferences only. Keep driver and camera settings on the API view. Use the recorded session plane for the map and confine estimated offsets to the 3D field. Restrict native 3D to the calibrated Monaco 2024 session. Use the API’s race catalog and each session’s own map for the remaining circuits and live timing. Joining a live view never starts or stops the shared upstream connection. Reserve connection requests for the explicit Connect to F1 button. Display client version, backend, graphics settings and frame timings in the app. Keep the branch unmerged for Mac review.
- **G5 Monaco scenery.** Use decorative motion for local flags, vegetation, yachts, water and spectators. Give every camera the same animation time from the presented replay samples or tour position. Let offline fixed and free viewpoints run on local time. Keep the animation enabled by default with a saved switch. Preserve all timing, recorded positions, car transforms, geometry and API behaviour independently of this setting. Use distance-based crowd detail and shared shader materials.
- **G5.5 Fairmont.** Use one section of Monaco 2024 and the SF-24 as the quality benchmark before expanding to other tracks. Keep the source geometry editable in Blender and derive the local rendering batches and car paint offline. Use original models, public photo references and freely reusable material scans. Desktop uses Forward+ by default. High opts into full render scale, screen-space lighting and reflections. Keep Mobile available at launch. Compare the same 0:42 trackside view and ten-second profile across machines. Preserve the authenticated server clock, car poses and all camera assignments. The standalone Cycles still is a visual reference. Apple silicon and RTX performance remain unverified.
- **G5.6 Fairmont study.** Review [one turn in Blender Cycles](blender/monaco/study/README.md) before porting the assets to the native Mac client. Use original work and freely reusable assets with recorded sources. Public photographs guide geometry and framing. Keep the replay transforms unchanged and label wheel motion and tyre deformation as estimates. Compare the same +42 s view, then review four seconds in motion. Keep the full circuit and Godot runtime unchanged during review.
- **G5.6 native integration.** After approval of the Cycles study, bake the local scenery into the existing Monaco circuit and use articulated SF-24 parts for both Ferrari drivers. Keep the replay transform and driver-specific paint and compound. Steering, spin and contact are local visual estimates derived from road geometry. Use the study's road triangles for contact near Fairmont. Share textured props and use intersecting canopy slices to limit rendering cost. The Y shortcut cues a four-second Leclerc pan on the active pane using the same replay clock. Leave the backend and camera assignments unchanged. Validate frame times on Apple silicon before expanding.

- **G5.7 Monaco surfaces.** Extend the approved Fairmont finishes, foliage, people, fencing, road wear and SF-24 contact to the full native course. Split the environment into five districts and a shared props scene. Retain the existing path, pit coordinates and API clock.
- **G5.8 Monaco landmarks.** Build original geometry against the [street drive, pole lap and public photos](blender/monaco/README.md#reference-pass). Reuse the approved freely reusable assets. Keep the original offline studies intact. The shapes and temporary furnishings are estimates.
- **G5.9 Monaco presentation.** Drive decorative motion from one replay time. Apply tunnel exposure separately per camera. Use Blender sightline tests to place local broadcast cameras for the active pane without seeking or changing the other assignments. Review appearance on Apple silicon before tuning performance.
- **G6 shared scenery.** Reuse the Blender ground, corridor and fence helpers, native mesh conversion, road-contact triangles and broadcast visibility checks. Load one venue at a time and keep fixed camera poses per circuit.
- **G6.1 Las Vegas Strip.** Use the existing 2024 survey and public references. Model original hospitality decks, plaza details and displays with the existing freely reusable surfaces.
- **G6.2 Las Vegas race.** Enable native replay for session 9644 alongside Monaco 9523. Keep the backend authoritative and preserve unusual positions including the opening sample for number 43. Other sessions retain the map view.
- **G6.3 lighting and field.** Drive the Sphere, displays, fountains and observation wheel from presentation time. Extend articulated wheels, chassis trim, helmet colors and 4K artwork across the ten teams and 22 entrants in the two 2024 fields. Model proportions, light effects and livery details are approximate.

- **E1 One WebGL renderer with scissor viewports.** All camera tiles share one scene and one GPU context. Each tile renders its own camera into its own rectangle, which avoids duplicating geometry and the browser's limit on WebGL contexts.
- **E2 Own camera controls.** We write our own small orbit/drag controller instead of three's `OrbitControls`, whose bare `'three'` import would need an inline import map. That would break `script-src 'self'` without a CSP hash.
- **E3 World mapping.** Session units are converted as world X = x·0.1, world Z = −y·0.1, world Y = (z − z_min)·0.1, all in metres. The scale is a measured approximation and is labeled as such.
- **E4 Presentation smoothing.** Camera heading and camera movement are damped on the client, which only affects drawing. Car positions still come only from interpolation between supplied samples, under the API `rendering` policy, with no bridging of gaps longer than `maxGapMs`.
- **E5 Low-poly procedural cars.** Each car is a simple team-colored procedural body with the driver's abbreviation. No third-party car models or liveries are used.

## Roadmap (value-driven milestones)

| Milestone | Value | How it is verified |
| --- | --- | --- |
| **M0 3D data foundation** (server) | Full-rate xyz samples, a pit-lane path, 3D geometry and the camera settings contract | Unit tests, API output on real Monza data, `npm run test:stream` |
| **M1 First 3D window** | Elevated track ribbon and moving team-colored cars, with an orbit/bird's-eye camera synced to the replay | Headless WebGL screenshots on real data. Car positions match the 2D map at the same render time. |
| **M2 Driver cameras** | Onboard (T-cam height) and chase camera for any car | Screenshots following a car through Monza's chicanes |
| **M3 Place cameras anywhere** | Trackside cameras placed from the 2D map or at a turn, with height and FOV, plus an auto TV director. Saved through REST. | REST round-trip tests and screenshots |
| **M4 Multi-window** | 2D map plus up to 4 independent camera tiles | Four-tile screenshots and a measured frame rate |
| **M5 Telemetry HUD** | Speed, gear, throttle, brake and DRS in onboard/chase tiles | Unit tests. Values match OpenF1 at the same timestamp. |
| **M6 Polish and docs** | Kerbs, sector tint, labels, README/API/STREAMING/VALIDATION updates | Full test suite and a visual review |

Status (20 November 2026): M0–M6 are implemented and verified on `feature/3d-cameras`; results are in [VALIDATION.md](VALIDATION.md).

Parallel tracks: the server work (M0, then M5's data loading) runs alongside the client work (M1, then M2/M3/M4). Integration is checked by the lead after each milestone.
