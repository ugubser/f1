"""Autódromo José Carlos Pace. Follow the two sides of the bowl separately."""

from pathlib import Path

import numpy as np
import shapely as shp
from scipy.ndimage import gaussian_filter1d, map_coordinates, median_filter
from scipy.spatial import cKDTree

if __package__:
    from .margins import measured_margins, normals
    from .reference import match_merges, service_road
    from .relief import cut_terraces
else:
    from margins import measured_margins, normals
    from reference import match_merges, service_road
    from relief import cut_terraces


def ease(t):
    t = np.clip(t, 0, 1)
    return t**2 * (3 - 2 * t)


def pit_road(line, samples, elevation):
    """The pit trace begins and ends partway along each white diagonal.

    Span the short reversal during service. The flat garage terrace sits
    above the entry and below the crest, then drops down a separate road
    inside the Senna S. Nearest-track elevations would cut through that road.
    """
    fixes = np.asarray(samples)[:, :2]
    if (
        len(line) != 4236
        or fixes.shape != (618, 2)
        or np.linalg.norm(fixes[237] - [41.75, 107.95]) > 0.2
        or np.linalg.norm(fixes[-1] - [487.75, -10.13]) > 0.3
    ):
        raise ValueError("Recheck the Interlagos pit trace")
    right = normals(line)

    def approach(first, last, a, b):
        k = np.arange(first, last + 1, 3)
        return line[k, :2] - right[k] * np.linspace(a, b, len(k))[:, None]

    points = np.vstack(
        [
            approach(3864, 3909, 0, 3.08),
            fixes[:233],
            fixes[242:],
            approach(948, 993, 3.72, 0),
        ]
    )
    lane = np.array(service_road(points, line, pin_ends=True))
    j = np.arange(len(lane))
    weight = ease(np.minimum(j, j[-1] - j) / 20)
    xy = lane[:, :2]
    xy += (gaussian_filter1d(xy, 3.2, axis=0, mode="nearest") - xy) * weight[:, None]
    # Remove fluctuations in the scan under the roof by using the level
    # concrete from the middle of the apron. Leave the ramp at each end.
    height = elevation(xy)
    blend = ease((j - 359) / 25) * ease((681 - j) / 21)
    height += (np.median(height[409:637]) - height) * blend
    lane[:, 2] = gaussian_filter1d(height, 6.5, mode="nearest")
    return match_merges(line, lane, (j < 149) | (j > len(j) - 200), inner=10, outer=14).round(4)


def camber(line, elevation):
    """Robust median of slopes on three chords, preserving the Turn 1 bank."""
    xy = line[:, :2]
    right = normals(line)
    slopes = []
    for radius in (2.6, 3.3, 4.0):
        delta = radius * right
        slopes.append((elevation(xy + delta) - elevation(xy - delta)) / (2 * radius))
    grade = np.clip(np.median(slopes, axis=0), -0.107, 0.158)
    grade = gaussian_filter1d(grade, 10, mode="wrap")
    k = np.arange(len(line))
    # Only the merges share pavement. Keep the crossfall under the
    # grandstands and both halves of the first downhill S.
    grade *= 1 - ease((k - 694) / 66) * ease((1048 - k) / 55)
    grade *= 1 - ease((k - 3814) / 50) * ease((4032 - k) / 65)
    return np.column_stack([grade, np.zeros(len(k))]).round(6)


