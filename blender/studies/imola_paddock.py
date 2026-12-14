"""Imola pit complex. Coordinates follow the pit lane and the OSM footprints."""

from math import cos, pi, sin

import studio as s
from events import palette
from palazzina import flag, rail
from trackside import Z, footing
from workshop import Pit, transporters

CREAM = s.mat("Paddock · porcelain", "e8e7df", 0.46)
ZINC = s.mat("Paddock · silver", "abb3b7", 0.46, 0.34)
SMOKE = s.mat("Paddock · shadow", "282e33")
SOLAR = s.mat("Paddock · photovoltaic", "243953", 0.23, 0.43)
PANES = palette("Glazing · Torre", "293742 253444 3e505e 5b6e76 425464 334048")
BRICK = s.mat("Torre · laterizio", "a52924", grain=8)
ROSSO = s.mat("Muretto · rosso", "d11d2b")
VERDE = s.mat("Muretto · verde", "0c7455")
GIALLO = s.mat("Torre · Modena", "ffcb16")
TERRA = s.mat("Torre · terrace", "bb6550", grain=3)


def arches(c, u):
    """Open arcades of the two brick-coloured rooftop lanterns."""
    v = s.left(u)
    for dx, x in enumerate((-2.08, 2.08)):
        for y in (-2.08, 2.08):
            a = c + u * x + v * y
            s.box(a + Z * 2.65, 0.42, 0.42, 5.58, BRICK, u)
            s.box(a + Z * 5.57, 0.6, 0.6, 0.21, CREAM, u)
            s.box(a + Z * 5.96, 0.45, 0.45, 0.62, BRICK, u)
            s.rod(a + Z * 6.25, a + Z * 6.62, 0.058, s.steel, 7)
    for j in range(4):
        d = (u, v, -u, -v)[j]
        w = s.left(d)
        p = c - w * 2.08
        s.box(p + Z * 1.22, 4, 0.28, 2.45, BRICK, d)
        s.box(p + Z * 5.0, 4, 0.32, 0.36, BRICK, d)
        for k in range(15):
            a = pi * k / 15
            b = pi * (k + 1) / 15
            ring = [
                p - w * 0.165 + d * (cos(t) * radius) + Z * (3.14 + sin(t) * radius)
                for t, radius in ((a, 1.71), (a, 1.97), (b, 1.97), (b, 1.71))
            ]
            s.solid(ring, [q + w * 0.33 for q in ring], BRICK)
        s.box(p + Z * 1.16 - w * 0.16, 3.55, 0.11, 2.21, CREAM, d)
        if j not in (0, 3):
            continue
        # Yellow heraldic plaque on each arcade, drawn as a silhouette
        # in relief. No photographed branding or decals.
        panel = p - w * 0.26 + Z * 3.43
        corners = [(-1, 1.36), (1, 1.36), (0.91, -0.92), (0, -1.39), (-0.91, -0.92)]
        s.poly([panel + d * x + Z * y for x, y in corners], GIALLO)
        for i, tint in enumerate((VERDE, CREAM, ROSSO)):
            s.box(
                panel + d * ((i - 1) * 0.62) + Z * 1.23 - w * 0.012,
                0.62,
                0.04,
                0.14,
                tint,
                d,
            )
        profile = [
            (-0.23, 0.41),
            (-0.56, 0.49),
            (-0.63, 0.62),
            (-0.18, 0.99),
            (0.03, 0.96),
            (0.25, 1.11),
            (0.19, 0.76),
            (0.31, 0.47),
            (0.19, 0.09),
            (0.51, -0.12),
            (0.69, 0.12),
            (0.73, 0.43),
            (0.85, 0.11),
            (0.73, -0.19),
            (0.5, -0.32),
            (0.44, -0.56),
            (0.72, -0.98),
            (0.54, -1),
            (0.18, -0.68),
            (0.1, -0.41),
            (-0.12, -0.7),
            (-0.38, -0.98),
            (-0.48, -0.9),
            (-0.31, -0.54),
            (-0.04, -0.28),
            (-0.38, 0.03),
            (-0.66, -0.08),
            (-0.74, 0.23),
            (-0.63, 0.3),
            (-0.57, 0.11),
            (-0.32, 0.32),
            (-0.1, 0.22),
            (-0.06, 0.67),
        ]
        s.poly([panel + d * x + Z * y - w * 0.031 for x, y in profile], s.black)
    s.box(c + Z * 2.41, 4.76, 4.76, 0.16, BRICK, u)


