# Map extracts

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The adapted map database in [Melbourne.json.gz](Melbourne.json.gz) is released under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Its [download location](https://github.com/ugubser/f1/blob/godot-ui/blender/studies/maps/Melbourne.json.gz) is also in the client credits. The uncompressed payload is UTF-8 JSON.

The input was the 12 December 2026 [BBBike Melbourne city extract](https://download.bbbike.org/osm/bbbike/Melbourne/), file `Melbourne.osm.pbf`, SHA-256 `7f1c4b75cd03246e16de2c161965a019f2c6a73b8ef4e4db3c8118e67a1e3f7b`. BBBike refreshes the download. The checked-in subset is sufficient to rebuild the art.

[extract.py](extract.py) uses osmium and Shapely. To update the subset, run `python blender/studies/maps/extract.py /path/to/Melbourne.osm.pbf` from the project root. Review the resulting diff and update the snapshot details above before rebuilding. Do not add the PBF to Git.

Coordinates use metres east and south of longitude 144.968644, latitude −37.849757, the first vertex of the [Melbourne circuit outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/au-1953.geojson). The projection uses 111,320 metres per degree and the cosine of the origin latitude for longitude. Coordinates are rounded to 0.1 m. This precision serves mesh generation. Source accuracy varies.

| Field | Contents |
| --- | --- |
| buildings | Way ID, height in metres and simplified exterior. Missing heights use level counts or a building-type estimate. The skyline crop extends beyond the near-field streets. |
| roads | Estimated width and simplified centreline, excluding tunnels |
| water | Albert Park Lake relation 346429, exterior followed by island rings |
| trees and rows | Point locations and lines for planting |
| pitches | Sport or golf type and exterior ring |

The model further filters these features for track clearances, temporary structures and detailed landmark replacements.

## Shanghai

[Shanghai.json.gz](Shanghai.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The client links to the [downloadable subset](https://github.com/ugubser/f1/blob/godot-ui/blender/studies/maps/Shanghai.json.gz). The source was the [Shanghai regional extract](https://download.geofabrik.de/asia/china/shanghai-latest.osm.pbf) from Geofabrik, retrieved 13 December 2026, SHA-256 `7bc3555c8d0df513d0428df2b99532dc8aa854eeb5fba87611d96be490ec1b40`.

Regenerate with `python blender/studies/maps/region.py Shanghai /path/to/shanghai.osm.pbf`. Local metres use longitude 121.21838, latitude 31.336835 from the [circuit outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/cn-2004.geojson) and the axes above. The regional schema adds a list of water polygons, land-use rings and separate structures. Each structure carries a way ID, type, estimated height, minimum height and exterior. Keep the original source snapshot if updating these identifiers.

## Suzuka

[Suzuka.json.gz](Suzuka.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The source is the [Kansai extract](https://download.geofabrik.de/asia/japan/kansai-latest.osm.pbf) from Geofabrik, snapshot `kansai-261212.osm.pbf` retrieved 13 December 2026, SHA-256 `d6ab6a48b59adbc7188f5b96fb840e0bc7aafb9ea57f18966b8e2bc5f7daaafd`.

Regenerate with `python blender/studies/maps/region.py Suzuka /path/to/kansai.osm.pbf`. The origin is longitude 136.540283, latitude 34.843344 from the [circuit outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/jp-1962.geojson). The regional schema includes open bleacher footprints. The line behind Spoon uses the positions of ways 922783876 and 922783878–81 from the same source, transcribed in [mie.py](../mie.py).

## Miami

[Miami.json.gz](Miami.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The client links to the [downloadable subset](https://github.com/ugubser/f1/blob/godot-ui/blender/studies/maps/Miami.json.gz). The [Florida extract](https://download.geofabrik.de/north-america/us/florida-latest.osm.pbf) from Geofabrik was retrieved 13 December 2026 as `florida-261212.osm.pbf`, SHA-256 `3faae86d23ffe549206b7f55c5ccdd8c3446f1fbf3e8cdbc026b8625262b2bf2`.

Regenerate with `python blender/studies/maps/region.py Miami /path/to/florida.osm.pbf`. The [registration outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/us-2022.geojson) starts at longitude −80.237371 and latitude 25.959092. The subset retains tennis and football pitches and 19 connecting ways for the Turnpike. Each item in `spans` contains its original way ID and the projected coordinates in travel order. Check their continuity in [gardens.py](../gardens.py) after changing the snapshot. The ramp heights are estimates.

## Montréal

[Montreal.json.gz](Montreal.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The source is the [BBBike Montréal extract](https://download.bbbike.org/osm/bbbike/Montreal/Montreal.osm.pbf) dated 12 December 2026, SHA-256 `f3ef38835ba08e7e747f72e0dff2ff610bed82ad71dcc7c3d48f754ab8c984ca`.

Regenerate with `python blender/studies/maps/region.py Montreal /path/to/Montreal.osm.pbf`. The origin is longitude −73.523246, latitude 45.501816 from the [circuit outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/ca-1978.geojson). The regional clip lacks the complete Saint Lawrence River relation. Rebuild the water surface using the mapped banks and islands, close the far edge within the channel and add back the lagoons and rowing basin.

## Monaco

[Monaco.json.gz](Monaco.json.gz) carries 2,896 mapped building outlines and 37 woodland polygons on both sides of the border. The first point in [F1 Circuits](https://github.com/bacinger/f1-circuits/blob/master/circuits/mc-1929.geojson) defines local east and south. [land.py](../../monaco/land.py) excludes lots already covered by the original first row of façades and the detailed central districts. It keeps 2,031 candidate sites. [corniche.py](../../monaco/corniche.py) seats them against the triangulated slope, rejecting submerged sites.

Data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), adapted under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Both inputs were retrieved on 13 December 2026.

| Source | SHA-256 |
| --- | --- |
| [Geofabrik Monaco](https://download.geofabrik.de/europe/monaco-latest.osm.pbf) | `98d0c8f10eb87d8269d5366a615b08ae1c616eb8d60e05e76ef02cad03053de3` |
| [OSM France Alpes-Maritimes](https://download.openstreetmap.fr/extracts/europe/france/provence_alpes_cote_d_azur/alpes_maritimes-latest.osm.pbf) | `206a620910e1dd112c65d86f3b7846d76ee580f4663b89e141af985549eff928` |

```sh
osmium extract -s complete_ways -b 7.368,43.70,7.466,43.773 -o alpes-small.osm.pbf alpes.osm.pbf
osmium merge monaco.osm.pbf alpes-small.osm.pbf -o local.osm.pbf
python3 blender/studies/maps/region.py Monaco local.osm.pbf
```

## Barcelona

[Barcelona.json.gz](Barcelona.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), released under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [Barcelona province extract](https://download.openstreetmap.fr/extracts/europe/spain/catalunya/barcelona-latest.osm.pbf) from OpenStreetMap France was dated 13 December 2026. Its SHA-256 was `01ff5e67dd2a112a5724a97573eaabc9710a704f680dac1e88253fe56545a987`. The registration origin is 2.261221° E, 41.570034° N from the [circuit outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/es-1991.geojson). The old chicane in [barcelona.py](../barcelona.py) follows approximate lateral distances from ways 1560896063, 1560896062, 1560896068 and 1560896067. The file includes 1,407 building outlines, 18 additional structures, 2,494 access paths and roads, 20 water polygons and 275 land-use areas.

[Barcelona-relief.json.gz](Barcelona-relief.json.gz) is a separate elevation survey of the Vallès and surrounding mountains. [Mapzen Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/) provide Terrarium heights at zoom 10. European terrain uses Copernicus data and information funded by the European Union, EU-DEM layers. See the [data attributions](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). The sample centre is 271 m west and 59 m south of the origin.

```sh
python3 blender/studies/maps/region.py Barcelona /path/to/barcelona.osm.pbf
python3 blender/studies/maps/ridges.py Barcelona -271 59
```

The elevation script reads 1,024 directions at 100 m intervals from 1,850 m through 50,050 m. It stores the highest sample in each widening band. [The mesh builder](../autodrome.py) scales the height and radius together beyond the inner ring to keep the distant ridges inside the camera clipping distance. This preserves the angle from the survey centre. The relative motion of far peaks from other positions, particularly aerial views, is approximate. No map tiles or reference footage are needed to run the viewer.

## Spielberg

[Spielberg.json.gz](Spielberg.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), released under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [Styria extract](https://download.openstreetmap.fr/extracts/europe/austria/steiermark-latest.osm.pbf) from OpenStreetMap France was dated 13 December 2026. SHA-256 was `bc032f7a6493fb2acd3e88ffea03c3e9c7b05749366a2b26a50f37b838451369`.

The origin is 14.765119° E, 47.220023° N from the [circuit outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/at-1969.geojson). The extract includes 1,745 building outlines, 9 structures, 871 roads, 55 water polygons, 266 areas of land cover and 14 practice lane segments. The [margin survey](../margins.py) uses 80 sections of wall or tyre barrier and 15 gravel polygons. Gaps at branches and ambiguous intersections at hairpins need separate review against the event drawings and footage.

[Spielberg-relief.json.gz](Spielberg-relief.json.gz) compresses the distant ridges in the same way as the Barcelona survey. The source was [Mapzen Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), Terrarium zoom 10, columns 552–555 and rows 357–361. The European data uses Copernicus data and information funded by the European Union, EU-DEM layers. See the [terrain credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).

```sh
python3 blender/studies/maps/region.py Spielberg /path/to/steiermark.osm.pbf
python3 blender/studies/maps/ridges.py Spielberg -228 -308
```

## Silverstone

[Silverstone.json.gz](Silverstone.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The circuit crosses a county boundary. Merge the two Geofabrik extracts before applying the [regional filter](region.py). Both inputs were dated 13 December 2026.

| Source | SHA-256 |
| --- | --- |
| [Northamptonshire](https://download.geofabrik.de/europe/united-kingdom/england/northamptonshire.html) | `4acba274beeaf337dd74fd778f982fd7bc4dfccc830024409bb72792b0ba11bd` |
| [Buckinghamshire](https://download.geofabrik.de/europe/united-kingdom/england/buckinghamshire.html) | `0eccf1740266972f3d661a4ab182ba8bed4a1d75f4e0123347f87729b4f0e443` |

The [circuit outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/gb-1948.geojson) supplies the origin at 1.015349° W, 52.07879° N. The subset contains 931 building outlines, 63 structural features, 1,307 road segments, 69 water polygons, 577 land areas, 49 practice or alternative lane sections, two parts of the National pit road and two old airstrips. The [survey](../silverstone_survey.py) uses 215 fences, 84 wall sections and 21 gravel polygons.

[Silverstone-relief.json.gz](Silverstone-relief.json.gz) uses 25 [Mapzen Terrarium tiles](https://registry.opendata.aws/terrain-tiles/) at zoom 10, columns 507–511 and rows 335–339. [Elevation credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) include EU-DEM and Copernicus. The distant field supplies the horizon. Pit and road elevations come from the survey.

```bash
osmium merge northamptonshire.osm.pbf buckinghamshire.osm.pbf -o silverstone.osm.pbf
python3 blender/studies/maps/region.py Silverstone silverstone.osm.pbf
python3 blender/studies/maps/ridges.py Silverstone -88 819
```

## Spa-Francorchamps

[Spa.json.gz](Spa.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [Wallonia extract from OpenStreetMap France](https://download.openstreetmap.fr/extracts/europe/belgium/wallonia_french_community-latest.osm.pbf) was dated 9 December 2026. Its SHA-256 is `fc2040bc78de5d1e835f1ebed3fe4dee2e6f121b24722cf9e01fa038828eddf3`.

The [circuit outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/be-1925.geojson) sets the origin at 5.96502° E, 50.444251° N. The subset includes 1,364 buildings, eight structures, 1,054 road segments, 42 water features, 1,180 land polygons, 77 barriers, 81 fences and 20 gravel areas. Separate road sections describe the 24-hour pits, Grand Prix pit lane, karting track and motorcycle link. The [survey](../spa_survey.py) combines these with the driven line and the slope model.

[Spa-relief.json.gz](Spa-relief.json.gz) uses 25 [Mapzen Terrarium tiles](https://registry.opendata.aws/terrain-tiles/) at zoom 10, columns 526–530 and rows 343–347. [Elevation source credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) include EU-DEM and Copernicus. The local survey controls the track elevations.

```bash
python3 blender/studies/maps/region.py Spa wallonia_french_community-latest.osm.pbf
python3 blender/studies/maps/ridges.py Spa 253 813
```

## Hungaroring

[Hungaroring.json.gz](Hungaroring.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [Geofabrik Hungary extract](https://download.geofabrik.de/europe/hungary-latest.osm.pbf) was dated 13 December 2026. Its SHA-256 is `15537df3af3ea148fa7df1fd5cfb889468d68be497dac8008a5f7345dde6d128`.

The [circuit outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/hu-1986.geojson) sets the origin at 19.245888° E, 47.58026° N. The subset contains 3,089 buildings, 1,217 road segments, eight water features, 155 land polygons, 16 grandstand outlines, two landing pads, a nine-pylon transmission line, two karting segments, 30 fences, nine barriers and two gravel beds. The 67 points along the pit lane help correct the entry in the [surface model](../mogyorod.py). The two sets of race buildings replace their mapped equivalents.

[Hungaroring-relief.json.gz](Hungaroring-relief.json.gz) uses 25 [Mapzen Terrarium tiles](https://registry.opendata.aws/terrain-tiles/) at zoom 10, columns 564–568 and rows 355–359. [Elevation credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) include EU-DEM and Copernicus. The driven profile sets local elevations.

```bash
python3 blender/studies/maps/region.py Hungaroring hungary-latest.osm.pbf
python3 blender/studies/maps/ridges.py Hungaroring 266 -306
```
