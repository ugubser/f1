"""Temporary Flamingo road deck, permanent crossings and race floodlights."""

from math import ceil

import autodrome as track
import studio as s
from trackside import Z, footing


def graded(a, b, width, depth, material):
    # Preserve both endpoint elevations on ramps and escalators.
    dy = s.left(s.unit(b - a)) * (width * 0.5)
    outline = [a - dy, b - dy, b + dy, a + dy]
    s.solid([p - Z * (depth * 0.5) for p in outline], [p + Z * (depth * 0.5) for p in outline], material)


# West to east across Koval. The two-lane 2024 bridge has much shorter
# kerb returns than the four-lane bridge from the inaugural event.
def flamingo(v):
    s.group("04a  /   Flamingo Road over Koval")
    r = v.road
    u = s.az(0.025)
    f = s.left(u)
    centre = r.at(1114, 0, 7.56)
    feet = []
    width = 9.52
    for i in range(-14, 14):
        x = i * 9.5
        a = centre + u * x
        b = a + u * 9.5
        for q in [a, b]:
            foot = q.copy()
            q.z = max(v.floor(foot) + 0.42, centre.z - max(abs((q - centre).dot(u)) - 33, 0) * 0.071)
        graded(a - Z * 0.6, b - Z * 0.6, width, 1.19, s.steel)
        graded(a, b, width, 0.09, s.meshblack)
        for d in [-1, 1]:
            for y, tint, w in [(0.12, s.gold, 0.129), (4.1, s.white, 0.16)]:
                offset = f * (y * d) + Z * 0.064
                graded(a + offset, b + offset, w, 0.032, tint)
            off = f * 4.6 * d + Z * 0.69
            graded(a + off, b + off, 0.34, 1.33, s.concrete)
            for z in (1.35, 2.15):
                s.rod(a + off + Z * z, b + off + Z * z, 0.075, s.iron, 5)
            s.rod(a + off, a + off + Z * 2.15, 0.11, s.iron, 6)
            if 1 < abs(i) < 12:
                p = a + f * (3.61 * d)
                bottom = p.copy()
                bottom.z = v.floor(bottom) - 0.13
                if p.z > bottom.z:
                    s.rod(bottom, p, 0.53, s.steel, 8)
                    s.box(bottom + Z * 0.32, 2.04, 1.88, 0.79, s.concrete, u)
                    feet.append(bottom)
        if -4 <= i <= 4:
            for j in [2.4, 7.1]:
                s.box(a + u * j - Z * 1.24, 1.58, 0.32, 0.118, s.tube, u)
    footing(s.flush("Two lanes · modular steel deck"), "Flamingo bridge supports", feet)
    for side in (-1, 1):
        p = centre + f * (side * 4.88) + Z * 0.29
        s.box(p, 36, 0.23, 2.66, s.meshblack, u)
        v.graphics.panel(p + f * (side * 0.128), -side * u, 35.97, 2.62, "battery", 3)
    for x in [-60, 45, 78]:
        p = centre + u * x - f * 1.97 - Z * max(abs(x) - 33, 0) * 0.071
        s.box(p + Z * 0.58, 4.67, 1.89, 0.83, s.white if x > 0 else s.slate, u)
        s.box(p + Z * 1.17, 2.46, 1.68, 0.68, s.nightglass, u)
        for y in [-0.79, 0.79]:
            for t in [-1.57, 1.57]:
                q = p + f * y + u * t + Z * 0.38
                s.rod(q - f * 0.17, q + f * 0.17, 0.34, s.black, 8)
            s.box(p + f * y + u * 2.38 + Z * 0.74, 0.07, 0.24, 0.14, s.pearl, u)
    s.flush("Flamingo street traffic and sign faces")


