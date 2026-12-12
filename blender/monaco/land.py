"""Prepare a continuous land mesh, carving the road bench and the quays."""

import json
from pathlib import Path
import numpy as np
import shapely as shp
from scipy.ndimage import map_coordinates, gaussian_filter1d
from scipy.spatial import cKDTree, Delaunay

out = Path(__file__).resolve().parent / "output"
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
    ramp = np.clip((d - 8) / 42, 0, 1)
    h = ref - 0.28 + np.clip((h - ref) * ramp, -0.78 * np.maximum(0, d - 8), 1.2 * np.maximum(0, d - 8))
    h = np.where(
        (x > 285 - y * 0.2) & (y > 210)
        | (x > 530) & (y > -450)
        | (x > 320 + y * 0.45)
        | (y > 1050) & (x > -190),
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
xy = np.unique(
    np.vstack([near, edges, grid(-890, 700, -655, 1220, 13), grid(-2600, 2400, -2200, 2600, 64)]), axis=0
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
result = dict(
    line=line.round(4).tolist(),
    ground=np.c_[xy, h].round(3).tolist(),
    faces=faces.tolist(),
    field=field[faces].max(1).tolist(),
)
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
pts = np.reshape(data["trees"], (-1, 2))
h, d, i = terrain(pts)
result["trees"] = np.c_[pts, h][(d > 11) & (h >= 0)].round(2).tolist()
(out / "land.json").write_text(json.dumps(result, separators=(",", ":")))
print(len(houses), "buildings,", len(faces), "triangles")
