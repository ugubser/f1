# Shanghai International Circuit | April 2024

Open [Shanghai.blend](output/Shanghai/Shanghai.blend) with Blender 4.5 LTS. The scene includes the textures and this guide. Use F12 at frames 1, 25, 49, 73, 97 and 121 for the grid, opening spiral, paddock, Anting, T14 and a circuit overview. Frames 145–5519 follow the driven line at about one metre per frame. Timeline markers cover all 16 corners.

Godot uses the six Blender camera poses. Additional lenses look along the pit entry, garage frontage, water garden, hairpin and pit lane. The 2026 survey has no usable pit trace and omits the automatic pit camera. Choose `--tour Shanghai` or `--tour Shanghai2026` offline. With the replay API configured, B opens the respective reference race.

## Comparing a lap

The [reference index](output/Shanghai/reference.csv) pairs 213 road stations and Blender frames with approximate timestamps in the [2024 pole lap](https://www.youtube.com/watch?v=Kw8WpbDDmB8). It uses car 1, lap 17 of qualifying session 9664, starting 5.34 seconds into the video. The race lap and qualifying lap follow slightly different lines.

| Clip time | Location and visual checks |
| --- | --- |
| 0–11 seconds | Press bridges, horizontal bands on the glass towers, roof lanterns, pit rail, double yellow fascia and hanging lights |
| 11–23 seconds | T1–4 rising spiral, view back through the second bridge, purple and red B sections and green boards |
| 23–38 seconds | T5–6 paired cantilevers, low spectator banks, braking boards and short hairpin |
| 38–54 seconds | T7–10 changing views across the infield, trees, white paddock roofs, skyline and crest |
| 54–73 seconds | T11 braking boards, red Anting covers, the tightening right and wide painted exit |
| 73–92 seconds | T13–15 two overhead signs, paired stands H and K, alternating lotus roofs and hairpin bank |
| 92 seconds to finish | T16 service fork, grass wedge, second pit road and the return to the bridges |

The [track walk](https://www.youtube.com/watch?v=eNHEqfjQNYc) shows how the steel roof lips, lattice masts and pit boxes meet the ground. The [aerial lap](https://www.youtube.com/watch?v=JAUesLlNt90) predates the race and informs permanent structures only. [Additional race footage](https://www.youtube.com/watch?v=KYc6bZ6lbnY) gives other traffic sightlines. See also the [FIA event and pit maps](https://www.fia.com/sites/default/files/decision-document/2024%20Chinese%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20Drawing%20and%20Red%20Zone.pdf#page=2), [Tilke architecture portfolio, pages 32–33](https://tilke.de/wp-content/uploads/2025/05/2025-Tilke-Portfolio-Architecture-LQ-1.pdf#page=32) and [circuit portfolio, page 47](https://tilke.de/wp-content/uploads/2024/12/2024-Portfolio.pdf#page=47). These are reference links. No video frames or portfolio imagery are included.

## Survey and limits

* The main survey follows Fernando Alonso, car 14, lap 45 of race 9673. It has 5,375 road stations and 846 pit stations, with a local entry join to remove a short reversal in the recorded trace. Race 9998 registers to the same survey. No 2023 Chinese Grand Prix appears in the catalogue.
* The second line follows Kimi Antonelli, car 12, lap 52 of race 11245. Its 5,448 stations, corner indices and broadcast shots are independent. The common asphalt contains both lines. Invalid location samples stay unavailable, including the opening placeholders. The client does not invent the missing 2026 pit trace.
* [Map data](maps/README.md) © OpenStreetMap contributors, ODbL 1.0. The curved stands, canopy footprints, team houses, roads, canals and buildings use a later map. The width profile, banking, runoff, fitted pond edge, skyline extensions, planting and crowd distribution are estimates. The models, sign art and seating are original interpretations of the 2024 event, shared by all available seasons. Existing CC0 texture and figure credits are in [the client notices](../../godot/THIRD_PARTY.txt).
* Distances refer to sampling the reconstructed path. The timing feed gives a driven line with measurement error. It does not provide surveyed track edges. The replay clock, field and individual driver samples still come from the API.
