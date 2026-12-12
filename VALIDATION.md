# Street circuit detail review — 12 December 2026

- `npm test` passed 225 tests. The street layers pass the same index, UV, finite-value and triangle checks as the other meshes. Tests cover the session-relative anchors, replacement of the Sphere footprint and preservation of sector tint through the tunnel.
- `npm run test:venues` passed all 93 historical race checks across 26 venues after including the new street layer in the clearance scan. The check found a 2026 Las Vegas panel cutting across the inside of a bend. The panel builder now subdivides the wall and omits sections without clearance.
- Loaded the 2024 Monaco, Las Vegas and Singapore races in Chromium with software WebGL. Each supplied 20 cars. Checked source changes, estimated-line opt-in, Orbit, Chase, Bird's-eye and seeking. A separate LAN API check created and deleted independent views and sought to all eight [review points](docs/STREET-CIRCUITS.md).
- For comparison, rendered the same 2024 lap samples, camera positions and lenses against the previous renderer at `b7a6363` and the new artwork. These are controlled single-car views. The corridor test omits the pits and outer edges. Physical GPU performance and live sessions were not tested.

# Replay circuits and cars for 2023–2026 — 12 December 2026

- `npm test` passed 222 tests. The suite builds all 26 venue packs offline and checks registration, geometry integrity and rendering budgets. A regression test rejects reference laps with a majority of repeated positions. A 2026 Hungaroring candidate had only 26 distinct positions in 315 samples.
- `npm run test:venues` passed 93 races on 26 circuits. This uses the historical cache and downloads missing laps and locations. It selects a clean lap per race, loads the venue through the same lookup as the client and checks both new scenery layers against boxes extending 3.2 m around the recorded centre samples, 0.28 to 3 m above the road. This excludes pit lanes, car-to-car contact, outer road edges and the original separate Monza meshes. The RMS difference between sampled alignment outlines and laps ranged from 3.67 to 11.41 m. This measures registration residuals, not geographic accuracy.
- Chromium drew the 41 team and year combinations (10, 10, 10, 11) and a chase view for each venue. Full replay checks covered Sakhir 2023, Monaco and Monza 2024, Spa 2025 and Madrid 2026. Four concurrent cameras worked after changing races during a deliberately delayed scenery load. These software-rendered checks do not measure GPU frame rates or verify live F1 sessions.
- `npm run test:lines` counted 8,937 recorded and 72 estimated overlapping car pairs over 45,625 Monza samples after fitting car height to the road. A continuing overlap counts at each sample. Timing, the 2D map and recorded coordinates remain independent of these illustrative offsets.
- `npm run test:stream` with and without `F1_ESTIMATED_LINES=1` had zero underruns and slow-consumer closures at 1×, 10× and 60×. Independent REST and ticketed WebSocket checks on the LAN preview confirmed estimates initially off, an unchanged replay clock on opt-in and aligned lateral hint arrays for 20 Monza and 21 Madrid cars at the start.

# Code review and Monza pilot — 12 December 2026

Local branch `feature/visual-fidelity`, based on `dc44e61`. This pass covered historical loading and cache I/O, live ingestion, delayed views, replay clocks, REST and WebSocket state, browser controls and the 2D and 3D renderers. See [decisions D10–D12](DECISION.md) and [artwork notes](docs/ARTWORK.md).

## Optional estimated 3D lines (D13)