def tower(v):
    """Rounded seven-storey timing building next to Piazza Ayrton Senna."""
    c = s.pt(-228.35, -64.61, 3.44)
    u = s.unit(s.pt(1, -0.094))
    n = s.left(u)
    v.exclude(c, u, 24, 16)

    def point(x, y, z=0):
        return c + u * x + n * y + Z * z

    def outline(z, w=0):
        # A rounded, glazed nose facing the start, with a square stair core.
        return (
            [point(-10.16 - w, -5.63 - w, z), point(6.32, -5.63 - w, z)]
            + [
                point(
                    6.32 + (3.92 + w) * cos(k * pi / 20),
                    -1.71 + (3.92 + w) * sin(k * pi / 20),
                    z,
                )
                for k in range(-9, 11)
            ]
            + [
                point(4.6, 2.21 + w, z),
                point(4.6, 5.44 + w, z),
                point(-10.16 - w, 5.44 + w, z),
            ]
        )

    feet = []
    for p in outline(0):
        p.z = v.floor(p) - 0.12
        feet.append(p)
    s.solid(feet, outline(1.54), VERDE)
    footing(s.flush("Torre · plinth"), "tower foundation", feet)
    for j in range(7):
        z = 1.54 + 3.11 * j
        lower, upper = outline(z), outline(z + 1.88)
        for (a, b), (d, e) in zip(s.ring(lower), s.ring(upper)):
            count = max(1, round((b - a).length / 1.43))
            for i in range(count):
                p = a.lerp(b, i / count)
                q = a.lerp(b, (i + 1) / count)
                s.poly([p, q, q + Z * 1.88, p + Z * 1.88], s.choice(PANES))
                s.rod(p, p + Z * 1.88, 0.054, ZINC if j < 4 else CREAM, 5)
        m = CREAM if j < 3 else SMOKE
        s.solid(outline(z + 1.88, 0.13), outline(z + 3.11, 0.13), m)
        for h in (1.88, 3.04):
            s.solid(outline(z + h, 0.17), outline(z + h + 0.072, 0.17), ZINC)
        if j >= 3:
            v.graphics.panel(
                point(-1.92, -5.795, z + 2.46),
                u,
                16.32,
                1.1,
                "tower" if j % 2 else "banner",
                2,
            )
        elif j == 2:
            for i in range(11):
                a = point(-9.41 + i * 1.49, -5.66, z + 1.79)
                b = a - n * 0.45 - Z * 0.73
                s.poly([a - 0.71 * u, a + 0.71 * u, b + 0.71 * u, b - 0.71 * u], SMOKE)
                s.rod(a, b, 0.038, ZINC, 4)
    s.solid(outline(23.31), outline(23.48), TERRA)
    s.box(point(-2.14, 1, 24.41), 7.7, 4.42, 1.86, CREAM, u)
    s.box(point(-2.14, 1, 25.44), 8.17, 4.93, 0.26, ZINC, u)
    for x in (-7.53, 2.39):
        arches(point(x, 2.6, 23.46), u)
    rail(point(-10, -5.64, 23.48), point(6.34, -5.64, 23.48))
    for x, y, h in [(-8, 1, 9.74), (-6, 4, 7), (3, 4.6, 10.9)]:
        a = point(x, y, 23.43)
        s.rod(a, a + Z * h, 0.046, s.steel, 6, 0.02)
        s.rod(a + Z * (h - 0.58), a + Z * (h - 0.58) + u * 0.72, 0.028, ZINC, 4)
    s.flush("Torre · ribbons, curved glazing and paired belvederes")


# 2024 FIA allocation, in fast-lane metres from the Rivazza fork. These
# are the median service stations in the recorded race, not a row of
# vehicles placed in the pits by the scenery.
STOPS = (326, 348, 371, 394, 416, 440, 463, 486, 509, 532)


