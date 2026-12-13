# Suzuka Circuit | April 2024

Open [Suzuka.blend](output/Suzuka/Suzuka.blend) in Blender 4.5 LTS. The file includes this guide and the textures. Render frames 1, 25, 49, 73, 97 and 121 for Grandstand V, Circuit Wheel, the Esses, the crossover, Spoon and the whole circuit. Frames 145–5916 ride one metre at a time around the road. The frame number measures distance along this reconstruction. It does not represent playback time.

In Godot choose `--tour Suzuka`. Look along the garages, watch a full revolution of the wheel in 12 minutes, or take the camera under the bridge. Switch scenery motion off to freeze the park. The [review](reviews/Suzuka/index.html) includes the standing restart and a timed lap with Lando Norris.

## Comparing a lap

The [reference index](output/Suzuka/reference.csv) registers 234 inspection positions with the [2024 pole onboard](https://www.youtube.com/watch?v=SHEVifntgl0). The video clock crosses zero at approximately 4.44 seconds. The guide uses car 1, lap 11 of qualifying session 9492, with a time of 1:28.197. Each apex has extra checks 12 and 24 metres either side. The film has a different camera position, field of view and driving line.

| Time into clip | Details to look for |
| --- | --- |
| 4–12 s | V1 below the overhanging roof of V2, falling pit building, timing tower, rolled white rails and two levels of B seating |
| 12–29 s | Red and white inside kerbs, pale grass, the long stand below the wheel, short green combs and staggered D sections |
| 29–42 s | Uphill exit at Dunlop, gravel at Degner, dark red boards and the narrow cut under the return straight |
| 42–54 s | Facing spectator banks above the crossing, the Hairpin screen, low grass seats and the treeline around 200R |
| 54–67 s | Grey pylons above the woods, rising bank and widened green exit at the second apex of Spoon |
| 67–80 s | Pair of green overhead signs, fencing high on the upper deck, crest and long 130R exit |
| 80–92 s | Brake boards, yellow bridge, Circuit Wheel, Q terraces, pit fork and the return to Grandstand V |

The [FIA circuit plan](https://www.fia.com/sites/default/files/decision-document/2024%20Japanese%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map.pdf) and [pit drawing](https://www.fia.com/sites/default/files/decision-document/2024%20Japanese%20Grand%20Prix%20-%20Pit%20Lane%20Drawing.pdf) locate the course equipment, left-hand pole and garages. The [paddock facility guide](https://www.suzukacircuit.jp/gp-office/pdf/suzuka_circuit_Facilities_Paddock.pdf) informed the shutters, terrace, team bays and control block. The [V2 guide](https://www.suzukacircuit.jp/eng/course_s/v2/) and [view from C in 2025](https://www.youtube.com/watch?v=8hCxaFR71I8) help check the stepped spectator sightlines across the first complex.

The [park plan](https://www.suzukacircuit.jp/map_s/pdf/suzuka_mp_guide_en.pdf) and [park fly-through](https://www.youtube.com/watch?v=hSS2t4WRf5M) show the ride, coaster and rear roof stays from outside the circuit. The [official attraction guide](https://www.suzukacircuit.jp/eng/park/attraction/circuit-wheel/) and [wheel catalogue](https://www.fwgp.com/db/fwdb2402/) inform the height, 48 m diameter, 36 upright cabins and period. The decorative wheel restarts at a reproducible angle when seeking. Its phase is unrelated to the race recording.

## Survey and limits

* Race 9496 provides car 4, lap 51 and the pit trace. The road has 5,772 samples and the service lane has 769. At the crossing, stations 2,505 and 4,864 are about six metres apart vertically. The terrain follows the lower approach. Separate abutments, girders and deck carry the road towards 130R. The client uses direction between neighbouring location samples to resolve the two heights when the map positions coincide. It retains the recorded horizontal coordinates.
* The available race data begins at the pit release after a red flag. The [opening clip](reviews/Suzuka/start.mp4) begins 218 seconds later, close to the standing restart. The optional 3D grid uses the recorded restart order and a group of stationary cars moving off together. Two retired cars are absent from the restart. These lateral offsets are estimates. The clock, reporting order and 2D positions come from the session.
* [Map data](maps/README.md) © OpenStreetMap contributors under ODbL 1.0. The map postdates the race. It supplies the stand footprints, access routes, land cover, water, building outlines and the power line at Spoon. The road edges, bank heights, pond levels, roof details, coaster track, line towers, crowds and race signage are original approximations. The April 2024 scenery is shared across seasons. Weather and temporary structures do not change with the selected date.
* Footage, aerials, maps in the facility guides and photos are visual references. The distributed art contains original geometry and lettering, derived open map data and the freely reusable resources in the [client credits](../../godot/THIRD_PARTY.txt).
