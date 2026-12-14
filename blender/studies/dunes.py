"""Zandvoort infield grandstands, dune track and coastal approach."""

from math import sin, pi

import studio as s
import autodrome as track
import zeekant
from pitgebouw import TINT, U, blue, coal, enamel, flag, magenta, navy, orange, red, slate, steel, wrap
from trackside import Z, footing


def bleachers(v, name, start, end, rows, height, tint, *, deck=1.67, rise=0.408, sign=None):
    """Open temporary steelwork. The rear wraps face the return leg of the track."""
    a, b = (s.pt(*p, height) for p in (start, end))
    u = s.unit(b - a)
    front = (a + b) / 2
    length = (a - b).length
    c, u, n = v.stand(
        name, 0, -1, 0, length, rows, deck=deck, rise=rise, banner=sign, occupancy=0.966, footprint=(front, u)
    )
    depth = rows * 0.84
    rear = c + n * (depth + 0.04)
    h = deck + rows * rise + 0.87
    count = max(2, round(length / 5.26))
    bases = []
    for j in range(count + 1):
        base = rear + u * length * (j / count - 0.5)
        foot = base.copy()
        foot.z = v.floor(base) - 0.13
        bases.append(foot)
        s.rod(foot, base + Z * h, 0.072, steel, 5)
        if j == count:
            continue
        if j % 2 == 0:
            flag(base + Z * (h - 0.09), U, TINT if j % 6 else (orange,) * 3, 0.83)
        step = length / count
        for k in range(max(1, int(h / 2.85))):
            x = base + Z * (k * 2.85)
            delta = u * step
            s.rod(x, x + delta, 0.063, steel, 5)
            s.rod(x + delta * (k % 2), x + Z * 2.85 + delta * (1 - k % 2), 0.046, steel, 5)
    footing(s.flush(name + " · back stays"), "stand stays", bases)
    if tint:
        p = rear + n * 0.134 + Z * (0.62 + h / 2)
        s.box(p, length, 0.105, h - 1.13, tint, u)
        for j in range(count):
            middle = (j + 0.5) / count - 0.5
            colors = (magenta, orange, blue, navy, red)
            for i in range(3):
                z = 0.26 * sin(13 * middle + i) + 0.098
                s.box(
                    p + u * (middle * length) + n * 0.072 + Z * (h * z - i * 0.43),
                    length / count,
                    0.03,
                    0.36,
                    colors[i],
                    u,
                )
        if length > 38:
            for side in (-1, 1):
                s.label(
                    name.upper(),
                    p + n * 0.133 + u * (side * length * 0.317) - Z * 1.73,
                    -u,
                    min(1.92, length * 0.019),
                    enamel,
                )
        s.flush(name + " · event wrap")


def arena(v, staff):
    """Grandstands flank both sides of the straight and close around the chicane."""
    s.group("04   /   The Arena and the lake stands")
    # Each front is measured separately. The open aisles widen around
    # the outer arc, as seen from the infield screen.
    for name, a, b, count, h, tint in [
        ("Arena out", (104, 286), (79, 119), 30, 2.99, wrap),
        ("Arena West", (80.2, 117), (85.1, 106.8), 22, 3.38, navy),
        ("Arena North 1", (86.8, 104.3), (97.4, 92.4), 24, 3.61, wrap),
        ("Arena North 2", (99.1, 91), (116, 83.4), 26, 3.76, wrap),
        ("Arena North 3", (118.3, 82.6), (145, 82), 26, 3.91, navy),
        ("Arena North 4", (148.1, 82.9), (178, 96.1), 18, 3.84, wrap),
        ("Arena in", (183, 99), (200, 110), 14, 3.68, blue),
        ("Eastside Club", (222, 91), (291, 66), 26, 4.81, wrap),
        ("Eastside", (359, 102), (241, 145), 29, 5.42, blue),
        ("Eastside 3", (238, 146), (151, 192), 29, 4.35, wrap),
        ("Eastside 4", (446, 79), (361, 101), 25, 5.27, blue),
        ("Arena Straight", (139, 239), (146, 285), 26, 2.25, wrap),
        ("Arena exit", (146.9, 288), (154.6, 326), 21, 2.21, navy),
        ("Hairpin", (578, 137), (662, 123), 25, 4.7, wrap),
    ]:
        bleachers(v, name, a, b, count, h, tint, sign="time" if name.startswith("Arena") else "event")
    zeekant.pavilion(v, staff)
    # The white tent at the exit from the infield hairpin.
    for x, y, w, d, h in [(699, 108, 30, 10, 4.22)]:
        p = s.pt(x, y)
        p.z = v.floor(p)
        v.tent(p, w, d, s.unit(s.pt(1, -0.147)), h)
    s.flush("Arena · hospitality tents")
    # Road-level LED wall in the middle of the bowl.
    tower(v, s.pt(141.7, 191.23), s.unit(s.pt(0.99, 0.18)), 12.87, 11.34)
    tower(v, s.pt(419, 31.16), s.unit(s.pt(-0.26, 1)), 11.26, 9.3)
    tower(v, s.pt(559, 143.88), s.unit(s.pt(0.23, -1)), 10.4, 9.84)
    tower(v, v.road.roadside(318, -1, 7.18), s.unit(s.pt(0.47, 0.88)), 17.23, 5.27)


