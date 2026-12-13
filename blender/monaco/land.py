"""Prepare a continuous land mesh, carving the road bench and the quays."""

import gzip
import json
import sys
from pathlib import Path

import numpy as np
import shapely as shp
from harbour import check_berths, marina
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.spatial import Delaunay, cKDTree

out = Path(__file__).resolve().parent / "output"
sys.path.insert(0, str(out.parents[1] / "studies"))
from reference import schedule

data = json.loads((out / "survey.json").read_text())
line = np.array(data["line"])
line[:, :2] = gaussian_filter1d(line[:, :2], 2.2, axis=0, mode="wrap")
line[:, 2] = gaussian_filter1d(line[:, 2], 5, mode="wrap")
tree = cKDTree(line[:, :2])
ox, oy, *dem = data["terrain"]
coast = shp.union_all([shp.make_valid(shp.Polygon(np.reshape(p[0], (-1, 2)))) for p in data["water"]])
shp.prepare(coast)


def terrain(points):
    x, y = points.T
    h = map_coordinates(np.reshape(dem, (81, 81)).astype(float), [(y - oy) / 64, (x - ox) / 64], order=1)
    d, i = tree.query(points)
    ref = line[i, 2]
    h = np.maximum(0, h - 4)
    h = np.where((x > -440) & (y > 290) & (y < 744) & (x < 30), 0.1, h)
    h = np.where((x > 163) & (x < 231) & (y > -150) & (y < -70), 17.4, h)
    h = np.where((x > 95) & (y < -45) & (y > -196) & (i > 1090) & (i < 1185), np.minimum(h, ref + 4), h)
    h = np.where((x > -38) & (x < 80) & (y > -57) & (y < 41), 41.2, h)
    # Retain the public DEM on the mountains. In the culvert the 64 m
    # cells bridge the two sides of the ravine and hide the entire chapel.
    gorge = np.clip(1 - np.abs((x + 460) * 0.91 - (y - 278) * 0.59) / 33, 0, 1)
    gorge *= np.clip((x + 596) / 46, 0, 1) * np.clip((290 - y) / 20, 0, 1)
    h = np.where((x < -437) & (y > 145), h - gorge * np.maximum(0, h - 8), h)
    # The Rock falls steeply to the service street. Keep the route and
    # low Port Hercule quays on the seaward side of the retaining wall.
    crest = 822 - (x + 357) * 0.232
    behind = np.clip((y - crest + 23) / 27, 0, 1)
    rock = np.maximum(h, np.clip(51 - (x + 420) * 0.04, 31, 52))
    h = np.where((x > -617) & (x < 91) & (y > 700) & (y < 971), h + (rock - h) * behind, h)
    ramp = np.clip((d - 8) / 42, 0, 1)
    h = ref - 0.28 + np.clip((h - ref) * ramp, -0.78 * np.maximum(0, d - 8), 1.2 * np.maximum(0, d - 8))
    h = np.where(
        (x > 285 - y * 0.2) & (y > 210) | (x > 530) & (y > -450) | (x > 320 + y * 0.45) | (y > 1050) & (x > -190),
        -4,
        h,
    )
    h = np.where(shp.contains_xy(coast, x, y), -3, h)
    return h, d, i


def grid(a, b, c, d, step):
    return np.mgrid[a:b:step, c:d:step].reshape(2, -1).T


near = grid(-550, 300, -270, 820, 3)
near = near[tree.query(near)[0] < 34]
edges = np.concatenate(
    [np.array(p.exterior.coords) for p in shp.get_parts(shp.segmentize(coast, 3)) if p.geom_type == "Polygon"]
)
crest = np.arange(-411, 72, 3.0)
wall = np.vstack([np.c_[crest, 822 - (crest + 357) * 0.232 + k] for k in (-24, -15, 0, 8)])
xy = np.unique(
    np.vstack([near, wall, edges, grid(-890, 700, -655, 1220, 13), grid(-2600, 2400, -2200, 2600, 64)]), axis=0
)
h, d, i = terrain(xy)
h[
    np.isin(xy[:, 0], edges[:, 0])
    & (shp.distance(coast.boundary, shp.points(xy)) < 0.02)
    & (xy[:, 0] < 400)
    & (xy[:, 1] < 930)
] = -0.05
faces = Delaunay(xy).simplices
field = np.where((d < 31) | (h < 5), 0, np.where(h < 95, 1, 2))
result = {
    "line": line.round(4).tolist(),
    "turns": schedule(out, line, data),
    "ground": np.c_[xy, h].round(3).tolist(),
    "faces": faces.tolist(),
    "field": field[faces].max(1).tolist(),
}
houses = []
for idx, (height, f) in enumerate(data["buildings"]):
    poly = shp.Polygon(np.reshape(f, (-1, 2))).buffer(0)
    if poly.geom_type != "Polygon" or poly.area < 25:
        continue
    poly = shp.orient_polygons(poly, exterior_cw=True)
    pts = np.array(poly.exterior.coords)[:-1]
    h, d, i = terrain(pts)
    if poly.distance(shp.LineString(line[:, :2])) < 8.1:
        continue
    houses.append([idx, round(float(np.median(h)), 2), height, round(float(d.min())), pts.tolist()])
result["houses"] = houses


def hinterland():
    """Keep the urban backdrop across Beausoleil and the Rock.

    Use the compact regional survey only beyond the existing façade study.
    Sample heights on both sides of each sloping site; the Blender modeller
    extends the buttress to the *actual triangulated* hillside at each corner.
    """
    folder = out.parents[1] / "studies" / "maps"
    with gzip.open(folder / "Monaco.json.gz") as source:
        region = json.load(source)
    occupied = shp.union_all([shp.Polygon(r) for _, _, _, _, r in houses])
    shp.prepare(occupied)
    road = shp.LineString(line[:, :2]).buffer(85)
    shore = shp.box(-510, 245, 390, 788)
    avoid = shp.union_all([road, shore, shp.box(-606, 816, -472, 957)])
    shp.prepare(avoid)
    sites = []
    for fid, height, r in region["buildings"]:
        p = shp.Polygon(r)
        if not p.is_valid or p.area < 49 or shp.intersects(occupied, p) or shp.intersects(avoid, p):
            continue
        p = shp.orient_polygons(p.simplify(1.2), exterior_cw=True)
        r = list(p.exterior.coords)[:-1]
        x, y = p.centroid.coords[0]
        if (x > 270 and y > 70) or (y > 980 and x > -170):
            continue
        sites.append([fid, min(height, 176), r])
    canopy = []
    for _, ring in region["land"]:
        area = shp.Polygon(ring)
        x0, y0, x1, y1 = area.bounds
        p = grid(x0, x1, y0, y1, 26)
        p = p[shp.contains_xy(area, *p.T)]
        p = p[~shp.intersects(avoid, shp.points(p)) & ~shp.intersects(occupied, shp.points(p))]
        canopy.extend(p.round(2).tolist())
    print(len(sites), "background footprints and", len(canopy), "woodland samples")
    return sites, canopy


result["backdrop"], result["woodland"] = hinterland()
result["sloops"] = marina(line, coast)
print(check_berths(line), "clear moorings,", len(result["sloops"]), "sailing yachts")
pts = np.reshape(data["trees"], (-1, 2))
h, d, i = terrain(pts)
result["trees"] = np.c_[pts, h][(d > 11) & (h >= 0)].round(2).tolist()
(out / "land.json").write_text(json.dumps(result, separators=(",", ":")))
print(len(houses), "buildings,", len(faces), "triangles")
