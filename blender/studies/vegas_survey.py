"""Las Vegas, November 2024. Clark County ground, towers and street openings."""

from pathlib import Path

import numpy as np
import shapely as shp
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d, map_coordinates, median_filter
from scipy.spatial import cKDTree

if __package__:
    from .margins import normals, passing
    from .reference import match_merges, service_road
else:
    from margins import normals, passing
    from reference import match_merges, service_road


def pit_road(line, samples):
    """The first trace reverses 25 m when timing switches to the pit channel."""
    if (
        len(line) != 6155
        or len(samples) != 286
        or np.linalg.norm(np.array(samples[16][:2]) - [-244.4, 197.2]) > 0.5
    ):
        raise ValueError("Recheck the Harmon pit fork")
    r = normals(line)
    points = [
        line[k] - np.r_[r[k] * w, 0] for k, w in [(5879, 0), (5900, 0.34), (5919, 2.8), (5942, 7.37), (5960, 9.93)]
    ]
    # Hold the fast lane across the dwell at the first garage. Blend the
    # pit exit onto the inside of T2 after the divider ends.
    points.extend(samples[16:93])
    points.extend(samples[113:280])
    points.extend([line[399] - np.r_[r[399] * 1.05, 0], line[416]])
    path = np.asarray(service_road(points, line, pin_ends=True))
    return match_merges(line, path, np.r_[0:139, len(path) - 119 : len(path)], inner=8, outer=12.5)


# Distances left and right from the recorded racing line to the concrete.
# The double yellow divider on Koval is NOT the centre of the usable width.
WIDTHS = [
    (0, 6.4, 8.7),
    (62, 6.46, 8.8),
    (156, 6.85, 8.09),
    (208, 9.38, 5.3),
    (237, 10.53, 4.48),
    (258, 8.68, 6.05),
    (282, 5.8, 17.2),
    (306, 4.93, 24.9),
    (334, 4.7, 17.62),
    (373, 5.32, 9.86),
    (417, 7.09, 6.21),
    (476, 8.51, 4.81),
    (510, 5.23, 7.61),
    (548, 4.69, 8.96),
    (583, 6.41, 6.42),
    (621, 9.16, 4.18),
    (649, 8.74, 4.4),
    (687, 8.8, 4.21),
    (727, 5.05, 8.91),
    (792, 4.6, 9.69),
    (921, 5.45, 8.59),
    (1080, 6.11, 8.1),
    (1181, 5.71, 8.41),
    (1454, 4.65, 9.51),
    (1504, 5.67, 9.06),
    (1525, 9.41, 7.67),
    (1545, 17.54, 4.57),
    (1578, 8.59, 5.7),
    (1631, 4.68, 8.4),
    (1720, 5.08, 7.6),
    (1802, 7.05, 5.71),
    (1868, 8.55, 4.31),
    (1959, 9.34, 4.12),
    (1994, 7.6, 5.4),
    (2026, 4.27, 12.29),
    (2051, 5.22, 11.1),
    (2083, 9.16, 4.65),
    (2113, 9.38, 4.41),
    (2147, 8.3, 4.29),
    (2177, 8.9, 4.21),
    (2207, 4.33, 13.88),
    (2241, 5.78, 8.83),
    (2281, 8.71, 4.86),
    (2398, 9.53, 4.64),
    (2555, 9.09, 4.49),
    (2637, 9.73, 4.22),
    (2692, 7.8, 5.47),
    (2798, 4.92, 8.49),
    (2926, 5.21, 8.77),
    (3027, 5.05, 9.75),
    (3115, 8.27, 7.94),
    (3165, 11.91, 5.65),
    (3192, 4.7, 18.25),
    (3222, 5.78, 10.44),
    (3279, 10.76, 4.48),
    (3384, 10.05, 5.51),
    (3506, 8.87, 6.42),
    (3675, 8.04, 7.29),
    (3880, 6.79, 8.78),
    (3967, 5.7, 10.14),
    (4043, 5.52, 10.12),
    (4153, 6.12, 9.37),
    (4271, 7.86, 8.17),
    (4377, 8.73, 9.82),
    (4497, 10.35, 7.79),
    (4583, 11.53, 6.2),
    (4725, 11.47, 5.53),
    (4842, 10.66, 5.9),
    (4954, 10.52, 5.76),
    (5026, 11.36, 5.43),
    (5086, 11.81, 5.41),
    (5124, 5.4, 15.3),
    (5149, 4.69, 13.09),
    (5172, 5.93, 9.63),
    (5196, 9.56, 4.19),
    (5222, 9.25, 4.27),
    (5253, 4.31, 9.99),
    (5295, 4.93, 9.45),
    (5406, 9.23, 5.89),
    (5641, 10.73, 4.91),
    (5806, 10.85, 5.66),
    (5904, 10.43, 5.34),
    (5952, 6.58, 8.77),
    (6014, 7.46, 12.19),
    (6060, 5.32, 12.04),
    (6106, 4.51, 10.14),
    (6155, 6.4, 8.7),
]


