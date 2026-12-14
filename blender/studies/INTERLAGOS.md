# Interlagos | Autódromo José Carlos Pace

The [comparison viewer](reviews/Interlagos/index.html) opens with six paired views of the November 2024 circuit. Switch to the fixed cameras to inspect the [Blender scene](output/Interlagos/Interlagos.blend). The [start](reviews/Interlagos/start.mp4) shows the field in spray. The [lap](reviews/Interlagos/lap.mp4) follows Max Verstappen on lap 67.

## Registering the two laps

Race 9636 supplies the 80.472 s lap and the pit trace. Qualifying 9627 supplies Norris’s 83.405 s lap 32. The [2024 pole video](https://www.youtube.com/watch?v=ZhERj8n4HEQ) crosses the line near 5.20 s. The first available race point is already about 47 local metres beyond that stripe. The study rotates its station numbers by −47 so the fitted qualifying crossing falls within 0.03 s of the control line. The grid is farther along the straight. The original samples, session time, classification and map are unchanged.

The [177 reference positions](output/Interlagos/reference.csv) pair stations with times in the pole video. They include intermediate changes of direction and every numbered turn. The comparison viewer registers the old two-metre samples by position. For example, old sample 2,100 now falls at station 11 after wrapping across the control line.

## Reading the circuit

| Local stations | Visual checks |
| --- | --- |
| 0–345 | The scalloped roof on the left faces the steel trusses of M. The pit wall continues over the crest. Norris starts on the right and Russell on the left. |
| 346–780 | The Senna S drops past the São Paulo lettering. Check the separate downhill pit exit and the green, yellow and white kerbs through Curva do Sol. |
| 781–1,560 | Follow the wooded slope and the long green stands to the blue roof ends. The asphalt escape at Descida do Lago reaches almost to the water. |
| 1,561–2,290 | The suites rise in steps. Behind the retaining wall at Laranjinha the pit entry is about nine metres above the racing line. The blue panels on the wall are higher than the boards on the fence. |
| 2,291–3,155 | Look for the double row of tyre boards, the village dome inside Bico de Pato and the bank of standing spectators at Mergulho. |
| 3,156–4,235 | The paired residential towers sit beyond Junção. The pit branch splits away on the left before the climb back past A and M. |

The [FIA drawing](https://www.fia.com/sites/default/files/decision-document/2024%20S%C3%A3o%20Paulo%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20Drawing%20and%20Red%20Zones.pdf) sets the pole side and the garage order. The [2024 event notes](https://www.fia.com/sites/default/files/decision-document/2024%20S%C3%A3o%20Paulo%20Grand%20Prix%20-%20Race%20Director%27s%20Event%20Notes%20V2.pdf) record resurfacing of both track and pit lane. The [2026 drawing](https://www.fia.com/system/files/decision-document/2026_sao_paulo_grand_prix_-_competition_notes_-_circuit_map_pit_lane_drawing_emergency_exits_map_and_red_zone.pdf) was a layout check. The [race broadcast](https://www.youtube.com/watch?v=gbxJT-yBdcs) shows fence gaps, sightlines, banks and wet asphalt out of view on the qualifying lap. The [2025 dry lap](https://www.youtube.com/watch?v=4Z3y6mYDJgM) helps distinguish the kerbs from standing water.

I used the [2024 event map](https://gpdestinations.com/wp-content/uploads/2025/10/2024-Brazil-Interlagos-F1-Spectator-Map.pdf), the organiser’s [grandstand photographs](https://f1saopaulo.com.br/arquibancadas/) and [hospitality photographs](https://f1saopaulo.com.br/hospitalidade/), and the [2024 village guide](https://gpdestinations.com/wp-content/uploads/2024/07/en_7068_Heineken-Village-2024-2.pdf) for the temporary structures. The garage roof, clubs, dome, flags, wall graphics and viewing decks are modelled locally. No broadcast frames, visitor photos or audio are included.

## Surface and weather

The [map and elevation notes](maps/README.md#interlagos) describe the 2017 city survey and the licences for its adapted layers. [The survey builder](interlagos_survey.py) samples three transverse chords through each section, smooths the median crossfall and tapers it through the two joins. The reconstructed road has 42.92 m of relief. The garage shelf stays level while the main straight climbs beside it. A stationary reversal in the pit samples is spanned only when building the service surface.

[OpenF1 weather reports](https://api.openf1.org/v1/weather?session_key=9636), race control and tyre choices informed an estimated surface-water curve. It rises before the red flag, falls after the rolling restart and remains damp on the final lap. The shader reads the displayed race time so a seek, pause or recording uses the same wetness. This curve is confined to the 2024 São Paulo race. The bare geometry inspection uses the overcast scene without replay spray.

## Limits

The same 2024 structures and artwork serve all four seasons. The old laser survey cannot resolve the 2024 resurfacing, local drains or every new building. Banking, barrier offsets, roof heights, audience density, flag detail, tree species, tyre spray and water depth are approximations. The event graphics are drawn reconstructions. The official track length and sampled line length differ. Do not use the scene to infer an exact GPS trajectory or a real camera lens.

See [geometry results](reviews/Interlagos/geometry.json), [camera and tyre checks](reviews/Interlagos/review.json) and the [rebuild commands](../INSPECTION.md#rebuild-interlagos).
