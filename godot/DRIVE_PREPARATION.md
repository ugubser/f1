# Preparing another Drive circuit

**G63 · 0.58.0** enables [all 24 meetings of 2024](DRIVE.md#2024-calendar). The [registry](art/circuits.json) contains 27 surveys of 26 venues. Shanghai has two layouts. Madrid, Sepang and Shanghai2026 remain survey studies outside Drive.

## What changed for 2024

- The [calendar](art/season_2024.json) binds the race sessions to local dates, practice, qualifying and six Sprint weekends. The original six venues retain their specialist bakes. The [season bake](tools/season_races.mjs) reproduces the other 18 fields and recorded challenges. Run it with `--check` to compare the installed data. Omitting the flag writes the selected files.
- The [Blender exporter](../blender/studies/drive_profile.py) measures kerb strips, barriers and the head of each permanent floodlight. The renderer uses the individual mast heights in Bahrain, Jeddah, Lusail and Abu Dhabi. Shanghai uses its existing 2024 deck. The Drive pit paths blend to the road at Melbourne, Shanghai and Spielberg. The source surveys and API poses are preserved.
- The original timing samples determine the recorded challenge, even when a retirement, a pit start or a delayed restart leaves fewer opponents. In the offline game, a grid is fitted to evenly spaced boxes if mapped cars are out of order or too close in the same lane. That affects Melbourne, Imola, Barcelona, Spielberg, Spa and Zandvoort. Estimated game boxes and substitute dry plans are marked in the opponent files. Missing service positions are estimated from adjacent garages. The [calendar guide](DRIVE.md#2024-calendar) explains Melbourne’s 19 entries and the two restart challenges.
- The [course tests](tests/drive_catalog.gd) check the starting footprints and distinguish two road levels at Suzuka and Abu Dhabi. A car on the other level must have no effect on contact, avoidance or slipstream. A car on the same level still affects the player.

## First review

For a quick inventory run only the first two commands from the repository root. They need Python 3.10+ with NumPy and use the installed artwork. A draft also works offline when both optional passes are omitted.

```sh
work=$(mktemp -d)
python3 godot/tools/prepare_drive.py inventory --out "$work/inventory"
python3 godot/tools/prepare_drive.py draft Sepang --out "$work/sepang"
```

To measure the authored walls and check recorded timing, use the [Blender build environment](../blender/INSPECTION.md) and Node 22+ with `npm ci`. Set `BLENDER` to the Blender 4.5 executable if needed. On a fresh checkout the Blender pass recreates the ignored survey and land inputs when missing. That step and the event pass can contact the historical providers. They use the existing caches and never open live timing.

```sh
python3 godot/tools/prepare_drive.py draft Madrid --blender --event --out "$work/madrid"
python3 godot/tools/prepare_drive.py batch --blender --event --out "$work/review"
```

Open **index.html** in the review directory. Select a survey, click the road or drag the station slider to inspect the path. Amber spans identify barriers that depart from the road normal. Use the **L** and **R** shortcuts to visit each side. Red dots locate a rejected connection, deck discrepancy or kerb strip. The violet dots show the sector gates. Jump to **Gate 1** and **Gate 2** to inspect them. On a playable course the buttons use its approved settings. A separate button appears when a measurement differs. The plan is rounded to metres for display. Use `report.json` for the measured errors.

Each output directory must be empty and outside `godot/art`. The batch produces a combined `inventory.json` and a directory per inactive study. The Blender pass uses a temporary folder and runs the [original study](../blender/studies/drive_profile.py) in memory. It leaves the installed districts and saved Blender scene alone. A survey without a usable pit lane gets a report only. A failed wall check leaves out `drive.json`. A failed field check leaves out `opponents.json`. Each generated game asset carries its own `draft` marker. Even if a single file is copied into a reviewed course, both the course check and Mac builder reject it. These commands leave Drive selection unchanged.

## What the tools can prepare

| Output | Derived from the survey or recording | Still needs a driving review |
| --- | --- | --- |
| `course.json` | Landmarks, turn direction from short chords, seven proposed practice groups, gates, sectors, grid bounds and pit connections | Names, entry and corner speeds, recovery points, safe passing areas, camera marks, gantry, board locations, limiter, merge and safety car berth |
| `drive.json` | Per-side barrier distances in mm, kerb strips with tapered ends and the installed painted edges | Runoff, walls that turn away from the road normal, pit taper, lighting and banked surfaces |
| `report.json` | Join distances, timing line, corners, clean-lap count and supported speed samples | Resolve warnings and every `null` value before activation |
| `grand_prix.json` | A candidate #16 reference and historical crossing targets when the field is compatible | Verify the start, classification, retirements, unusual pit starts and restarts |
| `opponents.json` | Compatible 20-car grid, local pace estimates, measured team bays and tyre plans | Check transit-only visits, garage order, contact, strategy and rejoin safety |

The [historical pass](tools/drive_event.mjs) projects samples into the survey’s own frame. It rejects a position more than 15 m from the route and interpolation across a gap over 1.1 s. It retains timed laps with three matching sectors and excludes opening laps and laps around service. The split and pace estimates use at least 20 valid laps within 10% of the fastest. Speeds require five usable readings near a landmark. An unsupported measurement stays unresolved. Personal bests, raw trajectories and API credentials are absent from the report.

## Comparison with the original six

The batch compares estimates for playable courses and shows the results in the map and `inventory.json`. It leaves the approved files in place. The following measurements and draft queue describe the original six-course G58 run. These comparisons measure agreement with the existing driving model. They cannot establish survey accuracy against the real circuit.

The timing pass used 4,646 laps from the five courses with a shared coordinate transform. Nine of the ten estimated gates matched their approved road stations exactly. Each pair below gives the end of sectors 1 and 2.

| Course | Clean laps | Measured gates | Drive gates | Measured lap / Drive lap |
| --- | ---: | ---: | ---: | ---: |
| Monza | 917 | 1,898 / 3,708 | 1,899 / 3,708 | 33 / 29 |
| Singapore | 1,101 | 1,570 / 3,355 | 1,570 / 3,355 | 46 / 46 |
| Las Vegas | 811 | 1,675 / 3,363 | 1,675 / 3,363 | 40 / 40 |
| Baku | 878 | 1,991 / 4,004 | 1,991 / 4,004 | 44 / 44 |
| Miami | 939 | 1,775 / 3,642 | 1,775 / 3,642 | 56 / 56 |

For Miami the automatic 10% cut kept 939 laps. The original manual pass used a 100-second limit and kept 940. Both placed the gates at 1,775 and 3,642.

The estimator picks the quickest clean race lap with complete position coverage for #16. Monza’s lap 33 took 83.226 s. The existing challenge keeps lap 29 at 83.229 s. The starting grid also needs review. Las Vegas mapped 20 boxes but #43 started from the pit lane. Baku mapped 18 boxes with #31 and #44 in the pits. Monaco uses a separate coordinate frame and a restart after the opening incident.

The Blender pass recovered all 113 kerb strips on Singapore, Las Vegas, Baku and Miami. The largest wall difference was one millimetre after rounding. Monza and Monaco have their own barrier models. Use the [course checks](tools/drive_check.py) and the dedicated driving tests for those two layouts.

## G58 review queue

Before adding the 18 new courses the full pass produced **20 course drafts**, **18 wall profiles** and **one complete set of preliminary race files**. The table shows the first item to investigate on each survey. A grid count is the number of boxes that could be mapped, independent of the number of starters. Listed laps are candidates from the timing feed. Check the choice against the event before release.

| Survey | Session | Turns | Grid boxes | #16 lap | First review |
| --- | ---: | ---: | ---: | ---: | --- |
| AbuDhabi | 9662 | 16 | 20 | 51 | Pit exit switches sides. Review the unchanged tyre sets for #30. |
| Austin | 9617 | 20 | 19 | 39 | Opening time for #63 and early exit for #44. |
| Bahrain | 9472 | 15 | 20 | 36 | Race files available. Check the displaced barriers and night lighting. |
| Barcelona | 9539 | 14 | 19 | 53 | Verify the start of #23 and the missing grid box. |
| Hungaroring | 9566 | 16 | 19 | 29 | Verify the start of #10. |
| Imola | 9515 | 19 | 19 | 27 | Review the start of #14 and the lap 23 visit by #23. |
| Interlagos | 9636 | 15 | 17 | 60 | Reconcile 19 opening laps with 20 entries and the late starts. |
| Jeddah | 9480 | 27 | 20 | 50 | Review the classification of #10 and the floodlights. |
| Lusail | 9655 | 16 | 20 | 53 | Check early retirements and same-set stops. |
| Madrid | 11369 | 24 | 21 | 51 | Eight kerb strips cross the wall. Review the 2026 field. |
| Melbourne | 9488 | 14 | 18 | 56 | Correct both pit joins and check the start of #24. |
| Mexico | 9625 | 17 | 19 | 61 | Review the start of #31 and the short runs of #23 and #22. |
| Montreal | 9531 | 14 | 18 | 39 | Recover the two missing start boxes from the source. |
| Sepang | 11731 | 15 | 0 | 54 | Resolve the 22-car field and missing grid. |
| Shanghai | 9673 | 16 | 19 | 33 | Match the installed deck to the study and repair the pit exit. |
| Shanghai2026 | 11245 | 16 | — | — | This layout needs a dedicated pit trace and survey fit. |
| Silverstone | 9558 | 18 | 18 | 43 | Check the starts of #11 and #10 and both missing boxes. |
| Spa | 9574 | 19 | 20 | 33 | Resolve #63’s classification and inspect the offset walls. |
| Spielberg | 9550 | 10 | 19 | 55 | Repair the 2.24 m entry and 0.71 m exit gaps. |
| Suzuka | 9496 | 18 | 0 | 53 | Reconcile the restart, grid and short runs by #3 and #23. |
| Zandvoort | 9582 | 14 | 19 | 62 | Review the start of #20 and the displaced barriers. |

**Bahrain was the first G63 course.** Both pit joins measured 11 mm. For session 9472, 1,017 laps support split stations 1,750 and 3,923. The trial candidate is Leclerc’s lap 36 in 1:34.090. The event pass found 20 starters, P2 for #16, 43 pit visits and a 57-lap race. The installed profile includes the reviewed wall spans and floodlights.

**Hungaroring has 14 numbered turns.** The [FIA map](https://www.fia.com/sites/default/files/decision-document/2024%20Budapest%20Event%20-%20Circuit%20Map%20-%20Budapest%202024.pdf#page=2) also marks 1A and 12A. Keep those markers in navigation and practice. The circuit picker uses `numbered_turns` for the displayed count.

**Melbourne exposed two gaps in the survey.** The study yields 14 turns, 24 kerb strips, 857 timed samples and a reference lap. The pit endpoints miss the deck by 2.408 and 2.403 m. Only 18 boxes map to the 19 starters. The game now joins the pit lane to the racing surface and provides 19 local boxes. The recording remains unchanged.

## Enabling a reviewed course

1. Reconcile the study, pit drawing and actual event. Keep a separate survey for a layout revision. Compare the painted edges against the installed road to within 1 cm and each pit join to within 10 cm.
2. Finalise the settings using [Miami’s course](art/miami/course.json) as an example. Use integer road stations, with `−1` reserved for the player’s view marker. Check the pit exit against the opening timing gates and leave the final gate before pit entry. Decide which side of the timing line contains the player’s garage.
3. Handle event exceptions in a reproducible bake using the [shared race tools](tools/standing_race.mjs). Use a season bake with a `--check` mode or a dedicated script like the [Miami race bake](tools/miami_race.mjs). Preserve the real retirement and tyre histories. Settle any roster or restart changes in the driving logic before using a different season.
4. Only after review, remove the `draft` field from each of the four approved files and install them alongside the survey. Add a `drive` row with `study`, `label` and `trackId2020`. A venue absent from the F1 2020 protocol uses `null`. The [catalog](drive/catalog.gd) supplies the common [track loader](drive/track.gd). Monza and Monaco retain their specialist surfaces. Each playable survey needs its own art directory.
5. Prepare the session timing and neutral sector references in [Weekend timing](drive/weekend/timing.gd). Regenerate [team data](tools/performance.mjs) with the new circuit registered. After reviewing the handling, run [the controlled lap tool](tools/performance_laps.gd) with `-- --write` and repeat the [performance checks](DRIVE.md#performance-checks). This supplies four reference laps for each chassis. The packager checks every seat for a driver rating, team settings and a complete lap table.
6. Regenerate Finder shortcuts with `python3 godot/tools/package_mac.py --sync-launchers`. Keep the root Monza launcher for compatibility. Verify all three launch paths, wheel paging, the confirm prompt and a return to the previous course. The [Mac package builder](tools/package_mac.py) rejects a draft marker, unresolved settings, missing surface data, a mismatched session or stale shortcuts.
7. Exercise dry and wet practice, the actual reference, all pit transitions and the local race matrix. Review the [camera sweep](../blender/INSPECTION.md) and test the exported game data before offering a download.

## Verification

```sh
python3 godot/tests/test_drive_preparation.py
node --test test/drive-event.test.mjs
python3 godot/tools/prepare_drive.py check
node godot/tools/season_races.mjs Bahrain --check
python3 godot/tools/prepare_drive.py check Bahrain --events
python3 godot/tools/prepare_drive.py check --events
godot --headless --path godot --script tests/drive_catalog.gd
godot --path godot --script tests/circuit_tabs.gd -- --drive Miami
godot --path godot --script tests/driver_views.gd -- --drive Miami
python3 godot/tests/wheel_launchers.py
```

The G58 six-course migration compared 39 settings and 14 binary arrays per circuit, covering 31,369 road stations. The captured values were identical before and after migration. The Godot catalog and menu tests exercised the exported data, including the 27 survey registrations, all six playable circuits and a 26-name paging fixture. The [Miami checks](MIAMI_DRIVE.md#verification) include both the recorded service and local racing paths.
