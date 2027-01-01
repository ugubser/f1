# F1 / Replay API

An API-first Formula 1 dashboard with historical OpenF1 replay and direct F1 subscription live timing. The included web UI is a client of the same API intended for native applications.

The [native Godot client for Apple silicon](godot/README.md) opens the same race catalog, timing, live feed and team radio. It includes 26 offline circuit tours and 2023–2026 team artwork. Use **O** for sessions and **Z** to cycle tours. Open the [offline circuit review](blender/studies/reviews/index.html) from a checkout to compare the 93 recorded races by year. See the [implementation and verification plan](godot/PARITY.md) for coverage and limitations.

Choose **Drive** in the native client to race at [Miami](godot/MIAMI_DRIVE.md), [Baku](godot/BAKU_DRIVE.md), [Las Vegas](godot/LAS_VEGAS_DRIVE.md), [Singapore at night](godot/SINGAPORE_DRIVE.md), [Monaco](godot/MONACO_DRIVE.md) or [Monza](godot/DRIVE.md#first-lap) using a joystick, keyboard or [TS-XW wheel and pedals](godot/DRIVE.md#ts-xw-on-mac). Outside Campaign, switch circuit in setup with **[** or **]**. Guided steering and Early braking are on by default. Hold the brake to cut power and release it to return smoothly to the current throttle setting. In [Time trial](godot/DRIVE.md#time-trial), chase your own best offline or compare against Leclerc’s lap 56 in Miami, lap 44 in Baku, lap 40 in Las Vegas, lap 46 in Singapore, lap 71 at Monaco or lap 29 at Monza.

**Drive 0.57.0** opens [Start](godot/DRIVE.md#start-menu). Choose **Single Race**, then a circuit and any of its 20 drivers from 2024. The preview shows your car, teammate and starting position. Try Norris at Miami or a pit-lane start with Hamilton at Baku. Choose **Go to grid** to plan your stop. **F3** returns to Start. [Circuit preparation](godot/DRIVE_PREPARATION.md) explains which events are playable.

[**Performance**](godot/DRIVE.md#car-performance) defaults to **2024 teams**. Compare the ten cars on the selected circuit or choose **Equal cars** to give everyone the same equipment. Race settings apply to warm-up, qualifying, Sprints and Grands Prix.

[**Race weekend**](godot/DRIVE.md#race-weekends) adds practice, knockout qualifying and a separate Sprint at Miami. Try **Single Race → Miami → Race weekend** or choose **Format → Race weekends** when creating a campaign. **My laps** shows your sector times and the gap to the target.

[**Campaign**](godot/DRIVE.md#campaign) takes one driver through the six reviewed 2024 races in calendar order, from Miami to Las Vegas. Choose any of the 23 drivers, set your distance and race settings, then select **Create season**. Both championships update after each race. Choose a saved season in **Start → Campaign** to continue or review results. All progress stays on this computer.

Each of the six circuits has standard, [Wi-Fi and USB dashboard launchers](godot/sf1000/README.md). On Mac, turn off rim Wi-Fi for wired use and open [Drive Miami with SF1000 USB.command](godot/Drive%20Miami%20with%20SF1000%20USB.command). Secure the base and stay clear during startup calibration. [Racing feedback](godot/sf1000/README.md#mac-racing-feedback) starts with **All effects** and **Firm** steering. Choose **Off** for the screen alone. Automatic gears are the default. Select [Assisted manual](godot/DRIVE.md#gearbox-and-paddles) for the paddles or **Z / X**. Switching circuits retains your controller calibration.

[**Single Race**](godot/DRIVE.md#single-race) runs offline with 19 simulated opponents who pass, defend and respond to contact. As Leclerc, start on pole in Baku or Monaco, P2 in Miami, P4 in Las Vegas or Monza, or P9 in Singapore. **Historical Challenge** opens Recorded GP and follows the actual field at 1× through the replay API with contact disabled. Choose the [57-lap Miami GP](godot/MIAMI_DRIVE.md#recorded-gp), the [51-lap Azerbaijan GP with two pit-lane starters](godot/BAKU_DRIVE.md#recorded-gp), the [50-lap Las Vegas race with a pit-lane starter](godot/LAS_VEGAS_DRIVE.md#recorded-gp), the [20-car Singapore GP](godot/SINGAPORE_DRIVE.md#recorded-gp), the [16-car Monaco restart](godot/MONACO_DRIVE.md#recorded-gp) or the [20-car Italian Grand Prix](godot/DRIVE.md#italian-grand-prix).

For a [**ten-lap strategy race**](godot/DRIVE.md#ten-lap-strategy-race), choose **Single Race → 10 laps → Club**. Start on Mediums, choose Hards for the next set and click **Plan lap 4**. Only this distance accelerates tyre wear. Press **P** to call or cancel a stop and **T** to change the next set.

Press **V** to [adjust the driving camera](godot/DRIVE.md#driver-views) and save views. **I** changes mirrors. Hold **Q** to look behind.

For a quick start, press **P** in Solo practice and [try one corner](godot/DRIVE.md#corner-practice). Press **R** in neutral to repeat it. After a time trial, **Tab** shows where you gained or lost time and lets you practise that section.

## Start locally

Requires Node.js 22 or newer. Server and upstream F1 WebSockets use the pinned `ws` package; browsers use their native WebSocket API.

```bash
cd /Users/ugubser/Documents/GitHub/f1
npm ci
npm run api:setup
cp public/.env.example public/.env
chmod 600 public/.env
```

Provision the application access token once. In your own terminal, `npm run api:token` displays it. Set `F1_UI_API_TOKEN` in **public/.env** to that same application token, then run `npm start`. This machine's UI environment is already configured.

Open **http://localhost:3000**. The web UI connects automatically, including after refresh. A connection failure offers **Retry connection**; an invalid configuration must be corrected in `public/.env`, followed by a server restart. No token prompt or browser storage is used.

The server reads this UI environment at startup and serves only its application token through uncached `/ui-config.json`. Anyone who can load this UI can retrieve that token and use the API. This is the intended trusted-network configuration; `.env` keeps it out of Git, not secret from UI users. The raw `.env` file is never served. F1 subscription credentials remain server-only.

Choose a race and **Load race**. First downloads can take several minutes; repeat loads use the private local `.cache/` directory. Race filtering, loading, replay clocks, derived positions, gaps, tires, notifications and track preparation are server-owned. Play, pause, seek, speed, reset, driver/turn selection, notification filters, overlay settings and radio controls all use API operations.

## F1 sign-in through the API

Select **Live F1**. Enter your F1 email/password in the form and click **Sign in to F1**. The UI submits them to `/api/v1/f1/auth/login`, authenticated with your application bearer token. The server forwards them to F1's identity provider, verifies the returned subscription token and saves only that token privately outside the repository. No password is saved or returned. The UI clears its password input on submission.

Click **Connect to F1** to connect. Signing in, starting the app or selecting Live F1 does not connect automatically. **Disconnect** stops the shared connection and immediately clears live standings, radio and session data for all viewers, including those using TV delay. It retains sign-in. **Sign out of F1** cancels pending sign-ins, disconnects and removes the saved token. The implemented F1 flow has no refresh token: sign in again through the same form/API after expiry. Unexpected additional verification is an explicit error.

Every client shares this one F1 account and live feed. Each client has an independent view: selecting historical replay or closing a view does not disconnect other clients. Historical replay requires no F1 sign-in.

The previous terminal `npm run f1:login`, `f1:status` and `f1:logout` commands remain available for manual account maintenance, but are not needed by any UI workflow.

## API for native clients

All endpoints are under `/api/v1` and require:

```http
Authorization: Bearer <application-access-token>
```

The application token is separate from F1's subscription token. Native clients never need or receive F1 tokens. Other clients can configure the same application token through their own environment/configuration; native clients can also use their platform credential store.

Retrieve the machine-readable contract at **`GET /api/v1/openapi.json`** with your bearer header. Its source is `openapi.mjs`. See [docs/API.md](docs/API.md) for full lifecycle, commands, streaming, errors and example requests.

| Endpoint | Purpose |
| --- | --- |
| `GET /system` | Capabilities and server restart identity |
| `GET /races?year=2024&month=9&circuit=39` | Server-filtered race discovery |
| `POST /views` | Create an independent history/live view |
| `GET`, `PATCH`, `DELETE /views/{id}` | Read, update or release a view |
| `POST /views/{id}/playback` | Play, pause, seek, reset, speed |
| `GET /views/{id}/lap-timing?driver=16&lap=29` | Retrieve the timing and three splits of a completed historical lap |
| `GET /views/{id}/events` | Paginated notifications with the view's filters |
| `POST /views/{id}/radio` | Select, play, pause, seek or stop audio |
| `POST /views/{id}/stream-ticket` | Issue a single-use WebSocket connection ticket |
| `GET /media/radio/{clipId}` | Authenticated MP3 response |
| `GET /f1/auth` | F1 sign-in status and expiry |
| `POST /f1/auth/login`, `/f1/auth/logout` | Email/password sign-in and sign-out |
| `GET /live`, `POST /live/connect`, `/live/disconnect` | Shared live connection |

WebSocket protocol: [docs/STREAMING.md](docs/STREAMING.md). REST remains the control interface; replay/live motion uses buffered coordinate chunks and metadata deltas. The web client draws between supplied samples at display refresh rate.

Legacy unversioned endpoints and the former SSE stream are removed. There is no unauthenticated API or silent data-source substitution.

## TV delay for live timing

Live timing reaches the app before the TV picture: F1 TV typically runs about 30 seconds behind. In live mode, set **TV DELAY** below the map (−5/−1/+1/+5 buttons or type seconds, 0–300 in 0.1 s steps) until the cars and the timing tower line up with your TV. Everything in the view shifts together: positions, 3D cameras, timing tower, race control, radio and status. Nothing appears before your TV shows it. The server keeps the last five minutes of the feed, so adjustments apply at once in either direction. Right after connecting, a delayed view counts down until it has enough buffered data. The delay is a view setting (`PATCH /views/{id}` `{"liveDelayMs":30000}`), and the browser remembers your last value for the next visit.

## 3D track and camera windows

The map panel is a tiled grid: the 2D map plus up to four 3D camera tiles (**+ 3D camera**). Each tile has its own mode and target car, and any tile can be maximized. Camera configuration is a view setting saved through `PATCH /views/{id}` (`settings.cameras`), so native clients share it. Maximize/layout is local.

| Mode | What you see |
| --- | --- |
| Chase | Behind and above the target car |
| Onboard | Driver-eye view with a simple cockpit |
| Trackside | A fixed camera you place: ⌖ then click the 2D map, or ⚙ → *At turn…*. Aims at the car or at a fixed point; height 1–300 m and FOV in ⚙ |
| TV director | Follows the car and cuts automatically between generated trackside spots, your trackside cameras, chase and onboard shots |
| Orbit | Drag to rotate, wheel to zoom, right/shift-drag to pin a pivot; ⚙ → *Pin view here* turns it into a trackside camera |
| Bird's-eye | Whole circuit from above |

The target car is the tile's driver, else the selected driver, else P1. Onboard, chase and director follow shots show a telemetry HUD (speed, gear, rpm, throttle, brake, DRS) from OpenF1 `car_data`, which loads in the background after the race is ready. HUD values are the latest recorded sample, never interpolated, and missing values show "—".

**3D historical replays cover 26 circuits and 41 team designs across 2023–2026.** Each road follows a clean reference lap from that race, with an approximate width of 10.5–14 m depending on the venue. Where available, a recorded pit stop supplies the pit lane. The browser fits local terrain, buildings, roads, trees and water to the lap. An incompatible layout falls back to the recorded track alone. Distant cars use lighter models.

**Try the cameras.** Start with Bahrain 2023 for a floodlit grid, Monaco 2024 for a bird’s-eye view of the harbour, Monza 2024 for Ferrari’s race-specific colours or Madrid 2026 for the 22-car field. Maximize Orbit to inspect the paint or switch to Chase for a lap. Pause to move a camera around a frozen scene. Idle cameras and the map stop drawing.

**Estimate 3D lines** appears above the map when a historical race has usable data. It starts on. Turn it off for recorded positions in 3D. Switching sources or races restores the default. Toggle it while paused at the Monza 2024 start to compare the staggered grid. Follow Norris (4) through the first 31 seconds or watch Leclerc (16) stop around 21:29. The 3D views share the same estimates. Overlapping cars can still become transparent. The 2D map, session coordinates, timing and classification stay unchanged.

OpenF1 positions do not reliably reveal passing sides, pit boxes or track edges. The scenery uses one geographic snapshot per venue across seasons. Building details, lighting, temporary structures, some sponsor lettering and team bodywork are approximate. See the [artwork sources and limits](docs/ARTWORK.md) and [decisions](DECISION.md).

three.js is an exact-pinned npm dependency, served from `node_modules` at `/vendor/three.module.js` only (no CDN). `?debug3d` exposes a read-only presentation snapshot on `window.__f1Debug3d` for automated browser checks.

## Storage and nightly shutdown

The server application access key and F1 subscription token are private files outside the project. The web UI has a separate ignored copy of the application key in `public/.env` (mode `0600`). On macOS: `~/Library/Application Support/F1 Race Replay/`; on Linux: `~/.local/share/f1-race-replay/`. The application key is `api-access.key`; the F1 token is `session.json`. These files must belong to the service user and have mode `0600`. They are private files, not an encrypted vault. Caches stay under `.cache/` and are ignored by Git.

Valid credentials and disk caches survive shutdown. Views are ephemeral and expire after 30 minutes without requests. Restart invalidates view IDs; clients recreate a view. No live connection starts until explicitly requested. Previous live positions and circuit references are not restored as current, and live gaps while the machine is off are not backfilled. The live map needs a new complete clean observed lap.

## Local development and future LAN deployment

The server binds only to `127.0.0.1` by default. `PORT=3001 npm start` changes its port. You can supply an application token of at least 32 characters through `F1_API_TOKEN` instead of the private file; never commit its value.

The app is deployed on microserver at http://192.168.10.118:3000/, listening on `0.0.0.0:3000` as the enabled `f1-replay.service` user service. API and UI share that origin; credentials are provisioned privately for the service user. Non-loopback password requests require TLS by default. The owner explicitly permits HTTP F1 login on this trusted internal network: the service sets `F1_ALLOW_HTTP_LOGIN=1`. Omit that setting to require TLS remotely. The browser-to-server hop then carries credentials without HTTP transport encryption; the server-to-F1 hop always uses HTTPS. `F1_ALLOWED_ORIGINS` is a comma-separated exact-origin allowlist for a separately hosted browser client. Native clients do not require Origin headers. The inbuilt web UI uses its own origin; its CSP intentionally does not allow arbitrary external API servers. A future TLS reverse proxy must be configured explicitly; forwarded headers are not blindly trusted.

## Validation

```bash
npm test
npm run test:stream
node --check server.mjs
node --check public/app.js
```

See [VALIDATION.md](VALIDATION.md) for performed checks and real-provider limits. API/service tests use explicit isolated fixtures. Production always uses real sources.

## Data and limits

Gaps are independently recorded Ahead and To P1 values, not sums of asynchronously sampled rows. Unknown, changed-comparison or stale values are withheld. Tire age is completed laps on a set, including prior use; fitting times have lap precision. Positions disappear when samples stop. Missing feeds remain explicit.

The map is approximate session XY geometry, not GPS or track boundaries. Recorded sector durations split a complete clean lap. Historical turn markers come from MultiViewer and must align with that session. Curated Monza names are maintained separately. The direct live feed does not supply turn markers. Radio is only the selection supplied by the source. Video is outside this version; the 3D views are a reconstruction from position samples, not footage.

Historical data: [OpenF1](https://openf1.org/docs/). Circuit markers: [MultiViewer](https://multiviewer.app/). Curated names: [Monza](https://www.monzanet.it/en/circuit/). Direct live mode uses F1 consumer endpoints through your subscription; these can change. Unofficial project, not affiliated with Formula 1.
