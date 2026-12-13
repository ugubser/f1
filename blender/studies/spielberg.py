"""Red Bull Ring, Austrian Grand Prix 2024. Metres along Verstappen's lap 68."""

# ruff: noqa: E402
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import studio as s
import styria
from events import Venue
from trackside import Z

if s.key != "Spielberg":
    raise ValueError("Expected the Spielberg survey")

# The level start grid is below the main hillside. The qualifying lap
# provides the kerb and paint stations, the race lap the road itself.
# fmt: off
WIDTH = {0:13.1, 272:13, 402:12.62, 438:12.83, 714:12.8, 1270:12.9, 1344:13.0,
         1465:12.52, 2040:12.48, 2157:13.0, 2250:12.86, 2510:12.54, 2670:12.85,
         2770:12.57, 3020:12.46, 3197:12.72, 3340:12.6, 3712:12.95,
         3870:12.61, 3928:12.96, 4046:13.0, 4230:13.1}
WALL = {int(side):dict(enumerate(m["wall"])) for side,m in s.data["margins"].items()}
GRAVEL = {int(side):m["gravel"] for side,m in s.data["margins"].items()}
KERBS = [
 (274,400,-1,1.37),(400,449,1,1.31),(440,543,-1,1.65),
 (891,934,-1,1.38),(1140,1330,-1,1.36),(1333,1373,1,1.4),(1375,1511,-1,1.47),
 (1983,2129,-1,1.22),(2141,2204,1,1.23),(2205,2331,-1,1.45),
 (2518,2659,1,1.36),(2660,2764,-1,1.34),(2771,2891,1,1.47),
 (2934,3062,-1,1.49),(3108,3231,1,1.26),(3263,3398,-1,1.34),
 (3550,3711,-1,1.4),(3721,3801,1,1.34),(3802,3899,-1,1.52),
 (3910,3966,1,1.26),(3967,4072,-1,1.49)]
NAMES = ["Niki Lauda", "Uphill kink", "Remus", "Schlossgold", "Rauch approach",
         "Rauch", "Würth", "Valley exit", "Jochen Rindt", "Red Bull Mobile"]
BLOCKS = [(448,535,-1),(882,1041,1),(1336,1405,-1),(2147,2336,-1),
          (2623,2798,1),(2931,3183,1),(3137,3392,-1),(3740,3854,-1),(3934,4031,-1)]
# fmt: on


def fork(i, side):
    return side > 0 and (363 <= i < 390 or 3864 <= i < 3889)


def boards(i, side):
    if any(a <= i < b and side == d for a, b, d in BLOCKS):
        return None
    for end, tile in [
        (425, "air"),
        (546, "air" if side > 0 else None),
        (773, "compute" if side > 0 else None),
        (936, None),
        (1122, None),
        (1250, "time"),
        (1385, None),
        (1614, "time"),
        (1850, None),
        (2129, "tyre"),
        (2171, "black"),
        (2426, "event"),
        (2665, "computer" if side > 0 else "event"),
        (2798, None),
        (2942, "zero"),
        (3080, "drive"),
        (3420, "zero"),
        (3706, None),
        (3832, "event"),
    ]:
        if i < end:
            return tile
    return "air"


