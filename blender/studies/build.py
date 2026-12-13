"""Build one of the original city studies with the shared Blender tools."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from studio import *  # noqa: F403

assert key in ("Singapore", "LasVegas", "Miami", "Baku")
if native:
    sys.path[:0] = [str(root), str(root.parent)]
    import vegas, circuit, native as infrastructure
    site = sys.modules[__name__]
    pit, pit_tree = vegas.lane(site) if lv else infrastructure.service_lane(site, infrastructure.CONTROLS[key])
    if ba:
        infrastructure.highland(data["ground"])
    scene["venue"] = "vegas" if lv else key.lower()
    survey = json.loads((out / "survey.json").read_text())
    scene["offset"] = survey["offset"]
    scene["fit"] = survey["fit"]


def pit_open(i, side):
    if not native:
        return False
    if lv:
        return side < 0 and (5920 < i < 5985 or 247 < i < 390)
    p = at(i, side * (width(i) + 0.34))
    return pit_tree.find((p.x, p.y, 0))[2] < (3.5 if ba else 5.5)


group("01   /   Terrain and streets")
mesh(
    "Landform",
    [(x, -y, h) for x, y, h in data["ground"]],
    data["faces"],
    [ground if not mi else sage, paving if lv else sage, ground if lv else cliff],
    data["field"],
)
if not lv:
    box(pt(0, 0, -1.04), 14500, 14500, 0.2, sea)
    if native:
        flush("Open water")
for width, points in data["roads"]:
    for a, b in zip(points, points[1:]):
        if min(a[3], b[3]) < 14 or min(a[2], b[2]) < -1:
            continue
        p, q = pt(*a[:3]) + Z * 0.08, pt(*b[:3]) + Z * 0.08
        v = left(unit(q - p)) * width / 2
        poly([p - v, q - v, q + v, p + v], paving)
flush("Neighbourhood streets")
group("02   /   Circuit")


# Reduce the width in the medieval section and on the two adjacent straights in Baku.
def width(i):
    if ba:
        return 4.04 + 2.25 * max(
            0, min(1, (min(abs(i - 2765) - 85, abs(i - 2280) - 192, abs(i - 4828) - 196)) / 46)
        )
    if sg:
        return 6.24
    return 7.36 if lv else 7.08


turns = {
    "Singapore": [375, 438, 516, 906, 1737, 1941, 2135, 2562, 2617, 2702, 2787, 2972, 3505, 4235, 4317, 4597],
    "LasVegas": [240, 481, 587, 1518, 1981, 2039, 2172, 3149, 5109, 5215],
    "Miami": [350, 449, 544, 1129, 1244, 1357, 1527, 1593, 3065, 3165, 3298, 3369, 3487, 4816, 4962],
    "Baku": [275, 605, 1476, 1700, 2037, 2092, 2485, 2689, 2843, 3245, 3692, 4050, 4633],
}[key]
colors = (
    [blue, green, navy, red, yellow]
    if sg
    else [black, violet, blue, black, navy]
    if lv
    else [navy, mint, green, blue, coral]
    if mi
    else [navy, red, blue, green, black]
)


def markings(i, j, side, offset, span_width, level, m):
    r, s = (width(x) * side + offset for x in (i, j))
    poly([at(i, r, level), at(i, r + span_width, level), at(j, s + span_width, level), at(j, s, level)], m)


for i in range(N):
    j = i + 1
    w = width(i)
    strip(i, j, -w - 0.12, w + 0.12, 0, 0, asphalt)
    corner = min(turns, key=lambda a: abs(i - a))
    turn = 1 if heading(corner - 18).cross(heading(corner + 18)).z < 0 else -1
    for side in (-1, 1):
        markings(i, j, side, -side * 0.73, side * 0.15, 0.018, white)
        if abs(i - corner) < 25 and side == turn:
            markings(
                i, j, side, -side * 1.48, side * 1.44, 0.044, white if i % 4 < 2 else (coral if mi else red)
            )
        elif mi or (lv and 1600 < i < 2470):
            markings(i, j, side, -side * 0.52, side * 0.52, 0.022, mint if mi else pink)
        if mi and (330 < i < 1640 or 3000 < i < 3500 or 4700 < i < 5050):
            for band, m in enumerate([skyblue, mint, coral]):
                strip(i, j, side * (w + 3 * band), side * (w + 3 * band + 3), -0.03, -0.03, m)
        strip(i, j, side * w, side * w, 0, -5, concrete)
    if not mi:
        if i % 10 < 5:
            strip(i, j, -0.06, 0.06, 0.018, 0.018, white)
        if lv or (sg and 3600 < i < 4300):
            for r in [-3.51, 3.51]:
                if i % 10 < 4:
                    strip(i, j, r, r + 0.12, 0.021, 0.021, white)
        if lv and 1400 < i < 1900:
            for r in [-0.19, 0.19]:
                strip(i, j, r, r + 0.12, 0.026, 0.026, yellow)
    if i % 600 == 599:
        flush("Road   •   " + str(j))
for t in turns:
    for k in range(9):
        offset = uniform(-1.9, 1.9)
        for i in range(t - 43, t + 16):
            r = offset + 0.68 * sin((i - t) * 0.046)
            strip(i, i + 1, r, r + 0.085, 0.004 + 0.001 * k, 0.004 + 0.001 * k, rubber)
for i in range(20):
    r = (-1) ** i * 2.7
    s = -11 - i * 9
    strip(s, s + 1, r - 1.23, r + 1.23, 0.03, 0.03, white)
    for j in (-1, 1):
        strip(s - 2, s, r + j * 1.19, r + j * 1.29, 0.033, 0.033, white)
for r in range(-12, 12):
    for i in [0, 1]:
        box(
            at(0, r * 0.5 + 0.25, 0.035) + heading(0) * (0.5 * i),
            0.5,
            0.5,
            0.015,
            white if (i + r) % 2 else black,
            heading(0),
        )
flush("Grid and tyre marks")
group("03   /   Race barriers and fencing")
caption = {
    "Singapore": "S I N G A P O R E",
    "LasVegas": "L A S   V E G A S",
    "Miami": "M I A M I",
    "Baku": "B A K U",
}[key]


def barrier(i):
    if lv and 1690 < i < 2250:
        return coral if i < 2020 else skyblue
    if ba and 2610 < i < 2870:
        return red
    return colors[(i // 127) % len(colors)]


for i in range(0, N, 2):
    j = i + 2
    for side in [-1, 1]:
        if pit_open(i, side):
            continue
        a = at(i, side * width(i))
        b = at(j, side * width(j))
        u = unit(b - a)
        c = at(i, side * (width(i) + 0.34))
        panel(a - Z * 0.34, b - Z * 0.34, 1.53, barrier(i))
        span(a + Z * 1.2, b + Z * 1.2, 0.34, 0.085, steel)
        rod(c, c + Z * 3.85, 0.061, steel, 5)
        rod(c + Z * 3.85, c + Z * 4.41 + left(u) * side * 0.58, 0.053, steel, 5)
        if i % 4 == 0:
            q = at(i + 4, side * (width(i + 4) + 0.34))
            for z in [1.52, 2.47, 3.8, 4.4]:
                k = Z * z + (left(u) * side * 0.58 if z > 4 else V())
                rod(c + k, q + k, 0.022, steel, 4)
            for k in range(1, 1 if native else 12):
                p = c.lerp(q, k / 12)
                panel(p + Z * 1.18, p + u * 0.015 + Z * 1.18, 2.65, iron)
        if i % 16 == 0 and (at(i + 3) + at(i - 3) - 2 * at(i)).length < 0.24:
            label(
                caption,
                at(i, side * (width(i) - 0.21), 0.61),
                heading(i) * -side,
                0.55,
                white if barrier(i) != yellow else red,
            )
    if i % 480 == 478:
        flush("Wall and mesh   •   " + str(i))
flush("Wall and mesh")
if native:
    circuit.catch_fence(site, lambda i: width(i) + 0.34, pit_open, (1.18, 3.85, 4.41, 0.58))
for i in [44] + [t - 86 for t in turns if t > 320 and t % 3 != 2]:
    u = heading(i)
    for s in [-1, 1]:
        if native and not lv and pit_open(i, s):
            continue
        box(at(i, s * (width(i) + 1.12), 3.17), 0.85, 0.76, 6.84, steel, u)
    screen(at(i, 0, 6.85), -left(u), width(i) * 2 + 3.6, 1.82, caption, pearl, barrier(i), 1.02)
flush("Gantry signage")
group("04   /   Lighting")
if night:
    for i in range(0, N, 24):
        u = heading(i)
        for s in [-1, 1]:
            if pit_open(i, s):
                continue
            p = at(i, s * (width(i) + 0.92), -0.34)
            rod(p, p + Z * 10, 0.148, steel, 7, 0.083)
            q = at(i, s * (width(i) - 1.5), 9.43)
            rod(p + Z * 9.93, q, 0.108, iron, 6)
            box(q, 3.8, 1.25, 0.29, steel, u)
            for k in [-0.38, 0, 0.38]:
                box(q - Z * 0.17 + left(u) * k, 3.64, 0.2, 0.085, tube, u)
        if i % 48 == 0:
            a, b = at(i, -8.8, 9.87), at(i, 8.8, 9.87)
            for z in [0, 0.67]:
                rod(a + Z * z, b + Z * z, 0.055, steel, 5)
            for j in range(20):
                rod(
                    a.lerp(b, j / 20) + Z * (j % 2) * 0.67,
                    a.lerp(b, (j + 1) / 20) + Z * ((j + 1) % 2) * 0.67,
                    0.044,
                    steel,
                    4,
                )
        light("Circuit luminaire", at(i, 0, 8.95), 3300, 11, (0.83, 0.89, 1))
    flush("Twin floodlights and steel trusses")
else:
    for i in range(0, N, 34):
        s = 1 if i % 68 == 0 else -1
        if pit_open(i, s):
            continue
        p = at(i, s * (width(i) + 1.76), -0.65)
        rod(p, p + Z * 7, 0.103, iron, 7, 0.06)
        q = p + Z * 7 + left(heading(i)) * s * 2.2
        rod(p + Z * 6.79, q, 0.06, steel)
        box(q, 0.52, 1.24, 0.18, iron, heading(i))
    flush("Street lighting")

group("05   /   City blocks")
for idx, base, H, d, points in data["houses"]:
    p = [pt(x, y, base) for x, y in points]
    c = sum(p, V()) / len(p)
    if sg and (idx in [6, 14, 19, 23, 37, 52, 68, 82, 85, 185] or (c - pt(-1238, 614)).length < 65):
        continue
    if ba and (
        (-1510 < c.x < -1310 and 380 < -c.y < 507) or idx in [144, 173] or (c - pt(50, -161)).length < 64
    ):
        continue
    if lv and (idx in [24, 69] or (c - pt(-626, -856)).length < 74):
        continue
    if mi and (c - pt(-145, 119)).length < 182:
        continue
    wall = choice(stucco) if not night else choice([stone, slate, glass, ground, plaster])
    if ba:
        H = max(H, choice([9, 11, 14, 17]))
    H = max(H, 4)
    solid([v - Z * 9 for v in p], [v + Z * H for v in p], wall, choice([ground, concrete, stone, slate]))
    box(c + Z * (H + 0.72), 5, 4, 1.52, concrete)
    for a, b in ring(p):
        L = (b - a).length
        if L < 4:
            continue
        u = unit(b - a)
        if d < 140 or H > 54:
            span(
                a + Z * H,
                b + Z * H,
                0.52,
                0.72,
                choice([gold, pearl, steel]) if night and H > 40 else plaster,
            )
        if ba and d < 39 and L > 7 and (at(nearest(a)[0]) - a).dot(-left(u)) > 0:
            facade(a, b, max(2, round(H / 3.55)), wall, H / max(2, round(H / 3.55)), False, H > 11)
        elif d < 110 or H > 22:
            windows(a, b, H, 4.1 if night else 3.6)
        elif L > 8:
            panel(a - left(u) * 0.1 + Z * (H * 0.38), b - left(u) * 0.1 + Z * (H * 0.38), 1.43, glass)
    if len(verts) > 125000:
        flush("District   •   " + str(idx))
flush("Districts")
group("06   /   Planted streets")
Palm, Pine, Shrub = map(prototype, [palm, pine, shrub])
for x, y, h in data["trees"]:
    plant(Pine if ba or sg else Palm, pt(x, y, h), uniform(0.68, 1.52))


def avenues(intervals):
    for i, j, side, step, species in intervals:
        for d in range(i, j, step):
            p = at(d, side, -0.23)
            if nearest(p)[1] < 11:
                continue
            plant(species, p, uniform(0.83, 1.44))
            plant(Shrub, p, uniform(0.62, 1.45))


group("07   /   Paddock and spectators")
side = infrastructure.GARAGES[key][0] if native else (-1 if sg else 1)
for t in [] if native else [-108, -65, -22, 21, 64, 107]:
    a, b = at(t + 21, side * 19), at(t - 21, side * 19)
    if side < 0:
        a, b = b, a
    a.z = b.z = min(a.z, b.z) - 0.22
    block(a, b, 12, 3 if lv else 2, white, 4.23)
    box(at(t, side * 22, 13.25 if lv else 8.8), 43, 20, 0.72, plaster, heading(t))
    for j in range(-18, 21, 6):
        box(at(t + j, side * 18.83, 1.85), 5.55, 0.36, 3.68, choice([blue, black, red, glass]), heading(t))
    if night:
        box(at(t, side * 17.17, 12.88 if lv else 8.44), 43, 0.39, 0.37, pink if lv else ice, heading(t))
flush("Pit garages")
for i in [-94, -46, 2, 50, 98]:
    stands(i, -side, 12, 46)

if ba:
    group("08   /   İçərişəhər")
    masonry = [
        mat("Absheron limestone " + str(i), c, grain=4)
        for i, c in enumerate(["c2a57e", "b9a080", "c4ae91", "d5bc99", "c7b394", "b49a77"])
    ]

    def bastion(c, r, h):
        rod(c - Z * 6, c + Z * h, r, stone, 36)
        for k in range(int(h / 0.52)):
            for j in range(30):
                a = (j + 0.5 * (k % 2)) * pi / 15
                b = a + pi / 15 - 0.005
                panel(
                    c + az(a) * (r + 0.086) + Z * (k * 0.52),
                    c + az(b) * (r + 0.086) + Z * (k * 0.52),
                    0.49,
                    choice(masonry),
                )
        for j in range(24):
            u = az(j * pi / 12)
            box(c + u * r + Z * (h - 0.45), 0.46, 0.77, 1.01, ivory, left(u))
            if j % 2 == 0:
                box(c + u * r + Z * (h + 1.06), r * 0.24, 1.02, 1.73, choice(masonry), left(u))
            if j % 3 == 1:
                box(c + u * (r + 0.13) + Z * (h - 3.2), 0.26, 0.17, 1.34, black, left(u))
        rod(c + Z * h, c + Z * (h + 0.38), r + 0.54, ivory, 36)

    def curtain(a, b, h):
        u = unit(b - a)
        length = (a - b).length
        box((a + b) * 0.5 + Z * (h / 2 - 2), length + 1, 2.8, h + 4, stone, u)
        for k in range(int(h / 0.57)):
            for j in range(int(length / 1.46)):
                p = a + u * (j + 0.5 + 0.48 * (k % 2)) * 1.46 + Z * (k + 0.5) * 0.57
                box(p, 1.425, 2.9, 0.533, choice(masonry), u)
        for j in range(int(length / 2.49)):
            box(a + u * (j + 0.5) * 2.49 + Z * (h + 0.67), 1.21, 2.35, 1.47, choice(masonry), u)

    for i, j in [
        (2600, 2652),
        (2652, 2677),
        (2698, 2720),
        (2720, 2757),
        (2757, 2787),
        (2787, 2808),
        (2808, 2834),
        (2860, 2920),
    ]:
        a, b = at(i, -8.3), at(j, -8.3)
        a.z = b.z = min(a.z, b.z) - 1
        curtain(a, b, 12.6)
    for i in [2622, 2706, 2741, 2783, 2821, 2884]:
        bastion(at(i, -12, -1), 6.56, 16 if i != 2706 else 20.3)
    for i, j in [(2610, 2657), (2708, 2742), (2743, 2779), (2865, 2900)]:
        a, b = at(j, 8.65), at(i, 8.65)
        a.z = b.z = min(a.z, b.z)
        block(a, b, 12, 4, choice([ivory, plaster, stucco[2]]), 3.75, True)
    for i in range(2708, 2791, 9):
        a = at(i, 6.38, 3.91)
        rod(a, a + Z * 2.69, 0.058, iron)
        rod(a + Z * 2.69, a + Z * 3.23, 0.18, ivory, 6, 0.28)
        rod(a + Z * 3.23, a + Z * 3.54, 0.32, iron, 6, 0.035)
    flush("Fortress climb   •   towers, battlements and balconies")
    # Maiden Tower. The projecting buttress faces the seafront.
    c = pt(-1359, 727, 0)
    rod(c - Z * 5, c + Z * 29, 9.44, stone, 44, 8.38)
    for k in range(29):
        z = 14 + k * 0.51
        rod(c + Z * z, c + Z * (z + 0.3), 9.29 - k * 0.025, ivory, 44)
    for z in (5, 10, 15, 20, 25):
        box(c + X * (9.58 - z * 0.034) + Z * z, 0.56, 1.16, 2.19, iron)
    box(c + pt(7, 7, 13), 17, 5.4, 29, stone, az(-0.8))
    rod(c + Z * 29, c + Z * 30, 8.47, ivory, 36)
    flush("Qız Qalası")
    group("09   /   Baku waterfront")
    # Palace arcade facing the boulevard.
    c = pt(5 if native else 19, -173, 1)
    u = az(0.41)
    for t in [-64, 0, 64]:
        p = c + u * t
        block(p - u * 31, p + u * 31, 39, 7, ivory, 4.68, True)
        for k in range(-3, 4):
            q = p + u * (k * 8.8) - left(u) * 1.89
            arch(q - u * 4 + Z * 8, q + u * 4 + Z * 8, 5, 0.47, plaster)
            box(q - u * 4 + Z * 3.65, 1.12, 1.4, 9, plaster, u)
        for s in [-1, 1]:
            q = p + u * s * 26
            box(q + Z * 35, 9, 9, 6, plaster, u)
            rod(q + Z * 38, q + Z * 44, 2.8, ivory, 8, 0.3)
    flush("Government House   •   arched frontage")
    # Three curved, tapering glass towers on the ridge.
    for j, (x, y, h, theta) in enumerate(
        [(-2302, 1320, 182, 0.64), (-2250, 1405, 165, 2.9), (-2358, 1427, 151, 4.6)]
    ):
        u = az(theta)
        v = left(u)

        def arc_ring(t):
            q = pt(x, y, 45 + h * t) + u * (50 * t**3)
            return [
                q + (u * 42 * cos(k * pi / 14) + v * 22 * sin(k * pi / 14)) * max(0.045, (1 - t**3) ** 0.55)
                for k in range(28)
            ]

        for k in range(44):
            a, b = arc_ring(k / 44), arc_ring((k + 1) / 44)
            for m in range(28):
                poly([a[m - 1], a[m], b[m], b[m - 1]], glasses[3])
                rod(a[m - 1], a[m], 0.16, chrome, 4)
                if m % 2 == 0:
                    rod(a[m], b[m], 0.14, steel, 4)
        rod(pt(x, y, -5), pt(x, y, 45), 23, glass, 20)
    flush("Flame Towers")
    for i in [800, 975, 1160, 1515, 1780, 2150, 3560, 3820, 4100, 4350]:
        a, b = at(i - 24, -19), at(i + 24, -19)
        if min(nearest(a)[1], nearest(b)[1]) < 15:
            continue
        a.z = b.z = min(a.z, b.z)
        block(a, b, 11, choice([4, 5, 6]), ivory, 3.84, True)
        if i in [3820, 4100]:
            cupola(a + Z * 23, 5.7, teal)
    flush("Boulevard façades")
    avenues(
        [
            (450, 1450, 12, 23, Pine),
            (1600, 2390, -12, 20, Pine),
            (2970, 3790, 13, 13, Pine),
            (3930, 5780, 13, 11, Pine),
            (4660, 5670, -15, 21, Pine),
        ]
    )
    for i in [152, 202, 4980, 5040, 5520]:
        stands(i, 1, 9, 42)
    views = [
        ("Castle climb", at(2698, 1, 6.3), at(2737, -1, 6.37), 25),
        ("Fortress at street level", at(2712, 0.53, 1.5), at(2734, 0, 2.24), 19),
        ("Maiden Tower", pt(-1268, 785, 41), pt(-1356, 726, 13), 36),
        ("Seafront", pt(180, 87, 84), pt(-6, -136, 13), 31),
        ("Old Town", pt(-1100, 335, 194), pt(-1500, 555, 20), 33),
        ("Caspian shore", pt(121, 1890, 1465), pt(-890, 341, 0), 29),
    ]
    markers = [
        (275, "Government House"),
        (2485, "Old Town"),
        (2689, "Castle climb"),
        (3245, "Crest"),
        (4050, "Turn 16"),
        (4520, "Maiden Tower"),
        (5200, "Boulevard"),
    ]
    group("10   /   Promenade and plazas")
    c = pt(-1359, 727, 0.23)
    ellipse(c, 48, 39, stone)
    for j in range(9):
        a = az(j * 0.698)
        p = c + a * 30
        if nearest(p)[1] > 15:
            plant(Pine, p, uniform(0.92, 1.3))
            rod(p - Z * 4, p + Z * 0.51, 3, ivory, 24)
            plant(Shrub, p + Z * 0.47, 2.1)
    for i in range(4200, 5940, 11):
        for side in [26, 42, 61]:
            p = at(i, side, 0)
            if nearest(p)[1] > 19:
                plant(Pine, p, uniform(0.87, 1.58))
    for j in range(16):
        p = pt(-47 + j * 9, -91 - 3.9 * j, 0.27)
        plant(Pine, p, uniform(0.83, 1.12))
    for i in range(2100, 2473, 3):
        if i % 15 == 0:
            box(at(i, 0, 0.028), 0.45, 3, 0.019, white, heading(i))
    for i in range(2600, 3300, 27):
        p = at(i, -42, -1)
        if nearest(p)[1] > 31:
            plant(Pine, p, 1.3)
    flush("Tower square")

if mi:
    group("08   /   Miami Gardens stadium")
    c = pt(-147, 131, 0)
    u = unit(pt(249, 153))
    v = left(u)

    def stadium(x, y, z=0, origin=c, east=u, north=v):
        return origin + east * x + north * y + Z * z

    def shape(w, d, z):
        return [
            stadium(x * w, y * d, z)
            for x, y in [
                (-0.78, -1),
                (0.78, -1),
                (1, -0.74),
                (1, 0.74),
                (0.78, 1),
                (-0.78, 1),
                (-1, 0.74),
                (-1, -0.74),
            ]
        ]

    box(c, 141, 79, 1.15, sage, u)
    for i in range(-5, 6):
        box(stadium(i * 10, 0, 0.6), 0.26, 64, 0.05, white, u)
    for i in range(35):
        a = shape(68 + i * 1.23, 38 + i * 1.76, i * 1.15 + 1)
        b = shape(69.24 + i * 1.23, 39.77 + i * 1.76, i * 1.15 + 1.06)
        for (x, y), (p, q) in zip(ring(a), ring(b)):
            poly([x, y, q, p], choice([teal, mint, azure]) if i % 12 else white)
            panel(p, q, 1.1, teal)
    for a, b in ring(shape(114, 104, 0)):
        length = (a - b).length
        t = unit(b - a)
        for z in [4, 11, 19, 27, 35, 42]:
            span(a + Z * z, b + Z * z, 5, 1, white)
            span(a + Z * (z + 2), b + Z * (z + 2), 2.5, 3, glass)
        for j in range(int(length / 6)):
            p = a + t * j * 6
            box(p + Z * 21, 1.38, 6, 44, plaster, t)
    for s in [-1, 1]:
        box(stadium(0, s * 91, 57), 265, 51, 1.8, white, u)
        box(stadium(s * 110, 0, 57), 45, 131, 1.8, white, u)
        screen(stadium(0, s * 109, 36), u * (-s), 56, 7, "M I A M I    G A R D E N S", white, teal)
        for j in range(-11, 12):
            span(stadium(11 * j, 65 * s, 56), stadium(11 * j, 116 * s, 56), 0.51, 2, steel)
        for t in [-1, 1]:
            p = stadium(t * 104, s * 94)
            rod(p, p + Z * 99, 2.12, white, 12, 0.83)
            for k in range(8):
                a = k * pi / 4
                q = p + Z * 58 + u * (32 * cos(a)) + v * (26 * sin(a))
                rod(p + Z * 95, q, 0.17, chrome, 5)
            box(p + Z * 24, 6.4, 6.4, 48, concrete, u)
    for k in range(14):
        j = k * 2 * pi / 14
        p = stadium(95 * cos(j), 80 * sin(j), 57)
        rod(p, p + Z * 0.72, 0.82, white)
    flush("Hard Rock Stadium   •   canopy, masts and seating bowl")
    group("09   /   Yacht club")
    # Painted water surrounds the dry-docked boats at the western loop.
    c = pt(-631, 266, 0.53)
    ellipse(c, 81, 51, mint, 96)
    for k in range(12):
        a = (k - 5.5) * 0.26
        yacht(-627 - 48 * cos(a), 266 + 23 * sin(a), az(pi + a), uniform(23, 31))
    box(pt(-604, 266, 0.49), 82, 34, 0.75, sand)
    for i in range(6):
        for j in range(3):
            p = pt(-635 + i * 11, 254 + j * 12, 1)
            rod(p, p + Z * 3, 0.083, steel)
            rod(p + Z * 3, p + Z * 4.25, 3.7, white if i % 2 else mint, 10, 0.01)
            box(p - X * 2, 0.8, 2.51, 0.35, plaster)
            box(p + X * 2, 0.8, 2.51, 0.35, plaster)
    flush("Marina   •   dry dock and cabanas")
    group("10   /   Beach Club and freeway")

    # Original dark palm silhouettes painted on the large aqua runoffs.
    def palm_paint(p, r):
        for i in range(10):
            d = az(i * pi / 5)
            lateral = left(d)
            for j in range(12):
                q = p + d * (r * j / 12) + lateral * (r * 0.21 * (j / 12) ** 2) + Z * 0.017
                for k in [-1, 1]:
                    poly(
                        [
                            q,
                            q + d * (0.095 * r),
                            q + d * (0.19 * r) + lateral * k * 0.11 * r * sin(pi * j / 12),
                        ],
                        teal,
                    )

    for j in [1100, 1190, 1340, 1480, 1550, 1650]:
        s = 1 if j < 1200 else -1
        p = at(j, s * 30, -0.17)
        ellipse(p, 24, 21, mint)
        palm_paint(p, 18)
    for i in [1100, 1160, 1210, 1390, 1440, 1520, 1580, 1640, 3110, 3450, 4840]:
        stands(i, 1 if i not in [1100, 1160, 1210] else -1, 12, 39)
    for a, b in [((568, -420), (635, -77)), ((635, -77), (768, 170)), ((768, 170), (895, 414))]:
        bridge(pt(*a), pt(*b), 31, 12.4)
    bridge(pt(805, -123), pt(562, 194), 14, 16.7)
    for i in [647, 911, 1300, 2425, 2934, 4390, 5020]:
        for k in range(7):
            p = at(i + 10 * k, -23 if i != 2425 else 24, -0.25)
            if nearest(p)[1] < 17:
                continue
            box(p, 9.5, 9.5, 6.1, plaster, heading(i))
            rod(p + Z * 3, p + Z * 6.65, 7.18, white, 4, 0.42)
    avenues(
        [
            (740, 1190, 18, 15, Palm),
            (1360, 1780, -18, 13, Palm),
            (1820, 2530, 20, 12, Palm),
            (2510, 3080, -17, 14, Palm),
            (3690, 4730, -16, 11, Pine),
            (4930, 5220, 19, 14, Palm),
        ]
    )
    flush("Flyovers and hospitality villages")
    views = [
        ("Stadium", pt(-530, 367, 222), pt(-134, 133, 26), 37),
        ("Yacht Club", pt(-806, 303, 76), pt(-640, 264, 9), 30),
        ("Miami Gardens", pt(207, -76, 117), pt(-137, 131, 18), 33),
        ("Underpasses", at(3300, 0.2, 2.1), at(3329, 0, 3.7), 20),
        ("Marina bend", at(1490, 0, 3.2), at(1523, -2, 3.5), 23),
        ("Autodrome", pt(140, 1340, 975), pt(-14, 116, 1), 29),
    ]
    markers = [
        (350, "Turn 1"),
        (1200, "Esses"),
        (1527, "Marina"),
        (3065, "Beach"),
        (3369, "Chicane"),
        (4816, "Hairpin"),
        (5150, "Stadium"),
    ]
    # Concourse, hospitality suites, car parks and access lanes around the bowl.
    c = pt(-147, 131, 0)
    box(stadium(0, 0, -0.52), 303, 261, 1.28, paving, u)
    for s in [-1, 1]:
        for j in range(-5, 6):
            p = stadium(22 * j, 121 * s, 0.16)
            if nearest(p)[1] < 20:
                continue
            plant(Palm, p, 1.4)
            box(p + v * (4 * s), 19, 5, 0.2, sage, u)
            for k in [-1, 1]:
                q = p + u * k * 7 + v * (4 * s)
                rod(q, q + Z * 6, 0.09, iron)
                box(q + Z * 6, 1.1, 0.54, 0.13, white)
        for j in [-1, 1]:
            p = stadium(111 * j, 87 * s, 0)
            rod(p, p + Z * 41, 13, concrete, 24)
            for z in range(5, 42, 5):
                rod(p + Z * z, p + Z * (z + 0.82), 16, white, 36)
                rod(p + Z * (z + 0.82), p + Z * (z + 2.01), 15.61, teal, 36)
    for k in range(14):
        p = stadium(-95 + 15 * k, -122, 0.3)
        if nearest(p)[1] < 17:
            continue
        box(p + Z * 4, 14, 12, 8, white, u)
        box(p + Z * 5, 14.2, 12.3, 3.1, glass, u)
        box(p + Z * 8.3, 15, 14, 0.65, white, u)
    screen(stadium(0, -123, 18), u, 40, 15, "M I A M I", white, coral)
    for i in [620, 800, 1030, 1310, 1690, 1930, 2350, 2510, 2860, 3690, 3980, 4470, 4670]:
        for j in range(8):
            p = at(i + j * 13, 30, -0.46)
            if nearest(p)[1] < 21:
                continue
            box(p, 12, 17, 9, plaster, heading(i))
            box(p + Z * 3.5, 12.3, 17.5, 2.9, glass, heading(i))
            box(p + Z * 5.6, 13, 18, 0.54, white, heading(i))
            plant(Palm, p + left(heading(i)) * 10, 1.35)
    flush("Stadium concourses and suites")
    for k, (x, y, angle, n, m) in enumerate(
        [
            (335, 135, 0.04, 33, 16),
            (476, 64, 0.1, 17, 16),
            (-483, 33, 0.15, 25, 16),
            (-643, 12, 0.23, 27, 15),
            (300, 576, 0.19, 43, 14),
            (-490, 559, 0.12, 44, 12),
            (-127, -349, 0.09, 45, 12),
            (390, -318, 0.04, 28, 10),
        ]
    ):
        a = az(angle)
        b = left(a)
        center = pt(x, y, 0.27)
        box(center - Z * 0.47, n * 3.45 + 14, m * 8 + 8, 1.11, paving, a)
        for i in range(n):
            for j in range(m):
                p = center + a * (i - n * 0.5) * 3.45 + b * ((j - m * 0.5) * 8 + (-1) ** j * 1.38)
                if nearest(p)[1] < 16:
                    continue
                box(p + a * 1.7 + Z * 0.1, 0.12, 5.21, 0.036, white, a)
                if rng.random() < 0.19:
                    continue
                col = choice([white, white, glass, red, black, steel, iron, blue])
                box(p + Z * 0.66, 1.9, 4.5, 1.07, col, a)
                box(p + Z * 1.28, 1.75, 2.44, 0.58, glass, a)
                box(p + Z * 1.61, 1.71, 2.31, 0.096, col, a)
        for i in range(n // 4):
            plant(Palm, center + a * (i * 13 - n * 1.5) + b * (m * 4), 1.5)
        flush("Parking   •   " + str(k))
    views[3] = ("Freeway chicane", at(3375, 0, 2.3), at(3396, 0, 3.5), 19)

if sg:
    group("08   /   Anderson Bridge and Fullerton")
    d = nearest(pt(-1240, 492))[0]
    for j in range(9):
        i = d - 36 + j * 9

        def hoop(k, r=0):
            a = pi * k / 24
            return at(i, cos(a) * (8.6 + r), 3.64 + (6.62 + r) * sin(a))

        for k in range(24):
            for layer in (0, 0.69):
                rod(hoop(k, layer), hoop(k + 1, layer), 0.117, plaster)
            rod(hoop(k), hoop(k + 1, 0.69), 0.081, white)
            rod(hoop(k, 0.69), hoop(k + 1), 0.063, white)
        for side in [-1, 1]:
            rod(at(i, side * 8.62, -4), at(i, side * 8.62, 4), 0.33, white)
            if j == 8:
                continue
            for z in (1, 4, 5.3):
                rod(at(i, side * 8.44, z), at(i + 9, side * 8.44, z), 0.14, plaster)
            for k in range(5):
                for s in (-1, 1):
                    rod(
                        at(i + k * 1.8, side * 8.44, 3 + s * 2.2),
                        at(i + (k + 1) * 1.8, side * 8.44, 3 - s * 2.2),
                        0.092,
                        white,
                    )
        if j < 8:
            rod(hoop(12), at(i + 9, 0, 10.26), 0.09, white)
    for i in (d - 39, d + 39):
        for s in [-1, 1]:
            p = at(i, s * 8.87)
            box(p + Z * 5, 2.35, 2.35, 14, plaster, heading(i))
            for z in [3.5, 10.9, 12.15]:
                box(p + Z * z, 3, 3, 0.45, pearl, heading(i))
            rod(p + Z * 12, p + Z * 14.2, 0.82, gold, 10, 0.26)
    flush("Nine portals and cross bracing")
    a, b = pt(-1179, 610, 0.6), pt(-1269, 559, 0.6)
    u = unit(b - a)
    v = -left(u)
    block(a, b, 56, 6, ivory, 5)
    for j in range(24):
        p = a + u * (2 + j * 4.3) + v * 2
        rod(p + Z * 4, p + Z * 26, 0.78, plaster, 12)
        for z in (4, 5, 25, 26):
            box(p + Z * z, 2.16, 2.14, 0.48, ivory, u)
        if j % 3 == 0:
            source = light("Façade wash", p + v * 5 + Z * 17, 1250, 6, (1, 0.63, 0.33))
            source.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
    for z in (5, 26, 30):
        span(a + Z * z + v * 2, b + Z * z + v * 2, 2, 0.51, gold)
    screen((a + b) * 0.5 + v * 3 + Z * 28, u, 42, 3.2, "T H E   F U L L E R T O N", pearl, stone, 2.04)
    flush("Fullerton   •   river colonnade")
    group("09   /   Marina Bay")
    # Hotel slabs curl out at the base. The deck overhangs the northern tower.
    c = pt(-400, 926)
    u = unit(pt(0.427, -0.904))
    v = left(u)

    def hotel(x, y, z, origin=c, east=u, north=v):
        return origin + east * x + north * y + Z * z

    for x in [-106, 0, 106]:

        def edge(f, s, b):
            t = f / 55
            return hotel(x + s * 36, b * 18 + 28 * (1 - t) ** 2, t * 193)

        for f in range(55):
            for side in (-1, 1):
                a, b = edge(f, -1, side), edge(f, 1, side)
                poly([a, b, edge(f + 1, 1, side), edge(f + 1, -1, side)], nightglass)
                span(a, b, 0.53, 0.46, bronze)
                for j in range(20):
                    p = a + u * (j * 3.6 + 0.19) + v * side * 0.21
                    panel(p, p + u * 3.12, 2.14, choice([*rooms, glass, glass, glass, glass, glass, glass]))
                for sign in [-1, 1]:
                    rod(edge(f, sign, side), edge(f + 1, sign, side), 0.42, gold)
                poly(
                    [edge(f, side, -1), edge(f, side, 1), edge(f + 1, side, 1), edge(f + 1, side, -1)], ivory
                )
        flush("Marina Bay Sands   •   " + str(x))

    def deck(z, length, w):
        return [hotel(18 + length * cos(k * pi / 48), w * sin(k * pi / 48), z) for k in range(96)]

    solid(deck(191, 156, 21), deck(199, 179, 28), bronze, sage)
    for z in (195, 197, 199):
        for a, b in ring(deck(z, 167 + (z - 195) * 3, 25 + (z - 195) * 0.8)):
            rod(a, b, 0.58, gold)
    ellipse(hotel(6, 6, 199.28), 83, 11, ice, 64, u)
    for j in range(-13, 15):
        plant(Palm, hotel(j * 10, -9, 199), 0.84)
    flush("SkyPark   •   infinity pool")
    for x, y, w, h in [
        (-1330, 754, 62, 245),
        (-1421, 766, 66, 214),
        (-1350, 840, 59, 185),
        (-1210, 940, 54, 255),
        (-1282, 856, 45, 224),
        (-1150, 1140, 54, 209),
        (-972, 1242, 93, 230),
        (-880, 1186, 70, 187),
        (-1104, 1171, 72, 254),
    ]:
        tower(pt(x, y), w, 55, h, nightglass, az(0.51), choice([ice, pearl, gold]))
    flush("Financial district")
    wheel(pt(-105, 258, 87), 75, az(0.61), 28, indigo)
    ellipse(pt(-105, 258, 1), 52, 41, ground)
    flush("Singapore Flyer   •   28 capsules")
    group("10   /   Sheares and Esplanade")
    for x, y, a, b in [
        (-292, 510, -279, 122),
        (-279, 122, -268, -4),
        (-268, -4, -222, -109),
        (-222, -109, -83, -218),
        (-83, -218, 151, -264),
    ]:
        bridge(pt(x, y), pt(a, b), 24, 23)
    bridge(pt(-299, 422), pt(-318, -40), 13, 14)
    flush("Benjamin Sheares Bridge")
    # Spiked sunshades on the two performing arts domes.
    for c in (pt(-992, 246), pt(-905, 295)):

        def dome(i, j):
            a = i * pi / 24
            b = (j + (i % 2) * 0.5) * pi / 30
            return c + pt(60 * cos(a) * cos(b), 43 * cos(a) * sin(b), 36 * sin(a))

        for i in range(12):
            for j in range(60):
                a, b, q, r = dome(i, j), dome(i, j + 1), dome(i + 1, j), dome(i + 1, j + 1)
                mid = (a + b + r + q) * 0.25 + Z * 2.13
                for k, t in enumerate([a, b, r, q]):
                    poly([t, [b, r, q, a][k], mid], [bronze, stone, gold, steel][k])
    flush("Esplanade   •   sunshades")
    avenues(
        [
            (580, 1180, 14, 13, Palm),
            (1350, 2490, -13, 14, Pine),
            (2490, 2710, 12, 13, Pine),
            (3010, 3480, -13, 17, Palm),
            (3930, 4190, -14, 14, Palm),
        ]
    )
    for i in (337, 614, 938, 1830, 2370, 3910, 3970, 4030, 4090):
        stands(i, -1, 13, 40, 28 if native and i == 337 else 12)
    views = [
        ("Anderson Bridge", at(d - 44, 0.23, 2.2), at(d + 6, 0, 6.35), 24),
        ("Singapore Flyer", pt(68, 465, 92), pt(-105, 258, 83), 24),
        ("Marina Bay Sands", pt(-1021, 341, 64), pt(-400, 924, 90), 41),
        ("Fullerton", pt(-1296, 368, 55), pt(-1232, 528, 17), 29),
        ("Sheares Viaduct", at(4138, 0, 1.5), at(4181, 0, 5.3), 19),
        ("Marina Bay", pt(527, 1280, 870), pt(-632, 170, 3), 29),
    ]
    markers = [
        (375, "Turn 1"),
        (906, "Raffles Boulevard"),
        (1941, "Stamford"),
        (2562, "Sling"),
        (d, "Anderson Bridge"),
        (2972, "Fullerton"),
        (3940, "Bay"),
        (4300, "Sheares"),
        (4550, "Flyer"),
    ]
    # Continuous low waterfront beneath the hotel and lit pier line.
    box(hotel(0, -20, 2), 483, 137, 8, concrete, u)
    for s in (-1, 1):
        box(hotel(0, s * 43 - 19, 12), 421, 34, 17, glass, u)
        for z in [7, 14, 20]:
            box(hotel(0, s * 43 - 19, z), 422, 35, 0.48, gold, u)
    for i in range(-13, 14):
        p = hotel(16 * i, 53, 4)
        plant(Palm, p, 0.96)
        rod(p, p + Z * 4, 0.13, pearl)
    for i in range(10):
        p = pt(-530, 655, 8)
        a = az(i * pi / 5)
        b = left(a)
        for k in range(8):

            def petal(f, s):
                t = f / 8
                return p + a * (12 + 43 * t) + b * (4 + 10 * t) * s + Z * (4 + t * t * 32)

            poly([petal(k, -1), petal(k, 1), petal(k + 1, 1), petal(k + 1, -1)], plaster)
            rod(petal(k, -1), petal(k + 1, -1), 0.31, ice)
        rod(p - Z * 8, petal(0, 0), 3, plaster)
    for i in range(0, 400, 12):
        p = pt(-820 + i, 255, 0.5)
        rod(p - Z * 2, p + Z * 3, 0.11, steel)
        rod(p + Z * 3, p + Z * 3.48, 0.28, gold)
        span(p, p + X * 12, 3, 1.27, stone)
    for i in range(13):
        p = pt(-1180 - i * 34, 990 + i * 11, 0)
        tower(p, 31, 37, uniform(55, 132), nightglass, az(0.15), gold if i % 2 else ice)
    flush("Bay promenade   •   lotus and podium")
if lv:
    group("08   /   Sphere and Koval Lane")
    # A continuous original LED design in spherical coordinates. No external images.
    spectrum = [
        neon("Spectrum " + str(i), col, 1.36)
        for i, col in enumerate(
            [
                "110847",
                "141398",
                "224ce9",
                "19cdfd",
                "48edff",
                "f5d994",
                "fc650a",
                "ff3553",
                "c811a8",
                "671aaf",
            ]
        )
    ]
    c = pt(-77, -1262, 26)

    def shell(a, b, r):
        return c + r * (az(a) * cos(b) + Z * sin(b))

    for k in range(110):
        y = -0.273 + k * (pi / 2 + 0.272) / 110
        y2 = -0.273 + (k + 1) * (pi / 2 + 0.272) / 110
        for j in range(256):
            a = j * pi / 128
            b = (j + 1) * pi / 128
            f = sin(4 * a + 6 * y + 2.3 * sin(a * 3 + y * 6)) * 0.34 + sin(9 * y - 2 * a) * 0.16 + 0.5
            m = spectrum[min(9, int(f * 10))]
            if j % 6 == 1 and k % 5 == 0:
                m = pearl if rng.random() < 0.45 else m
            poly([shell(a, y, 87), shell(b, y, 87), shell(b, y2, 87), shell(a, y2, 87)], m)
    rod(c - Z * 29, c - Z * 17, 91, glass, 88)
    for h in [4, 8, 11]:
        for j in range(96):
            rod(
                c + az(j * pi / 48) * 91 + Z * (h - 26),
                c + az((j + 1) * pi / 48) * 91 + Z * (h - 26),
                0.36,
                pink,
            )
    for j in range(12):
        p = c + az(j * pi / 6) * 94
        light("LED spill", p, 8500, 31, (0.23, 0.17, 1) if j % 2 else (1, 0.036, 0.23))
    flush("Exosphere   •   electric tides")
    wheel(pt(-626, -856, 91), 79, az(0.29), 28, pink)
    flush("High Roller")
    for i in [1575, 1640, 1710, 1780, 1840, 1910, 2110, 2210, 2270]:
        stands(i, 1, 14, 42)
    group("09   /   Paris Las Vegas")
    base = pt(-986, -282, 14)

    def leg(i, z):
        w = 1.2 + 24 * max(0, 1 - z / 150) ** 3.75 + 7 * (1 - z / 150)
        return base + pt(w * (-1 if i in [0, 3] else 1), w * (-1 if i < 2 else 1), z)

    for j in range(38):
        h = j * 4
        color = hot if j < 10 else gold if j < 25 else indigo
        for i in range(4):
            n = (i + 1) % 4
            a, b, f, g = leg(i, h), leg(n, h), leg(i, h + 4), leg(n, h + 4)
            rod(a, f, 0.81 if j < 15 else 0.43, color)
            if j >= 6:
                rod(a, b, 0.22, gold)
                rod(a, g, 0.15, color)
                rod(b, f, 0.15, color)
            else:
                for offset in [X, Y]:
                    rod(a + offset * 2.6, f - offset * 2.6, 0.28, gold)
                    rod(a - offset * 2.6, f + offset * 2.6, 0.28, hot)
            if j == 0:
                arch(a, b, 22, 0.77, gold)
    for z, w in [(27, 38), (58, 23), (138, 9)]:
        box(base + Z * z, w, w, 3.3, iron)
        box(base + Z * (z + 1.7), w + 0.5, w + 0.5, 0.72, gold)
    rod(base + Z * 151, base + Z * 166, 0.71, pearl, 8, 0.15)
    c = pt(-1025, -378, 59)
    rod(c - Z * 46, c - Z * 16, 4.9, iron, 16)
    for k in range(23):
        for j in range(36):

            def balloon(i, h):
                a = (h / 23 - 0.5) * pi
                return c + az(i * pi / 18) * cos(a) * 16.2 + Z * sin(a) * 19.4

            a, b, q, r = balloon(j, k), balloon(j + 1, k), balloon(j + 1, k + 1), balloon(j, k + 1)
            poly([a, b, q, r], spectrum[1 if j % 2 else 2])
            if j % 3 == 0:
                rod(a, r, 0.18, gold)
            if k in (5, 9, 14, 18):
                rod(a, b, 0.31, gold)
    screen(c - X * 16.5, -Y, 23, 6.5, "P A R I S", hot, navy, 4.17)
    for k in [18, 24, 27]:
        rod(c - Z * k, c - Z * (k + 0.7), 7.1, gold, 20)
    flush("Eiffel lattice and balloon")
    for j in range(4):
        a = az(pi / 4 + j * pi / 2)
        tower(pt(-836, -265, 14) + a * 51, 104, 43, 112, stone, a, gold)
        for k in [-1, 1]:
            p = pt(-836, -265, 14) + a * 99 + left(a) * k * 16
            cupola(p + Z * 112, 6.6, gold)
            rod(p, p + Z * 113, 5, bronze, 12)
    flush("Hotel wings")
    group("10   /   The Strip and Bellagio")
    for j in range(7):
        a = az((j - 3) * 0.142)
        p = pt(-1359, -329, 13) + a * 92
        tower(p, 34, 59, 116 + 7 * (j == 3), stone, a, gold)
    c = pt(-1164, -333, 14.3)
    ellipse(c, 73, 136, sea, 100)
    for k in range(91):
        p = c + pt(18 * cos(k * 0.064), k * 2.59 - 116)
        height = 7 + 14 * (0.5 + 0.5 * cos(k * 0.31)) + 13 * (0.5 + 0.5 * sin(k * 0.13))
        rod(p, p + Z * height + X * 4, 0.31, ice, 5, 0.069)
        rod(p + X * 3, p + Z * height * 0.73 + X * 10, 0.24, pearl, 5, 0.11)
    flush("Fountain pool")
    for i in range(3480, 5070, 39):
        for s in [-1, 1]:
            if (s == -1 and 4470 < i < 4780) or (s == 1 and 4450 < i < 4820):
                continue
            u = -s * heading(i)
            p = at(i, s * 34, 0)
            height = choice([9, 14, 19, 26])
            box(p + Z * height / 2, 38, 15, height, choice([slate, bronze, glass]), u)
            for k in range(3):
                screen(
                    p + Z * (height * 0.65) - left(u) * 8 + u * (k - 1) * 11.6,
                    u,
                    10.9,
                    height * 0.57,
                    choice(["VEGAS", "777", "LAS", "NEON", "ACE", "VIVA", "LUCKY", "SHOW"]),
                    choice([pink, gold, ice, hot, pearl]),
                    choice([blue, black, violet]),
                )
            for z in [2, 3, height]:
                box(p + Z * z - left(u) * 7.72, 38, 0.5, 0.32, choice([pink, hot, ice, gold]), u)
            if i % 5 == 0:
                screen(p + Z * (height + 5), u, 31, 9, "L A S   V E G A S", gold, black)
    flush("Marquees   •   Las Vegas Boulevard")
    avenues([(3540, 5000, -17, 17, Palm), (3560, 5020, 16, 19, Palm), (1050, 1490, -14, 15, Palm)])
    for i in [4100, 4870, 5010]:
        bridge(at(i, -39, 0), at(i, 39, 0), 6, 7.6)
    flush("Pedestrian crossings")
    views = [
        ("Sphere", pt(216, -1113, 93), pt(-62, -1260, 42), 32),
        ("Paris", pt(-1166, -460, 94), pt(-964, -284, 78), 22),
        ("The Strip", at(4456, 0.4, 3.6), at(4544, -7, 12.7), 18),
        ("High Roller", pt(-460, -599, 102), pt(-655, -861, 85), 25),
        ("Bellagio", pt(-952, -127, 135), pt(-1223, -330, 65), 26),
        ("Las Vegas", pt(712, 814, 1574), pt(-547, -792, 6), 32),
    ]
    markers = [
        (240, "Turn 1"),
        (1518, "Koval"),
        (1981, "Sphere"),
        (3149, "Boulevard"),
        (4140, "High Roller"),
        (4660, "Paris"),
        (5109, "Chicane"),
    ]
    # A second row of lower storefronts screens the bases of the resorts.
    for i in range(4410, 4820, 22):
        for side in [-1, 1]:
            if native and side == 1 and 4460 < i < 4750:
                continue
            p = at(i, side * 22, -0.42)
            u = heading(i) * (-side)
            for k in [-1, 0, 1]:
                box(p + u * k * 6.8 + Z * 2.6, 6.57, 6.1, 5.6, nightglass, u)
                for s in (-1, 1):
                    q = p + u * (k * 6.8 + 3 * s) - left(u) * 3.17
                    rod(q, q + Z * 5.6, 0.094, gold)
            screen(
                p + Z * 6.2 - left(u) * 3.31,
                u,
                20.9,
                1.74,
                choice(
                    [
                        "B O U L E V A R D",
                        "L A S    V E G A S",
                        "P A R I S" if side == -1 else "B E L L A G I O",
                    ]
                ),
                gold,
                black,
                1.04,
            )
    for i in range(18):
        p = pt(-1267, -493 + 19 * i, 13)
        plant(Palm, p, 1.64)
        rod(p, p + Z * 6, 0.15, gold)
    flush("Boulevard   •   promenade")
    for i in range(24):
        p = pt(-112 + 83 * cos(i * pi / 12), -1262 + 97 * sin(i * pi / 12), 1.42)
        if nearest(p)[1] > 20:
            box(p, 13, 10, 5.8, meshblack)
            box(p + Z * 2.97, 14, 11, 0.27, ice if i % 2 else pink)
    flush("Sphere concourse")
if night:
    group("10B   /   City at night")
    # Warm street lamps and traces of traffic away from the racing surface.
    for w, points in data["roads"]:
        if w < 8:
            continue
        for j in range(0, len(points), 4):
            x, y, z, d = points[j]
            if d < 19 or z < -0.74 or (native and pit_tree.find((x, -y, 0))[2] < 6):
                continue
            p = pt(x, y, z)
            rod(p, p + Z * 5.7, 0.084, iron, 4)
            box(p + Z * 5.8, 1, 0.43, 0.35, gold)
            if j % 8 == 0:
                box(p + X * 2 + Z * 0.39, 1.11, 2.38, 0.8, glass)
                box(p + X * 2 + Y + Z * 0.58, 0.94, 0.24, 0.21, hot)
    flush("Street lighting")
if sg:
    group("10C   /   Bayfront")
    for i in range(11):
        a = pt(-292 + i * 24, 369, 1.67)
        if nearest(a)[1] > 22:
            box(a, 22, 12, 5.4, glass)
            box(a + Z * 3.1, 24, 14, 0.53, ice)
            plant(Palm, a + Y * 8, 1.2)
    for j in range(30):
        a = az(j * pi / 15)
        p = pt(-105, 258, 1) + a * 46
        if nearest(p)[1] > 14:
            plant(Palm, p, 1.38)
            rod(p, p + Z * 4, 0.11, gold)
    for i in range(10):
        p = pt(-105, 258, 0) + X * (i - 5) * 7
        box(p + Z * 3.5, 6.9, 34, 6, nightglass)
        box(p + Z * 6.67, 6.95, 35, 0.37, ice)
    flush("Flyer plaza")
    for j in range(18):
        p = pt(-1180 - j * 36, 713 - j * 17, 2)
        if nearest(p)[1] > 60:
            tower(p, 29, 29, uniform(50, 131), slate, az(-0.45), choice([pearl, ice]))
    flush("Riverfront")
if ba:
    group("10B   /   Boulevard promenade")
    # Walks, seating and paved aprons around the old city walls.
    c = pt(-1359, 727, 0.9)
    ellipse(c, 46, 34, ground)
    for r in (21, 25, 29, 33):
        for j in range(60):
            p = c + az(j * pi / 30) * r
            q = c + az((j + 1) * pi / 30) * r
            if nearest(p)[1] > 12:
                span(p, q, 0.39, 0.15, ivory)
    for j in range(16):
        p = c + az(j * pi / 8) * 23
        if nearest(p)[1] < 14:
            continue
        box(p + Z * 0.8, 3, 0.79, 0.51, cedar, az(j * pi / 8))
        rod(p, p + Z * 4.5, 0.094, iron)
        rod(p + Z * 4.5, p + Z * 5.18, 0.23, plaster, 6, 0.35)
        rod(p + Z * 5.18, p + Z * 5.46, 0.37, iron, 6, 0.04)
    for i in range(4330, 5840, 6):
        for side in [29, 54]:
            a, b = at(i, side, 0.12), at(i + 6, side, 0.12)
            if nearest(a)[1] > 15:
                span(a, b, 6.44, 0.38, ivory)
    for i in range(2660, 2905, 10):
        p = at(i, -25)
        if nearest(p)[1] > 16:
            plant(Pine, p, uniform(0.7, 1.16))
    for k in range(14):
        p = pt(-44 + 9 * k, -62 - 3.9 * k, 0.68)
        if nearest(p)[1] > 20:
            box(p, 8.93, 23, 0.59, stone, az(0.41))
            plant(Pine, p, 1.17)
    flush("Esplanade and tower square")
    views[2] = ("Maiden Tower", pt(-1290, 776, 31), pt(-1357, 726, 14), 37)
    views[4] = ("Old City climb", pt(-1289, 368, 81), pt(-1404, 437, 9), 32)
if mi:
    group("10B   /   Stadium campus")
    # Keep the transport concourse within the grounds, clear of the race line.
    for j in range(-9, 10):
        p = stadium(j * 13, 127, 0.53)
        if nearest(p)[1] > 20:
            box(p, 13, 20, 0.32, concrete, u)
            plant(Palm, p + v * 6, 1.6)
    for i in range(620, 1090, 13):
        p = at(i, 21, 0.43)
        if nearest(p)[1] > 16:
            plant(Palm, p, 1.35)
    for i in range(3260, 3620, 8):
        p = at(i, -23, -0.48)
        if nearest(p)[1] > 16:
            plant(Pine, p, 1.3)
    for x, y in [(165, 149), (-445, 193), (-168, -98), (230, 261), (-623, 377)]:
        p = pt(x, y, 0.24)
        if nearest(p)[1] < 22:
            continue
        rod(p, p + Z * 23, 0.86, iron)
        screen(p + Z * 21, u, 28, 13, "M I A M I", white, coral)
    for j in range(35):
        p = pt(206 + j * 9, 274, 0.43)
        if nearest(p)[1] > 20:
            box(p, 8.97, 43, 0.55, concrete)
            plant(Palm, p + Y * 15, 1.24)
            box(p, 8.6, 13, 4.6, glass)
            rod(p + Z * 2.34, p + Z * 5.42, 6.83, white, 4, 0.08)
    for j in range(16):
        p = pt(-637 + 10 * j, 236, 0.97)
        if nearest(p)[1] > 20:
            plant(Palm, p, 1.26)
    flush("Plazas and hospitality")
    views[2] = ("Start straight", at(-117, 0, 5.3), at(13, 14, 10), 25)
if lv:
    # Six beams at the starting gantry and a low LED canopy on the pit side.
    for i in range(-118, 127, 6):
        a, b = at(i, 17, 13), at(i + 6, 17, 13)
        rod(a, b, 0.26, hot)
        rod(a + Z * 0.63, b + Z * 0.63, 0.22, pearl)
    flush("Pit canopy")
    views[4] = ("Bellagio", pt(-952, -127, 135), pt(-1223, -330, 65), 26)
if native:
    infrastructure.apron(site, *infrastructure.GARAGES[key])
    if lv:
        vegas.strip(site)
        vegas.plazas(site)
    else:
        infrastructure.dress(site)
    infrastructure.seat_plants(site)

finish(views, markers, native_dir)
