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

## Zandvoort

[Zandvoort.json.gz](Zandvoort.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [Geofabrik North Holland extract](https://download.geofabrik.de/europe/netherlands/noord-holland-latest.osm.pbf) has SHA-256 `d44fef073db8fbc5a0be8d64218f3427675b3e5a7aba46c4b8951a31bf388eed`. The latest local object revision is 12 December 2026.

The [circuit outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/nl-1948.geojson) sets the origin at 4.540491° E, 52.388408° N. The subset includes 1,078 buildings, 1,527 road segments, 55 water features, 406 land polygons, three circuit links, 56 pit points, 56 scrub and 14 sand polygons, 32 barriers, 53 fences, eight gravel beds and the beach outline.

[Zandvoort-height.npz](Zandvoort-height.npz) uses the [Actueel Hoogtebestand Nederland](https://www.rijkswaterstaat.nl/zakelijk/open-data/actueel-hoogtebestand-nederland) via [PDOK WCS](https://service.pdok.nl/rws/ahn/wcs/v1_0?service=WCS&version=2.0.1&request=GetCapabilities) under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). [ahn.py](ahn.py) fills holes, smooths and resamples two half-metre tiles in RD New (EPSG 28992) to a local one-metre ground height grid in centimetres NAP. Relative canopy heights use a three-metre grid in decimetres.

| WCS subset | SHA-256 |
| --- | --- |
| [Ground](https://service.pdok.nl/rws/ahn/wcs/v1_0?service=WCS&version=2.0.1&request=GetCoverage&coverageId=dtm_05m&subset=x%2896550,98500%29&subset=y%28488300,490250%29&format=image/tiff) | `1f643c48de4d8970a08cdd4f8d55d3d8591742edfc39f775e89ed00cdfe22844` |
| [Surface](https://service.pdok.nl/rws/ahn/wcs/v1_0?service=WCS&version=2.0.1&request=GetCoverage&coverageId=dsm_05m&subset=x%2896550,98500%29&subset=y%28488300,490250%29&format=image/tiff) | `04440440d91c3e16ef65b944723d0c0e2c3b9e9754f0d24b23a9b75a6c8cb128` |

[Zandvoort-cover.npz](Zandvoort-cover.npz) is a two-metre classification of the [2024 aerial mosaic](https://service.pdok.nl/hwh/luchtfotorgb/wms/v1_0?service=WMS&request=GetCapabilities) © [Beeldmateriaal Nederland / Het Waterschapshuis](https://www.beeldmateriaal.nl/dataroom), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reprojection, colour averaging and classification retain only sand, dry grass, darker vegetation and unmarked cells. All scene materials are authored separately.

The reduced grids are enough for routine builds. To regenerate the classification, request JPEG tiles `orthoXY.jpg` at 2,400 × 2,400 pixels on the PDOK WMS 1.3.0 layer `2024_orthoHR`, EPSG 28992. Each covers a 400 m square starting at (97120 + 400X, 488640 + 400Y), with both indices running from 0 to 2 from the southwest. Raster reduction also needs rasterio, pyproj, Pillow, NumPy and SciPy.

```bash
python3 blender/studies/maps/region.py Zandvoort noord-holland-latest.osm.pbf
python3 blender/studies/maps/ahn.py dtm.tif dsm.tif --ortho path/to/tiles
```

## Monza

[Monza.json.gz](Monza.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [OpenStreetMap France Lombardy extract](https://download.openstreetmap.fr/extracts/europe/italy/lombardia-latest.osm.pbf) dated 13 December 2026 has SHA-256 `b60f445716550fdaa47e3a0ef6c5553b4275e9b4d644acbbd97ab11cf5b7a337`. Origin 9.281223° E, 45.618975° N. The regional subset includes the 12 connected ways of the high-speed oval, 55 structures, 1,796 buildings, 6,428 mapped trees, 95 woodland polygons and golf greens. Forest relations keep their interior holes.

[Monza-height.npz](Monza-height.npz) adapts the ground heights from [TINITALY](https://tinitaly.pi.ingv.it/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Tarquini S., I. Isola, M. Favalli, A. Battistini, G. Dotta (2023). [TINITALY, a digital elevation model of Italy with a 10 meters cell size (Version 1.1)](https://doi.org/10.13127/tinitaly/1.1). Istituto Nazionale di Geofisica e Vulcanologia (INGV).

The [WCS cutout](https://tinitaly.pi.ingv.it/TINItaly_1_1/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=TINItaly_1_1__tinitaly_dem&subset=E%28518000%2C527000%29&subset=N%285048000%2C5057000%29&format=image%2Ftiff) covers a 9 km square in UTM 32N. Its SHA-256 is `dac1ff0b9269de499783cf2d78fd8c87d5d9782ee1d75f38e208802dd2f5a5bc`. [heights.py](heights.py) uses rasterio and pyproj to resample the coverage onto the local 10 m grid and convert heights to decimetres. The [park builder](../monza_survey.py) subtracts 179 m and blends the road cutting and pit platform into the ground.

[Monza-relief.json.gz](Monza-relief.json.gz) uses 20 [Mapzen Terrarium tiles](https://registry.opendata.aws/terrain-tiles/) at zoom 10, columns 536–540 and rows 364–367. [Elevation credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) include EU-DEM and Copernicus. The coarse grid supplies the distant horizon.

```bash
osmium extract -b 9.214,45.568,9.348,45.670 -s complete_ways -o lombardia-park.osm.pbf lombardia-latest.osm.pbf
python3 blender/studies/maps/region.py Monza lombardia-park.osm.pbf
python3 blender/studies/maps/heights.py Monza dem.tif -3750 -4850 4900 3520
python3 blender/studies/maps/ridges.py Monza 581 -291
```

## Madrid

[Madrid.json.gz](Madrid.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [downloadable subset](https://github.com/ugubser/f1/blob/godot-ui/blender/studies/maps/Madrid.json.gz) includes 13 ways for the M-11 and its access ramps. Coordinates use the first [circuit outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/es-2026.geojson) vertex at longitude −3.616887, latitude 40.465178. The [OpenStreetMap France extract](https://download.openstreetmap.fr/extracts/europe/spain/comunidad_de_madrid-latest.osm.pbf) was dated 11 December 2026. Its SHA-256 was `23005d88bef7283f097bd00dcb6b317916d2ad1ab52333b432592892c8c848d0`.

[Madrid-height.npz](Madrid-height.npz) contains a local 5 m grid. Obra derivada de MDT05 del Instituto Geográfico Nacional, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) [ign.es](https://www.ign.es/resources/licencia/Condiciones_licenciaUso_IGN.pdf). The [WCS extract](https://servicios.idee.es/wcs-inspire/mdt?service=WCS&version=2.0.1&request=GetCoverage&coverageId=Elevacion25830_5&subset=x%28443000,452000%29&subset=y%284476000,4485000%29&format=image/tiff) covered 443000–452000 m east and 4476000–4485000 m north in EPSG 25830. The GeoTIFF SHA-256 was `eac7475c4a9cb6d666e4f6e44ab43250b15521e269ab23eb055ff9a80f974e7d`. The build crops, reprojects, resamples and stores the elevations in decimetres. The road survey controls the surface inside the racing corridor. The 671 m reference level is local to this circuit.

[Madrid-relief.json.gz](Madrid-relief.json.gz) uses 16 [Mapzen Terrarium tiles](https://registry.opendata.aws/terrain-tiles/) at zoom 10, columns 500–503 and rows 384–387. The [source credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) include EU-DEM and Copernicus. The regional grid supplies the distant horizon.

```bash
python3 blender/studies/maps/region.py Madrid comunidad_de_madrid-latest.osm.pbf
python3 blender/studies/maps/heights.py Madrid dem.tif -3850 -4400 3590 3280 --step 5
python3 blender/studies/maps/ridges.py Madrid -170 -802
```

## Baku

[Baku.json.gz](Baku.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [downloadable subset](https://github.com/ugubser/f1/blob/godot-ui/blender/studies/maps/Baku.json.gz) includes street frontages, the Caspian shoreline and four piers. The origin is the first [circuit outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/az-2016.geojson) vertex at longitude 49.853247, latitude 40.372688. The [Geofabrik extract](https://download.geofabrik.de/asia/azerbaijan-latest.osm.pbf) was dated 13 December 2026 at 21:20:59 UTC. Its SHA-256 was `58b76f9dad2f9536cb5cdb149558f2f6b288d783de46663124b9537ee025b924`.

[Baku-relief.json.gz](Baku-relief.json.gz) uses 16 [Mapzen Terrarium tiles](https://registry.opendata.aws/terrain-tiles/) at zoom 10, columns 652–655 and rows 384–387. See [source credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). The surface near the roads follows the measured lap.

```bash
python3 blender/studies/maps/region.py Baku azerbaijan-latest.osm.pbf
python3 blender/studies/maps/ridges.py Baku -810 388
```

## Sepang

[Sepang.json.gz](Sepang.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [downloadable subset](https://github.com/ugubser/f1/blob/godot-ui/blender/studies/maps/Sepang.json.gz) covers the circuit, stands, service lanes, gravel, local roads and planting. The [Geofabrik Malaysia, Singapore and Brunei extract](https://download.geofabrik.de/asia/malaysia-singapore-brunei.html) used here has timestamp 2026-12-13 21:20:59 UTC and SHA-256 `ba653d02e6346b450057552ee3b3de6c27dad1bcb8db4aed27ef2d62a27af477`. Local origin is 101.735641° E, 2.760529° N. The main route spans 20 mapped ways. The pit approach follows the north loop.

[Sepang-relief.json.gz](Sepang-relief.json.gz) uses twelve [Mapzen Terrarium tiles](https://registry.opendata.aws/terrain-tiles/) at zoom 10, columns 800–802 and rows 502–505. See [source credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). The recorded lap, pit levels and spectator terraces override the coarse regional relief at the circuit.

```bash
python3 blender/studies/maps/region.py Sepang malaysia-singapore-brunei-latest.osm.pbf
python3 blender/studies/maps/ridges.py Sepang 230 -50
```

## Singapore

[Singapore.json.gz](Singapore.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [downloadable subset](https://github.com/ugubser/f1/blob/godot-ui/blender/studies/maps/Singapore.json.gz) covers the river, reservoir, roads, shorelines, vegetation and buildings in central Singapore. The [Geofabrik Malaysia, Singapore and Brunei extract](https://download.geofabrik.de/asia/malaysia-singapore-brunei.html) used here has timestamp 2026-12-13 21:20:59 UTC and SHA-256 `ba653d02e6346b450057552ee3b3de6c27dad1bcb8db4aed27ef2d62a27af477`. Local origin is 103.864144° E, 1.291728° N. The extract uses multipolygon relations for the Singapore River, Marina Reservoir and six building footprints. Negative building identifiers denote these relations. Deck profiles and night lighting are part of the model.

Regenerate with `python3 blender/studies/maps/region.py Singapore malaysia-singapore-brunei-latest.osm.pbf`.

## Austin

[Austin.json.gz](Austin.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [downloadable subset](https://github.com/ugubser/f1/blob/godot-ui/blender/studies/maps/Austin.json.gz) covers the circuit, pit lane, bridges, grandstands, service tunnels, kart loop, roads, vegetation and water. The [BBBike Austin extract](https://download.bbbike.org/osm/bbbike/Austin/Austin.osm.pbf) used here was last modified on 2026-12-12 at 17:01:33 UTC with SHA-256 `42804e94761dea1b51bdce6f42f53b401aa3e28970bdf74662110a8d648b4625`. Local origin is 97.639651° W, 30.13176° N.

[Austin-height.npz](Austin-height.npz) contains a 2 m resampling of the public domain USGS 3D Elevation Program bare-earth surface. The [Texas Central B1 survey](https://data.usgs.gov/datacatalog/data/USGS%3A77ae0551-c61e-4979-aedd-d797abdcde0e) was flown in 2017. The input rasters are one-metre NAD83 / UTM 14N (EPSG 26914). Heights in the reduced file are decimetres above the source datum. Subtract 151.19 m for the local scene. The eastern tile takes precedence on the overlap.

| Source | SHA-256 |
| --- | --- |
| [x63 y334](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/TX_Central_B1_2017/TIFF/USGS_one_meter_x63y334_TX_Central_B1_2017.tif) | `1ebe3cc26f2be7833acb4a1fb55cbefebf658df761a54179c3a57a070551b1bc` |
| [x62 y334](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/TX_Central_B1_2017/TIFF/USGS_one_meter_x62y334_TX_Central_B1_2017.tif) | `07b7fed72922afb200ff0e00e402698fb596052cb576ccac7cefd4f9c19667b2` |

As a separate roof-height check, intact chunks from USGS [3097514d3](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/LPC/Projects/USGS_LPC_TX_Central_B1_2017_LAS_2019/laz/USGS_LPC_TX_Central_B1_2017_stratmap17_50cm_3097514d3_LAS_2019.laz) and [3097514d4](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/LPC/Projects/USGS_LPC_TX_Central_B1_2017_LAS_2019/laz/USGS_LPC_TX_Central_B1_2017_stratmap17_50cm_3097514d4_LAS_2019.laz) were projected from EPSG 6343 to the local frame. These were partial point clouds. The ground grid uses both complete DEM tiles. The Blender build only needs the reduced files.

[Austin-relief.json.gz](Austin-relief.json.gz) uses sixteen [Mapzen Terrarium tiles](https://registry.opendata.aws/terrain-tiles/) at zoom 10, columns 232–235 and rows 420–423 for the distant terrain. See [source credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).

```bash
python3 blender/studies/maps/region.py Austin Austin.osm.pbf
python3 blender/studies/maps/heights.py Austin USGS_one_meter_x63y334_TX_Central_B1_2017.tif -2100 -2510 3450 2010 --step 2 --adjacent USGS_one_meter_x62y334_TX_Central_B1_2017.tif
python3 blender/studies/maps/ridges.py Austin 540 -310
```

## Mexico City

[Mexico.json.gz](Mexico.json.gz) is an adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [downloadable subset](https://github.com/ugubser/f1/blob/godot-ui/blender/studies/maps/Mexico.json.gz) covers the park, permanent stands, streets, trees, sports fields, Line 9 and building footprints. The [BBBike Mexico City extract](https://download.bbbike.org/osm/bbbike/MexicoCity/MexicoCity.osm.pbf) used here has HTTP modification time 2026-12-12 16:55:54 UTC and SHA-256 `29e67af6341fb701ee52f3cdf092aed86a4260609dd55947d3f578513767746e`. Local origin is 99.094338° W, 19.406226° N.

[Mexico-height.npz](Mexico-height.npz) contains surface heights resampled onto a two-metre grid, quantized to decimetres. Fuente: INEGI, Modelo digital de elevación de tipo superficie con resolución de 1.5 metros generado a partir de datos de altimetría del relieve. E14A39c3, 2020. See the [catalogue](https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=889463843221), [terms](https://www.inegi.org.mx/contenidos/inegi/doc/terminos_info.pdf) and [source archive](https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/imagen_cartografica/1_10_000/lidar/1_5m/Superficie/889463843221_t.zip), SHA-256 `0ae90e04e6a6e11dbb371e9e66ca8b115f15dd5d12073830f224baafe5f0cbe3`. The 2018 optical surface in Mexico ITRF2008 UTM 14N includes roofs and vegetation. F1 Replay resampled and processed this information. Ground estimation, canopy detection and the outer neighbourhood roof groups are project interpretations. INEGI has no role in their production.

[Mexico-relief.json.gz](Mexico-relief.json.gz) uses sixteen [Mapzen Terrarium tiles](https://registry.opendata.aws/terrain-tiles/) at zoom 10, columns 228–231 and rows 454–457. See the [source credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).

```bash
python3 blender/studies/maps/region.py Mexico MexicoCity.osm.pbf
python3 blender/studies/maps/heights.py Mexico conjunto_de_datos/e14a39c3_ms.tif -1490 -1630 2780 2220 --step 2
python3 blender/studies/maps/ridges.py Mexico 460 490
```

## Interlagos

[Interlagos.json.gz](Interlagos.json.gz) is a local adaptation of © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Source [São Paulo, OpenStreetMap France](https://download.openstreetmap.fr/extracts/south-america/brazil/southeast/sao-paulo-latest.osm.pbf), 11 December 2026, SHA-256 `f9ea05cb5d51dcaaaa4f8cc9586aa5fb62761c576f7d3cee234fe61f25674a4d`. The subset includes the kart circuit, access roads, fences, reservoirs, lake and surrounding buildings. The origin is longitude −46.699905°, latitude −23.703744° in the [Interlagos outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/br-1940.geojson).

[Interlagos-height.npz](Interlagos-height.npz) derives from the [2017 GeoSampa airborne laser survey](https://metadados.geosampa.prefeitura.sp.gov.br/geonetwork/geoprodam/api/records/03944df3-cd3c-4ea1-bbe8-44732d6f8be4), © Prefeitura do Município de São Paulo, Secretaria Municipal de Urbanismo e Licenciamento (SMUL), GEOINFO. See the [City’s data licence](https://prefeitura.sp.gov.br/web/licenciamento/w/licen%C3%A7a-para-uso-de-dados-do-geosampa). The adapted survey, derived ground mesh, roof and canopy data are available under [Creative Commons Attribution ShareAlike 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Retain the source, changes and licence with reuse. The municipal survey and OSM subset are supplied separately.

[paulista.py](paulista.py) defines the sixteen tiles from the [public mirror](https://registry.opendata.aws/pmsp-lidar/). Download each file as `<tile>.laz`, for example [3333-454](https://laz-m3dc-pmsp.s3.sa-east-1.amazonaws.com/MDS_color_3333-454.laz). Install laspy with the lazrs backend and pyproj for this optional step. The script converts SIRGAS 2000 / UTM 23S returns to east and south offsets. It crops 82,122,975 returns. For these sheets the ground includes classes 2 and 20. The script fills gaps, smooths the ground and stores centimetres relative to 740 m on a one-metre grid. The canopy and roof heights are in decimetres above ground at three-metre spacing. The player does not contain point colours or original images.

[Interlagos-relief.json.gz](Interlagos-relief.json.gz) uses [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) on AWS, zoom 10, columns 377–380 and rows 580–582. See the [source credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). The local reducer rejects isolated peaks around the reservoirs. A check against the [Copernicus GLO-30 surface](https://registry.opendata.aws/copernicus-dem/) at 23.73323° S, 46.75742° W and 23.76981° S, 46.65768° W confirmed that both spurious returns above 1,200 m were hundreds of metres too high. Copernicus data were used for comparison only.

```bash
python3 blender/studies/maps/region.py Interlagos sao-paulo-latest.osm.pbf
python3 blender/studies/maps/paulista.py /path/to/sheets
python3 blender/studies/maps/ridges.py Interlagos 250 -230
```

## Las Vegas

[LasVegas.json.gz](LasVegas.json.gz) contains street, land cover, park and building outlines adapted from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) from Geofabrik was retrieved on 14 December 2026. SHA-256 of the PBF is `001c67d968f5f714bedbe2e16aca67078bb7c5d7313be35266457115802acaa0`. Origin −115.161202°, 36.109904°. Local axes point east and south.

[LasVegas-height.npz](LasVegas-height.npz) is a crop of the [USGS one-metre Clark County DEM](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/NV_ClarkCounty_B22/TIFF/USGS_1M_11_x66y400_NV_ClarkCounty_B22.tif), SHA-256 `be3f0600e50ddfb561266e7ae6ef80f64dc61b25edbb4f3737461ae53728b206`. The ground is reprojected from NAD83 UTM zone 11N and stored in decimetres. Subtract 628.28 m when working in the local scene.

[LasVegas-surface.npz](LasVegas-surface.npz) uses [USGS 3DEP NV_ClarkCo_2_B22](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json). The [reducer](strip.py) reads 1,050 EPT nodes in Web Mercator, drops noise classes and accumulates the highest accepted return in two-metre cells. The 21,550,668 accepted points cover about 98.7% of the crop. Use the packed grids for a fixed source. The [USGS data](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits) are public domain. Regenerating the surface needs pyproj and laspy with the lazrs backend.

[LasVegas-relief.json.gz](LasVegas-relief.json.gz) uses [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) on AWS, zoom 10, columns 182–186 and rows 400–403. See the [terrain credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). The ridges are sampled around the centre of the valley view.

```bash
python3 blender/studies/maps/region.py LasVegas nevada-latest.osm.pbf
python3 blender/studies/maps/heights.py LasVegas USGS_1M_11_x66y400_NV_ClarkCounty_B22.tif -1860 -2000 800 740 --step 1
python3 blender/studies/maps/strip.py /path/to/local/clark --download
python3 blender/studies/maps/ridges.py LasVegas -460 -789
```
## Lusail

[Lusail.json.gz](Lusail.json.gz) contains 295 building outlines, four boundary traces, the inside approach to Turn 16, four connecting roads, the kart circuit, land cover, planting and the main access network. The southern extension retains 205 distant building outlines with height tags or floor counts, including Lusail Plaza. Coordinates are in local metres east and south of 51.449681°, 25.489077° on the [F1 Circuits outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/qa-2004.geojson).

Adapted from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [OSM France Qatar extract](https://download.openstreetmap.fr/extracts/asia/qatar-latest.osm.pbf) dated 13 December 2026 has SHA-256 `31fe065de70d618aa311c93ee2d2a1df36b57e94d68b820c014911d92301c841`. Use the full country file to include the skyline. The scene compresses its distance and height after extraction.

[Lusail-relief.json.gz](Lusail-relief.json.gz) uses [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) on AWS, zoom 10, columns 656–659 and rows 435–438. See the [terrain credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).

```bash
python3 blender/studies/maps/region.py Lusail qatar-latest.osm.pbf
python3 blender/studies/maps/ridges.py Lusail 348 -170
```

## Abu Dhabi

[AbuDhabi.json.gz](AbuDhabi.json.gz) retains 630 building outlines, 13 landmark traces, three service lane segments, the north and south short courses, karting roads, barriers, two marina piers, both major coaster paths and the central opening in the Ferrari World roof. Coordinates are metres east and south from 54.605463°, 24.469970° on the [F1 Circuits outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/ae-2009.geojson). Join the coastline to the extraction boundary and select the channel containing the marina. Retain the interior rings so the islands stay dry. The script checks that the channel area is about 6.34 km² and the control line is on land.

Adapted from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [OSM France UAE extract](https://download.openstreetmap.fr/extracts/asia/united_arab_emirates-latest.osm.pbf) dated 13 December 2026 has SHA-256 `5038eec17b1982251072129754267462522935259946e0a8a8a90936ee5a7751`. Use the full file to keep both sides of the channel.

[AbuDhabi-relief.json.gz](AbuDhabi-relief.json.gz) uses [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) on AWS, zoom 10, columns 665–668 and rows 438–441. See the [terrain credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).

```bash
python3 blender/studies/maps/region.py AbuDhabi united_arab_emirates-latest.osm.pbf
python3 blender/studies/maps/ridges.py AbuDhabi 25 -103
```

## Bahrain

[Bahrain.json.gz](Bahrain.json.gz) includes 796 buildings, 19 landmark outlines, 106 barrier fragments and the approaches to the pit lane. Keep the outer circuit and the adjacent kart and drag courses separate. The local origin is 50.510539°, 26.031766° on the [F1 Circuits outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/bh-2002.geojson). Distances are metres east and south.

Adapted from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [OSM France Bahrain extract](https://download.openstreetmap.fr/extracts/asia/bahrain-latest.osm.pbf) dated 13 December 2026 has SHA-256 `0b20e5aee97cc6555d4afab1827ea10b5662e15d39b42d54a05d0d88658ab445`.

[Bahrain-relief.json.gz](Bahrain-relief.json.gz) uses [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) on AWS, zoom 10, columns 654–657 and rows 433–436. See the [terrain credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).

```bash
python3 blender/studies/maps/region.py Bahrain bahrain-latest.osm.pbf
python3 blender/studies/maps/ridges.py Bahrain 380 20
```

## Jeddah

[Jeddah.json.gz](Jeddah.json.gz) retains 825 buildings, nine circuit segments, three pit ways, seven pier polygons, ten landmark outlines, two mosque locations, the central footbridge, streets and the shoreline with its island. Coordinates are metres east and south of 39.105076°, 21.631053°, the origin of the [F1 Circuits outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/sa-2021.geojson). The lagoon, banked corner and arcades are reconstructed in [the local survey](../jeddah_survey.py).

Adapted from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [OSM France extract for Saudi Arabia](https://download.openstreetmap.fr/extracts/asia/saudi_arabia-latest.osm.pbf) dated 9 December 2026 has SHA-256 `c0d828387af3774f0f9746b54334b80458b989b0a7cbf0eb43e4b06b7cd10800`.

[Jeddah-footprints.json.gz](Jeddah-footprints.json.gz) is a separate projection of [Microsoft Global ML Building Footprints](https://github.com/microsoft/GlobalMLBuildingFootprints) under [CDLA Permissive 2.0](CDLA-Permissive-2.0.md). The [13 August 2026 manifest](https://bfppub.blob.core.windows.net/%24web/2026-08-13/dataset-links.csv) lists the [Kingdom of Saudi Arabia tile 122310111](https://bfppub.z5.web.core.windows.net/2026-08-13/global-buildings.geojsonl/RegionName=KingdomofSaudiArabia/quadkey=122310111/part-00138-110f5303-ff85-4c71-a2bf-c6070024fec8.c000.csv.gz), SHA-256 `84a7f7603fe93c8e45c7a3edc89dc623f276739d50036fd793423dc480c52293`. Save it as `buildings.csv.gz`. Of 399,866 records the extractor keeps 5,034 valid exterior rings at least 56 m² in area, with the first vertex in the local crop. Each record pairs its negated one-based source row with a ring rounded to 0.1 m and simplified at 0.65 m. The scene uses 4,274 of these shapes after screening for overlap with one another, the track, dedicated models, mapped buildings, roads and water. Heights are estimates.

[Jeddah-relief.json.gz](Jeddah-relief.json.gz) uses [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) on AWS, zoom 10, columns 621–624 and rows 447–450. See the [terrain credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).

```bash
python3 blender/studies/maps/region.py Jeddah saudi_arabia-latest.osm.pbf
python3 blender/studies/maps/footprints.py buildings.csv.gz
python3 blender/studies/maps/ridges.py Jeddah -139 -743
```

## Imola

[Imola.json.gz](Imola.json.gz) retains 5,298 building outlines, 40 structure parts, 138 barriers, the pit approach, roads, spectator areas, memorials, sports fields, fruit plots and water. Coordinates are metres east and south of longitude 11.716701°, latitude 44.344056° on the [F1 Circuits outline](https://github.com/bacinger/f1-circuits/blob/master/circuits/it-1953.geojson). Adapted database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The 13 December 2026 [OSM France extract](https://download.openstreetmap.fr/extracts/europe/italy/emilia_romagna-latest.osm.pbf) has SHA-256 `4d8425402b032ed58f089e3b3751644cc9e1ce39dc4e03bae77d73d9d440c630`.

[Imola-height.npz](Imola-height.npz) contains derived measurements © Regione Emilia-Romagna under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [romagna.py](romagna.py) reprojects and samples [DTM RER 2022](https://geoportale.regione.emilia-romagna.it/catalogo/dati-cartografici/altimetria/layer-3) at 2 m over the site and 0.5 m across each road section. [DTM RER 2023–24](https://geoportale.regione.emilia-romagna.it/catalogo/dati-cartografici/altimetria/layer-60) fills the missing south-east corner beyond the track. The two signed stripe distances are traces of the [2022 RGB orthophotos](https://geoportale.regione.emilia-romagna.it/catalogo/dati-cartografici/cartografia-di-base/immagini/layer-10) sampled perpendicular to the registered line. Ground, profiles and stripes are stored in centimetres. The [district survey](../imola_survey.py) shifts the ground by −37.70 m, bridges the underpass and adapts the width and verges to the available recordings. The downloaded photographs and service rasters are excluded.

[Imola-relief.json.gz](Imola-relief.json.gz) uses [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) on AWS, zoom 10, columns 543–547 and rows 369–372. See [terrain credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).

Only regenerating the measurement archive requires Rasterio, pyproj, Pillow and the local `tiles` directory below. The regular scene build uses the checked-in measurements. Generate the survey first so that the profiles follow the same race.

```bash
node blender/studies/survey.mjs Imola
python3 blender/studies/maps/region.py Imola emilia_romagna-latest.osm.pbf
python3 blender/studies/maps/ridges.py Imola -232 357
mkdir -p tiles
service=https://servizigis.regione.emilia-romagna.it
wcs='SERVICE=WCS&VERSION=1.0.0&REQUEST=GetCoverage&COVERAGE=1&CRS=EPSG:7791&RESPONSE_CRS=EPSG:7791'
for i in 0 1; do
    x=$((715080 + i * 1240))
    curl -fsSL "$service/wcs/dtmrer2022?$wcs&BBOX=$x,4912480,$((x+1240)),4914080&WIDTH=2480&HEIGHT=3200&FORMAT=GeoTIFF" -o "tiles/ground-$i.tif"
done
curl -fsSL "$service/wcs/dtmrer2023_24?$wcs&BBOX=715080,4912480,717560,4914080&WIDTH=2480&HEIGHT=1600&FORMAT=GeoTIFF" -o tiles/overview.tif
wms='SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&STYLES=&LAYERS=RER2022_RGB&CRS=EPSG:7791'
for y in 4912600 4913100 4913600; do
    for x in 715200 715750 716300 716850; do
        curl -fsSL "$service/wms/rer2022_rgb?$wms&BBOX=$x,$y,$((x+550)),$((y+500))&WIDTH=2750&HEIGHT=2500&FORMAT=image/jpeg" -o "tiles/photo-$x-$y.jpg"
    done
done
python3 blender/studies/maps/romagna.py tiles
python3 blender/studies/land.py Imola
```
