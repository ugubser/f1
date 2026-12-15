"""Measure pit dividers and register the service strips of the Blender scenes."""

from mathutils import Vector
from mathutils.kdtree import KDTree

UP = Vector((0, 0, 1))

# Metres from the fast lane, measured to the marked rectangle where present.
# On an unmarked apron use the free strip between the hatching and equipment.
# Newer scenes (Bahrain, Jeddah, Imola) already specify this on the master.
SERVICE_CENTRES = {
    "abudhabi": 5.02,
    "austin": 6.65,
    "baku": 5.00,
    "barcelona": 5.30,
    "hungaroring": 5.30,
    "interlagos": 6.65,
    "vegas": 5.45,
    "lusail": 4.92,
    "madrid": 5.55,
    "melbourne": 5.55,
    "mexico": 6.55,
    "miami": 5.40,
    "monaco": 3.65,
    "montreal": 5.20,
    "monza": 4.65,  # Allow for the folded air hoses in front of the Palazzina.
    "sepang": 5.85,
    "shanghai": 5.60,
    "silverstone": 6.20,
    "singapore": 5.67,
    "spa": 5.85,
    "spielberg": 6.05,
    "suzuka": 5.50,
    "zandvoort": 5.48,
}

# Stations bounding the usable apron, including 8 m of transition at each
# end. Team assignments move between years. Keep a stop on the measured
# line if the apron has already given way to a wall, tunnel or grass.
SERVICE_EXTENTS = {
    "abudhabi": (294, 605),
    "austin": (380, 663),
    "baku": (208, 546),
    "interlagos": (374, 660),
    "jeddah": (294, 561),
    "vegas": (244, 503),
    "madrid": (134, 607),
    "mexico": (262, 550),
    "miami": (216, 489),
    "monza": (246, 488),
    "sepang": (520, 873),
    "silverstone": (500, 790),
    "spa": (264, 552),
    "spielberg": (300, 623),
    "zandvoort": (237, 455),
}


def service(venue, data):
    first, last = SERVICE_EXTENTS.get(venue, data["service_bounds"])
    distance = data.get("box_distance", SERVICE_CENTRES.get(venue))
    side = data.get("garage_side")
    if side is None:
        side = -1 if data["service_offsets"][0] < 0 else 1
    if not (
        3 <= first
        and first + 16 < last < len(data["pit"]) - 4
        and distance
        and distance > 0
        and side in (-1, 1)
    ):
        raise ValueError(f"Invalid service apron for {venue}")
    return {
        "garage_side": side,
        "service_bounds": [first, last],
        "box_distance": distance,
    }


def plan(point):
    return Vector((point.x, point.y, 0))


def vertex(point):
    return Vector((point[0], -point[2], point[1]))


def closest(p, a, b):
    d = b - a
    t = (p - a).dot(d) / max(d.length_squared, 1e-8)
    return a + d * max(0, min(1, t))


def simplify(points):
    """Follow bends to within 4 cm. Use a single segment on the straights."""
    a, b = points[0], points[-1]
    if len(points) <= 2:
        return points
    error, i = max(
        ((p - closest(p, a, b)).length_squared, k)
        for k, p in enumerate(points[1:-1], 1)
    )
    if error <= 0.04**2:
        return [a, b]
    return simplify(points[: i + 1])[:-1] + simplify(points[i:])


def trace(data, rays):
    """Sample the space between the two roads, ignoring kerbs and overpasses."""
    lap = [vertex(p) - UP * 1.42 for p in data["path"]]
    pit = [vertex(p) for p in data["pit"]]
    tree = KDTree(len(lap))
    for i, p in enumerate(lap):
        tree.insert(plan(p), i)
    tree.balance()

    def wall_at(p):
        _, k, gap = tree.find(plan(p))
        if not 3.8 < gap < 45:
            return None
        a = min(
            (closest(p, lap[k], lap[(k + step) % len(lap)]) for step in (-1, 1)),
            key=lambda x: (x - p).length_squared,
        )
        if abs(p.z - a.z) >= 2.75:
            return None
        obj, pt, normal = rays.cast(a + UP * 0.55, p - a)
        if (
            obj
            and abs(normal.z) < 0.45
            and min((pt - a).length, (pt - p).length) > 1.55
        ):
            return plan(pt)
        return None

    def tip(inside, outside, point):
        # The nose can lie between two adjacent survey stations.
        for _ in range(6):
            probe = (inside + outside) * 0.5
            hit = wall_at(probe)
            if hit is not None and (hit - point).length < 2:
                inside, point = probe, hit
            else:
                outside = probe
        return point

    runs = []
    run = []

    def finish():
        if len(run) >= 4 and (run[-1] - run[0]).length >= 2.5:
            runs.append([[round(p.x, 3), round(-p.y, 3)] for p in simplify(run)])
        run.clear()

    for j, p in enumerate(pit):
        hit = wall_at(p)
        if run and (hit is None or (hit - run[-1]).length > 4.25):
            run.append(tip(pit[j - 1], p, run[-1]))
            finish()
        if hit is not None:
            if not run and j:
                run.append(tip(p, pit[j - 1], hit))
            run.append(hit)
    finish()
    return runs