def boulevard(v, k, left, right, sign, depth=5.3, hotel=False):
    """A roof, safety screens and access escalators on each end of the deck."""
    r = v.road
    u = r.right[k]
    f = s.left(u)
    p = r.at(k, (right - left) / 2, 6.12)
    length = left + right
    name = "Venetian" if hotel else "Boulevard"
    shell = s.ivory if hotel else s.slate
    s.box(p, length, depth, 0.75, shell, u)
    s.box(p + Z * 0.37, length, depth + 0.18, 0.21, s.concrete, u)
    feet = []
    for d in (-1, 1):
        for t in [-1, 1]:
            off = d * (length * 0.5 - 4.1) if t < 0 else d * (length * 0.5 - 13.5)
            if abs(off + (right - left) * 0.5) < r.barrier(k, d) + 2:
                continue
            q = p + u * off
            foot = q.copy()
            foot.z = v.floor(q) - 0.13
            feet.append(foot)
            s.rod(foot, q, 0.89, s.concrete, 10)
            s.box(q - Z * 0.68, 1.68, depth, 0.68, s.ivory, u)
        q = p + u * (d * (length * 0.5 - 2.41))
        tower = q + f * (depth * 0.58 + 1.66)
        base = tower.copy()
        base.z = v.floor(tower) - 0.12
        feet.append(base)
        s.box((tower + base) * 0.5 + Z * 1.96, 4.46, 4.57, tower.z - base.z + 3.91, s.nightglass, u)
        s.box(tower + Z * 4, 4.7, 4.9, 0.3, shell, u)
        for x in (-2.13, 0, 2.13):
            a = base + u * x - f * 2.29
            s.rod(a, a + Z * (tower.z - base.z + 4.08), 0.064, s.steel, 5)
        for step in [-1, 1]:
            a = q + f * (step * (depth * 0.5 - 0.12)) + Z * 0.35
            b = a + f * (18.3 * step)
            b.z = v.floor(b) - 0.09
            feet.append(b)
            graded(a, b, 3.46, 0.56, s.steel)
            for t in [-1.68, 0, 1.68]:
                dy = u * t + Z * 0.98
                s.rod(a + dy, b + dy, 0.078, s.pearl if t == 0 else s.chrome, 5)
                s.panel(a + u * t, b + u * t, 0.94, s.nightglass)
    footing(s.flush(f"{name} · deck {k}"), "Boulevard crossings", feet)
    for d in (-1, 1):
        c = p + f * (depth * 0.5 * d)
        s.box(c + Z * 1.93, length, 0.097, 2.91, s.nightglass, u)
        s.box(c + Z * 3.29, length + 0.23, 0.31, 0.21, shell, u)
        s.box(c + Z * 0.053, length, 0.22, 0.091, s.gold if hotel else s.ice, u)
        for j in range(ceil(length / 2.2) + 1):
            q = c + u * length * (j / ceil(length / 2.2) - 0.5)
            s.box(q + Z * 1.86, 0.133, 0.22, 3.16, shell, u)
        a = c + f * (d * 0.19) + Z * 0.99
        v.graphics.panel(a, -u * d, length * 0.93, 2.4, sign, round(length / 11.8))
    if hotel:
        s.box(p + Z * 3.45, length, depth + 0.97, 0.35, s.ivory, u)
        for j in range(0, round(length), 7):
            q = p + u * (j - length * 0.5 + 1) + Z * 3.67
            s.box(q, 0.58, depth + 1.2, 0.18, s.gold, u)
    s.flush(f"{name} · bronze mullions and privacy screens {k}")


def crossings(v):
    s.group("04b  /   Pedestrian crossings")
    for k, a, b, tile in [
        (2519, 39, 37, "volcan"),
        (3096, 52, 36, "strip"),
        (3496, 45, 46, "depot"),
        (4377, 48, 45, "sales"),
        (4503, 39, 56, "zero"),
        (5054, 44, 50, "city"),
        (5228, 38, 37, "sea"),
    ]:
        boulevard(v, k, a, b, tile, hotel=k in (3096, 3496))
    # Track-specific box trusses and temporary access from the zone gates.
    for k, side, tile in [
        (83, 1, "zero"),
        (206, 1, "zero"),
        (472, 1, "globe"),
        (1383, -1, "depot"),
        (1468, -1, "depot"),
        (2012, 1, "exchange"),
        (2835, 1, "sales"),
        (5338, 1, "air"),
        (5923, 1, "time"),
    ]:
        track.gantry(v, k, tile, side, tip=6.8, height=5.92, depth=1.43)
    for k, tile in [
        (693, "bull"),
        (1022, "battery"),
        (1730, "mobile"),
        (1892, "mobile"),
        (2119, "energy"),
        (5814, "time"),
    ]:
        v.bridge(k, tile, width=4.37, clearance=5.97, repeat=2)
    # Braking boards are mounted on top of the barriers.
    for turn, d in [(275, 1), (1544, -1), (2030, 1), (2200, 1), (3192, 1), (5129, 1)]:
        for dx, tile in [(150, "distance"), (100, "hundred"), (50, "fifty")]:
            k = turn - dx
            p = v.road.roadside(k, d, -0.22, 2.74)
            u = v.road.right[k]
            s.box(p, 1.07, 0.145, 0.89, s.black, u)
            s.box(p + u * d * 0.37 - Z * 0.31, 0.083, 0.098, 1.4, s.steel, u)
            v.graphics.panel(p - s.left(u) * 0.076, u, 1.05, 0.87, tile)
    s.flush("Overhead distances and braking references")


