"""Fit the road, dunes and polder lakes at Zandvoort to the Dutch AHN."""

from pathlib import Path

import numpy as np
import shapely as shp
from scipy.ndimage import gaussian_filter1d, map_coordinates, median_filter
from scipy.spatial import cKDTree


def smooth(values, sigma):
    return gaussian_filter1d(values, sigma, axis=0, mode="wrap")


def fit_road(samples, offsets, bowl):
    """Robust transverse least squares, preserving the camber of the bowl.

    The scanner also sees kerbs, drains and the occasional car. Use the
    median over adjacent stations and downweight large residuals. Fit a
    plane everywhere except the visibly curved Hugenholtz section.
    """
    y = median_filter(samples.astype(float), (5, 1), mode="wrap")
    plane = np.stack([np.ones_like(offsets), offsets], axis=1)

    def solve(basis):
        weights = np.ones(y.shape)
        for _ in range(4):
            weighted = weights[:, None, :] * basis.T
            coefficients = np.linalg.solve(weighted @ basis, weighted @ y[..., None])[..., 0]
            weights = 1 / (1 + ((y - coefficients @ basis.T) / 0.075) ** 2)
        return coefficients

    flat = solve(plane)
    curved = solve(np.column_stack([plane, offsets**2]))
    coefficients = np.column_stack([flat, np.zeros(len(y))])
    return smooth(coefficients + (curved - coefficients) * bowl[:, None], 5.7)


def pit_road(line, samples, data, bank, dem):
    """Follow the mapped fork until the position channel enters the pit.

    The first nine fixes backtrack north to south on the main straight.
    Rejoin the measured stop at the kink, including the pit exit through
    Tarzan. Both meshes need the same camber while they overlap.
    """
    from reference import service_road
    from margins import normals

    trace = np.array(samples)[:, :2]
    lane = np.array(data["pit"])
    if len(trace) != 347 or len(lane) != 56 or np.linalg.norm(trace[9] - [-30.8, 96.3]) > 1:
        raise ValueError("Recheck the Zandvoort pit entrance and exit")
    launch = line[3915, :2]
    # At the last group of boxes the reported stop folds back eight
    # metres and retraces the same pavement. Keep just one pass.
    path = np.vstack([launch, lane[1:3], trace[12:190], trace[198:-3], line[450, :2]])
    pit = np.array(service_road(path, line, pin_ends=True))
    j = np.arange(len(pit))
    blend = np.clip(np.minimum(j, j[-1] - j) / 11, 0, 1)
    pit[:, :2] += (gaussian_filter1d(pit[:, :2], 2.8, axis=0, mode="nearest") - pit[:, :2]) * blend[:, None]
    xy = pit[:, :2]
    _, k = cKDTree(line[:, :2]).query(xy)
    right = normals(line)[k]
    r = np.einsum("ij,ij->i", xy - line[k, :2], right)
    along = np.einsum("ij,ij->i", xy - line[k, :2], np.column_stack([right[:, 1], -right[:, 0]]))
    height = line[:, 2]
    shared = np.interp(k + along, np.arange(len(line)), height, period=len(line))
    shared += bank[k, 0] * r - 0.029
    measured = gaussian_filter1d(median_filter(dem(xy), size=15), 10)
    # Inside the divider the garages and the working lane are on a
    # common bench. Transfer the crossfall only where the two roads join.
    taper = np.clip(np.maximum((137 - j) / 34, (j - 519) / 35), 0, 1)
    transfer = taper * np.clip((13.4 - r) / 4, 0, 1)
    pit[:, 2] = gaussian_filter1d(measured + transfer * (shared - measured), 1.85, mode="nearest")
    pit_bank = np.column_stack([gaussian_filter1d(bank[k, 0] * transfer, 2), np.zeros(len(k))])
    return pit.round(4), pit_bank.round(6)


