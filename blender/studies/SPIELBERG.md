# Red Bull Ring | Austrian Grand Prix, June 2024

Open [Spielberg.blend](output/Spielberg/Spielberg.blend) in Blender 4.5 LTS. Frames 1, 25, 49, 73, 97 and 121 look along Start–Ziel, over Niki Lauda, into the uphill hairpin, at the steel bull, across Rindt and over the Murtal. The moving camera begins at frame 145. Each step advances one station along the recorded lap. The [comparison viewer](reviews/Spielberg/index.html) includes the start, a lap at replay speed and matching views of the previous and current models.

## Place the road and the cameras

[Verstappen’s race lap 68](https://api.openf1.org/v1/laps?session_key=9550&driver_number=1&lap_number=68) supplies the line. Its 67.719 seconds become 4,297 spatial stations. The lap 23 stop supplies the 899-station pit route. A diagonal on entry avoids Turn 10 and the uphill exit cuts inside Turn 1. The model smooths the height of the pit approach while retaining the measured plan and both merge heights.

[The pole lap](https://www.youtube.com/watch?v=Dogj-U9_XoI) starts near 0:05.20 in the clip. [Qualifying lap 17](https://api.openf1.org/v1/laps?session_key=9541&driver_number=1&lap_number=17) took 64.314 seconds. The [157 reference positions](output/Spielberg/reference.csv) match the two laps by place. A fixed time offset would drift through the braking zones.

| Pole video | Section | Recognisable details |
| --- | --- | --- |
| 0:05–0:11 | Start and Lauda | Faceted lounge above the stand on the left, stepped pit building on the right, crest above the grid |
| 0:11–0:20 | Climb to Turn 2 | Long Red Bull stand, service fork and two facing Austrian flags where the motorcycle route crosses the F1 straight |
| 0:20–0:25 | Remus | Forest on the left, gravel on each side and a steep turn into the view over the valley |
| 0:25–0:38 | Descent to Schlossgold | Spectators on the high bank, two yellow crossings, black P Zero panel and broad outer gravel |
| 0:38–0:55 | Turns 4–8 | Infield TV, gravel terraces, long left bends and the stand beside the bull |
| 0:55–1:09 | Rindt and return | Woods on both sides of the green bridge, narrow gravel strips, pit road branching before the final right and a red apron |

## Check the structures

- Compare the [start and first lap](https://www.youtube.com/watch?v=b0yb1zH2m7c&t=7s) with the grid, the screens along the first climb, the two crossing routes at 0:25 and the downhill bank at 0:42. The [FIA event drawings](https://www.fia.com/sites/default/files/decision-document/2024%20Austrian%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20Drawing%20and%20Red%20Zones.pdf) supply the DRS distances, garage numbering including 12A and the shared rear bays. [The event guide](https://www.fia.com/sites/default/files/spg2024_0060_f1_mediakit_2024_eng_a4_300dpi_240625_view_tisc_0.pdf) locates the stands and spectator areas.
- The [aerial pass from 5:12](https://www.youtube.com/watch?v=jqut-HxCrvM&t=312s) shows the Driving Center skid pad, the bull and Tribüne Mitte together. Follow it to the photovoltaic roof and the projecting Wing. The [venue’s 2024 brochure](https://www.redbullring.com/en/wp-content/uploads/sites/1/2024/05/Meetings-Incentives-Conventions-Events-B2B-Business-Red-Bull-Ring-Spielberg-Broschuere-240523.pdf) shows the pit suites, Driving Center and hillside terrace of the Schönberghof.
- The [steel fabricator’s photographs](https://sachan.at/kunstobjekte/red-bull-stierfertigung.html) show the open triangular plates, flared arch and horns. [The sculpture](spielberg_bull.py) uses an original perforated shell. Its silhouette, plate arrangement and pose are approximations. Inspect it from the side with **4** or face on with **I** in Godot.

## Construction and limits

[The map extract and ridge samples](maps/README.md#spielberg) supply the local outlines and horizon. [Cross-sections](margins.py) intersect the nearest mapped wall and gravel along the normal at each station. At gaps, junctions and sharp bends [the track model](spielberg.py) resolves ambiguous edges with measurements from the images. Road widths, banking and surface colours are estimated. The two narrow gravel strips introduced at the end of the lap follow the 2024 footage.

[Styria](styria.py) adds the temporary stands, local buildings, valley villages and the paddock. [The trees](park.py) combine the existing broadleaf texture with a [CC0 Norway spruce atlas](https://tevy.dev/models/norway-spruce). Trunks, branch planes and the wind animation are built in the project. No video frames or photographs are distributed.

The 2023–26 race sessions share this 2024 setting. Buildings and land cover draw on a later map. Event equipment, sponsor artwork, crowds and tree positions are reconstructed. At long range, compressed ridges approximate the horizon from the circuit centre. The server continues to supply all timing and car positions.
