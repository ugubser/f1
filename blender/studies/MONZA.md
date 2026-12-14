# Autodromo Nazionale Monza | Parco di Monza

Open the [comparison viewer](reviews/Monza/index.html), the [race start](reviews/Monza/start.mp4), [Verstappen’s lap 43](reviews/Monza/lap.mp4) or the [Blender scene](output/Monza/Monza.blend). The six fixed cameras run from the pit straight to a view of the whole park. In Godot use **I** to inspect the podium, first chicane, Serraglio and Parabolica.

## A lap through the references

The [199 viewing positions](output/Monza/reference.csv) pair the local metre index with the Blender timeline and the [2024 Norris pole lap](https://www.youtube.com/watch?v=pr1kXumP3dk). The start of the timed lap is about 5.22 seconds into that video. The [2024 race](https://www.youtube.com/watch?v=sTmpbEYUba0) shows the first chicane from the opposite direction. [Sainz in 2023](https://www.youtube.com/watch?v=X7_5VQWTj6s) gives a view before the [2024 resurfacing](https://www.monzanet.it/en/the-future-of-f1-starts-from-monza/).

| Pole video | Place | Landmarks to compare |
| --- | --- | --- |
| 0:04–0:11 | Rettifilo | Suspended podium, white stand canopies, start lights, workshops and yellow bridge |
| 0:12–0:20 | Prima Variante | Road continuing straight between the two apexes, offset black blocks, green island, three spectator terraces |
| 0:21–0:33 | Biassono | Tall trees behind the inside rail, broad outside gravel and the approach to Roggia |
| 0:34–0:40 | Roggia | Orange secondary kerbs, open bypass, blue triangle and spectator seats |
| 0:41–0:48 | Lesmo | Two right turns in woodland, with the gravel and kerbs on the left |
| 0:49–0:59 | Serraglio | Narrowing cutting, metal rails, covered passage and the climb into daylight |
| 1:00–1:04 | Ascari | Three direction changes with gravel on alternating sides |
| 1:05–1:14 | Back straight | Two pedestrian crossings, spectator banks and distance signs |
| 1:15–1:24 | Alboreto and pit entry | Wide bowl of gravel outside Parabolica, inside grass, blue pit wedge and yellow bollard |

## Two roads at one crossing

The [high-speed ring](https://www.monzanet.it/sopraelevata-monza/) is scenery. The mapped centrelines meet at one location near station 3538. The modern road descends below the concrete structure. On the upper road, the horizontal breakpoints and rises of the five slabs come from the [1954 design, pages 9–10](https://win.monzasport.it/documenti/Sopraelevata.pdf). The last slab reaches a rise of 6.2 metres and a grade of roughly 80 percent. [The trackside view](https://win.monzasport.it/prato_da_variante_dal_sottopasso_al_serraglio.htm) shows the railings and trees beside the entrance.

[monza_ring.py](monza_ring.py) blends that cross-section into the intervening straight. [sopraelevata.py](sopraelevata.py) builds the two banks, ribs, weathered panel seams and bridge. The level road sections at the joins are represented in the ground cover. The ramps and pier spacing are reconstructed. The inspection casts rays over the upper deck as well as along the road beneath it.

## Grid, pits and trees

[The FIA event drawing, pages 2–3](https://www.fia.com/sites/default/files/decision-document/2024%20Italian%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20Drawing%20and%20Red%20Zones.pdf) gives the pit order. Numbers 03–60 include the walkway at 28. [The view down the straight](https://www.invitalia.it/news-media/news/autodromo-nazionale-di-monza-al-la-gara-da-oltre-412-milioni-di-euro-la-riqualificazione) shows the front rows and exposed roof trusses. [The venue presentation](https://www.assolombardaservizi.it/wp-content/uploads/2025/09/PRESENTAZIONE_MICE_2025_2026-1.pdf) shows the hospitality floors, terraces and paddock. [The podium from the crowd](https://www.motorsport.com/f1/news/eight-things-we-learned-from-the-2024-italian-grand-prix/10650672/) informed the projecting deck and railings.

The Blender scene uses 5,761 metre-scale stations on the 2024 race path from session 9590, driver 1. The start is roughly 269 stations after the timing line. The 944 pit stations join the road after Parabolica and again before Turn 1. The [survey](monza_survey.py) uses mapped entrance points to avoid a sideways jump in the pit trace and fits the merges back to the course. The actual race and timing samples are unchanged.

[Terrain and map credits](maps/README.md#monza) cover the ground grid, horizon, paths, pitches, individual trees and woodland boundaries. [parco.py](parco.py) fills gaps in the canopy while leaving the fairways, bridges, stands and access roads open. The straight bypass at Turn 1 extends beyond the nearest corner’s verge. Props and trees are checked against the projected runoff faces as well as the centreline.

## Limits

All four replay years share the 2024 setting. The buildings, liveries on trackside boards, tree shapes, barriers, runoff widths, pit facilities and daylight are visual approximations. The 10 m ground grid cannot measure kerb profiles or the shape of the bridge. The onboard reference and race lap use different drivers, lines and lenses. The artwork uses original geometry and lettering. Reference photos and film frames are excluded from the deliverables.