def margins(line, pit):
    keys = np.array(WIDTHS)
    width = PchipInterpolator(keys[:, 0], keys[:, 1:])(np.arange(len(line)))
    stations = np.r_[5942:6155, 0:307]
    points = line[stations, :2]
    tree = cKDTree(pit[:, :2])
    normal = normals(line)[stations]
    a = width[stations, 0]
    for _ in range(4):
        a -= np.maximum(0, 3.36 - tree.query(points - normal * a[:, None])[0])
    if a.min() < 3.96:
        raise ValueError("Check the Strip pit separator")
    width[stations, 0] = a
    return width.round(3)


def fade(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


class Strip:
    datum = 628.28
    radius = 43

    def __init__(self, line, samples, data):
        self.line = line
        self.pit = pit_road(line, samples)
        self.wall = margins(line, self.pit)
        folder = Path(__file__).with_name("maps")
        with np.load(folder / "LasVegas-height.npz") as grid:
            self.origin = grid["origin"]
            self.ground = grid["decimetres"] * 0.1 - self.datum
        with np.load(folder / "LasVegas-surface.npz") as grid:
            self.offset = grid["origin"]
            self.step = int(grid["step"])
            self.tops = grid["decimetres"] * 0.1 - self.datum
        self.avenues = [p for w, p in data["roads"] if w >= 9]
        xy = line[:, :2]
        r = normals(line)
        a = xy - r * self.wall[:, :1]
        b = xy + r * self.wall[:, 1:]
        self.corridor = shp.union_all(
            [
                shp.Polygon(np.vstack([a, a[:1], b[:1], b[::-1]])).buffer(0).buffer(1.67, quad_segs=3),
                shp.LineString(self.pit[:, :2]).buffer(12.9, quad_segs=3),
            ]
        )
        shp.prepare(self.corridor)
        # The lidar predates Grand Prix Plaza and parts of the Sphere
        # service roads. Infer crossfall only along pre-existing streets.
        dh = self.elevation(xy + 3 * r) - self.elevation(xy - 3 * r)
        support = np.zeros(len(line))
        for start, stop in [(736, 1508), (2270, 3150), (3250, 5093), (5301, 5869)]:
            support[start:stop] = 1
        s = gaussian_filter1d(median_filter(dh / 6, 21) * support, 10)
        self.bank = np.c_[np.clip(s, -0.036, 0.036), np.zeros(len(s))].round(5)

    def elevation(self, xy):
        return map_coordinates(self.ground, (xy - self.origin).T[::-1], order=1, mode="nearest")

    def terrain(self, xy, d, i):
        base = self.elevation(xy)
        edge = self.line[i, 2] - 0.64
        # Fill the former vacant lot. Today's paddock sits on a level pad
        # up to four metres above the ground in the county survey.
        x, y = xy.T
        fill = fade((x + 263) / 54) * fade((164 - x) / 53) * fade((y + 252) / 97) * fade((233 - y) / 81)
        base += fill * np.maximum(5.67 - base, 0)
        return edge + (base - edge) * fade((d - 13.4) / 14.6)

    def infield(self, cover):
        roads = cover.regions["street"]
        cover.add("paving", shp.LineString(self.line[:, :2]).buffer(29, quad_segs=3), 12)
        plaza = shp.Polygon([(-198, 151), (-241, -182), (94, -189), (134, -91), (-95, 159)])
        cover.add("apron", plaza, 10)
        cover.add(
            "park",
            shp.Polygon([(-177, -136), (-96, -115), (-88, -22), (-171, -48)]).difference(roads),
            7,
        )

    def setback(self, poly):
        if poly.intersects(self.corridor):
            poly = poly.difference(self.corridor).simplify(0.28)
            if poly.geom_type == "MultiPolygon":
                poly = max(poly.geoms, key=lambda p: p.area)
        return poly

    def populate(self, result, cover, coast):
        result["avenues"] = self.avenues
        result["towers"] = self.towers()
        result["margins"] = {str(k): {"wall": w.tolist()} for k, w in zip((-1, 1), self.wall.T)}
        result["passing_limits"] = passing(self.wall).ravel().tolist()
        result["banking"] = np.vstack([self.bank, np.zeros((len(self.pit), 2))]).tolist()

    def roofs(self, houses):
        # Take the lower roof for a sprawling casino. Taller wings are
        # separate footprints, measured on the upper returns below.
        for house in houses:
            _key, base, _height, _, ring = house
            poly = shp.Polygon(ring).buffer(-1.6)
            if poly.is_empty:
                continue
            x, y, X, Y = np.rint((np.array(poly.bounds) - np.tile(self.offset, 2)) / self.step).astype(int)
            y, x = max(y, 0), max(x, 0)
            if y >= Y or x >= X:
                continue
            block = self.tops[y : Y + 1, x : X + 1]
            row, col = np.nonzero(block > base + 2)
            xx = (x + col + 0.5) * self.step + self.offset[0]
            yy = (y + row + 0.5) * self.step + self.offset[1]
            z = block[row, col][shp.contains_xy(poly, xx, yy)] - base
            if len(z) > 16:
                q = np.percentile(z, 32 if poly.area > 5800 else 59)
                house[2] = round(float(np.clip(q, 3.0, 205.0)), 1)

    def towers(self):
        """Separate the wings of a resort from its long low casino podium.

        Most hotels here have a Y, arc or cross plan above the retail floor.
        Keep the surveyed silhouettes. Fill short gaps from reflective roofs
        before tracing the edge and simplifying stair steps in the lidar.
        """
        from scipy.ndimage import binary_closing, find_objects, label

        ys, xs = np.indices(self.tops.shape, dtype=float)
        query = np.c_[xs.ravel(), ys.ravel()] * self.step + self.offset + self.step * 0.5
        height = self.tops - self.elevation(query).reshape(self.tops.shape)
        results = []
        for threshold in (35, 71, 114):
            high = height > threshold
            parts, _n = label(binary_closing(high, iterations=2))
            for j, (r, c) in enumerate(find_objects(parts), 1):
                use = parts[r, c] == j
                if np.count_nonzero(use) < 98:
                    continue
                xy = self.offset + np.array([c.start, r.start]) * self.step
                # Dissolve one horizontal run of adjacent two-metre cells
                # at a time. Each run is a rectangle, including end cells.
                rows, x = np.nonzero(np.diff(np.pad(use, ((0, 0), (1, 1))), axis=1))
                y = rows[::2] * self.step + xy[1]
                x = x * self.step + xy[0]
                outline = shp.union_all(shp.box(x[::2], y, x[1::2], y + self.step))
                polygon = shp.orient_polygons(outline.simplify(3.23), exterior_cw=True)
                if polygon.geom_type != "Polygon" or polygon.area < 333:
                    continue
                a, b = polygon.centroid.coords[0]
                if not (-1770 < a < 825 and -2010 < b < 730):
                    continue
                # Bespoke structures are built from their own reference
                # drawings. The wheel has sparse returns above the cabins.
                if (
                    np.hypot(a + 77, b + 1262) < 110
                    or -695 < a < -566
                    and -1002 < b < -733
                    or -1034 < a < -940
                    and -342 < b < -128
                    and polygon.area < 1500
                ):
                    continue
                z = self.tops[r, c][use & high[r, c]]
                ground = float(self.elevation(np.array([[a, b]]))[0])
                top = float(np.percentile(z, 58))
                if threshold > 35:
                    # Add only a distinct higher stage to a broad shared
                    # podium. Identical outlines would cause depth shimmer.
                    lower = [q for q in results if q[0] < threshold and q[2].intersects(polygon)]
                    if (
                        not lower
                        or any(
                            q[1] >= top - 3 and q[2].intersection(polygon).area > polygon.area * 0.8 for q in lower
                        )
                        or all(q[1] >= top - 10 or q[2].area < polygon.area * 1.18 for q in lower)
                    ):
                        continue
                if top < ground + threshold - 3 or polygon.distance(self.corridor) < 1.6:
                    continue
                results.append((threshold, top, polygon))
        return [
            [level, round(top, 2), np.round(poly.exterior.coords[:-1], 2).tolist()] for level, top, poly in results
        ]
