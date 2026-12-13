"""Mogyoród · the valley, driving school, chicane and spectator hills."""

import gzip
import json
from itertools import pairwise

import autodrome as track
import studio as s
from hillside import banks, base, towers
from supergold import (
    U,
    V,
    anthracite,
    at,
    blue,
    cloth,
    concrete,
    glass,
    grass,
    oxide,
    red,
    seam,
    shadow,
    sky,
    white,
)
from trackside import Z, footing

with gzip.open(s.root / "maps" / "Hungaroring.json.gz") as f:
    data = json.load(f)

navy = s.mat("Timing and barriers · navy", "172942", 0.46)
cobalt = s.mat("Timing and barriers · azure", "254eac", 0.55)
orange = s.mat("Supporters · orange", "f76013")
black = s.mat("Cladding · near black", "1d1d20", 0.39, 0.17)


def edge(id, start, end):
    pts = next(points for key, points in data["stands"] if key == id)
    return pts[start], pts[end]


def trim(guide, gap=1.1):
    a, b = (s.pt(*p) for p in guide)
    u = s.unit(b - a)
    a += u * gap
    b -= u * gap
    return (a.x, -a.y), (b.x, -b.y)


def halls(v):
    """Use the front edges of the spectator blocks, following the natural tiers."""
    s.group("06   /   The spectator hills")
    for name, key, a, b, rows, parts, ad in [
        ("Gold · upper straight", 1412550387, 3, 0, 14, 2, "tyre"),
        ("Gold · lower straight", 658606806, 1, 2, 13, 2, "tyre"),
        ("Gold · braking zone", 230979487, 0, 1, 20, 3, "bridge"),
        ("Chicane · west", 231059801, 0, 1, 15, 2, "zero"),
        ("Chicane · east", 231059800, 1, 2, 17, 4, "zero"),
        ("Chicane · upper terrace", 231059802, 0, 1, 11, 2, None),
        ("Hilltop", 1085151671, 0, 1, 15, 2, "exchange"),
        ("Final turn · east", 230979476, 0, 1, 23, 2, "tyre"),
        ("Final turn · bend", 230979493, 4, 0, 23, 2, "bridge"),
        ("Silver · terrace 1", 230979489, 3, 0, 23, 1, "tyre"),
        ("Silver · terrace 2", 230979498, 3, 0, 23, 1, "tyre"),
        ("Silver · terrace 3", 1085151669, 3, 0, 24, 1, None),
        ("Silver · terrace 4", 1085151668, 3, 0, 22, 1, None),
        ("Silver · upper east", 230979482, 0, 1, 13, 1, None),
        ("Silver · upper centre", 1085151660, 0, 1, 12, 1, None),
        ("Silver · upper west", 1085151661, 0, 1, 12, 1, None),
    ]:
        guide = trim(edge(key, a, b))
        track.bleachers(v, name, guide, rows, sections=parts, banner=ad)
    # The Silver 5 stand is mapped as a building. Use a continuous pair
    # of seating banks instead of placing a solid roof beside Turn 12.
    track.bleachers(v, "Silver 5", [(742, 26), (705, 61)], 13, sections=2, banner="energy")
    track.bleachers(v, "Silver 5 · extension", [(703, 63), (674, 98)], 13, sections=2, banner="energy")
    track.bleachers(v, "End of the straight", [(566, 239), (613, 186)], 16, sections=2, banner="energy")
    track.bleachers(v, "T4 · outside", [(411, -732), (390, -796)], 9, sections=2, banner="exchange")
    track.bleachers(v, "T5 · hillside", [(338, -936), (396, -953)], 9, sections=2, banner="exchange")
    track.bleachers(v, "Last corner · entry", [(503, 235), (486, 301)], 22, sections=2, banner="tyre")


def bank_flag(p, u, away):
    cloth(p - Z * 0.06, u, (red, white, cobalt) if away else (red, white, grass), 0.83)


def crowd(v):
    for start, stop, d, n, offset in [
        (244, 515, -1, 5, 19),
        (574, 708, -1, 9, 8),
        (818, 879, -1, 6, 5),
        (1002, 1150, 1, 7, 12),
        (1559, 1670, 1, 6, 11),
        (1730, 1966, 1, 7, 9),
        (1915, 2080, -1, 9, 7),
        (2100, 2256, -1, 6, 29),
        (2480, 2592, -1, 8, 7),
        (2633, 2773, -1, 5, 8),
        (2687, 2790, 1, 6, 5),
        (2840, 2954, -1, 7, 5),
        (3032, 3135, -1, 7, 5),
        (3135, 3258, -1, 7, 8),
        (3330, 3490, -1, 6, 8),
        (3564, 3707, -1, 6, 9),
        (3975, 4072, -1, 8, 35),
        (4130, 4257, -1, 6, 37),
    ]:
        banks(v, start, stop, d, n, seam, bank_flag, "Mogyoród", offset, width=14.4)