def boxes(v, lane, pit):
    v.exclude(s.pt(69, -34), s.X, 250, 23)
    for team, j in enumerate(STOPS):
        door = s.pt(lane(j, 0).x, -24.7, lane(j, 0).z - 0.025)
        pit.garage(team, door, s.X, width=21.86, doors=3, reach=5.9)
        for d in (-1, 1):
            p = lane(j + 3 * d, 5.42, 0.042)
            s.box(p, 0.151, 3.68, 0.021, CREAM)
            s.box(p - s.X * d * 0.54, 1.08, 0.14, 0.025, pit.trim[team])
            for side in (-1, 1):
                s.box(
                    lane(j + d * 9, 5.62 + side * 1.9, 0.032),
                    2.15,
                    0.12,
                    0.018,
                    s.white,
                )
        for delta in (-1, 0, 1):
            p = door + s.X * delta * 7.3
            s.label(
                str(4 + team * 3 - delta), p - s.Y * 0.51 + Z * 4.44, s.X, 0.48, SMOKE
            )
        s.flush("Box marks · red line and stopping square")
        i, _ = s.nearest(lane(j, 0))
        # The engineers face the race, so use the reversed road tangent.
        q = v.road.roadside(i, 1, 0.45)
        pit.desk(team, q, -s.heading(i), 2.23)

    for j in range(260, 591):
        for a, b, col in [
            (2.09, 2.28, ROSSO),
            (2.37, 2.46, CREAM),
            (7.44, 7.54, CREAM),
        ]:
            s.poly(
                [
                    lane(j, a, 0.031),
                    lane(j, b, 0.031),
                    lane(j + 1, b, 0.031),
                    lane(j + 1, a, 0.031),
                ],
                col,
            )
    for j, direction in ((212, -1), (715, 1)):
        for side in (-1, 1):
            p = lane(j, side * 1.53, 0.036)
            s.box(p, 0.28, 2.92, 0.026, CREAM, s.unit(lane(j + 2, 0) - lane(j, 0)))
        p = lane(j, 4.18)
        base = p.copy()
        base.z = v.floor(p) - 0.16
        s.rod(base, p + Z * 2.7, 0.07, s.steel, 7)
        for height in (1.69, 2.44):
            s.rod(p + Z * height, p + Z * height + s.X * 0.09, 0.369, ROSSO, 24)
            s.rod(
                p + Z * height + s.X * 0.09,
                p + Z * height + s.X * 0.12,
                0.293,
                CREAM,
                24,
            )
            if direction > 0:
                s.box(
                    p + Z * height + s.X * 0.13,
                    0.035,
                    0.042,
                    0.68,
                    SMOKE,
                    (s.Y + Z).normalized(),
                )
            else:
                s.label("60", p + Z * height + s.X * 0.15, s.Y, 0.313, SMOKE)
    s.flush("Fast lane, speed limits and assembly points")


def suites(v):
    # The long low pavilion, the stepped Paddock Club and the glazed
    # media centre are three distinct buildings. Follow the rising pit.
    for j in range(30):
        x = 181.8 - 7.91 * j
        p = s.pt(x, -24.54, 1.68 - x * 0.00442)
        s.box(p + s.Y * 13.36 + Z * 1.5, 7.96, 9.34, 6.57, SMOKE)
        s.box(p + s.Y * 7.6 + Z * 4.49, 7.96, 21.2, 0.75, CREAM)
        s.box(p - s.Y * 3.11 + Z * 4.56, 7.94, 0.34, 0.87, SMOKE)
        v.graphics.panel(p - s.Y * 3.29 + Z * 4.54, s.X, 7.9, 0.82, "sea")
        rail(
            p - s.Y * 2.66 - s.X * 3.955 + Z * 4.87,
            p - s.Y * 2.66 + s.X * 3.955 + Z * 4.87,
        )
        if j < 22:
            for d in (-1, 1):
                a = p + s.X * (d * 3.9)
                s.rod(a + Z * 4.73, a + Z * 8.18, 0.07, ZINC)
                for off in (0, 16.9):
                    q = a + s.Y * off + Z * 8.18
                    s.rod(q, q + s.Y * (8.45 - off) + Z * 1.93, 0.087, CREAM, 6)
            s.box(p + s.Y * 16.97 + Z * 6.39, 7.9, 0.14, 3.55, CREAM)
            for k in range(5):
                a = p + s.X * (k * 1.584 - 3.15)
                s.box(a + Z * 6.48, 1.55, 0.19, 3.23, s.choice(PANES))
                s.box(a - s.X * 0.78 + Z * 6.48, 0.07, 0.24, 3.27, CREAM)
            for y, z, d in ((-0.56, 8.03, 1), (17.46, 8.03, -1)):
                a = p + s.Y * y + Z * z
                b = p + s.Y * 8.45 + Z * 10.13
                s.poly(
                    [a - s.X * 3.96, a + s.X * 3.96, b + s.X * 3.96, b - s.X * 3.96][
                        ::d
                    ],
                    CREAM,
                )
            if j % 2 == 0:
                v.crowd.row(p - s.Y * 1.28 + Z * 4.87, s.X, 6.97, 0.61, True, "gallery")
        else:
            s.box(p + s.Y * 8.21 + Z * 8.06, 7.93, 17.92, 6.87, s.choice(PANES))
            for h in (6.62, 9.66, 11.55):
                s.box(p + s.Y * 8.24 + Z * h, 7.95, 18.66, 0.22, ZINC)
            for k in (-3.91, -2, 0, 2):
                s.box(p + s.X * k - s.Y * 0.92 + Z * 8, 0.081, 0.41, 6.62, ZINC)
            flag(p + Z * 11.7, s.unit(s.pt(-1, 0.37)), 1.21, j % 3 == 1)
    s.flush("Sala Ayrton Senna · façades and galleries")["support_layer"] = "gallery"
    # Formula One management and scrutineering at the east end.
    v.exclude(s.pt(205, -32), s.X, 45, 24)
    for i in range(6):
        p = s.pt(182 + 8 * i, -22.4, 0.92)
        s.box(p + s.Y * 9.8 + Z * 1.2, 7.98, 19.75, 6.45, SMOKE)
        for j in range(12):
            s.box(p - s.Y * 0.19 + Z * (0.12 + j * 0.27), 7.44, 0.27, 0.25, ZINC)
        s.label("FIA" if i > 2 else "FOM", p - s.Y * 0.26 + Z * 3.72, s.X, 0.864)
        s.box(p + s.Y * 9.8 + Z * 6.09, 8, 20.43, 3.83, CREAM)
        s.box(p - s.Y * 0.55 + Z * 6.07, 7.57, 0.4, 1.92, s.choice(PANES))
        s.box(p + s.Y * 9.81 + Z * 8.12, 8.02, 21.6, 0.47, ZINC)
    for i in range(5):
        p = s.pt(193 + 6.7 * i, -33, 9.46)
        s.box(p, 4.68, 5.51, 1.41, ZINC)
        for d in (-1, 1):
            s.rod(
                p + s.X * d * 1.1 + Z * 0.67, p + s.X * d * 1.1 + Z * 0.84, 1, SMOKE, 12
            )
    s.flush("Scrutineering · shutters and rooftop plant")