def verge(r):
    """Each strip meets the same measured edge at both ends of every station."""
    for side in (-1, 1):

        def section(j):
            i = j % s.N
            edge = r.limit(i, side)
            outside = r.barrier(i, side) + 0.26
            near, far = GRAVEL[side][i]
            if side < 0:
                # The two new narrow gravel beds at T9 and T10 sit against
                # the kerb, with Austrian tricolours beyond the gravel.
                if 3786 <= i <= 3897 or 3964 <= i <= 4082:
                    near, far = edge + 1.61, edge + 4.18
                if 433 <= i <= 577 or 1354 <= i <= 1495:
                    near = max(near, edge + 9.8)
            elif 2772 <= i <= 2894:
                near = edge + 1.6
            a = min(outside, max(near, edge))
            b = min(outside, max(far, a))
            return [
                r.at(j, side * d, -0.008 - 0.074 * (d - edge) / (outside - edge)) for d in (edge, a, b, outside)
            ]

        for i in range(s.N):
            if fork(i, side) or (side > 0 and 390 <= i < 524):
                continue
            a, b = section(i), section(i + 1)
            inner, outer = r.grass, r.grass
            if side < 0:
                if any(
                    x <= i < y
                    for x, y in [(374, 556), (882, 1050), (1296, 1512), (2130, 2290), (3134, 3378), (3711, 4090)]
                ):
                    inner = r.pavement
                if 390 <= i < 550 or 1328 <= i < 1510 or 3742 <= i < 4085:
                    outer = r.pavement
            elif 385 <= i < 519 or 765 <= i < 1118 or 3850 <= i < 4120:
                inner = outer = r.pavement
                if 768 <= i < 892:
                    inner = outer = r.grass
            for j, material in enumerate((inner, r.sand, outer)):
                if a[j] == a[j + 1] and b[j] == b[j + 1]:
                    continue
                s.poly([a[j], a[j + 1], b[j + 1], b[j]][::side], material)
    s.flush("Verge and traps")["contact_material"] = r.pavement.name