def tower(v, pos, u, width, height):
    """Braced rear projection tower with video panels facing both terraces."""
    c = pos.copy()
    c.z = v.floor(c)
    n = s.left(u)
    bases = []
    v.exclude(c, u, width, 3.9)
    s.box(c + Z * 0.71, 4.26, 3.32, 2.21, slate, u)
    for i in range(4):

        def leg(j):
            return c + u * (0.83 if j % 4 in (1, 2) else -0.83) + n * (0.83 if j % 4 in (2, 3) else -0.83)

        a, b = leg(i), leg(i + 1)
        foot = a.copy()
        foot.z = v.floor(a) - 0.11
        bases.append(foot)
        s.rod(foot, a + Z * (height + 1.55), 0.099, coal, 5)
        for k in range(round(height / 1.45)):
            p = a + Z * (k * 1.45)
            q = b + Z * (k * 1.45)
            s.rod(p, q, 0.058, coal, 5)
            s.rod(p, q + Z * 1.45, 0.047, steel, 5)
            s.rod(q, p + Z * 1.45, 0.047, steel, 5)
    h = width * 0.5625
    screen = c + Z * (height + h * 0.5)
    s.box(screen, width, 0.94, h, coal, u)
    for d in (-1, 1):
        v.graphics.panel(screen - n * (d * 0.49), u * d, width - 0.34, h - 0.34, "video")
    footing(s.flush("Grand Prix · rear projection"), "display towers", bases)


def fence_signs(r, first, last, side, tile, height):
    """Upper hoardings follow the catch fence rather than the racing line.

    Along Tarzan the outer fence is up to twice as long as the inner line.
    Repeat each sign by physical distance and snap the ends to mesh seams.
    """

    def point(i, top):
        return r.roadside(i, side, 0.038, 1.06 + top * height)

    i = first
    while i < last:
        j = i + 1
        while j < last and (point(j, 0) - point(i, 0)).length < 4.19 * height:
            j += 1
        if (point(last, 0) - point(j, 0)).length < 1.9 * height:
            j = last
        run = list(range(i, j + 1))[::-side]
        for k, (a, b) in enumerate(zip(run, run[1:])):
            r.graphics.quad(
                [point(a, 0), point(b, 0), point(b, 1), point(a, 1)], tile, k / (j - i), (k + 1) / (j - i)
            )
        i = j


def floor_panel(r, begin, end, side, tile, offset, width):
    """A UV strip following the bank and the local white line."""
    for k in range(begin, end):
        a, b = (k, k + 1) if side < 0 else (k + 1, k)

        def point(i, y):
            return r.at(i, side * (r.limit(i, side) + offset + y), 0.04)

        start = (a - begin if side < 0 else end - a) / (end - begin)
        r.graphics.quad(
            [point(a, 0), point(b, 0), point(b, width), point(a, width)], tile, start, start + 1 / (end - begin)
        )