- In the [2024 Italian GP grid](https://api.openf1.org/v1/starting_grid?meeting_key=1244), all 20 places matched the pre-start classification. At replay start all centres lay within 9 cm of a line through P1 and P20. [OpenF1 location](https://openf1.org/docs/#location) lacks reliable track width placement. A separate spot check of six cars in the two minutes before qualifying returned only zero coordinates. Garage locations remain unknown.
- The 30 [Monza pit records](https://api.openf1.org/v1/pit?session_key=9590) had lane durations but no stop durations. Estimate the pull-in from a stationary run of at least 700 ms during the lane visit. Handle extended parking independently when the samples stay near the recorded pit path for 30 seconds. A separate fix uses the recorded exit timestamp and subtracts lane duration for entry. The stationary telemetry fell before the timestamp in the Monza sample.
- `npm run test:lines` reads the real Monza dataset and compares oriented 5.6 × 2 m footprints at 100 ms intervals using the view service, motion buffer and road normals. At 45,625 instants there were 8,939 overlapping pair samples on the recorded line and 65 with estimates. This counts repeated contacts and parked cars. It measures visual overlap only. Exact passing sides, garage placement and real-world contact cannot be recovered from this data.
- In Chromium, all 20 grid cars were visible without overlaps. At 13:04:04.767 UTC the centres of cars 4 and 81 were 0.067 m apart with the option off and 3.115 m apart with it on. Map dots were identical in both comparisons. Inspected car 16 at 13:25:03 UTC, checked four concurrent cameras, paused rendering and source reset. The hardware context dropped under GPU memory pressure. These checks used SwiftShader, so they do not establish hardware frame rates.
- `npm test` passed 189 tests. `npm run test:stream` and `F1_ESTIMATED_LINES=1 npm run test:stream` had zero underruns and zero slow-consumer closures at 1×, 10× and 60×. A separate LAN REST and ticketed WebSocket check confirmed the default, unchanged clock and 20 aligned hint arrays. Historical replay only. No live F1 connection was used.

## Review results

| Finding | Change and verification |
| --- | --- |
| Disconnect could expose withheld live standings | Clear the shared session before publishing disconnect. Tests check standings, radio, events and geometry at zero and positive delays. The saved sign-in remains available. |
| Session boundaries and gap timestamps | Reject older position samples crossing a session boundary. Use the timestamps of displayed gaps and exclude future timestamps. |
| Mutating objects in old snapshots could hide changes from the stream | Isolate radio state and the list of missing drivers. Clear old radio selections on replay restart and hide historical progress in live mode. |
| Invalid calendar selection while loading or after a request failed | Disable loading until the calendar has a valid selection. Checked the control during an intentionally delayed calendar request. |
| Old radio responses could override a newer seek or reopened clip | Apply the latest state after download, reject aborted responses and support explicit retry after media errors. Tested with deferred responses. |
| Paused map and camera tiles kept redrawing | Schedule one frame on input, new data or layout changes. Reuse the scene track for camera placement. Verify frame counts and interaction below. |
| Many different delays caused repeated feed reconstruction | Keep at most one copy per distinct delay up to the default 12-view limit. Expire idle copies and evict by access order. Twelve fixture views retained their copies over 100 rounds spaced 50 ms apart. This trades more memory at high concurrency for less CPU. |
| Every timing update cloned the field and the reference lap queue kept growing | Capture two prior scalar values for affected drivers. Retire pending laps after selecting a reference. |
| Synchronous cache compression could block live updates | Use asynchronous gzip and gunzip with 128 KiB chunks. Existing files remain readable. JSON serialization and parsing still run on the main thread. |
| Browser responsibilities were concentrated in one file | The application coordinates snapshots and commands. Separate modules own live controls, stream retries, radio playback, driver and event panels, map rendering and 3D artwork. The API contract and camera controls are unchanged. |

## Verification

- `npm test` passed all 180 tests on Node 24.16.0. This includes authentication, live fixtures, state deltas, playback, browser module tests, cache compatibility and geometry limits.
- `npm run test:stream` used an isolated loopback API and real Monza 2024 data at 1×, 10× and 60×. Each run had 373 distinct position frames, no buffer underruns and no slow-consumer closures.
- In headless Chromium at 1920×1050 on an RTX 4090, the app reported about 60 fps with 20 cars, the map and four camera tiles. In a paused single-camera view the 3D and map frame counters held at 15 and 7 for 2.6 seconds. Four paused cameras also stopped rendering over 2.4 seconds. Wheel zoom, drag, resize, driver selection, turn selection, a 30.1 s delay, switching to live and returning to the replay passed without page errors. Sign-in used an intercepted test response with fixture input.
- Inspected Ferrari 16 and McLaren 4 from both sides, onboard and chase. The circuit mesh has 66,854 triangles. A sampling check of vertices and triangle centres 0.2–1.9 m above the recorded road found minimum horizontal distances of 6.87 m from the reference line and 3.07 m from the pit path after moving a bridge support. This sampling check can miss intersections between samples.
- Cache experiment used the 20 largest local gzip files, read and rewritten sequentially into scratch storage. Median results across three runs with a 1 ms timer are below. The worst timer gap fell most during writes, with a small increase in total write time. These local timings include filesystem and JSON work.

| Cache operation | Previous batch | New batch | Previous worst timer gap | New worst timer gap |
| --- | ---: | ---: | ---: | ---: |
| Read | 106.5 ms | 104.8 ms | 8.8 ms | 7.4 ms |
| Write | 387.3 ms | 409.8 ms | 25.4 ms | 7.7 ms |

A real live session, real F1 credentials, lower-end GPUs, mobile devices and the microserver were outside this verification. The browser and timing measurements are local observations. Art direction and landmark placement need owner review before extending coverage.

---

# Live TV delay — 26 November 2026

Branch `feature/live-delay` (owner decision D9). No real F1 session was running, so live checks used a test-only harness: the real server and real `F1LiveClient`, with a mock F1 socket replaying recorded Monza 2024 (session 9590) positions, laps and race control at 1× on wall-clock time. No F1 connection was made.

- **Exactness:** a 20 s delayed view matched the real-time view at the same earlier instant for every car: 0.00 m worst difference over 5,080 comparisons (254 instants, compared with the real-time snapshots just before and after each instant).
- **Timing:** with 30 s set before connecting, the delayed view showed its first positions 30.1 s after connect; its clock stayed 29,994–29,999 ms behind real time. No event newer than the delayed clock ever appeared (90 polls).
- **Changing the delay:** 30→10 s and 10→45 s applied in 3–5 ms with cars present immediately; −1, 300001 and 2.5 are rejected. A new delay replays at most 30 s from a checkpoint: about 20 ms at race-scale volume (20 cars, 25 min, 45k messages), against 220 ms when replaying the whole 5-minute window.
- **Browser (headless Chromium):** buttons and typed values apply, the status counts down ("It starts in 25 s") and then reads "Shown 30 s behind live timing", +1 s applies instantly, the value survives a reload, there is no horizontal scroll at 390 px, and no page errors.
- **Explicit disconnect** shows at once in the delayed view.
- **Tests:** 160 automated tests pass (from 151).
- **Deployed to microserver** (27 November 2026) as `releases/530cfab-live-delay-20261127`, built from commit 530cfab plus this uncommitted working tree. The previous release is kept for rollback. 160/160 tests pass on Node 22.23.2. UI returns 200, `.env` 404 and the API 401 without a token. An authenticated check on the server accepted `liveDelayMs` 30000, rejected 300001, and the snapshot clock ran 30 s behind.
- **Not verified:** a real F1 live session, and the actual offset of your TV source (set by eye).

---

# 3D track and camera windows — 20 November 2026

Branch `feature/3d-cameras`. Milestones M0–M6 are in [DECISION.md](DECISION.md). All checks use real Monza 2024 data (session 9590) through isolated loopback servers with random per-run tokens. No F1 connection was made.

- **Data feasibility (free OpenF1 API):** `location` ≈ decimetres (one lap traces 5,734 m vs 5,793 m official), median sampling 240 ms, z spans about 12.5 m. All cars are snapped to one line (VER within 0.05 m median of LEC's line). Interlagos 2026 (session 11412) is also available on the free API.
- **M0:** full-rate locations (cache tag `location-v2`). The reference lap has 323 points at 240 ms, 5,738 m, 3 sectors and 11/11 turns aligned. The pit lane has 108 points from car 27 lap 5, up to 19.4 m off the racing line, and is 744 m long. The 30 recorded stops yield 25 valid traces that agree to 0.03 m median; 5 were rejected for frozen-position jumps. Camera PATCH round-trip works and 8 invalid cases are rejected with no partial change.
- **Streaming:** `npm run test:stream` gives 0 underruns and 0 slow-consumer closes at 1×/10×/60×. 60× totals 1.69 MB over 6 s, with a largest message of 494 KiB (five telemetry streams). The slow-consumer threshold was raised from 512 KiB to 1 MiB for these packets; see docs/STREAMING.md. All measurements were on loopback; a real LAN is unverified.
- **M5 telemetry:** `car_data` for all 20 cars loads in about 35 s after `ready` (about 11.7 MB held in typed arrays). Delivered rows equal raw OpenF1 rows (36/36 compared). The HUD at two paused instants (T1, Roggia) showed the exact OpenF1 row at or before the instant, 124 ms and 131 ms old.
- **M1:** 3D bird's-eye cars sit within 2.7 m of the 2D map dots at the same render time (20/20 cars). Car heights are within 0.07 m of the track.
- **M2:** chase/onboard through T1 and Roggia at 1× and 10× had no heading flips. The largest per-frame turn at 10× was 13.5°, which is the car's real turn rate.
- **M3/M4:** trackside cameras placed by map click at T1 and via *At turn* at Ascari both persist through REST. The director made 13–16 cuts per minute. Four tiles (chase, trackside, director, onboard) stayed independent and persisted. There is no horizontal scroll at 800/1280/1600/1920 px.
- **Performance at 1600×1000:** headless Chromium on an RTX 4090 (Vulkan) ran 4 tiles plus the map at 60 fps, using 0.6/0.9 ms CPU per frame (p50/p95). SwiftShader software rendering ran about 26 fps with 1 tile and 12 fps with 4.
- **Tests:** 151 automated tests pass (from 104), including track geometry, pose/telemetry buffering, pit-lane derivation, telemetry decoding, camera contract, director/placement maths and HUD states.
- **Deployed to microserver** (20 November 2026) as `releases/e248fcd-3d-cameras-20261120`. The previous release is kept for rollback. 151/151 tests pass on Node 22.23.2. UI, vendor and 3D modules return 200, `.env` returns 404 and the API returns 401 without a token. Over the LAN, Monza loaded (full-rate re-download, ready in 37 s, car_data in 73 s) and chase/onboard tiles rendered with HUD values. Service memory was 223 MB after the load.
- **Not verified:** live-mode 3D (D7), real-device GPUs other than the headless RTX 4090, and slow networks. Headless Vulkan logs one WebGL context loss/restore at startup, not caused by app code; rendering recovers.

---

# Trusted LAN deployment — 10 November 2026

- Owner explicitly authorized HTTP F1 password submission on the trusted LAN. `F1_ALLOW_HTTP_LOGIN=1` enables this deployment option; the default still requires TLS for remote credentials. Forwarded headers do not authorize password transport, and application bearer authentication is unchanged.
- All 104 tests pass locally and on microserver (Node.js 22.23.2). A LAN HTTP check of the running service returns 401 for an unauthenticated login request, and 400 schema validation for an authenticated empty login body instead of 426. No F1 password or real login attempt was needed for this transport check. The existing saved F1 sign-in remains valid.
- The user opened TCP port 3000 in the firewall. Independent network requests reach the UI (200) at http://192.168.10.118:3000/. The enabled user service listens on `0.0.0.0:3000`; lingering enables startup without an interactive login. Code is under `~/apps/f1/current`, cache under `~/apps/f1/cache`, private credentials under `~/.local/share/f1-race-replay/`. No Caddy or changes to other services were needed.
- The base deployment is commit `6a31b6b`; the HTTP-login option is a subsequent local patch, also deployed. Deployment details are recorded in `~/apps/f1/DEPLOYMENT.md` on microserver. The follow-up HTTP-login option, its tests and deployment documentation are included in this change.

---

# UI environment configuration — 10 November 2026

- 103 automated tests pass on Node.js 26.8.1 and 22.23.2. New coverage checks private UI environment permissions and symlink rejection, parsing/invalid or absent configuration, the explicit public bootstrap allowlist, raw environment-file denial, and automatic bearer-authenticated connection on repeated client loads.
- `public/.env` was provisioned locally with the existing application token, mode `0600`, and verified ignored by Git. No credential rotation was performed. The bootstrap deliberately exposes the application credential to UI users, never F1 subscription tokens or other environment entries. All application REST endpoints still require bearer authentication.
- The running local server was restarted. Browser verification confirmed automatic connection before and after refresh, without a token input; the race calendar loaded through the authenticated API. Replay loading was also checked after automatic connection.
- No deployment, commit or push was performed for this change.

---

# Validation — 10 November 2026, buffered WebSockets (2.1)

- **100 automated tests pass on both Node.js 26.8.1 and Node.js 22.23.2**, tested locally. The latter matches the microserver's previously inspected runtime version; no code was deployed there.
- REST controls are retained. The former SSE route is removed. New tests cover bearer-protected, expiring single-use tickets; no pre-auth socket data; origin/query rejection; ticket reuse/expiry; unauthenticated timeout; metadata deltas; source/seek/speed epochs; coordinate buffering; ACK limits; sanitized errors and fresh same-view reconnect snapshots. Actual WebSocket wire messages conform to the declared native-client schemas.
- Deterministic 60 Hz presentation tests at **1x, 10x and 60x** match actual supplied fixture coordinates on every frame. Long gaps do not become invented movement; underruns stop at the supplied coverage limit; obsolete epochs are discarded. A separate test proves live positions less than 600 ms apart are retained.
- Real-data buffer benchmark: actual cached **Monza 2024 / session 9590**, isolated loopback API server, same MotionBuffer as the web client. Each speed ran for approximately six seconds, with **zero buffer underruns** and a distinct driver-81 position at every sampled frame. Node timer cadence was approximately 58 frames/second, not claimed to be a physical display measurement. REST control latency averaged approximately 3–4 ms per tested play command.

| Speed | Wall seconds | Replay seconds | Distinct position frames | Buffer underruns | Control ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1x | 6.01 | 6.01 | 347 | 0 | 3.2 |
| 10x | 6.01 | 60.05 | 350 | 0 | 3.9 |
| 60x | 6.01 | 360.89 | 348 | 0 | 3.4 |

- Browser checks with the real Monza race independently verified continuous presentation. At 1x: **83.870 wall seconds / 83.860 replay seconds / 5,030 draw frames**; 10x: **70.473 / 704.896 / 4,229 frames**; 60x: **31.249 / 1,875.240 / 1,875 frames**. Each sampled draw advanced presentation time (distinct-time frame counts equal draw counts), approximately **60 Hz** at all three speeds. Buffering was false at the recorded start/end samples. Pause, seek, driver selection and source restoration also passed. No browser console warnings/errors were observed.
- Browser Live F1 connected through the new downstream WebSocket stream with the existing saved sign-in, showing **22 cars** and the upstream ended-session waiting state. Switching to live cleared historical turn markers immediately; switching back restored the historical time/driver, paused. Active-race position cadence and upstream-to-screen latency cannot be measured from an ended session.
- Production F1 transport now uses the same pinned `ws` library for consistent private-header support on the supported Node runtimes. An actual authenticated connection with this implementation returned **waiting / Ends / 22 cars**. F1 tokens remain server-side; REST login/logout and application bearer access are unchanged. The owner had already confirmed a fresh subscription login through the v2 web/API form.
- Full numeric results are in [docs/stream-benchmark.json](docs/stream-benchmark.json); repeat with `npm run test:stream`. Socket bytes include initial snapshots/buffers. JSON is retained; binary encoding was unnecessary for this local workload. Live rendering adds a deliberate 300 ms source buffer, and never removes delay already present upstream.
- Local-only verification. Nightly reboot behavior, TLS/reverse-proxy deployment, performance on the microserver hardware and sustained active-session coverage remain separate deployment checks. Valid access/F1 tokens and caches persist; view IDs, sockets and motion buffers do not. Nothing was deployed, committed or pushed for this iteration.

---

# Validation — 10 November 2026, API-first v2

- All **84 automated tests pass** on Node.js 26.8.1. Existing race-rule, JWT/storage and SignalR checks remain; HTTP tests now target the bearer-protected v1 API. New service/transport/contract checks cover independent views/clocks, server-derived frames, cancellation, expiry, source-switch races, authentication and radio.
- Unauthenticated, incorrect-token and URL-token requests are rejected for application APIs, including legacy routes, F1 sign-in, media and SSE. Native requests work without browser-specific Origin/action headers; allowed browser preflight and rejected foreign origins are tested.
- F1 API password login, sign-in status, explicit connect, logout, concurrent login rejection, cancellation and logout-vs-save ordering pass with isolated fixtures. Invalid bodies and raw upstream errors do not echo passwords or F1 tokens. Application access key creation/storage rejects overwrite, symlinks and public permissions.
- OpenAPI response schemas are checked against real HTTP fixture responses for system, races, auth, live state, historical/live views, events, playback and radio. A separate structural check of actual provider responses (system, discovery, historical view and live view) also passed. The checker covers the schema vocabulary used in this contract; it is not a general OpenAPI linter or proof of every external SDK generator.
- API-only acceptance on the final local server loaded actual Monza 2024 with **20 cars, 3 sectors and 11 aligned turns**. It sought to 40%, selected driver 81/turn 6, read events, retrieved a **135,936-byte** radio clip through protected media, and proved a second view kept its independent time. No browser calculations were involved.
- The final local server started disconnected with the persisted sign-in still valid. An explicit API connect succeeded using the owner's existing saved F1 token: session status **Ends**, **22 drivers**, waiting for a live session. Disconnect and source restoration returned the historical view to its prior time, paused. This was **not a fresh email/password sign-in** and did not verify active-race streaming.
- Browser verification with actual Monza: load/seek, gaps/tires, driver selection, sector colors, named turns and turn selection worked through the new endpoints. Play/pause advanced/stopped the server clock. Switching to live showed the saved sign-in, explicit connect returned 22 cars, and returning to history restored the time/driver. Radio played from an authenticated Blob URL; pause, seek and close worked. No console warnings/errors were observed.
- The email/password form was additionally exercised against an explicitly isolated fixture server. It submitted through the login API, cleared the password field, showed signed-in/expiry status and left F1 disconnected until Connect. Logout returned to signed-out/disconnected. At **390 px** viewport width, the final login UI had no horizontal overflow (content 375 px); console warnings/errors were absent. No owner password was requested or submitted by the agent.
- The local application access key was provisioned privately outside Git, and the final API/UI is running at localhost:3000. Temporary browser-validation servers are removed after checks. Nothing was deployed to microserver, committed or pushed in this iteration.

## Remaining real-provider checks

- Completed after the v2 implementation: the owner confirmed a **fresh real-account API sign-in** through the new UI. This is owner-reported evidence; fixture login and agent-observed saved-token connection remain explicitly separate checks.
- Sustained active-session updates, circuit reconstruction after reconnect and all live message variants still need verification during an active F1 session. No missing live data is backfilled or replaced with another source.
- LAN TLS/reverse-proxy setup, microserver lifecycle and native application integration are outside this local iteration. Nightly restart behavior is defined and service state/expiry are tested; the host's actual shutdown schedule has not been changed or exercised.

---

# Validation — 10 November 2026, F1 connection setup fix

- Reproduced the signed-in connection failure without logging the subscription token, cookie values or connection identifiers.
- F1's OPTIONS bootstrap returned HTTP 405 with AWSALB/AWSALBCORS cookies. The following authenticated POST succeeded with HTTP 200. The app incorrectly rejected the bootstrap before reaching that POST.
- Fixed handling of this specific affinity-cookie response. POST failures remain errors; authorization failures still stop retries. New errors identify the failed HTTP stage without exposing upstream response bodies.
- Added three regression tests: OPTIONS 405 with affinity succeeds, OPTIONS 405 without affinity stops, and POST 405 with affinity remains an error. All 62 tests pass.
- Authenticated direct WebSocket connection now succeeds with the saved sign-in, returning session 11412, 22 drivers and session status `Ends`. The idle state is shown as waiting for a live session, rather than claiming the map is building.
- The authenticated idle connection stayed established for 36 seconds with zero connection errors. After restarting the local server, browser verification showed “Connected to F1. Waiting for an active session”, 22 drivers and no console warnings/errors.
- Active-race position and map updates remain to be checked during a session. No credentials needed to be re-entered.

## Earlier validation — 8 November 2026, direct F1 live mode

- All 59 automated tests pass: 31 existing replay/timing tests and 28 new authentication, streaming, live-state and access-control tests.
- The current public F1 account script and F1 authorization-form preflight both returned HTTP 200. The client/policy configuration was discovered and the returned credential destination matched id.formula1.com. No account credentials were submitted.
- Tests verify PKCE/state checks, credential-origin restrictions, signed subscription JWTs, expiry, private token-file permissions, symlink rejection, non-interactive CLI refusal and suppression of sensitive upstream errors.
- Streaming tests verify authenticated negotiation/cookies, JSON handshake and subscription, split/coalesced frames, safe snapshots, authorization failure without anonymous access, reconnect snapshots, stale source data, logout, cancellation and authenticated radio proxying. A real local WebSocket handshake confirms the installed Node runtime sends custom Authorization/Cookie headers without token query parameters.
- State tests verify indexed/array partial updates, older-leaf rejection, prototype-key rejection, compressed UTC positions, tire stints, pit transitions, message corrections, session resets, a complete clean observed reference lap and independent gap freshness.
- HTTP tests verify same-origin actions, Origin/Host rejection, local-only policy, no HTTP password endpoint and generic live error responses. Historical HTTP/API tests still pass.
- Browser checks: Live F1 displays signed-out instructions and disables Connect until a token exists. Historical Monza loads all 20 cars; seeking to 40% gives 30:24 and the expected gaps. Switching to Live F1 and back restores that time, driver selection and the paused replay. No console errors were observed.
- Mobile live sign-in instructions were checked near 390px with no horizontal overflow. No password field is exposed in the dashboard; the signed-out Connect button is disabled.
- Authenticated F1 sign-in, upstream subscription entitlement, live position variants and sustained real-session coverage remain unverified until the owner signs in. Synthetic fixtures test the protocol; they are not a production source.

## Earlier validation — race timing addition

- All 31 automated tests pass: the previous 19 checks plus 12 timing/API tests.
- Timing tests cover P1/P2/P3 semantics, recorded totals, seeking in both directions, future-value exclusion, formation-lap exclusion, missing or malformed fields, stale samples, inactive cars, driver/rival position changes and lap-gap units.
- API tests verify available and empty timing responses, input validation, explicit upstream failure and continued access to race metadata.
- Monza 2024 returned 20,444 interval records. At 13:33:59 UTC, Perez in P2 had +2.937s in both columns; Piastri in P3 had +3.762s Ahead and +6.725s To P1. The small difference from adding P2/P3 intervals is retained from the asynchronous source.
- Browser checks: both columns populated for the racing field; selecting Piastri identified Perez as the car ahead, Verstappen as P1 and the sample timestamp. Seeking to the start cleared pre-race timing; seeking back restored the earlier readings. Play advanced recorded gap values. At 70% replay time the lapped cars displayed +1 LAP rather than invented seconds. Tsunoda's old timing was withheld.
- Responsive check near 390px: each driver has a labeled second line for Ahead and To P1, with no horizontal overflow detected. Desktop retains both as columns.
- Timing uses the last recorded source value, with a 15-second freshness limit. This is not a continuous timing estimate. Only Monza was checked end to end for the new timing view.

## Earlier validation — 8 November 2026, iteration 2

- Node.js 26.8.1: all 19 automated tests passed with `npm test`.
- Syntax checks passed for server.mjs, public/app.js, public/replay.js and track-names.mjs; `git diff --check` passed.
- Replay tests cover interpolation, stale/missing positions, coordinate filtering, future-lap exclusion and complete uninterrupted reference laps.
- New tests cover completed-lap tire age, prior tire use, stint changes, missing age/coverage, unfinished retirement laps, unequal sector boundaries, missing/inconsistent sector timing, telemetry gaps, marker projection and incompatible geometry, multi-car message attribution, future/other-driver exclusion, backward seeking, category filters, pit entry/exit disclosure, separately labeled stationary duration, invalid event dates and radio URL restrictions.
- HTTP tests cover static routes, method/input rejection, optional-source failure/empty/available states and circuit-provider failure. They use injected data loaders and do not depend on public API availability.

## Real-data checks

- Monza 2024 (session 9590): all 20 car trajectories loaded in the browser. Additional feeds returned 50 stints, 61 race-control records, 30 pit-lane visits and 60 radio clips; these normalize to 181 notebook events because pit entry and exit are separate.
- Monza's reference lap for car 16 was lap 33, with sector durations 27.189 / 28.364 / 27.673 seconds. All 11 MultiViewer markers aligned with the same-session trace; maximum projection error was approximately 37 coordinate units. The UI can choose another driver's complete lap as its reference (car 1, lap 43, in the checked load).
- Silverstone 2024 (session 9558): car 44 returned 8,352 compact position samples. Lap 45 supplied all three sectors; all 18 turn markers aligned. This was an API/geometry check, not a full-field browser replay.

## Browser checks

- Loaded Monza with all cars; inspected compound/age rows and sector colors, numbered turns, selectable details and source availability.
- Seeking to 40% reached lap 22 at 30:24 elapsed. Selecting Ricciardo showed the multi-car incident with Hulkenberg, investigations, penalties and pit entry/exit, without unrelated drivers' individual messages.
- Reaching the end showed Leclerc's hard tires at age 38 completed laps. Radio-only filtering showed five Leclerc clips. Pressing Listen opened the native audio player and playback began successfully.
- Closing radio, selecting its 43:14 event timestamp, and pressing play advanced the replay clock. Pause held playback. Source messages and tire state followed seeking backward.
- Sectors and Turns can be independently disabled; removing Turns also removes markers and disables the names switch. Names are shown in a clickable directory to avoid overlapping labels.
- Checked the responsive layout at approximately 390px, including map controls, turn names, notebook and driver tracker. No horizontal page overflow was detected. Desktop layout was inspected in the in-app browser.

## Limits

Only Monza was tested end to end with all drivers. Coverage for other tracks and seasons depends on both providers. Curated turn names cover Monza; other tracks may only have numbers. Approximate marker alignment is not a surveyed validation of circuit topology or minor layout revisions. Sector boundaries come from a single lap's timing, rather than official surveyed coordinates. Pit exit times are derived, not separate position observations. Missing optional feeds are reported individually. No live feed, video integration, account authentication, deployment or publication was added.