# Distances to the front fence, in local metres. The lake, the infield and
# the shed on the Reta Oposta have multiple parallel fences on the map.
PERIMETER = {
    -1: [
        (0, 9.1),
        (80, 9.5),
        (237, 9),
        (285, 8.7),
        (320, 8.9),
        (353, 11),
        (382, 16),
        (413, 15),
        (428, 14),
        (461, 22),
        (478, 25),
        (526, 22),
        (578, 17),
        (617, 12),
        (664, 10.4),
        (695, 11),
        (750, 13),
        (820, 15),
        (910, 15),
        (1020, 15),
        (1185, 17),
        (1300, 19),
        (1340, 21),
        (1385, 14),
        (1410, 11.4),
        (1453, 12.6),
        (1471, 13),
        (1550, 10),
        (1605, 9.4),
        (1674, 10),
        (1773, 11),
        (1818, 17.4),
        (1921, 15),
        (1974, 21),
        (2011, 34),
        (2036, 45),
        (2062, 44),
        (2121, 40),
        (2150, 33),
        (2191, 27),
        (2222, 29),
        (2278, 35),
        (2310, 34),
        (2340, 31),
        (2372, 21),
        (2406, 14),
        (2444, 12.5),
        (2479, 16),
        (2510, 21),
        (2606, 31),
        (2655, 14),
        (2690, 17),
        (2725, 26),
        (2754, 21),
        (2779, 16),
        (2860, 13),
        (2921, 11),
        (2982, 12),
        (3075, 14),
        (3168, 12),
        (3212, 11),
        (3249, 12.4),
        (3311, 13.4),
        (3372, 15.7),
        (3445, 11.2),
        (3536, 10.3),
        (3606, 9.48),
        (3664, 9.6),
        (3730, 10.6),
        (3816, 10),
        (3863, 11.2),
        (3918, 14.8),
        (3956, 8.95),
        (4060, 8.55),
        (4178, 9.05),
    ],
    1: [
        (0, 10),
        (48, 10.6),
        (85, 9.15),
        (229, 9.1),
        (263, 11),
        (298, 19.5),
        (328, 21.6),
        (350, 34),
        (378, 49),
        (412, 43),
        (442, 36),
        (463, 29),
        (492, 30),
        (562, 27),
        (655, 30),
        (719, 24),
        (777, 18),
        (848, 20),
        (949, 16.6),
        (1010, 11.7),
        (1160, 11.7),
        (1272, 10.1),
        (1352, 10.5),
        (1375, 18),
        (1398, 38),
        (1426, 69),
        (1440, 69),
        (1460, 51),
        (1488, 32),
        (1522, 28),
        (1579, 34),
        (1605, 38),
        (1649, 27),
        (1680, 26),
        (1762, 23),
        (1811, 19),
        (1891, 19),
        (1977, 16),
        (2048, 16),
        (2114, 14),
        (2176, 15),
        (2262, 19),
        (2300, 15.8),
        (2334, 17),
        (2368, 22),
        (2434, 20),
        (2480, 20),
        (2513, 17),
        (2574, 14),
        (2630, 11.7),
        (2699, 13),
        (2741, 12),
        (2804, 24),
        (2843, 20),
        (2880, 22),
        (2929, 31),
        (2970, 45),
        (3020, 36),
        (3060, 34),
        (3102, 30),
        (3149, 16),
        (3173, 12),
        (3207, 22),
        (3234, 38),
        (3256, 44),
        (3282, 38),
        (3327, 30),
        (3361, 21),
        (3402, 13),
        (3470, 10.8),
        (3520, 12),
        (3566, 20),
        (3628, 24),
        (3665, 20),
        (3735, 10),
        (3837, 9.4),
        (3883, 12.4),
        (3950, 21.1),
        (4028, 22),
        (4069, 17),
        (4162, 11),
        (4221, 10),
    ],
}


def skyline(rings):
    """Reject isolated spikes in the nearby Terrarium water returns.

    Some pixels above the Guarapiranga and Billings reservoirs exceed
    1,200 m. A 21-sample azimuth median excludes these narrow outliers
    without lowering the actual distant ranges in the other bands.
    """
    rings = np.array(rings)
    z = rings[:, 1:]
    median = median_filter(z, size=(1, 21), mode="wrap")
    reject = (rings[:, :1] < 12500) & (z > median + 85)
    z[reject] = median[reject]
    # Soften the shoulders of the same isolated spikes, not the mountains
    # beyond the city. Two sectors span about three Terrarium texels.
    nearby = rings[:, 0] < 12500
    z[nearby] = np.rint(gaussian_filter1d(z[nearby].astype(float), 2.1, axis=1, mode="wrap"))
    return rings.tolist()