def paint(v):
    r = v.road
    s.group("02   /   Dutch Grand Prix")
    # Turquoise apron in the Hugenholtz bowl, then the painted cut
    # below the Hunserug. Longitudinal breaks are visible on the onboard.
    torq = s.mat("Paint · sea green", "008e73", grain=4)
    cyan = s.mat("Paint · cyan", "1596d2", grain=4)
    green = s.mat("Paint · watch green", "006530", grain=4)
    for j in range(6):
        k = 729 + 14 * j
        r.stripes(k, k + 14, 1, 2.96, cyan if j % 2 else torq, 0.05, 0.023)
        floor_panel(r, k, k + 14, 1, "energy", 0.19, 2.71)
    track.stripes(r, -1, [(829, 0, 0), (874, 1.69, 2.2), (911, 2.84, 3.06), (944, 0, 0)], (cyan, torq))
    track.stripes(
        r, -1, [(2353, 0, 0), (2373, 1.47, 6.2), (2422, 1.61, 7.11), (2472, 1, 5.11), (2499, 0, 0)], (None, s.navy)
    )
    floor_panel(r, 2394, 2428, -1, "sea", 1.94, 6.49)
    track.stripes(r, -1, [(2991, 0, 0), (3009, 1.08, 6), (3021, 1.51, 7.28), (3033, 0, 0)], (None, navy))
    floor_panel(r, 3008, 3023, -1, "exchange", 1.52, 5.29)
    track.stripes(
        r,
        1,
        [(3343, 0, 0), (3377, 1.2, 5.11), (3419, 1.32, 6.67), (3458, 1.44, 6.84), (3491, 0, 0)],
        (None, green),
    )
    floor_panel(r, 3409, 3437, 1, "time", 1.74, 5.83)
    r.stripes(3174, 3205, 1, 1.16, red, 0.18, 0.053)
    r.stripes(3205, 3219, 1, 1.16, enamel, 0.18, 0.053)
    s.flush("Runoff · sea green, blue and Dutch red")
    track.barrier_paint(
        r, [(1993, 2113, -1), (592, 634, 1), (3082, 3119, 1), (3164, 3200, -1)], (blue, navy), length=5
    )
    for first, last, side, tile, height in [
        (251, 369, -1, "zero", 2.46),
        (693, 878, 1, "energy", 2.15),
        (1572, 1674, -1, "tyre", 1.86),
        (2118, 2203, -1, "depot", 1.97),
        (2397, 2492, -1, "sea", 1.74),
        (3663, 3733, 1, "zero", 2.32),
    ]:
        fence_signs(r, first, last, side, tile, height)
    # Seven spans across the dunes and the Arena exit.
    for station, board, width in [
        (492, "sales", 1.88),
        (969, "energy", 1.66),
        (1457, "tyre", 1.8),
        (1856, "tyre", 1.83),
        (2358, "depot", 1.67),
        (2743, "air", 1.88),
        (3255, "time", 1.9),
    ]:
        vwidth = width if station != 3255 else 2.21
        v.bridge(station, board, vwidth, 6.29)


