"""Interpolate the local terrain, coastline, building bases and street elevations."""

import json
from pathlib import Path

import numpy as np
import shapely as shp
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree, Delaunay


def prepare(source):
    key = source.parent.name
    data = json.loads(source.read_text())
    line = np.array(data["line"])
    line[:, :2] = gaussian_filter1d(line[:, :2], 2.4, axis=0, mode="wrap")
    line[:, 2] = gaussian_filter1d(line[:, 2], 6, mode="wrap")
    tree = cKDTree(line[:, :2])
    ox, oy, *dem = data["terrain"]

    def elevation(p):
        return map_coordinates(
            np.reshape(dem, (81, 81)).astype(float),
            [(p[:, 1] - oy) / 64, (p[:, 0] - ox) / 64],
            order=1,
            mode="nearest",
        )

    datum = np.median(elevation(line) - line[:, 2])
    coast = shp.union_all(
        [
            shp.make_valid(shp.Polygon(np.reshape(p[0], (-1, 2)), [np.reshape(r, (-1, 2)) for r in p[1:]]))
            for p in data["water"]
        ]
    )
    shp.prepare(coast)

    def terrain(points):
        x, y = points.T
        d, i = tree.query(points)
        ref = line[i, 2]
        h = np.maximum(0.1, elevation(points) - datum)
        if key in ("Miami", "Singapore"):
            h = np.clip(h, 0, 2)
        if key == "Baku":
            h = np.where(y > 130 - x * 0.43, np.minimum(h, 2), h)
        h = (
            ref
            - 0.26
            + np.clip(
                (h - ref) * np.clip((d - 11) / 100, 0, 1),
                -0.3 * np.maximum(0, d - 11),
                0.32 * np.maximum(0, d - 11),
            )
        )
        water = shp.contains_xy(coast, x, y)
        if key == "Singapore":
            water |= (y > 450) & (x > -960) & (x < -305) & (y < 890)
        if key == "Baku":
            water |= (y > np.maximum(360 - 0.42 * x, 210 - 0.64 * x)) & (x > -1430)
        if key != "LasVegas":
            h = np.where(water, -3.5, h)
        return h, d, i

    x, y = line[:, :2].min(0).astype(int)
    X, Y = line[:, :2].max(0).astype(int)

    def grid(pad, step):
        return np.mgrid[x - pad : X + pad : step, y - pad : Y + pad : step].reshape(2, -1).T

    near = grid(55, 4)
    near = near[tree.query(near)[0] < 39]
    edges = [
        np.array(p.exterior.coords)
        for p in shp.get_parts(shp.segmentize(coast, 4))
        if p.geom_type == "Polygon"
    ]
    xy = np.unique(np.vstack([near, grid(400, 17), grid(2100, 85), *edges]), axis=0)
    h, d, i = terrain(xy)
    faces = Delaunay(xy).simplices
    field = np.where(d < 20, 0, np.where(d < 150, 1, 2))
    result = dict(
        line=line.round(4).tolist(),
        ground=np.c_[xy, h].round(3).tolist(),
        faces=faces[:, ::-1].tolist(),
        field=field[faces].max(1).tolist(),
    )
    center = shp.LineString(line[:, :2])
    houses = []
    for idx, (height, f) in enumerate(data["buildings"]):
        if key == "Miami" and idx in (0, 1):
            continue
        poly = shp.Polygon(np.reshape(f, (-1, 2))).buffer(0)
        if poly.geom_type != "Polygon" or poly.area < 32 or poly.distance(center) < 10:
            continue
        poly = shp.orient_polygons(poly, exterior_cw=True)
        pts = np.array(poly.exterior.coords)[:-1]
        h, d, i = terrain(pts)
        houses.append([idx, round(float(np.median(h)), 2), height, round(float(d.min())), pts.tolist()])
    result["houses"] = houses
    pts = np.reshape(data["trees"], (-1, 2))
    h, d, i = terrain(pts)
    result["trees"] = np.c_[pts, h][(d > 14) & (h >= 0)].round(2).tolist()
    result["roads"] = []
    for width, f in data["roads"]:
        route = shp.segmentize(shp.LineString(np.reshape(f, (-1, 2))), 7)
        pts = np.array(route.coords)
        h, d, i = terrain(pts)
        result["roads"].append([width, np.c_[pts, h, d].round(2).tolist()])
    (source.parent / "land.json").write_text(json.dumps(result, separators=(",", ":")))
    print(key, len(houses), "buildings,", len(faces), "triangles")


for src in Path(__file__).resolve().parent.glob("output/*/survey.json"):
    prepare(src)