class Interlagos:
    radius = 92

    def __init__(self, line, samples, terrain, data):
        self.line = line
        self.right = normals(line)
        self.data = data
        with np.load(Path(__file__).with_name("maps") / "Interlagos-height.npz") as grid:
            self.origin = grid["origin"]
            self.datum = float(grid["datum"])
            self.ground = grid["ground"] * 0.01
            self.crowns = grid["crowns"] * 0.1
            self.roofs = grid["roofs"] * 0.1
        self.outer = np.array(terrain[2:]).reshape(81, 81) - self.datum
        self.base = np.asarray(terrain[:2])
        z = gaussian_filter1d(self.elevation(line[:, :2]), 6.2, mode="wrap")
        if abs(np.median(z - line[:, 2])) > 1 or np.max(abs(z - line[:, 2])) > 2.2:
            raise ValueError("Check Interlagos terrain datum")
        line[:, 2] = z
        self.bank = camber(line, self.elevation)
        self.pit = pit_road(line, samples, self.elevation)
        self.margins = measured_margins(line, data, PERIMETER, minimum=8.6, smooth=6, match=3.4)
        # At Curva do Sol the mapped fence follows the far side of
        # the slip road. Keep the divider between the two traffic lanes.
        k = np.r_[3964 : len(line), 0:781]
        clearance = cKDTree(self.pit[:, :2]).query(line[k, :2])[0]
        wall = np.asarray(self.margins[-1]["wall"])
        wall[k] = np.minimum(wall[k], clearance - 4.55)
        self.margins[-1]["wall"] = wall.round(2).tolist()

    def elevation(self, xy):
        local = xy - self.origin
        edge = np.minimum(local, self.ground.shape[::-1] - local).min(axis=1)
        nearby = map_coordinates(self.ground, local.T[::-1], order=1, mode="nearest")
        distant = map_coordinates(self.outer, ((xy - self.base) / 64).T[::-1], order=1, mode="nearest")
        return distant + (nearby - distant) * ease(edge / 125)

    def terrain(self, xy, d, i):
        ground = self.elevation(xy)
        across = ((xy - self.line[i, :2]) * self.right[i]).sum(axis=1)
        bed = self.line[i, 2] + np.clip(across, -8.2, 8.2) * self.bank[i, 0] - 0.54
        return bed + (ground - bed) * ease((d - 8.3) / 9)

    def cut_terraces(self, xy, h):
        cut_terraces(self.line, self.margins, self.bank, xy, h)
        # The DEM blends the upper box entry and lower Ferradura shelf.
        # Grade an extra cell below the front edge of the vertical cut.
        # An explicit skirt on the Blender wall closes the back to the pit.
        k = np.arange(2050, 2287)
        wall = np.array(self.margins[-1]["wall"])[k, None]
        face = self.line[k, :2] - self.right[k] * wall
        gap = cKDTree(self.pit[:321, :2]).query(face)[0]
        offset = np.clip(gap - 6.5, 0.66, 5.86)
        base = face - self.right[k] * offset[:, None]
        local = cKDTree(xy).sparse_distance_matrix(cKDTree(base), 5.7, output_type="coo_matrix")
        level = self.line[k, 2] - 8.2 * self.bank[k, 0] - 0.34
        np.minimum.at(h, local.row, level[local.col])

    def infield(self, cover):
        axis = shp.LineString(self.line[:, :2])
        kart = shp.union_all([shp.LineString(c).buffer(3.56) for c in self.data["karting"]])
        cover.add("kart", kart, 3)
        links = shp.union_all([shp.LineString(c).buffer(5.1) for c in self.data["links"]])
        # The old straight crosses the back of the infield above Mergulho.
        old = shp.LineString([(64, -62), (16, -121), (77, -125), (127, -112), (418, -509), (586, -839)])
        cover.add("practice", links.union(old.buffer(6.42)).difference(axis.buffer(9.8)), 5)
        paddock = shp.Polygon(
            [
                (0, -67),
                (102, -90),
                (199, -188),
                (349, -277),
                (394, -212),
                (293, 42),
                (181, 198),
                (212, 231),
                (120, 267),
                (69, 249),
            ]
        )
        cover.add("apron", paddock.difference(axis.buffer(16)), 6)
        cover.add("concrete", shp.LineString(self.pit[:, :2]).buffer(7).difference(axis.buffer(11)), 4)
        fan = shp.Polygon([(616, -461), (683, -419), (564, 25), (504, 7)])
        cover.add("oval", fan.difference(axis.buffer(14)), 8)

    def populate(self, result, cover, coast):
        result["margins"] = self.margins
        result["banking"] = np.vstack([self.bank, np.zeros((len(self.pit), 2))]).tolist()
        result["reservoirs"] = self.data["reservoirs"]
        result["relief"]["rings"] = skyline(result["relief"]["rings"])
        # One dominant crown per six-metre cell. Use the measured return
        # location as well as its height. Discard thin vegetation on roofs.
        heights = self.crowns
        y, x = np.mgrid[: heights.shape[0], : heights.shape[1]]
        best = np.argsort(-heights.ravel(), kind="stable")
        blocks = ((y // 2) * heights.shape[1] + x // 2).ravel()
        best = best[np.unique(blocks[best], return_index=True)[1]]
        xy = np.column_stack([x.ravel()[best], y.ravel()[best]]) * 3 + self.origin
        crown = heights.ravel()[best]
        keep = (crown > 3.6) & (self.roofs.ravel()[best] < 2)
        keep &= cKDTree(self.line[:, :2]).query(xy)[0] > 14
        keep &= cKDTree(self.pit[:, :2]).query(xy)[0] > 8
        keep &= ~shp.contains_xy(coast, *xy.T)
        for key in ["kart", "practice", "apron", "oval"]:
            keep &= ~shp.contains_xy(cover.regions[key].buffer(2), *xy.T)
        result["crowns"] = np.c_[xy[keep], crown[keep]].round(1).tolist()

    def roofline(self, houses, crowns):
        """Estimate missing building heights from a cluster of roof returns.

        A single cell may contain an antenna or neighbouring house. Keep
        mapped heights except the regional 7.2 m fallback, and require
        multiple interior hits. Exclude canopies inside mapped buildings.
        """
        tree = shp.STRtree([shp.Polygon(row[-1]) for row in houses])
        valid = ~np.isin(
            np.arange(len(crowns)),
            tree.query(shp.points(np.array(crowns)[:, :2]), predicate="dwithin", distance=1.35)[0],
        )
        extent = shp.box(*self.origin, *(self.origin + self.ground.shape[::-1]))
        for j in tree.query(extent):
            row = houses[j]
            poly = tree.geometries[j]
            if row[2] != 7.2 or poly.area < 70:
                continue
            # Test only the tightly bounded 3 m cells for this footprint.
            start = np.maximum(0, np.floor((np.array(poly.bounds[:2]) - self.origin) / 3).astype(int))
            end = np.minimum(
                self.roofs.shape[::-1], np.ceil((np.array(poly.bounds[2:]) - self.origin) / 3).astype(int)
            )
            y, x = np.mgrid[start[1] : end[1], start[0] : end[0]]
            inside = shp.contains_xy(poly, x * 3 + self.origin[0], y * 3 + self.origin[1])
            returns = self.roofs[y[inside], x[inside]]
            hits = returns[returns > 2.6]
            if len(hits) >= max(7, 0.59 * len(returns)):
                row[2] = round(float(np.median(hits)), 1)
        return np.array(crowns)[valid].tolist()