def thickets(v, leaves):
    """Crouching, wind-pruned crowns. Multi-stem plants meet the bank at one root."""
    from park import foliage
    from trackside import instance

    shapes = []
    for k in range(4):
        tops = []
        for j in range(6):
            u = s.az(j * 2.4 + k * 0.94)
            p = u * (5.1 if j else 0) + Z * s.uniform(3.6, 6.44)
            s.rod(-Z * 0.31, p, 0.31, s.bark, 5, 0.066)
            tops.append((p, s.uniform(1.73, 2.6), u))
        shapes.append(foliage("Dune_" + str(k), leaves, tops))
    # Onboard, the vegetation is a continuous low silhouette from the
    # Scheivlak exit, interrupted by paths and the cut at Masters.
    for first, last, side, min_d, max_d, spacing, h in [
        (304, 351, -1, 18, 34, 4, 3.7),
        (451, 545, -1, 13, 34, 4, 3.5),
        (574, 651, -1, 14, 26, 4, 3.26),
        (981, 1097, -1, 13, 26, 4, 2.3),
        (1142, 1196, -1, 4, 13, 3, 2.8),
        (1337, 1408, 1, 13, 24, 3, 1.84),
        (1497, 1540, 1, 13, 20, 3, 2.45),
        (1593, 1693, -1, 24, 40, 4, 2.4),
        (1718, 1923, -1, 8, 29, 3, 3.77),
        (1704, 1800, 1, 10, 18, 3, 3.57),
        (1821, 1972, 1, 8, 26, 3, 3.46),
        (1988, 2096, -1, 9, 25, 3, 3.42),
        (2011, 2169, 1, 8, 21, 3, 3.73),
        (2180, 2271, -1, 13, 24, 3, 4.17),
        (2357, 2496, 1, 6, 22, 4, 3.77),
        (2516, 2602, -1, 9, 18, 3, 3.63),
        (3400, 3464, -1, 24, 32, 4, 3.05),
        (3488, 3522, 1, 11, 26, 3, 2.83),
        (3661, 3836, 1, 13, 32, 3, 4.12),
    ]:
        for j in range(first, last, spacing):
            for d in range(min_d, max_d, 4):
                p = v.road.roadside(j + s.rng.randrange(-2, 2), side, d + s.uniform(-1.9, 1.8))
                if v.occupied(p, 1.95) or not v.road.outside(p, 4.4):
                    continue
                p.z = v.floor(p) - 0.11
                if p.z < 2.4:
                    continue
                obj = instance(s.choice(shapes), p, s.az(s.uniform(0, 2 * pi)), h * s.uniform(0.07, 0.119))
                obj["motion"] = "Gum"
                footing(obj, "plantings")


def hardstanding(v, i, lift):
    """Two red recovery booms on the narrow service shelf at Scheivlak."""
    from trackside import instance

    p = v.road.roadside(i, 1, 3.96)
    u = s.heading(i, 3)
    n = s.left(u)
    feet = []
    for side in (-1, 1):
        for edge in (-1, 1):
            q = p + side * u * 5.19 + edge * n * 1.81
            q.z = v.floor(q) - 0.09
            feet.append(q)
    p.z = max(q.z for q in feet) + 0.17
    base = min(q.z for q in feet) - 0.12
    s.box(p - Z * ((p.z - base) / 2), 10.73, 3.83, p.z - base, slate, u)
    ob = footing(s.flush("Service shelf"), "recovery pads", feet)
    ob["support_layer"] = "crane pads"
    footing(instance(lift, p, u), "recovery cranes", layer="crane pads")
    v.exclude(p, u, 11, 4.4)


def beach_grass():
    """Fan of folded marram leaves with a few upright seed heads."""
    pigments = [
        s.mat("Beach grass", color) for color in ("626336", "888543", "aea260", "9f8b4c", "655c39", "c2ae73")
    ]
    blades = []
    for j in range(4):

        def clump():
            for k in range(35):
                spread = s.az(s.uniform(0, 2 * pi))
                v = s.left(spread) * s.uniform(0.016, 0.031)
                out = s.uniform(0.1, 0.39)
                a = spread * s.uniform(0.014, 0.193) - 0.11 * Z
                b = a + spread * (0.37 * out) + Z * s.uniform(0.24, 0.39)
                tip = b + out * spread + Z * (0.4 - 0.81 * out) + 0.12 * s.X
                color = s.choice(pigments[:4])
                s.poly([a - v, a + v, b + 0.68 * v, b - 0.68 * v], color)
                s.poly([b - 0.68 * v, b + 0.68 * v, tip], color)
                if k % 7 == 0:
                    root = a * 0.84
                    p = root + Z * s.uniform(0.59, 0.84) + s.X * 0.17
                    s.poly([root - v * 0.42, root + v * 0.42, p], pigments[4])
                    s.poly([p - v * 0.54, p + v * 0.54, p + Z * 0.16 + s.X * 0.036], pigments[-1])

        blades.append(s.prototype(clump))
        blades[-1].name = f"Static_marram_{j}"
    return blades