class Coast:
    def __init__(self, line, samples, data):
        from margins import normals

        with np.load(Path(__file__).with_name("maps") / "Zandvoort-height.npz") as grid:
            self.origin = grid["origin"]
            self.ground = grid["ground"].astype(float) * 0.01
            self.canopy = grid["canopy"].astype(float) * 0.1
        if len(line) != 4213:
            raise ValueError("Recheck Zandvoort survey stations")
        self.right = normals(line)
        x = np.arange(-4.5, 4.51, 0.5)
        observed = np.stack([self.sample(line[:, :2] + self.right * r) for r in x], axis=1)
        k = np.arange(len(line))
        bowl = np.interp(k, [708, 737, 809, 839], [0, 1, 1, 0])
        z, tilt, curve = fit_road(observed, x, bowl).T
        # Dromo describes a progressive 4.5 to 19 degree section.
        # Avoid extrapolating the steeper middle of the bowl into the
        # kerbs. The final turn is a planar 18 degree bank.
        lower, upper = np.tan(np.deg2rad([4.5, 19.0]))
        cap = np.maximum(0, np.minimum(tilt - lower, upper - tilt) / 13.3)
        curve = smooth(np.clip(curve, 0, cap), 2.2)
        # The near side of the pit fork and a return tunnel interrupt
        # the ground returns. Bridge just these two lateral scans.
        for start, stop in ((3530, 3588), (3899, 3933)):
            t = (k[start:stop] - start) / (stop - start)
            for value in (z, tilt):
                value[start:stop] = value[start] * (1 - t) + value[stop] * t
        z = smooth(z, 2.4)
        tilt = smooth(tilt, 2.65)
        line[:, 2] = np.round(z, 4)
        self.bank = np.column_stack([tilt, curve]).round(6)
        self.pit, self.pit_bank = pit_road(line, samples, data, self.bank, self.sample)
        self.beach = shp.Polygon(data["beach"]).buffer(0)
        # The water's edge is open. Extend the seaward side of the mapped
        # strand beyond both ends of the sand polygons.
        self.shore = np.array(
            [
                (y, shp.intersection(self.beach, shp.LineString([(-2200, y), (900, y)])).bounds[0])
                for y in range(-1330, 2900, 25)
            ]
        )
        self.shore = self.shore[np.isfinite(self.shore[:, 1])]

    def coast(self, y):
        k, x = self.shore.T
        return np.interp(y, k, x + 0.4 * k) - 0.4 * y

    def sample(self, points):
        return map_coordinates(self.ground, (points[:, :2] - self.origin).T[::-1], order=1, mode="nearest")

    def terrain(self, points, h):
        x, y = points.T
        delta = points - self.origin
        room = np.minimum(delta, self.ground.shape[::-1] - delta).min(axis=1)
        weight = np.clip((room - 8) / 115, 0, 1)
        height = self.sample(points)
        h = h * (1 - weight) + height * weight
        # The dry gravel tongue of the Arena extends into the bench
        # of the return leg. Cut the lip back under the gravel.
        lip = np.hypot(x - 143.1, y - 166.9)
        h = np.minimum(h, 2.98 + np.maximum(lip - 13.15, 0) * 0.57)
        # The long trap continues downhill at right angles to its fence.
        # Fit that slope through the part where the two verges meet.
        along = (x - 140.6) * 0.47 - (y - 139.5) * 0.883
        across = (x - 140.6) * 0.883 + (y - 139.5) * 0.47
        outside = np.maximum(abs(along) - 22, abs(across) - 9)
        h = np.minimum(h, 2.27 + 0.10 * across + 0.54 * np.maximum(outside, 0))
        # Keep the North Sea below the beach front, including the distant
        # continuation where the fallback DEM sees the seafront buildings.
        shore = x - self.coast(y)
        h = np.minimum(h, np.maximum(-3.0, shore * 0.042 + np.maximum(shore - 66, 0) * 0.6))
        return h

    def infield(self, cover, line, data):
        course = shp.LineString(line[:, :2])
        beach = self.beach.intersection(shp.box(-2200, -1800, 400, 2530))
        sand = shp.union_all([shp.Polygon(r).buffer(0) for r in data["sand"]])
        brush = shp.union_all([shp.Polygon(r).buffer(0) for r in data["scrub"]])
        cover.add("dune", beach.union(sand.difference(course.buffer(14))).simplify(0.42), 10)
        cover.add("scrub", brush.difference(course.buffer(19)).simplify(0.72), 12)
        links = shp.union_all([shp.LineString(way).buffer(4.9) for way in data["shortcuts"]])
        cover.add("practice", links.difference(course.buffer(8)), 5)
        lot = shp.Polygon(
            [(-50, 116), (146, -326), (167, -286), (144, -106), (90, -60), (3, 84), (45, 184), (-59, 270)]
        )
        # Race-weekend delivery space extends around the back of the
        # Hugenholtz bowl all the way to the support paddock.
        court = shp.Polygon(
            [
                (-83, 278),
                (-68, 208),
                (-13, 79),
                (19, 2),
                (74, -103),
                (137, -139),
                (140, -110),
                (112, -66),
                (52, -6),
                (58, 27),
                (92, 53),
                (55, 73),
                (36, 122),
                (51, 211),
                (43, 291),
                (-21, 306),
            ]
        )
        cover.add("apron", lot.union(court).difference(course.buffer(9)), 8)

    def surface(self, result, line, xy, faces):
        """Give the exposed dunes their local sand, straw and shrub colours."""
        with np.load(Path(__file__).with_name("maps") / "Zandvoort-cover.npz") as grid:
            center = xy[faces].mean(axis=1)
            cover = map_coordinates(grid["cover"], (center - grid["origin"]).T[::-1] / 2, order=0)
        offset = result["surfaces"].index
        field = np.asarray(result["field"])
        permitted = (field < 3) | np.isin(field, [3 + offset(k) for k in ("grass", "meadow", "scrub")])
        distance, station = cKDTree(line[:, :2]).query(center)
        x, y = center.T
        delta = np.einsum("ij,ij->i", center - line[station, :2], self.right[station])
        left, right = [np.asarray(result["margins"][d]["wall"]) for d in (-1, 1)]
        fence = np.where(delta < 0, left[station], right[station])
        permitted &= (distance > fence + 1.1) & ((x > 204) | (y < -420) | (y > 337) | (x < -143))
        result["surfaces"].append("marram")
        for key, i in (("dune", 1), ("marram", 2), ("scrub", 3)):
            field[permitted & (cover == i)] = 3 + offset(key)
        result["field"] = field.tolist()

    def plants(self, rng, line, water):
        """Use the surface model to find clumps, not individual tree meshes."""
        y, x = np.nonzero(self.canopy > 0.78)
        candidates = np.column_stack([x, y]) * 3 + self.origin
        height = self.canopy[y, x]
        east, south = candidates.T
        infield = (east < 281) & (south > -484) & (south < 510) & (east > -196)
        outside = (east > self.coast(south) + 89) & (south > -795) & (south < 531) & (east > -162)
        keep = ~infield & outside & (height < 13.8)
        xy = candidates[keep] + rng.uniform(-1.2, 1.2, (keep.sum(), 2))
        distance = cKDTree(line[:, :2]).query(xy)[0]
        wet = shp.contains_xy(water, *xy.T)
        good = (distance > 16.4) & (distance < 409) & ~wet
        probability = np.interp(distance, [30, 144, 410], [0.73, 0.38, 0.16])
        good &= rng.uniform(size=len(xy)) < probability
        return np.c_[xy, height[keep]][good].round(2).tolist()


