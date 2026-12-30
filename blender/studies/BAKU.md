# Baku | The Old City and the Caspian

The road follows Lando Norris in the 2024 Azerbaijan Grand Prix, lap 42 in session 9598. His stop on lap 37 supplies the pit geometry. The road follows the fast lane around the inside of Turn 1. Its entrance extends back along the boulevard to remove a reversed connection and the final taper extends to meet the main lap. None of this changes a position or lap time in the replay.

The [FIA circuit map and pit drawing](https://www.fia.com/sites/default/files/decision-document/2024%20Azerbaijan%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20Drawing%20and%20Red%20Zones.pdf) distinguish the start line from the timing line. The [2024 spectator map](https://cdn.bakucitycircuit.com/docs/Event-guide-2024-EN.pdf#page=6) identifies the grandstands and crossings.

## Street widths

At Turns 8 and 9, [Formula 1 measured 7.6 m](https://www.youtube.com/watch?v=MAgRg4crMCI). The two walls converge to this distance at the tower. On the boulevard, two parts of the circuit come within nine metres of each other. Their inner barriers follow a common median. For every metre of the lap the model reserves space for a car between its estimated centre and each wall. This limit applies to the optional estimated lines. The feed does not measure tyre-to-barrier distances.

## Reading the lap

The [reference times](output/Baku/reference.csv) project Charles Leclerc’s qualifying fixes, session 9594 lap 19, onto the race lap. The [2024 pole lap](https://www.youtube.com/watch?v=XJLzhPCVNaE) starts approximately 3.48 s into the clip. The [race highlights](https://www.youtube.com/watch?v=7ynDOY1PR74) supply reverse and elevated views. The clips and photographs served as references for original geometry and lettering.

| Film time | Road stations | What to look for |
| --- | --- | --- |
| 0:03–0:14 | 0–610 | The angular end of the pit wall, the Absheron hotel and a narrowing left into the first tree-lined street |
| 0:14–0:40 | 610–2,035 | The long approach to Turn 3, arched shopfronts, tall street trees and the chicane |
| 0:40–0:50 | 2,035–2,480 | A second part of the race comes into view across the central divider |
| 0:50–1:01 | 2,480–2,839 | The climb, square masonry joints at the first bastion, alternating shade and the flags over the Double Gates |
| 1:01–1:21 | 2,839–4,053 | The ridge, hard braking for the downhill left by Philharmonic Hall, then the Four Seasons at Azneft Square |
| 1:21–1:44 | 4,053–5,962 | The sweep beside the park, narrow median, footbridges, pit entrance and the long view to the Crescent |

## Fixed views

1. **Absheron.** [The grid](https://kontraspor.com/formula-1/17-heyecan-azerbaycan-grand-prixinde-16958), [Turn 1](https://www.as-web.jp/f1/1126342) and [the home straight](https://formula1-data.com/media/45341) show the garage canopy, staggered boxes, pit exit and grandstand opposite. The stone arcades and corner towers of Government House rise behind the pit roof.
2. **Qala divarı.** Compare the [bastion and fencing](https://www.dive-bomb.com/article/formula-1-preview-azerbaijan-grand-prix) from below. Each level of the curtain wall steps up the hill. Both the camera and the estimated passing lines use the tight local clearances.
3. **Qoşa Qala.** The [reserve’s photographs of the gates](https://icherisheher.gov.az/en/activity/restorations/parnye-vorota) show two open portals, battlements, flags and the projecting stonework above each arch.
4. **Qız Qalası.** The [tower description](https://unesco.preslib.az/en/page/LJvq2RpiFE) and [wall detail](https://commons.wikimedia.org/wiki/File:Unusual_construction_of_the_Maiden_Tower,_Baku_(36898425612).jpg) guided the tapered drum, bands and projecting buttress. [Looking down from the tower](https://commons.wikimedia.org/wiki/File:Old_city_baku_azerbaijan2.jpg) reveals the [Bazaar Square](https://icherisheher.gov.az/en/monuments/show/bazar-meydani) and [arched gallery](https://commons.wikimedia.org/wiki/File:Bazar_Square.jpg).
5. **Neftçilər.** Follow the divided street, the trees in Seaside National Park, the mall, promenade and four piers. Use the [Philharmonic stand](https://tickets.formula1.com/en/f1-10851-azerbaijan/10965-philarmoniya), [hall](https://commons.wikimedia.org/wiki/File:Azerbaijan_State_Philharmonic_Hall_2016.jpg) and [hotel](https://idea.az/company/project/four-seasons-hotel-baku/) to check the transition from the hill to the shore.
6. **Bakı körfəzi.** The [Flame Towers](https://www.hok.com/projects/view/baku-flame-towers/), [TV mast](https://en.wikipedia.org/wiki/Baku_TV_Tower) and [Crescent](https://www.dsa.design/experience/crescent-development) mark opposite ends of the coast.

## G56 driving views

At road height the most useful references were the [walled climb](https://www.dive-bomb.com/article/formula-1-preview-azerbaijan-grand-prix) and the existing lap above. The [street detail generator](baku_streets.py) adds window surrounds, keystones, iron railings, flower boxes and lanterns. Near the Double Gates it builds the inside of the arches, the wall behind them and the street furniture. Look from the TV pod at Turns 8–12, then use the third fixed camera to see the gate openings.

The [boulevard park](https://commons.wikimedia.org/wiki/File:Baku_Boulevard_Park.jpg), [Park Bulvar frontage](https://commons.wikimedia.org/wiki/File:Park_Bulvar.jpg) and [pier supports](https://commons.wikimedia.org/wiki/File:Baku_Boulevard_under_the_pier.jpg) inform the paving, planted areas, lights, stairs and open approaches to the landings. The generators use the mapped shoreline and path tangents. Reference photos are for observation only.

For an editable scene, follow [Rebuild Baku](../INSPECTION.md#rebuild-baku). In Blender, timeline frames 1, 25, 49, 73, 97 and 121 show Absheron, the castle climb, the Double Gates, Maiden Tower, the promenade and the bay. From frame 145, **Parcours** advances one road station per frame. This is an inspection camera at a constant spatial interval. Use [Drive](../../godot/BAKU_DRIVE.md) for vehicle speed, traffic, the animated promenade and rain effects.

## Scope and limits

The four seasons share a 2024 scene. It combines the [local map subset](maps/README.md#baku) with the sampled lap. Old City levels, arcade placement, street widths away from the measured section, facade details, planting, yacht berths and roof heights are estimates. Trees, spectators, boats and flags are static in the Blender study. More distant parts of the city use simplified blocks. The road, scenery and lettering are original models and drawings. No photographs or video frames are redistributed.