def vegetation(v):
    from park import Park, broadleaf, reuse
    from trackside import instance

    s.group("06   /   Duindoorn, marram and the lakes")
    wood = Park(v, broadleaf)
    # The ridges are low and wind pruned. Taller crowns are largely
    # confined to the sheltered lakes, Gerlach and the edge of town.
    for x, y, height in sorted(s.data["clumps"], key=lambda p: -p[2]):
        p = s.pt(x, y)
        if height >= 3.2:
            wood.plant(p, min(12.8, height * 1.06), minimum=3.68)
        elif v.road.outside(p, 1.7) and not v.occupied(p, 1.48):
            p.z = v.floor(p) - 0.046
            reuse(
                wood.bush[s.choice(["shrub_02", "shrub_03"])],
                p,
                s.az(s.uniform(0, 2 * pi)),
                min(2.52, height * 1.24),
            )
    for x, y, _ in s.data["trees"]:
        wood.plant(s.pt(x, y), s.uniform(4.6, 9.4), minimum=4.42)
    # The pocket below the final banking, and the two narrow bands of
    # vegetation between Tarzan, the crest and the first dune hollow.
    for x, y, w, d, h, count in [
        (-42, 353, 32, 36, 6.54, 147),
        (-66, 321, 11, 42, 5.8, 69),
        (11, 396, 41, 14, 5.7, 112),
        (173, -70, 24, 28, 3.48, 72),
        (213, -151, 24, 59, 5.68, 120),
        (256, -133, 43, 52, 5.89, 111),
        (217, -253, 16, 32, 4.97, 69),
        (278, -375, 32, 48, 6.41, 87),
        (106, -479, 52, 29, 3.96, 106),
        (-130, -356, 51, 29, 5.37, 76),
    ]:
        for j in range(count):
            wood.plant(s.pt(x + s.uniform(-w, w), y + s.uniform(-d, d)), h * s.uniform(0.72, 1.16), minimum=3.22)
    # Leave the upper dune crests in the western and eastern sectors
    # open. The lowest layer here is individual fans of straw and leaves.
    thickets(v, wood.gums[0].materials[-1])
    grass = beach_grass()
    for first, last, side, depth in [
        (251, 408, -1, 13),
        (548, 709, -1, 11),
        (817, 948, -1, 7),
        (1014, 1272, -1, 23),
        (1298, 1551, -1, 18),
        (1345, 1602, 1, 11),
        (1537, 1943, -1, 16),
        (1659, 1844, 1, 9),
        (1858, 1948, 1, 7),
        (1960, 2294, -1, 7),
        (2136, 2314, 1, 5),
        (2349, 2670, -1, 6),
        (2386, 2540, 1, 13),
        (3361, 3545, -1, 12),
        (3596, 3926, -1, 9),
        (3701, 3862, 1, 9),
    ]:
        for j in range(first, last, 3):
            for _ in range(s.rng.randrange(1, 6)):
                k = j + s.rng.randrange(-2, 3)
                off = s.uniform(1.09, depth)
                p = v.road.roadside(k, side, off)
                if v.occupied(p, 0.51) or not v.road.outside(p, 0.98):
                    continue
                p.z = v.floor(p) - 0.045
                if p.z < 1.41:
                    continue
                ob = instance(s.choice(grass), p, s.az(s.uniform(0, 2 * pi)), s.uniform(0.51, 1.37))
                footing(ob, "plantings")