# The primary lighting rail changes sides at the street intersections.
RUNS = [
    (0, 341, 1),
    (343, 632, 1),
    (623, 722, -1),
    (731, 1104, -1),
    (1125, 1545, -1),
    (1547, 1804, -1),
    (1805, 2042, 1),
    (2043, 2232, 1),
    (2224, 2508, -1),
    (2529, 2823, -1),
    (2824, 3084, 1),
    (3105, 3204, 1),
    (3211, 3486, 1),
    (3507, 3904, 1),
    (3914, 4365, 1),
    (4389, 4492, -1),
    (4517, 5041, 1),
    (5064, 5217, 1),
    (5241, 5640, 1),
    (5643, 5911, -1),
    (5913, 6155, 1),
]


def floodlights(v):
    s.group("04c  /   Night race · pole trusses")
    r = v.road
    fixtures = 0
    for a, b, d in RUNS:
        feet = []
        count = round((b - a) / 3.31)
        prev = None
        for i in range(count + 1):
            k = round(a + i * (b - a) / count)
            q = r.roadside(k, d, -1.18, 9.81)
            g = r.right[k % s.N]
            f = s.left(g)
            if prev is not None:
                p, side = prev
                for dx, z in [(-0.234, 0.23), (0.234, 0.23), (0, -0.18)]:
                    s.rod(p + Z * z + side * dx, q + Z * z + g * dx, 0.047, s.steel, 5)
                for sign in (-1, 1):
                    half = p.lerp(q, 0.5) - Z * 0.18
                    s.rod(p + side * 0.234 * sign + Z * 0.23, half, 0.038, s.steel, 4)
                    s.rod(half, q + g * 0.234 * sign + Z * 0.23, 0.033, s.steel, 4)
            prev = q, g
            if i % 8 == 0 or i == count:
                top = q + g * (2.1 * d) + Z * 0.32
                foot = top.copy()
                foot.z = v.floor(foot) - 0.13
                feet.append(foot)
                s.box(foot + Z * 0.66, 0.85, 0.74, 1.35, s.concrete, f)
                s.rod(foot, top, 0.135, s.steel, 7, 0.093)
                s.rod(top, q + Z * 0.21, 0.094, s.steel, 6)
                s.rod(top - Z * 2.42, q - Z * 0.1, 0.071, s.iron, 5)
                s.rod(foot + Z * 0.17, top + g * 0.1, 0.025, s.black, 4)
                v.exclude(foot, f, 0.91, 0.93)
            if i == count:
                continue
            fixtures += 1
            s.box(q - Z * 0.38, 0.66, 0.94, 0.18, s.meshblack, f)
            for t in [-1, 1]:
                c = q - Z * 0.59 + g * (t * 0.233)
                s.poly(
                    [
                        c + f * x + g * y + Z * (-0.25 * x + d * 0.34 * y)
                        for x, y in [(-0.322, -0.19), (-0.322, 0.19), (0.322, 0.19), (0.322, -0.19)]
                    ],
                    s.tube,
                )
        footing(s.flush(f"Floodlight bank {a}"), "light columns", feet)
    s.scene["floodlights"] = fixtures
    for k in range(0, s.N, 20):
        light = s.light("Koval · floodlight pool", r.at(k, 0, 8.73), 3870, 13.2, (0.94, 0.954, 1))
        light.data.shape = "RECTANGLE"
        light.data.size_y = 18
    for row in s.data["pit"][94:538:19]:
        s.light("Pit lane · apron lighting", s.pt(*row) + Z * 7.6, 3310, 13, (0.97, 0.96, 1))
