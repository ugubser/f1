# Circuit de Barcelona-Catalunya | June 2024

Open [Barcelona.blend](output/Barcelona/Barcelona.blend) in Blender 4.5 LTS. The guide and textures are packed. Frames 1, 25, 49, 73, 97 and 121 show the main grandstand, Elf, Repsol, the Rooftop, the stadium and the circuit. The moving camera begins at frame 145 and follows one spatial sample per frame. In Godot use `--tour Barcelona` or `--tour Catalunya`. Press **B** for the replay with the server running.

See the [comparison viewer](reviews/Barcelona/index.html) for six pairs of onboard images, six static views and recordings of the start and full lap.

## Two laps, two roles

The road follows [Lando Norris on lap 51](https://api.openf1.org/v1/laps?session_key=9539&driver_number=4&lap_number=51) of the 2024 race. His 77.115-second lap supplies 4,616 longitudinal samples. The pit route follows the stop on lap 23, with 877 resampled positions including the joins. The mesh spans a short reversal at the stationary box and follows the approach to the first usable entry sample. Car positions and race timing still come from the recorded session.

[Norris’s pole lap](https://www.youtube.com/watch?v=pY0XNHVU-b0) provides the visual reference. The onboard timer starts about 5.20 seconds into the clip. [Qualifying lap 11](https://api.openf1.org/v1/laps?session_key=9535&driver_number=4&lap_number=11) took 71.383 seconds. The [184-row index](output/Barcelona/reference.csv) maps race stations to the qualifying car’s passing times, including the approach, apex and exit of each turn. Compare those times rather than running the two laps at the same speed.

## What to look for

| Time in pole clip | Section | Reference details |
| --- | --- | --- |
| 5–14 s | Straight | Curved metal return and solar roof on the left. Three hospitality levels, control tower glazing, yellow pit fascia and timing pylon on the right. |
| 14–23 s | Elf and Renault | A blue escape lane leads to a sloping spectator bank and an outdoor screen. A continuous arc of pines follows the right-hander. |
| 23–40 s | Repsol and Seat | Tree lines on both sides give way to an open gravel apron, the downhill left and a yellow bridge over the descent. |
| 40–50 s | Würth and Campsa | The red and white kerbs change sides. The ascent opens onto the back straight above the pit complex. |
| 50–61 s | Rooftop to La Caixa | Look under the two red projecting decks and through the brake markers towards the hairpin. |
| 61–76 s | Stadium to home | Graderia G curves around the road. The old chicane cuts across the inside of Turn 13. The pit entry branches right before the fast final turn. |

The [FIA circuit and pit-lane drawings](https://www.fia.com/sites/default/files/decision-document/2024%20Spanish%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20Drawing%20and%20Red%20Zones%20V2.pdf) establish the 14 turns, left-hand pole, two DRS activation distances and numbered boxes. The [race start and overhead replay](https://www.youtube.com/watch?v=ojUQLuSqV4s&t=48s) show the two bridges and pit-wall arrangement. Albon starts from the pits in the session data.

The [Montmeló landscape study](https://www.montmelo.cat/media/repository/plans_i_projectes/projectes/PAE_GRADERIA_DOC_4.z0908_EIIP_Montmelo_graderia_v05_red_SGT.pdf#page=27) shows the two rakes, gallery and back of the long main stand. The [2024 renovation dossier](https://premsa.circuitcat.com/2024/MotoGP/Presentacio/La%20transformacio%20del%20Circuit_Novetats_2024_CAT.pdf) and [Rooftop tour](https://www.youtube.com/watch?v=bTYKs7LX-UY&t=9s) show the lift core, cantilevers, glazing and roof terrace from above and below.

## Construction and limits

[The route](barcelona.py) defines estimated edges, kerbs, signage and different paved, grass and gravel widths at each turn. [The architecture](montmelo.py) uses the [local map and terrain survey](maps/README.md#barcelona). A shared [curved stand](events.py) joins the front and rear edges of adjacent bays at a common angle. The [terrain pass](relief.py) blends steep changes between sections. The inspector measures exposed wall height at both ends and the middle of each panel.

The lane widths, building sections, vegetation, spectators, branding and temporary installations are interpretations. A 2026 map supplies context for the 2024 scene. Replays from other seasons share these surroundings. The horizon preserves approximate viewing angles from the circuit centre, with compressed distances for the outer hills. The cloud cover is fixed for review. It uses the sky portion of [Overcast Soil](https://polyhaven.com/a/overcast_soil) by Sergej Majboroda under [CC0](https://polyhaven.com/license). No photographs or video frames from the event are distributed.