def alternative_routes(r):
    """Two different forks uphill. The club cut-through turns to the right,
    then the motorcycle track crosses from left to right. Both are closed
    for the Grand Prix. Use the same slope and station normals as the F1 line.
    """
    from trackside import interpolate

    violet = s.mat("Schikane · edge", "292957", grain=4.6)
    red = s.mat("Schikane · Österreich", "d91731", grain=4.3)

    def marker(i, d, z):
        return r.at(
            i,
            d,
            z
            - 0.007
            - 0.074
            * max(0, (abs(d) - r.limit(i, 1 if d > 0 else -1)))
            / (r.barrier(i, 1 if d > 0 else -1) - r.limit(i, 1 if d > 0 else -1) + 0.26),
        )

    # Limit of the aggregate at the crossing of the two layouts.
    def ribbon(start, end, guide, side, color, level):
        def row(i):
            near, far = guide(i)
            limit = r.barrier(i, side) - 0.18
            return [marker(i, side * min(limit, d), level) for d in (near, far)]

        for i in range(start, end):
            a, b = row(i), row(i + 1)
            if a[0] != a[1] or b[0] != b[1]:
                s.poly(a[::side] + b[::-side], color)

    route = interpolate(
        {
            823: -2.4,
            844: -5.6,
            857: -8.4,
            902: -21.9,
            911: -22.7,
            916: -21.1,
            936: 0,
            953: 19.1,
            960: 24,
            967: 26.44,
            973: 25.74,
            981: 23,
            1079: 0,
        },
        s.N,
    )
    for start, end, side in [(825, 942, -1), (930, 1080, 1)]:

        def centre(k):
            return side * route[k]

        # Strip and white lines fall away with the cross-section. Clip
        # at the F1 edge so paint never crosses the live car trajectories.
        for lo, hi, mat, z in [
            (-6.4, 6.4, r.pavement, 0.012),
            (5.66, 6.7, violet, 0.016),
            (5.48, 5.68, s.white, 0.019),
            (-6.4, -5.4, violet, 0.016),
            (-5.42, -5.23, s.white, 0.019),
        ]:

            def clipped(k):
                edge = r.limit(k, side) + 0.16
                return max(centre(k) + lo, edge), max(centre(k) + hi, edge)

            ribbon(start, end, clipped, side, mat, z)
    # White and scarlet triangles face each other across the live straight.
    for start, apex, end, side in [(840, 908, 928, -1), (945, 968, 1038, 1)]:

        def triangle(k):
            a = r.limit(k, side) + 0.35
            b = centre(k) - 6.73
            w = max(0, min(b - a, (end - k) * 0.87, (k - start) * 0.83))
            return a, w

        for x, y, mat, z in [(0, 1, violet, 0.026), (0.063, 0.936, red, 0.029), (0.063, 0.936, s.white, 0.032)]:

            def flag(k):
                a, w = triangle(k)
                if mat == s.white:
                    ratio = (k - apex) * side / 10.1
                    return a + w * max(x, min(y, ratio - 0.28)), a + w * max(x, min(y, ratio + 0.28))
                return a + x * w, a + y * w

            ribbon(start, end, flag, side, mat, z)
    # The club circuit branches before the crossing. A narrow wedge of
    # grass separates the two routes and the far service road.
    club = interpolate({774: 0, 793: 11.6, 806: 29.4, 815: 48}, s.N)
    for lo, hi, mat, z in [
        (-6.8, 6.8, r.pavement, 0.012),
        (-6.8, -6.57, s.white, 0.02),
        (6.57, 6.8, s.white, 0.02),
    ]:
        ribbon(
            772,
            816,
            lambda k: (max(r.limit(k, 1) + 0.19, club[k] + lo), max(r.limit(k, 1) + 0.19, club[k] + hi)),
            1,
            mat,
            z,
        )
    for i in range(891, 987):
        d = r.limit(i, 1) + 5.17
        if i < 908 or d + 0.88 >= r.barrier(i, 1):
            continue
        a, b = [marker(j, r.limit(j, 1) + 5.17, -0.06) for j in (i, i + 1)]
        s.span(a + Z * 0.59, b + Z * 0.59, 0.53, 1.28, [s.white, violet][i // 5 % 2])
    s.flush("T2 · motorcycle chicane and club link")


def paint(r):
    purple = s.mat("Asphalt · violet", "353070", grain=5.3)
    scarlet = s.mat("Runoff · Austrian red", "ca1930", grain=3.6)
    lime = s.mat("Kerb · fluorescent", "d5df14")
    dark = s.mat("Service hatching", "162448")
    for start, end, side, gap, width, colour in [
        (280, 399, -1, 1.37, 0.87, purple),
        (445, 554, -1, 1.62, 1.38, purple),
        (466, 602, -1, 3, 3.17, r.green),
        (463, 510, -1, 1.68, 0.17, lime),
        (681, 774, 1, 0, 1.24, purple),
        (817, 905, 1, 0, 1.24, purple),
        (919, 1180, -1, 0, 1.81, purple),
        (1141, 1330, -1, 1.39, 1.65, purple),
        (1369, 1509, -1, 1.48, 1.5, purple),
        (1379, 1468, -1, 1.62, 0.27, lime),
        (1983, 2134, -1, 1.27, 1.37, purple),
        (2203, 2329, -1, 1.42, 1.01, purple),
        (2483, 2641, 1, 1.32, 0.38, purple),
        (2771, 2893, 1, 1.44, 0.22, purple),
        (3100, 3235, 1, 1.23, 1.58, purple),
        (3254, 3422, -1, 1.31, 1.56, purple),
        (3389, 3554, -1, 0, 1.21, purple),
        (3535, 3711, -1, 1.38, 1.06, purple),
        (3789, 3901, -1, 1.46, 0.24, purple),
        (3963, 4073, -1, 1.46, 0.33, purple),
        (4069, 4175, -1, 0, 1.53, purple),
    ]:
        r.stripes(start, end, side, width, colour, gap, 0.026 if colour == lime else 0.01)
    # Extend and taper each band with the barrier. Straight, fixed-width
    # rectangles would cross the fence at both ends of each escape road.
    for start, end, gap, size, colors in [
        (397, 486, 2.03, 18.2, [scarlet, s.white, scarlet]),
        (1332, 1482, 3.08, 21, [scarlet, s.white, scarlet]),
        (3848, 3963, 5.1, 22.7, [scarlet, s.white, scarlet]),
        (3967, 4081, 4.4, 10.1, [scarlet]),
    ]:

        def line(j, band):
            w = max(0.0, min(size, r.barrier(j, -1) - gap - r.limit(j, -1) - 0.26))
            taper = min(1, (j - start + 0.3) / 18, (end - j + 0.3) / 28)
            return r.at(j, -r.limit(j, -1) - gap - w * taper * band / len(colors), 0.014)

        for i in range(start, end):
            for k, m in enumerate(colors):
                s.poly([line(i, k), line(i + 1, k), line(i + 1, k + 1), line(i, k + 1)], m)
    for start, stop in [(3861, 3907), (439, 465), (1341, 1363)]:
        for i in range(start, stop):
            r.stripes(i, i + 1, -1, 2.35, s.white if i % 4 == 0 else dark, 1.77, 0.02)
    for a, b in [(410, 432), (1338, 1351), (2149, 2162)]:
        r.stripes(a, b, 1, 0.91, lime, 1.35, 0.036)
    s.flush("Steiermark · runoff stripes and hatched service entrances")
    track.barrier_paint(r, BLOCKS, [purple, s.white], 6)


def branches(r, lane):
    """The pit road leaves before T10 and cuts inside Lauda before rejoining."""

    def quad(a, b, c, d, mat=r.pavement):
        s.poly([a, b, c, d], mat)

    # The pit spline is diagonal through the last corner. Extend a wedge
    # from the main edge to the wheel path until it clears the wall nose.
    for i in range(3864, 3889):
        d = 16.4 if i < 3879 else 14.6
        quad(r.at(i, 6.06, -0.032), r.at(i, d, -0.14), r.at(i + 1, d, -0.14), r.at(i + 1, 6.06, -0.032))
    r.link(3865, 3889, 1, lambda j: lane(round((j - 3865) * 33 / 24), -2.82, -0.058))
    # Build a continuous surface alongside the pit exit at its actual
    # grade. The diverging roads have different station spacing.
    match = [(363, 752), (392, 777), (410, 791), (437, 810), (458, 830), (478, 851), (490, 864), (524, 898)]
    for (a, b), (c, d) in zip(match, match[1:]):

        def cross(i):
            j = round(b + (i - a) * (d - b) / (c - a))
            return (
                r.at(i, 6.09, -0.026),
                lane(j, -2.89, -0.064),
                lane(j, 3.19, -0.047),
                r.roadside(i, 1, 0.06, -0.085),
            )

        for i in range(a, c):
            p, q = cross(i), cross(i + 1)
            quad(p[0], p[1], q[1], q[0])
            quad(p[2], p[3], q[3], q[2], r.grass if i >= 390 and i < 449 else r.pavement)
    obj = s.flush("Paved forks")
    obj["contact_material"] = r.pavement.name
    obj["pit_fork"] = True

    # The garage-side lane is red with white borders. Timing desks
    # stand on their own narrow apron on the race side of the wall.
    red = s.mat("Fast lane · vermilion", "bd1d35", grain=5.1)
    for i in range(201, 699):
        for a, b, h, m in [
            (-6.87, -3.42, -0.065, r.pavement),
            (-4.3, -2.17, 0.003, red),
            (3.44, 4.68, 0.011, red),
            (4.68, 4.83, 0.013, s.white),
            (-4.49, -4.31, 0.006, s.white),
        ]:
            if (i < 237 or i >= 648) and m != r.pavement:
                continue
            quad(lane(i, a, h), lane(i, b, h), lane(i + 1, b, h), lane(i + 1, a, h), m)
    s.flush("Fast lane · red edges")["contact_material"] = r.pavement.name
    for i in (237, 648):
        quad(
            lane(i, -1.97, 0.038), lane(i, 4.8, 0.038), lane(i + 1, 4.8, 0.038), lane(i + 1, -1.97, 0.038), s.white
        )
    s.flush("Pit limiter marks")
    # Continuous white line on the inside of the pit exit.
    for i in range(865, 898):
        quad(
            lane(i, -1.9, 0.027),
            lane(i, -1.75, 0.027),
            lane(i + 1, -1.75, 0.027),
            lane(i + 1, -1.9, 0.027),
            s.white,
        )
    r.marking(524, 581, lambda j: -1.16 + (j - 524) * 0.072, 0.16, period=6, paint=3)
    s.flush("Pit return · climbing link")


def pavement(r):
    s.group("02   /   Grand Prix circuit and pit bypass")
    # Match the downhill road plane across the diagonal entry. A level
    # pit edge at the first few samples stands 19 cm above the racing line.
    slope = (s.line[3861].z - s.line[3871].z) / 10
    delta = s.unit(s.pt(*s.data["pit"][5]) - s.pt(*s.data["pit"][0]))
    fall = slope * s.left(delta).dot(s.heading(3865))
    lane = track.service_lane(
        r,
        198,
        702,
        width=3.5,
        depth=13.25,
        grade=(11, 842),
        markings=(12, 865),
        crossfall=lambda j: fall * min(1, max(0, (20 - j) / 12)),
    )
    verge(r)
    branches(r, lane)
    r.kerbs(KERBS, (s.white, s.red))
    r.marking(0, s.N, lambda j: -r.limit(j, -1) + 0.09, 0.16)
    for a, b in ((0, 457), (524, 3860), (3887, s.N)):
        r.marking(a, b, lambda j: r.limit(j, 1) - 0.09, 0.16)
    r.grid(73, 20)
    alternative_routes(r)
    paint(r)
    r.walls(
        fork,
        boards,
        lambda i, d: (
            (
                d < 0
                and (
                    i < 425
                    or 493 < i < 949
                    or 1100 < i < 1343
                    or 1401 < i < 2067
                    or 2386 < i < 2608
                    or 2698 < i < 2980
                    or 3380 < i < 3722
                    or i > 3831
                )
            )
            or (d > 0 and (550 < i < 762 or 1075 < i < 1324 or 1380 < i < 2594 or 3175 < i < 3850))
        ),
    )
    track.distance_boards(
        r,
        [
            (405, -1, [150, 100, 50]),
            (1343, -1, [150, 100, 50]),
            (2158, -1, [150, 100, 50]),
            (2675, 1, [100, 50]),
            (2996, 1, [50]),
            (3732, -1, [100, 50]),
        ],
    )
    track.facing_rail(r, [(541, 862, -1), (1039, 1115, -1), (1600, 1821, -1), (3470, 3708, -1)], s.steel)


def finish():
    names = list(zip(s.data["turns"], [f"T{k + 1:02}  {name}" for k, name in enumerate(NAMES)], strict=True))
    views = [
        ("Start–Ziel", s.at(4206, 1.8, 5.8), s.at(116, 0, 9.4), 28),
        ("Niki Lauda", s.pt(-390, 222, 102), s.pt(-365, 39, 22), 37),
        ("Hairpin", s.pt(-671, -548, 139), s.pt(-807, -684, 66), 31),
        ("Der Bulle", s.pt(-289, -309, 43), s.pt(-304, -359, 32.5), 41),
        ("Rindt and pit entry", s.pt(552, -352, 112), s.pt(370, -227, 13), 34),
        ("Murtal", s.pt(-308, 576, 1850), s.pt(-186, -264, 29), 44),
    ]
    s.finish(views, names, s.native_dir, sun_position=s.pt(-339, 244, 639), notes="SPIELBERG.md")


track.start_survey("spielberg", service=(268, 623))
floor = track.landscape(WALL)
road = track.Autodrome(WIDTH, WALL, floor, "spielberg")
road.grass.diffuse_color = s.rgb("5b812c")
pavement(road)
venue = Venue(road)
styria.build(venue)
road.graphics.flush()
finish()