def margins(line, data):
    """Follow permanent Armco and individual gravel beds under the race overlay."""
    from margins import cross_sections, fairing

    sections = cross_sections(line, data)
    # Anchor gaps in the mapped perimeter from the 2024 orthophoto. The
    # paddock wall has its own course alongside the measured pit lane.
    # fmt: off
    anchors = {
        -1: [
            (0,14.2),(87,14.3),(209,15.5),(231,17.4),(252,23.4),
            (274,32.6),(294,48),(308,46),(333,36.2),(363,23.5),(404,13.7),
            (455,12.7),(525,12.2),(582,11.3),(611,19),(627,28),(650,30),
            (688,23.1),(721,13.8),(750,11.9),(791,11.4),(826,13.2),
            (882,16.3),(932,18.5),(975,23.3),(1012,20.4),(1080,13.8),
            (1147,11.3),(1210,12),(1289,14.8),(1334,15.1),(1424,14.4),
            (1502,15.2),(1534,20.8),(1590,33.7),(1645,43.8),
            (1700,36),(1745,31.2),(1785,22.7),(1832,11.5),(1908,13.4),
            (1944,20.1),(1959,35.4),(1971,57.6),(1984,52),(2010,40.7),
            (2053,30),(2118,25.9),(2159,27),(2178,37.7),(2191,38.2),
            (2207,29.1),(2251,13.4),(2309,12.8),(2367,24),(2392,26.4),
            (2438,25.3),(2484,17.7),(2552,13.1),(2673,13),(2762,12.1),
            (2868,11.9),(2961,13.4),(3000,17.4),(3013,39.2),(3023,52.4),
            (3042,49.8),(3081,41.8),(3105,32.8),(3136,17.4),(3162,11),
            (3254,10.9),(3337,12.1),(3371,20.1),(3393,34),(3424,33),
            (3470,29.6),(3519,22.3),(3559,15),(3603,10.1),(3690,10.3),
            (3751,10.6),(3848,11),(3911,12.8),(3950,14.1),(4170,13.9)
        ],
        1: [
            (0,11.7),(175,10.1),(215,11.8),(235,17.2),(256,17),
            (278,16.2),(317,12.4),(346,11.7),(387,13.8),(444,13),
            (521,12.4),(582,11.8),(630,10.3),(691,11.6),(738,11.2),
            (780,10.6),(823,10.4),(910,10.2),(997,10.4),(1126,12),
            (1173,16),(1232,16.8),(1304,16.7),(1373,11.4),(1473,11.6),
            (1554,11.3),(1639,11.4),(1748,12.2),(1806,14.4),(1895,15.4),
            (1964,11.4),(2013,10.5),(2104,12.5),(2170,12.2),(2231,12.9),
            (2278,11.8),(2334,11.2),(2382,13.7),(2406,24.6),(2424,39.3),
            (2455,35.8),(2498,31.1),(2555,17.1),(2620,11.8),(2707,11.6),
            (2809,17.1),(2912,16.2),(2998,12),(3014,15.6),(3057,19.2),
            (3093,16.2),(3155,11.7),(3273,11.4),(3344,14.8),(3374,15.1),
            (3412,16.4),(3454,16),(3502,11.5),(3568,9.4),(3684,10.3),
            (3742,11.9),(3832,11.3),(3923,13),(3967,13.4),(4004,14.1),
            (4096,12.5)
        ],
    }
    # fmt: on
    ids = np.arange(len(line))
    for side in (-1, 1):
        sample = sections[side]
        station, value = np.asarray(anchors[side]).T
        wall = np.interp(ids, station, value, period=len(line))
        mapped = np.array(sample["wall"])
        close = (abs(mapped - wall) < 3.65) & (mapped > 9)
        wall[close] = mapped[close]
        wall = fairing(wall, 13, minimum=8.82, sigma=4.4)
        sample["wall"] = wall.round(2).tolist()
        low, high = np.array(sample["gravel"]).T
        # A strong outward racing line often clips the surveyed edge.
        # The plan view distinguishes gravel on the far side of a wall.
        low = np.maximum(smooth(low, 1.72), 7.78)
        high = np.minimum(smooth(high, 1.72), wall - 0.59)
        sample["gravel"] = np.c_[low, np.maximum(low, high)].round(2).tolist()
    left = sections[-1]
    left["course"] = arena_wall(line, left["wall"])
    # A normal can look through two legs of the chicane. Cast instead
    # along the same two segments as Autodrome.at, back from the moved
    # wall to the ten metre hinge and then to the driving line.
    from margins import bent_gravel, normals

    gravel = [shp.Polygon(c).buffer(0) for c in data["traps"]]
    right = normals(line)
    for i, shift in left["course"].items():
        a = line[i, :2]
        width = left["wall"][i]
        end = a - width * right[i] + shift[:2]
        low, high = bent_gravel(a, a - 10 * right[i], end, width, gravel)
        low = max(7.78, low)
        left["gravel"][i] = [round(low, 2), round(max(low, min(width - 0.6, high)), 2)]
    return sections


def arena_wall(line, offsets):
    """Keep the gravel inside the Arena from folding back on itself.

    The centre of curvature moves faster than the left barrier at Hans
    Ernst. Use independent points on the approach and on the return leg.
    """
    from margins import follow_wall, normals

    origin = line[:, :2]
    right = normals(line)
    original = origin - right * np.asarray(offsets)[:, None]
    wall = original.copy()
    wall[[3010, 3021, 3034, 3090, 3117]] = [(171, 168), (149, 177.9), (132.4, 167), (119.6, 142.4), (117.3, 148)]
    for start, end, guide in [
        (2980, 3010, [(195, 158.4)]),
        (3010, 3021, [(158, 174.1)]),
        (3021, 3034, [(143, 179), (139, 179), (136, 175)]),
        (3034, 3090, [(127.8, 157.2), (122, 144.6)]),
        (3090, 3117, [(117.8, 142.6), (117, 145)]),
        (3117, 3146, [(117.8, 154.1)]),
    ]:
        for j, delta in follow_wall(wall, start, end, guide).items():
            wall[j] += delta
    return {i: [*np.round(wall[i] - original[i], 3).tolist(), 0.0] for i in range(2981, 3146)}