def duneside(v):
    """Standing spectators use independent points on the irregular crests."""
    from copy import copy

    # One spectator per mesh here. A rigid six-seat row would float on
    # one end or cut the dune on the other, even along the same contour.
    fans = copy(v.crowd)
    fans.COUNT = 1
    fans.rows = {}
    s.group("05   /   Spectators on the crests")
    for first, last, side, setback, rows in [
        (279, 368, -1, 6.28, 4),
        (401, 439, -1, 4.2, 2),
        (566, 600, -1, 5.8, 2),
        (962, 1051, 1, 4.21, 2),
        (1415, 1460, -1, 4.81, 3),
        (1536, 1595, -1, 4.14, 2),
        (1899, 1944, -1, 7.2, 3),
        (2157, 2190, -1, 6.72, 2),
        (3373, 3513, -1, 5.47, 6),
    ]:
        for j in range(first, last):
            u = s.heading(j) * -side
            if j % 18 == 0:
                p = v.road.roadside(j, side, setback + rows + 1.6)
                if v.road.outside(p, 1) and not v.occupied(p, 1.57):
                    p.z = v.floor(p) - 0.058
                    flag(p, U, TINT if j % 36 else (orange,) * 3, 1.22)
            if j % 32 in (0, 1):
                continue
            for row in range(rows):
                if s.rng.random() > 0.89:
                    continue
                p = v.road.roadside(j, side, setback + row * 1.11 + s.uniform(-0.09, 0.09)) + u * s.uniform(
                    -0.21, 0.21
                )
                if not v.road.outside(p, 1.5) or v.occupied(p, 0.62):
                    continue
                p.z = v.floor(p) - 0.038
                if p.z > 1.41:
                    fans.row(p, u, 0.59, 0.95, True, "terrain")
    s.flush("Crest flagpoles")


def support(v, staff):
    s.group("05   /   Recovery and television")
    kit = track.equipment(
        v,
        staff.staff,
        [
            (229, -1),
            (294, -1),
            (407, -1),
            (554, -1),
            (711, 1),
            (813, 1),
            (933, -1),
            (1094, 1),
            (1251, 1),
            (1401, -1),
            (1582, -1),
            (1632, 1),
            (1784, -1),
            (1932, -1),
            (2043, 1),
            (2125, -1),
            (2261, -1),
            (2392, 1),
            (2542, 1),
            (2697, -1),
            (2954, 1),
            (3035, -1),
            (3184, 1),
            (3301, 1),
            (3391, -1),
            (3539, 1),
            (3677, 1),
            (3893, -1),
        ],
        [
            (274, -1),
            (406, -1),
            (698, -1),
            (888, 1),
            (1260, 1),
            (1531, 1),
            (1698, 1),
            (1979, -1),
            (2148, 1),
            (2412, -1),
            (2906, -1),
            (3033, -1),
            (3244, -1),
            (3458, -1),
            (3671, -1),
        ],
        [
            (441, -1, 6.8),
            (691, 1, 6.9),
            (1130, 1, 7.5),
            (1252, 1, 7.62),
            (1923, 1, 6.35),
            (2008, -1, 8.1),
            (2251, -1, 7.2),
            (2409, 1, 8.91),
            (2931, 1, 6.91),
            (3490, 1, 6.32),
            (3743, 1, 6.44),
        ],
    )
    # Dutch mobile cranes have a red-orange telescopic boom. Their
    # silhouettes mark the two sides of the crest on the onboard.
    kit.yellow = red
    lift = s.prototype(kit.lift)
    lift.name = "Static_orange_crane"
    for station in (1653, 1671):
        hardstanding(v, station, lift)
    for i, d in [
        (266, -1),
        (580, -1),
        (859, -1),
        (1236, 1),
        (1249, 1),
        (1927, -1),
        (2029, 1),
        (2172, -1),
        (2440, 1),
        (2998, -1),
        (3386, -1),
        (3622, 1),
        (3870, 1),
    ]:
        for j in (i, i + 4, i - 4, i + 9, i - 10):
            for off in (5.7, 8.6, 12.5, 16.4):
                p = v.road.roadside(j, d, off)
                if kit.place(lift, p, s.heading(j) * d, 10.32, 3.72):
                    break
            else:
                continue
            break
    return kit


def build(v, staff):
    from architecture import city

    paint(v)
    arena(v, staff)
    support(v, staff)
    s.group("07   /   Zandvoort aan Zee")
    zeekant.boulevard(v)
    zeekant.campsite(v)
    duneside(v)
    vegetation(v)
    s.group("07   /   Zandvoort aan Zee")
    city(v, omit=(52473177, 906789793, *zeekant.BLOCKS))
    s.bpy.data.orphans_purge(do_recursive=True)