def checker(v, c, u, width, depth, height, school):
    """White and charcoal façades at T1 and beside the driving centre."""
    n = s.left(u)
    corners = [
        c + u * (width * x) + n * (depth * y) for x, y in [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
    ]
    feet = [base(v, p, 0.19) for p in corners]
    c = c.copy()
    c.z = max(p.z for p in feet)
    v.exclude(c, u, width + 3.1, depth + 3.5)
    s.solid(feet, [q + Z * c.z for q in corners], concrete)
    s.box(c + Z * height * 0.5, width, depth, height, black, u)
    for i in range(4):
        axis = [u, n, -u, -n][i]
        front = -s.left(axis)
        w, t = (width, depth) if i % 2 == 0 else (depth, width)
        p = c + front * (t * 0.5 + 0.08)
        if school:
            for level in range(3):
                s.box(p + Z * (height * (level + 0.5) / 3), w + 0.11, 0.14, height / 3 - 0.17, glass, axis)
                for j in range(6):
                    q = p + axis * ((j - 2.5) * w / 6) + Z * (height * (level + 0.5) / 3)
                    s.box(
                        q + front * 0.138,
                        w / 6 - 0.14,
                        0.183,
                        height / 3 - 0.305,
                        white if (j + level) % 4 else sky,
                        axis,
                    )
            s.box(p + Z * (height + 0.43), w + 0.22, 0.3, 0.99, black, axis)
            if i in (0, 2):
                v.graphics.panel(p + Z * (height + 0.45) + front * 0.2, axis, w - 0.25, 0.86, "city", 2)
        else:
            count = 15 if not i % 2 else 8
            for j in range(count):
                q = p + axis * (w * ((j + 0.5) / count - 0.5))
                plate = j in (0, 1, 4, 6, 7, 9, 10, 12, 14)
                if plate:
                    s.box(q + Z * 0.49 * height, w / count - 0.055, 0.23, height * 0.98, white, axis)
                else:
                    for k in range(6):
                        s.box(
                            q + Z * (height * (k + 0.5) / 6),
                            w / count - 0.21,
                            0.18,
                            height / 6 - 0.24,
                            sky if (j + k) % 3 == 1 else glass,
                            axis,
                        )
                s.box(q + axis * (w / (2 * count)) + Z * 0.5 * height, 0.066, 0.31, height, black, axis)
            s.box(p + front * 0.16 + Z * (height - 0.52), w + 0.21, 0.62, 1.34, anthracite, axis)
            s.box(p + front * 0.13 + Z * 1.02, w + 0.18, 0.31, 1.42, black, axis)
    s.box(c + Z * (height + 0.14), width + 1.31, depth + 1.71, 0.33, seam, u)
    for j in range(4):
        s.box(c + Z * (height + 0.87) + u * ((j - 1.5) * 2.48), 1.91, 3.8, 1.25, shadow, u)
    if school:
        for i in range(5):
            q = c + u * ((i - 2) * 2.52)
            s.rod(q + Z * height, q + Z * (height + 2.43), 0.09, white, 5)
        s.box(c + Z * (height + 2.49), width - 0.4, depth - 0.2, 0.29, anthracite, u)
    else:
        q = c + Z * (height - 3.46) - n * (depth * 0.57)
        s.box(q, 13.51, 1.55, 5.87, concrete, u)
        s.box(q - n * 0.83, 12.9, 0.18, 4.89, sky, u)
        for k in range(-3, 4):
            s.box(q + u * (1.63 * k) - n * 0.978, 0.11, 0.21, 5.42, white, u)
        s.box(q + Z * 3.26, 16, 3.1, 0.66, anthracite, u)
        s.label("HUNGARORING", q - n * 1.08, u, 1.26, white)
    footing(s.flush("Driving centre" if school else "Turn 1 · striped tower"), "timing tower foundations", feet)


def overpass(v):
    """Service road above the depression before the long second turn."""
    k = 917
    r = v.road
    u = r.right[k]
    f = s.left(u)
    d1, d2 = 19.93, 17.87
    c = r.at(k, (d2 - d1) * 0.5, 6.03)
    length = d1 + d2
    s.box(c, length + 1.66, 8.43, 0.97, concrete, u)
    for x in range(-3, 4):
        s.box(c + f * x - Z * 0.51, length, 0.52, 0.61, shadow, u)
    for d, off in [(-1, -d1), (1, d2)]:
        a = r.at(k, off)
        v.exclude(a, f, 12, 7.45)
        s.box(a + Z * 2.11, 5.6, 9.5, 8.5, concrete, u)
        for i in range(4):
            t = a + f * ((i - 1.5) * 2.17) - u * (d * 2.78)
            s.box(t + Z * 2.32, 0.82, 0.61, 6.99, shadow, u)
    for side in (-1, 1):
        p = c + f * side * 4.23 + Z * 0.65
        s.box(p, length, 0.45, 2.84, anthracite, u)
        v.graphics.panel(p + f * 0.24 * side, -u * side, length, 2.76, "time", 4)
        for j in range(21):
            a = p + u * (j / 20 - 0.5) * length
            s.rod(a + Z * 1.14, a + Z * 2.13, 0.051, seam, 5)
        s.box(p + Z * 2.11, length, 0.09, 0.12, seam, u)
    s.flush("T2 · service bridge and bearing seats")

    level = c.z + 0.508
    s.box(c + Z * 0.498, length + 1.68, 7.67, 0.043, shadow, u)
    for d in (-1, 1):
        s.box(c + Z * 0.535 + f * 3.49 * d, length + 1.69, 0.13, 0.021, white, u)
    # The public service road continues past both abutments, towards
    # the pit complex on the right, and downhill into the trees on the left.
    for sign, offset, guide in [
        (
            -1,
            -d1,
            [
                (40.7, -160.2),
                (41.2, -163.9),
                (41.2, -168.6),
                (40.8, -173.1),
                (40, -176.2),
                (38.7, -179.7),
                (36.7, -182.7),
                (34.1, -185.7),
                (31.6, -188),
                (28.7, -190.2),
            ],
        ),
        (
            1,
            d2,
            [
                (4.9, -115.8),
                (0.9, -112.4),
                (-2.2, -110.1),
                (-6.9, -107.5),
                (-11.9, -105.3),
                (-18, -103.3),
                (-24, -101.4),
                (-30.6, -99.6),
            ],
        ),
    ]:
        nodes = [r.at(k, offset + sign * 0.84)] + [s.pt(*p) for p in guide]
        rows, footings = [], []
        for i, q in enumerate(nodes):
            axis = s.unit(nodes[min(i + 1, len(guide))] - nodes[max(i - 1, 0)]) if i else sign * u
            w = s.left(axis)
            width = 3.84 - 1.03 * i / len(guide)
            points = [q + w * width * t for t in (-1, 1)]
            h = level + (v.floor(q) + 0.056 - level) * i / len(guide)
            ground = [base(v, p, 0.19) for p in points]
            footings.extend(ground)
            row = [s.V((p.x, p.y, max(h, g.z + 0.29))) for p, g in zip(points, ground)]
            rows.append((row, ground))
            v.exclude(q, axis, 13, width * 2 + 1)
        for (a, g), (b, h) in pairwise(rows):
            s.solid(g + h[::-1], a + b[::-1], concrete, shadow)
            for x in (0, 1):
                s.rod(a[x], a[x] + Z * 1.04, 0.063, seam, 6)
                for z in (0.04, 0.66, 1.03):
                    s.rod(a[x] + Z * z, b[x] + Z * z, 0.081 if z > 0.1 else 0.14, white if z < 0.2 else seam, 6)
        footing(s.flush("T2 · graded approach road"), "service bridge ramps", footings)

    # The long, tall retaining wall has red, white and green bands
    # following the slope, with MOL panels on the descent.
    def q(k, h):
        return r.roadside(k, 1, 1.21, h)

    def point(j, z):
        return r.roadside(j, 1, 1.29, z)

    for j in range(885, 1050):
        if 912 <= j < 922:
            continue
        top = 6.82 if j < 1013 else 6.82 - (j - 1013) * 0.166
        s.panel(point(j, -0.56), point(j + 1, -0.56), top + 0.58, concrete)
        s.rod(point(j, top), point(j + 1, top), 0.083, seam, 5)
        if j % 4 == 0:
            s.rod(point(j, top - 0.05), point(j, top + 1.34), 0.062, seam, 5)
        s.rod(point(j, top + 1.34), point(j + 1, top + 1.34), 0.04, seam, 5)
        if 924 <= j < 1014:
            for i, colour in enumerate([grass, white, red]):
                z = 1.05 + 1.86 * i
                s.poly([q(j, z), q(j + 1, z), q(j + 1, z + 1.86), q(j, z + 1.86)], colour)
    for a, b in [(927, 947), (954, 974), (981, 1001)]:
        for j in range(a, b):
            v.graphics.quad(
                [r.roadside(i, 1, 1.11, h) for i, h in [(j + 1, 1.51), (j, 1.51), (j, 6.04), (j + 1, 6.04)]],
                "mol",
                (b - j - 1) / (b - a),
                (b - j) / (b - a),
            )
    s.flush("Retaining wall · descent to the bowl")


def valley(v):
    """White event roofs at the top of the Turn 2 bank."""
    for j in range(9):
        k = 1052 + j * 8
        r = v.road
        u = s.heading(k, 6)
        p = r.roadside(k, 1, 17.81)
        # Staggered footings and a level skirt under each awning.
        if v.occupied(p, 4.66) or not r.outside(p, 7):
            continue
        corners = [p + u * x + s.left(u) * y for x, y in [(-4, -4), (4, -4), (4, 4), (-4, 4)]]
        ground = [base(v, q) for q in corners]
        p.z = max(x.z for x in ground) + 0.31
        s.solid(ground, [s.V((q.x, q.y, p.z)) for q in ground], shadow)
        v.tent(p, 8.14, 8.14, u, 3.04)
        s.box(p + s.left(u) * 4 + Z * 1.66, 6.74, 0.2, 1.66, glass, u)
        footing(s.flush("T2 · paddock awning"), "hospitality bank", ground)


def broadcast_mast(v, k, d, gap, height):
    """Lattice platform, equipment cabinet, antenna and wind bracing."""
    u = s.heading(k, 6) * -d
    n = s.left(u)
    c = base(v, v.road.roadside(k, d, gap))
    v.exclude(c, u, 4.85, 4.29)
    feet = [base(v, c + u * x + n * y) for x, y in [(-1.25, -1), (1.25, -1), (1.25, 1), (-1.25, 1)]]
    top = c + Z * height
    for a, b in s.ring(feet):
        a1 = s.V((a.x, a.y, top.z))
        b1 = s.V((b.x, b.y, top.z))
        s.rod(a, a1, 0.081, shadow, 6)
        s.box(a + Z * 0.217, 0.57, 0.59, 0.69, concrete, u)
        steps = round(height / 1.85)
        for j in range(steps):
            s.rod(a.lerp(a1, j / steps), b.lerp(b1, (j + 1) / steps), 0.041, seam, 5)
            s.rod(a.lerp(a1, (j + 1) / steps), b.lerp(b1, j / steps), 0.036, shadow, 5)
        for h in (0.65, 1.14):
            s.rod(a1 + Z * h, b1 + Z * h, 0.053, seam, 6)
        s.rod(a1, a1 + Z * 1.16, 0.066, white, 6)
    s.box(top, 3.11, 2.65, 0.26, anthracite, u)
    for h in (height * 0.52, height):
        s.box(c + Z * (h + 0.51), 2.86, 2.41, 0.93, anthracite, u)
        s.box(c + Z * (h + 1.22), 1.26, 1.44, 1.35, blue, u)
    for x in (-0.81, 0.81):
        p = top + n * 0.85 + u * x
        s.rod(p, p + Z * 4.59, 0.052, seam, 6)
        s.box(p + Z * 3.79, 0.18, 0.39, 1.51, white, u)
    s.rod(top - n * 0.69 + Z * 1.56, top - n * 1.41 + Z * 1.48, 0.21, anthracite, 8, end=0.37)
    footing(s.flush("Camera and communications mast"), "camera scaffold", feet)


def ridge(v, kit):
    from park import reuse

    # From the far side of the ridge the drop towards T12 is too steep
    # for standing terraces. Keep this strip as a staffed service road.
    for i in range(3863, 3952, 3):
        u = s.heading(i, 7)
        p = base(v, v.road.roadside(i, -1, 4.81), 0.034)
        if not v.occupied(p, 0.65):
            if i % 4 == 0:
                kit.place(kit.vans[2], p, u, 5.92, 2.59)
            elif i % 5:
                reuse(
                    kit.people[s.choice(["engineer-in-hard-hat", "tourist-with-camera", "middle-aged-man"])],
                    p,
                    u,
                    0.971,
                )
    for i, d in [(3405, -1), (3493, -1), (3922, -1), (583, -1), (3154, -1), (2211, 1)]:
        for gap in (6.2, 9.6, 15.3):
            if kit.place(kit.hoist, v.road.roadside(i, d, gap), s.heading(i, 9), 9.65, 3.25):
                break


def circuit_signs(v):
    overpass(v)
    broadcast_mast(v, 2248, 1, 8.2, 14.2)
    broadcast_mast(v, 3135, -1, 23, 13.86)
    broadcast_mast(v, 3935, -1, 9, 11.3)
    for k, label, side, reach in [
        (1413, "compute", 1, 13),
        (3171, "energy", -1, 16.21),
        (3626, "depot", 1, 12.35),
        (3783, "depot", -1, 21.46),
    ]:
        track.gantry(v, k, label, side, tip=reach)
    for k, side, gap, w, yaw in [
        (541, 1, 32, 11, 0.54),
        (1078, 1, 56, 9, 0.64),
        (2084, 1, 32, 10, 0.37),
        (2225, 1, 32, 12, 0.38),
        (2924, 1, 49, 12, 0.74),
        (3212, 1, 33, 12, 0.37),
        (3657, -1, 29, 9, 0.65),
        (3958, 1, 47, 11, 0.26),
    ]:
        v.screen(k, side, gap, w, yaw)
    # Oblique panels at the ends of the long approaches.
    for k, d, gap, w, kind, h in [
        (576, -1, 52, 18, "bridge", 3.8),
        (588, -1, 50, 16, "tyre", 3.5),
        (602, -1, 42, 15.3, "bridge", 3.21),
        (1157, 1, 27, 16, "zero", 2.6),
        (1774, 1, 34, 15.4, "air", 2.65),
        (2306, -1, 21, 9.2, "zero", 1.98),
        (2401, 1, 31.51, 11, "zero", 2.25),
        (2681, -1, 34, 17.83, "exchange", 2.25),
        (3064, -1, 41, 16, "energy", 3.04),
        (3436, -1, 58, 30.44, "energy", 4.4),
        (3456, -1, 57, 20.31, "energy", 3.87),
        (3724, 1, 33, 12, "depot", 2.76),
        (4002, -1, 29, 15.6, "tyre", 2.7),
        (4017, -1, 30, 15.6, "bridge", 2.68),
    ]:
        u = s.heading(k, 11) * -d
        n = s.left(u)
        centre = v.road.at(k, d * gap)
        # Keep the face outside the crash barrier and rest the legs on
        # the terrain on the far side, even on the graded escape roads.
        centre += n * max(0, max((v.road.roadside(j, d, 1.44) - centre).dot(n) for j in range(k - 12, k + 13)))
        legs = [base(v, centre + u * (sign * w * 0.37)) for sign in (-1, 1)]
        centre.z = max(centre.z + 0.93, max(p.z for p in legs) + 0.23) + 0.5 * h
        for p in legs:
            s.rod(p, s.pt(p.x, -p.y, centre.z), 0.113, shadow, 6)
        s.box(centre, w, 0.28, h, shadow, u)
        v.graphics.panel(centre - n * 0.17, u, w, h, kind, 1 if w / h < 6 else 2)
        v.exclude(centre, u, w + 0.28, 2.11)
        footing(s.flush("Trackside hoarding " + str(k)), "sign legs", legs)


def turn_thirteen(v):
    """The high infield bank behind the yellow runoff and open suites above it."""
    r = v.road

    def top(j, depth):
        height = 4.81 * min(1, (j - 3657) / 21, (3778 - j) / 19)
        return r.roadside(j, 1, depth, max(0.32, height))

    contact = []
    for j in range(3657, 3778):
        a, b, c, d = top(j, 3.3), top(j + 1, 3.3), top(j + 1, 14.3), top(j, 14.3)
        foot = [base(v, p, 0.16) for p in (a, b, c, d)]
        contact.extend(foot)
        s.solid(foot, [a, b, c, d], concrete if j % 3 else seam, shadow)
        s.rod(a, b, 0.095, white, 5)
        if j % 2 == 0:
            s.rod(a, a + Z * 1.13, 0.056, seam, 5)
        for h in (0.53, 1.12):
            s.rod(a + Z * h, b + Z * h, 0.042, seam, 5)
        v.exclude((a + c) / 2, s.unit(b - a), 4, 12)
    footing(s.flush("T13 · stepped earth retaining wall"), "retaining walls", contact)
    for j in range(3681, 3755, 5):
        a, b = top(j, 6.13), top(j + 5, 6.13)
        u = s.unit(b - a)
        n = -s.left(u)
        width = (b - a).xy.length - 0.19
        c = (a + b) / 2
        c.z += 0.26
        s.box(c + n * 2.87 - Z * 0.267, width, 9.48, 0.54, anthracite, u)
        s.flush("T13 · terrace floor")["support_layer"] = "seats"
        for i in (-1, 1):
            p = c + u * (width * 0.44 * i)
            for depth in (-0.66, 6.9):
                s.rod(p + n * depth - Z * 0.11, p + n * depth + Z * 3.36, 0.136, white, 7)
        s.box(c + n * 6.01 + Z * 1.64, width, 2.97, 3.42, glass, u)
        s.box(c + n * 2.91 + Z * 3.48, width + 0.12, 9.91, 0.38, anthracite, u)
        s.box(c + n * 2.71 + Z * 3.79, width, 9.82, 0.28, white, u)
        s.box(c + n * 4.47 + Z * 4.25, 2.8, 1.76, 0.78, shadow, u)
        s.box(c - n * 2.08 + Z * 3.47, width + 0.09, 0.14, 0.54, red if j % 3 else blue, u)
        if j % 2:
            s.rod(c + Z * 3.89, c + Z * 6.85, 0.051, white, 6)
            bank_flag(c + Z * 6.82, u, j % 3 == 0)
        v.crowd.row(c, u, width - 0.3, 0.73, True)
        v.crowd.row(c + n * 1.17, u, width - 0.3, 0.73, True)
    s.flush("T13 · shaded terraces")


def motorhome(v, x, y, width, depth, levels, colour, trim):
    """Temporary team buildings on the service road behind the transporters."""
    centre = at(x, y)
    v.exclude(centre, U, width + 0.43, depth + 0.6)
    feet = [
        base(v, centre + U * (width * i) + V * (depth * j))
        for i, j in [(-0.5, -0.5), (-0.5, 0.5), (0.5, 0.5), (0.5, -0.5)]
    ]
    centre.z = max(p.z for p in feet) + 0.4
    s.solid(feet, [s.V((p.x, p.y, centre.z)) for p in feet], shadow)
    for level in range(levels):
        c = centre + Z * level * 3.34
        s.box(c + Z * 1.71, width - 0.23, depth - 0.31, 3.29, glass, U)
        s.box(c + Z * 0.41, width, depth, 0.82, colour, U)
        s.box(c + Z * 3.02, width + 0.16, depth + 0.22, 0.67, colour, U)
        s.box(c + Z * 2.79, width + 0.23, depth + 0.29, 0.12, trim, U)
        for side in (-1, 1):
            s.box(c + U * side * (width * 0.5 - 0.32) + Z * 1.46, 0.72, depth, 2.85, colour, U)
            for i in range(1, 9):
                q = c + U * (width * (i / 9 - 0.5)) + V * side * (depth * 0.5 - 0.09)
                s.box(q + Z * 1.6, 0.12, 0.18, 2.17, seam, U)
            for j in (-1, 0, 1):
                s.box(c + U * side * (width * 0.5 - 0.08) + V * 2 * j + Z * 1.69, 0.25, 0.09, 2.43, seam, U)
    roof = centre + Z * (levels * 3.34)
    s.box(roof, width + 0.45, depth + 0.46, 0.28, seam, U)
    for x1 in (-0.36, -0.17) if levels > 1 else ():
        q = roof + U * x1 * width
        s.box(q + Z * 0.64, 2.61, 5.46, 1.11, shadow, U)
        for j in range(-1, 2):
            a = q + V * 1.69 * j + Z * 1.19
            s.rod(a, a + Z * 0.035, 0.73, anthracite, 12)
    s.box(roof + U * width * 0.2 + Z * 0.27, width * 0.46, depth * 0.83, 0.27, colour, U)
    footing(s.flush("Paddock · team hospitality"), "event buildings", feet)


def paddock(v, kit):
    from park import reuse
    from rescue import pad

    s.group("09   /   Medical centre, paddock and fan village")
    turn_thirteen(v)
    valley(v)
    ridge(v, kit)
    for outline in data["helipads"]:
        p = s.pt(*outline[0])
        pad(v, outline, U, occupied=(p - at(0, 0)).dot(U) < -205)

    # The low, zinc-clad medical centre follows the mapped rectangle
    # next to the approach to pit lane. The ambulance bay faces the pads.
    c = at(-200.54, 18.24)
    v.exclude(c, U, 29.6, 18.83)
    feet = [base(v, c + U * x + V * y) for x, y in [(-13.6, -8.1), (-13.6, 8.1), (13.6, 8.1), (13.6, -8.1)]]
    c.z = max(p.z for p in feet) + 0.24
    s.solid(feet, [s.V((p.x, p.y, c.z + 3.73)) for p in feet], white)
    s.box(c + Z * 3.88, 28.11, 17.21, 0.36, shadow, U)
    for d in (-1, 1):
        for j in range(-4, 5):
            t = c + V * 8.16 * d + U * j * 2.9
            s.box(t + Z * 1.95, 2.43, 0.17, 1.49, glass, U)
            s.box(t + Z * 1.95, 0.09, 0.21, 1.57, seam, U)
        for y in (-3.84, 1.6, 5.21):
            q = c + U * 13.63 * d + V * y
            s.box(q + Z * 1.55, 0.25, 2.87, 3.26, seam, U)
            s.box(q + Z * 1.83, 0.31, 2.6, 0.72, blue, U)
    for j in range(15):
        s.box(c + U * ((j - 7) * 1.93) + Z * 4.09, 0.036, 17.19, 0.065, seam, U)
    s.box(c + V * 9.23 + Z * 3.32, 24, 2.11, 0.28, white, U)
    s.box(c + V * 9.11 + Z * 2, 3.09, 1.93, 4.01, white, U)
    for w, h in [(1.5, 0.43), (0.44, 1.5)]:
        s.box(c + V * 10.11 + Z * 2.52, w, 0.11, h, red, U)
    footing(s.flush("Medical centre · ambulance bays"), "medical centre", feet)
    for j in range(4):
        kit.place(kit.vans[0], at(-213 + j * 5.29, 32.7), V, 5.84, 2.52)
    for x in (-228, -224, -219, -181, -177, -173):
        kit.place(kit.vans[0 if x % 3 else 2], at(x, 18), -V, 5.89, 2.55)
    for x in (-215, -213, -189, -187):
        reuse(kit.people["engineer-in-hard-hat"], base(v, at(x, 39.7), 0.025), V, 0.98)

    # Service marquees, workshops and the team motorhomes on the ridge.
    for x, y, w, d in [(-149, 19, 33, 14), (-151, 51, 35, 21), (-102, 29, 30, 18), (-92, 57, 31, 14)]:
        motorhome(v, x, y, w, d, 1, white, red)
        q = base(v, at(x, y), -0.13)
        for h in (-1, 1):
            a = q - V * (h * d * 0.5) + Z * 3.56
            s.poly(
                [a - U * w * 0.51, a + U * w * 0.51, q + U * w * 0.51 + Z * 5.84, q - U * w * 0.51 + Z * 5.84],
                white,
            )
        for h in (-1, 1):
            t = q + U * h * w * 0.51 + Z * 3.51
            s.poly([t + V * d * 0.5, t - V * d * 0.5, t + Z * 2.33], white)
        s.flush("Service court · pitched marquees")
    for j in range(11):
        x = -163 + j * 9.09
        for y in (11.2, 42.1, 69.3):
            kit.place(kit.vans[s.choice((0, 0, 0, 1, 2))], at(x, y), U, 5.87, 2.58)
    for j, paint in enumerate([navy, anthracite, red, orange, grass, blue, white, anthracite, shadow, white]):
        x = -52.5 + j * 32.5
        motorhome(
            v,
            x,
            61.8,
            29.8 if j % 3 else 27.51,
            12.3,
            2 if j % 4 != 3 else 3,
            white if j % 3 == 2 else anthracite,
            paint,
        )
        for i in (-1, 1):
            kit.place(kit.vans[2 if j % 3 else 0], at(x + 6.94 * i, 52.79), U, 5.81, 2.56)

    for j in range(27):
        x = 327 + j * 7.62
        for y in (15, 39):
            p = at(x, y)
            if not v.road.outside(p, 12.5) or v.occupied(p, 7):
                continue
            p.z = v.floor(p)
            if j % 6 == 0 or abs(v.floor(p - V * 3) - p.z) > 0.36:
                kit.place(kit.vans[0], p, U, 5.86, 2.62)
                continue
            v.tent(p, 6.77, 7.2, U, height=3.26)
    s.flush("Support paddock · pit exit")


def visitors(v, kit):
    from equipment import Visitors
    from park import reuse

    cars = Visitors(v)
    for x, y, cols, rows in [
        (-136, -158, 74, 4),
        (95, -173, 75, 4),
        (376, -139, 74, 3),
        (563, -111, 20, 3),
        (688, 118, 19, 4),
        (663, 213, 30, 4),
        (257, 788, 17, 2),
        (595, 1011, 29, 2),
    ]:
        cars.field(at(x, y), U, cols, rows)
    for i in range(25):
        x = -65.8 + i * 12.17
        p = at(x, -99)
        p.z = v.floor(p) - 0.07
        if v.occupied(p, 7.32):
            continue
        if i % 6 == 0:
            kit.place(kit.vans[0], p, U, 5.88, 2.65)
        else:
            v.tent(p, 10.5, 9.16, U, height=3.21)
            s.box(p + V * 4.67 + Z * 2.84, 10.52, 0.23, 0.74, [oxide, blue, red, anthracite, orange][i % 5], U)
        for j in range(9):
            q = base(v, p + U * s.uniform(-5.5, 5.5) + V * s.uniform(6, 16), 0.035)
            if not v.occupied(q, 0.69):
                reuse(
                    kit.people[s.choice(["tourist-with-camera", "woman-in-casual-clothes", "middle-aged-man"])],
                    q,
                    U if j % 3 else -V,
                    s.uniform(0.91, 1.07),
                )
    s.flush("Outfield · fan village")


def grounds(v):
    s.group("10   /   Mogyoród, access roads and wooded valley")
    from architecture import city

    city(v, omit=[123905481, 230979479, 231414067, 231443446, 294740484, 230979485, 230979500, 1085151666])
    # Leave the sight line to the black and white timing building open.
    v.exclude(s.pt(-276, -295), s.unit(s.pt(-0.3, -1)), 67, 53)
    # The permanent tree cover is thickest between the overpass and
    # the crest. Open gaps at the spectator banks and marshal posts.
    # fmt: off
    park=track.forests(v,[
        (96,429,-1,78,8,15),(469,640,-1,54,8,16),(510,674,-1,32,6,17.2),
        (637,901,-1,10,6,16.5),(811,901,1,28,6,11.4),(927,1088,-1,10,6,15.3),
        (1019,1196,1,40,7,16.4),(1087,1262,-1,7,5,14.5),(1169,1337,1,18,7,16.3),
        (1283,1770,-1,7,6,17),(1304,1596,1,9,6,15.3),(1437,1557,-1,21,6,17),
        (1640,1753,-1,16,6,14.7),(1631,1812,1,45,8,12.1),(1828,2061,-1,24,6,13.83),
        (1841,1975,1,18,8,11.7),(2080,2342,-1,67,8,12.54),(2311,2617,1,55,7,12.61),
        (2411,2590,-1,17,6,13.13),(2453,2620,1,19,6,11),(2581,2787,-1,22,6,13.12),
        (2630,2818,1,23,7,14.12),(2756,3071,-1,34,8,13.23),(2879,3075,1,18,7,10.4),
        (3139,3371,-1,64,8,15.09),(3390,3558,-1,33,8,14.39),(3536,3655,1,28,8,13.1),
        (3852,4102,-1,69,7,14.4),(4095,4267,-1,73,8,12.52)],
        patches=[(-512,-389,222,344,410),(-153,-428,140,88,310),(103,-552,130,218,811),
                 (429,-1264,473,216,597),(789,-688,88,172,226),(824,-495,101,183,257),
                 (411,-469,89,184,231),(374,601,176,89,210)],low=8.2,high=15.66)
    # fmt: on
    for x, y in s.data["woodland"]:
        park.plant(s.pt(x, y), s.uniform(9, 16.7), minimum=5.6)
    s.bpy.data.orphans_purge(do_recursive=True)


def build(v, staff):
    checker(v, s.pt(-292, -324), s.unit(s.pt(1, -0.045)), 30, 15.9, 20.83, False)
    checker(v, s.pt(523, -648), s.unit(s.pt(-0.92, -0.39)), 19.31, 15.63, 12.28, True)
    towers(v, [s.pt(*p) for p in data["pylons"]], seam, "Zugló–Kerepes")
    halls(v)
    s.group("07   /   Walkways and banks")
    circuit_signs(v)
    crowd(v)
    s.group("08   /   Race operations")
    kit = track.equipment(
        v,
        staff,
        [
            (323, -1),
            (509, 1),
            (612, -1),
            (691, 1),
            (817, -1),
            (1011, 1),
            (1128, -1),
            (1203, 1),
            (1318, -1),
            (1433, 1),
            (1584, 1),
            (1736, -1),
            (1918, 1),
            (2063, 1),
            (2183, 1),
            (2371, -1),
            (2510, 1),
            (2673, 1),
            (2827, 1),
            (2999, -1),
            (3081, 1),
            (3195, 1),
            (3367, -1),
            (3451, 1),
            (3597, -1),
            (3775, -1),
            (3924, -1),
            (4176, -1),
        ],
        [
            (531, 1),
            (600, -1),
            (701, -1),
            (1081, 1),
            (1288, -1),
            (1743, 1),
            (2037, -1),
            (2333, -1),
            (2510, -1),
            (2921, 1),
            (3109, -1),
            (3417, 1),
            (3477, -1),
            (3947, -1),
        ],
        [
            (458, 1, 14),
            (623, -1, 23),
            (1101, 1, 32),
            (1349, -1, 25),
            (1884, 1, 15),
            (2217, 1, 19),
            (2476, 1, 28),
            (3025, 1, 31),
            (3433, -1, 29),
            (3510, 1, 11),
        ],
    )
    paddock(v, kit)
    visitors(v, kit)
    grounds(v)