def race_control(v):
    """Solar canopy over the angled western wing and its glazed press boxes."""
    u = s.unit(s.pt(1, 0.227))
    w = s.left(u)
    c = s.pt(-106.3, -45.49, 2.34)
    v.exclude(c, u, 99, 24)
    feet = []
    for i in range(16):
        p = c + u * (i - 7.5) * 6.04 - Z * (i - 7.5) * 0.038
        for d in (-1, 1):
            a = p + w * d * 9.26
            a.z = v.floor(a) - 0.13
            feet.append(a)
            s.rod(a, p + w * d * 9.26 + Z * 8, 0.32, CREAM, 6)
        s.box(p + Z * 1.42, 6.14, 18.54, 6.01, SMOKE, u)
        for j in range(3):
            a = p + u * (j - 1) * 2
            s.box(a - w * 9.56 + Z * 2.51, 1.92, 0.54, 3.8, ZINC, u)
            s.box(a - w * 10.22 + Z * 6.03, 1.89, 0.16, 2.87, s.choice(PANES), u)
            s.box(a - w * 10.23 + Z * 6.19, 1.89, 0.22, 0.13, CREAM, u)
        s.box(p + Z * 6.29, 6.08, 19.86, 3.68, s.glass, u)
        for h in (4.53, 7.82):
            s.box(p + Z * h, 6.12, 21.3, 0.52, CREAM, u)
        for t in range(6):
            q = p + w * (t - 2.5) * 3.43 + Z * 8.14
            s.box(q, 5.96, 3.21, 0.14, SOLAR, u)
            for d in (-1, 1):
                s.box(q + u * d * 1.1 + Z * 0.077, 0.045, 3.24, 0.023, ZINC, u)
    footing(s.flush("Centro direzionale · solar array"), "race control piers", feet)
    v.graphics.panel(c - w * 10.7 + Z * 4.51, u, 23, 0.91, "city", 3)


def build(v, lane):
    s.group("03   /   Torre, boxes and pit terrace")
    pit = Pit(v)
    tower(v)
    boxes(v, lane, pit)
    suites(v)
    race_control(v)
    bays = []
    for team, j in enumerate(STOPS):
        for side in range(-2, 3):
            bays.append((team, s.pt(lane(j, 0).x + side * 3.9, -53.6), s.Y))
    transporters(v, pit, bays)
    return pit.staff
