"""IFEMA Madrid · the hall grid, double pit building and the south plaza."""

from math import ceil, cos, pi, sin

import autodrome as track
import studio as s
from events import palette
from trackside import attribute, footing
from workshop import Pit, signal_bridge

# East to west along the finishing straight, then north into the grounds.
U = s.unit(s.pt(-0.9864, 0.1644))
V = -s.left(U)
Z = s.Z
ORIGIN = s.pt(211.39, -33.86, 1.49)
seam, zinc, ceramic, ash = palette("IFEMA · cladding", "878b8b c5c9c6 e2e1da 525357")
glass = [s.mat("Glazing · IFEMA", c, 0.18, 0.48) for c in ("243541", "465c64", "4a6671", "617982")]
claret = s.mat("Truss roof · oxide", "af453d", 0.6, 0.17)
carmine = s.mat("Rojigualda", "bb1027")
gold = s.mat("Gualda", "ffd220")
soot = s.mat("Painted anthracite", "22242a")


def at(x, y, z=0):
    return ORIGIN + U * x + V * y + Z * z


def box(x, y, z, w, d, h, m):
    s.box(at(x, y, z), w, d, h, m, U)


def roof_plant(x, y, z, count):
    for j in range(count):
        a = x + j * 4.1
        box(a, y, z + 0.62, 3.63, 2.52, 1.32, seam)
        for u in (-0.83, 0.83):
            s.rod(at(a + u, y, z + 1.26), at(a + u, y, z + 1.36), 0.635, s.iron, 10)
            for t in (-0.26, 0, 0.26):
                box(a + u, y + t, z + 1.38, 1.1, 0.052, 0.037, zinc)


# Hall numbers and envelopes, snapped to the exhibition avenue. Leave the
# narrow service streets open where the circuit doubles back at Halls 12/14.
HALLS = [
    (4681838, 1, 240, 345, 35, 109),
    (79851606, 2, 34, 139, 37, 109),
    (79851588, 3, 204, 406, 111, 231),
    (79851586, 4, -20, 178, 111, 231),
    (79851601, 5, 204, 347, 234, 350),
    (1003443531, 5.1, 351, 407, 247, 334),
    (79851596, 6, -11, 149, 234, 350),
    (79851599, 7, 204, 407, 353, 473),
    (79851604, 8, -18, 179, 353, 473),
    (79851589, 9, 212, 409, 476, 612),
    (79851587, 10, -20, 173, 476, 612),
    (79852010, 12, -191, -52, 30, 155),
    (23978680, 14, -186, -57, 162, 296),
]
REPLACED = {h[0] for h in HALLS} | {79851593, 516419415, 516419416}


def pavilion(v, number, x0, x1, y0, y1):
    """Rolled eaves, ventilators, glazed entrances and divided loading doors."""
    w, d = x1 - x0, y1 - y0
    x, y = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    h = 16.7 if number in (1, 2, 12, 14) else 13.84
    v.exclude(at(x, y), U, w + 1, d + 1)
    box(x, y, h * 0.5 - 2.85, w, d, h + 3.3, ceramic)
    box(x, y, h - 1.43, w + 0.55, d + 0.55, 0.49, zinc)
    box(x, y, 2.27, w + 0.34, d + 0.34, 4.75, ash)
    # Cylindrical edge rolls on the long barrel roofs.
    box(x, y, h - 0.41, w - 3.6, d - 0.3, 1.6, zinc)
    for side in (-1, 1):
        a = x + side * (w * 0.5 - 1.81)

        def curl(i, b):
            return at(
                a + side * 1.94 * cos(i * pi / 14),
                b,
                h - 1.41 + 1.94 * sin(i * pi / 14),
            )

        for i in range(7):
            s.poly([curl(i, y0), curl(i + 1, y0), curl(i + 1, y1), curl(i, y1)], ceramic)
        for j in range(2, d, 5):
            for i in range(7):
                s.rod(curl(i, y0 + j), curl(i + 1, y0 + j), 0.05, seam, 4)
        for j in range(2, d, 3):
            box(
                x + side * (w * 0.5 + 0.07),
                y0 + j,
                h * 0.5 + 1.6,
                0.17,
                0.13,
                h - 6.08,
                zinc if j % 4 else seam,
            )
        for j in range(10, d - 9, 20):
            a = x + side * (w * 0.5 + 0.22)
            box(a, y0 + j, 2.73, 0.18, 13, 5.53, s.slate)
            box(a + side * 0.15, y0 + j, 2.55, 0.2, 11.46, 5.08, seam)
            for t in range(1, 9):
                box(a + side * 0.29, y0 + j, t * 0.52, 0.08, 11.47, 0.055, zinc)
            box(a + side * 0.72, y0 + j, 5.53, 1.84, 13.33, 0.24, s.white)
            for t in (-4, 4):
                box(a + side * 0.31, y0 + j + t, 2.15, 0.09, 2.09, 0.66, glass[1])
        # Oversized numbers remain readable from the corridor and service road.
        face = x + side * (w * 0.5 + 0.25)
        for b in (y0 + 9, y1 - 9):
            box(face, b, 9.24, 0.34, 10.2, 6.68, s.blue)
            s.label(str(number), at(face + side * 0.19, b, 9.28), -V * side, 5.42, s.white)
        b = y + side * (d * 0.5 + 0.28)
        box(x, b, 3.72, w - 0.58, 0.27, 7.84, glass[1])
        for j in range(1, w, 3):
            box(x0 + j, b + side * 0.16, 3.81, 0.104, 0.21, 7.64, zinc)
        box(x, b + side * 0.34, 7.74, w + 0.2, 1.31, 0.32, ceramic)
        for j in range(6, w, 12):
            box(x0 + j, b + side * 0.09, h - 3.3, 1.01, 0.07, 1.86, glass[0])
    for j in range(7, int(w) - 4, 12):
        box(x0 + j, y, h + 0.62, 2.46, d - 11, 0.65, seam)
        box(x0 + j, y, h + 0.96, 2.04, d - 12, 0.13, ceramic)
        for k in range(6, d - 10, 9):
            box(x0 + j, k + y0, h + 0.84, 2.49, 0.24, 0.41, ash)
    roof_plant(x0 + 14, y0 + 12, h + 0.47, 6)
    s.flush(f"Pabellón {number} · puertas y lucernarios")


def galleries(v):
    s.group("05   /   Recinto ferial")
    for _, *item in HALLS:
        pavilion(v, *item)
    # North convention centre and main pedestrian spine.
    v.exclude(at(190, 641), U, 149, 57)
    for x, width, d, h in (
        (191, 146, 52, 12),
        (191, 128, 48, 15.6),
        (191, 101, 40, 17.1),
    ):
        box(x, 639, h / 2 - 2, width, d, h + 4, glass[1])
        box(x, 639, h, width + 2.2, d + 2.1, 0.54, ceramic)
    for j in range(47):
        box(122 + 3 * j, 665.28, 6.2, 0.26, 0.61, 12.4, ceramic)
    for dz in (3, 5.9, 9.1):
        box(191, 665.45, dz, 145, 0.46, 0.16, s.steel)
    box(191, 666.05, 7.82, 32.2, 0.88, 6.4, s.blue)
    v.graphics.panel(at(191, 666.53, 7.82), U, 32, 6.25, "ifema")
    box(191, 668, 5.75, 143, 7, 0.53, ceramic)
    roof_plant(172, 643, 17.37, 10)
    for y in range(82, 605, 11):
        for dx in (-1, 1):
            a = at(191 + dx * 10.4, y, -2.32)
            b = at(191 + dx * 8.04, y, 9.5)
            s.rod(a, b, 0.28, claret, 8)
            s.rod(b, at(191, y, 11.56), 0.19, s.white, 6)
            s.rod(b, b + V * 11, 0.23, claret, 7)
            s.rod(a + Z * 6, b - dx * U * 3.8, 0.17, claret, 6)
            s.poly([b, b + V * 11, at(191, y + 11, 11.56), at(191, y, 11.56)], ceramic)
    v.exclude(at(191, 349), U, 25, 531)
    s.flush("Puerta Norte · Avenida de los pabellones")

    # The onboard shows the first yellow bridge, the second near the 100
    # board and a fully glazed elevated link immediately before the hairpin.
    for y, kind in [(604, "depot"), (478, "depot"), (326, None)]:
        start, end = (-59, -14)
        box((start + end) / 2, y, 6.56, end - start, 6.1, 0.84, ash)
        box((start + end) / 2, y, 10.02, end - start, 6.5, 0.43, s.white)
        for half in (-1, 1):
            box(-36.5, y + half * 2.66, 8.34, 45, 0.41, 3.22, glass[0])
            for j in range(start, end, 3):
                box(j, y + half * 2.88, 8.33, 0.108, 0.21, 3.33, zinc)
            if kind:
                v.graphics.panel(at(-36.5, y + half * 3.14, 8.34), half * U, 44.9, 3.5, kind, 3)
        for x in (-49, -22):
            box(x, y, 2.16, 1.12, 5.3, 8.63, seam)
            v.exclude(at(x, y), U, 2.4, 8)
        s.flush(f"Pasarela · {y}")
    # High loading screens along the east edge, with regular silver reveals.
    for x, y0, y1 in ((-49, 353, 612), (-220, 41, 299)):
        v.exclude(at(x, (y0 + y1) / 2), U, 5, y1 - y0)
        box(x, (y0 + y1) * 0.5, 4.55, 2, y1 - y0, 13.1, seam)
        for j in range(y0 + 2, y1, 4):
            box(x + 1, j, 5, 0.33, 0.24, 11.8, zinc)
        box(x, (y0 + y1) * 0.5, 11.11, 2.6, y1 - y0, 0.23, ceramic)
    s.flush("Puerta Este · instalaciones")


def garages(v):
    s.group("06   /   Recta de meta")
    pit = Pit(v)
    pit.trim[8] = carmine
    pit.trim.append(zinc)
    # (first door, doors, constructor / support office), from the
    # supplementary race notes. Door numbers increase towards pit exit.
    occupants = [
        (1, 3, "FIA"),
        (4, 2, 3),
        (6, 2, 1),
        (8, 2, "FOM"),
        (10, 2, 0),
        (12, 2, 2),
        (14, 2, 6),
        (16, 2, 7),
        (18, 2, 4),
        (20, 2, 9),
        (22, 1, "FIA"),
        (23, 1, "FOM"),
        (24, 2, 8),
        (26, 2, 5),
        (28, 2, 10),
    ]
    spacing = 11.1
    team = 0
    for door, count, entry in occupants:
        start = (-17.5 if door < 16 else 229) + (door - (1 if door < 16 else 16)) * spacing
        span = count * spacing
        a = start + 0.5 * span
        if isinstance(entry, int):
            pit.garage(entry, at(a, 22), -U, span, 3.55, count)
            # Eleven booths share the wide, straight portion of the wall.
            k = (-55 + 21 * team) % s.N
            pit.desk(entry, v.road.roadside(k, 1, 0.19), -s.heading(k), 1.78)
            team += 1
        else:
            box(a, 26, 1.78, span, 9.27, 5.85, soot)
            for i in range(count):
                x = start + (i + 0.5) * spacing
                box(x, 21.27, 1.44, spacing - 0.84, 0.27, 3.22, seam)
                for z in range(7):
                    box(x, 21.11, z * 0.416, spacing - 0.89, 0.15, 0.077, ash)
                s.label(entry, at(x, 21.34, 3.69), -U, 0.86, s.white)
        for i in range(count):
            x = start + (i + 0.1) * spacing
            box(x, 21.01, 3.68, 0.91, 0.23, 0.78, soot)
            s.label(str(door + i), at(x, 20.88, 3.69), -U, 0.55, s.white)
            box(x, 17.44, 0.045, 0.106, 3.17, 0.019, s.white)
        s.flush(f"Puertas {door}–{door + count - 1}")
    for start, count in [(-17.5, 15), (229, 14)]:
        width = count * spacing
        x = start + width * 0.5
        v.exclude(at(x, 27), U, width + 3, 18)
        box(x, 30.86, 1.43, width, 2.63, 6.33, soot)
        box(x, 26.26, 4.93, width + 0.29, 13.41, 0.84, soot)
        for z in (5.35, 9.5):
            box(x, 27.84, z + 1.74, width, 8.94, 3.68, soot)
            box(x, 25.96, z + 3.83, width + 0.38, 14.08, 0.65, ash)
            box(x, 19.07, z + 3.86, width + 0.42, 0.39, 0.51, soot)
            box(x, 19.58, z - 0.21, width + 0.2, 0.51, 0.44, s.iron)
            box(x, 20.04, z - 0.31, width + 0.47, 1.27, 0.62, soot)
        box(x, 25.6, 13.85, width + 0.7, 15.53, 0.56, ceramic)
        # A separate surface lets the reopened blend verify every guest's feet.
        s.flush("Boxes · forjados")["support_layer"] = "suites"
        for z in (5.35, 9.5):
            for j in range(count):
                a = start + j * spacing
                v.crowd.row(
                    at(a + spacing * 0.5, 20.76, z),
                    -U,
                    spacing - 1.11,
                    0.88,
                    True,
                    "suites",
                )
                for i in range(5):
                    b = a + (i + 0.5) * spacing / 5
                    box(b, 23.24, z + 1.71, 2.15, 0.36, 3.57, glass[(i + j) % 4])
                    box(b - 1.094, 23.02, z + 1.74, 0.082, 0.075, 3.61, s.steel)
                    box(b, 19.93, z + 0.59, 2.19, 0.08, 1.11, glass[2])
                    box(b - 1.09, 19.86, z + 0.55, 0.052, 0.075, 1.17, s.chrome)
                box(a, 20.89, z + 1.73, 0.25, 1.49, 3.59, soot)
                box(
                    a + spacing * 0.5,
                    21.83,
                    z + 3.39,
                    spacing - 0.83,
                    0.085,
                    0.064,
                    s.white,
                )
                box(a + spacing * 0.5, 19.91, z + 1.16, spacing, 0.085, 0.088, s.chrome)
                if z < 6:
                    box(a + spacing * 0.5, 19.71, z + 0.32, spacing, 0.21, 1.31, soot)
                    v.graphics.panel(
                        at(a + spacing * 0.5, 19.592, z + 0.33),
                        -U,
                        spacing - 0.02,
                        1.28,
                        "tyre",
                        2,
                    )
                else:
                    v.graphics.panel(
                        at(a + spacing * 0.5, 18.86, z + 3.85),
                        -U,
                        spacing,
                        0.62,
                        "circuit" if j % 3 else "gp",
                        2,
                    )
            for side in (-1, 1):
                box(x + side * width * 0.5, 26.31, z + 1.65, 0.36, 12.76, 3.83, glass[0])
        for j in range(count):
            box(start + (j + 0.5) * spacing, 25.68, 14.17, 0.164, 15.4, 0.115, ash)
        roof_plant(start + 4, 28, 14.18, count * 2)
        s.flush("Paddock Club · dos terrazas")
    # Temporary glass suites beside the gap between the two blocks.
    for j in range(5):
        v.tent(at(160 + 15 * j, 45), 14.84, 14.41, U, 4.93)
    s.flush("Acceso · pabellones 1 y 2")
    r = v.road
    signal_bridge(v, 177, spans=(9.31, 8.86))
    face = r.at(177, 0, 8.69) - s.heading(177) * 1.05
    s.box(face, 18.66, 0.44, 2.88, soot, r.right[177])
    v.graphics.panel(face - s.heading(177) * 0.25, r.right[177], 18.51, 2.83, "watch")
    s.flush("Luces · cartel")
    track.gantry(v, 16, "watch", tip=8.5)
    track.gantry(v, 302, "watch", tip=6.33)
    return pit.staff


def divider(v, lane):
    for side, start, end in [(-1, 624, 796), (1, 610, 820), (1, 37, 115)]:
        for j in range(start, end, 3):
            a, b = lane(j, 3.49 * side), lane(min(end, j + 3), 3.49 * side)
            s.span(a + Z * 0.36, b + Z * 0.36, 0.37, 1.53, ceramic)
            s.rod(a + Z * 1.02, a + Z * 3.39, 0.055, s.steel, 5)
            for z in (1.18, 2.17, 3.33):
                s.rod(a + Z * z, b + Z * z, 0.037, s.steel, 4)
            if j % 9 == 0 or (j - start) % 9 == 0:
                v.graphics.panel(a + Z * 0.52, -s.unit(b - a) * side, 2.96, 0.91, "city")
    a = lane(801, 3.76)
    s.rod(a - Z * 0.52, a + Z * 4, 0.12, s.iron, 8)
    s.box(a + Z * 3.45, 0.91, 0.51, 1.91, s.black, V)
    for j in range(3):
        b = a + Z * (2.86 + 0.58 * j)
        s.rod(b, b - U * 0.38, 0.24, glass[0], 9)
    s.flush("Pit exit · segregated bypass")


def flag(v):
    """The official dimensions refer to the cloth before it is gathered."""
    foot = at(515, -13)
    foot.z = v.floor(foot) - 0.17
    s.rod(foot, foot + Z * 1.29, 2.42, s.concrete, 16)
    s.rod(foot + Z * 0.81, foot + Z * 54.17, 0.64, s.white, 16, 0.237)
    s.rod(foot + Z * 54, foot + Z * 54.73, 0.29, s.bronze, 12, 0.094)
    footing(s.flush("Bandera · mástil de 54 m"), "flag foundations", [foot])
    v.exclude(foot, U, 6, 6)
    u = s.unit(U * 0.83 - V * 0.48)
    side = s.left(u)

    def point(i, j):
        t = i / 48
        return (
            foot
            + Z * (53.81 - 16.66 * j / 32 - 0.64 * t - 0.46 * t * sin(8 * t))
            + u * (24.25 * t)
            + side * (0.57 * sin(14.5 * t + j * 0.083) * (0.34 + t) + 0.71 * t * sin(20 * t))
        )

    samples = []
    for i in range(48):
        for j in range(32):
            corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            color = gold if 8 <= j < 24 else carmine
            # Simplified shield and flanking columns, folded with the cloth.
            if 12 <= j <= 19 and abs(i - 16) <= 3 - max(0, j - 17):
                color = (s.white, carmine)[(i // 4 + j // 4) % 2]
            if 12 <= j <= 19 and abs(i - 16) == 5:
                color = s.white if j % 3 else carmine
            if 14 <= i <= 18 and j in (10, 11):
                color = s.bronze if j == 11 or i % 2 else carmine
            s.poly([point(a, b) for a, b in corners], color)
            samples.extend((a / 48, b / 32) for a, b in corners)
    attribute(s.flush("Bandera · 25 × 16,66 m"), samples, "Flags")


def congress(v):
    # Palacio Municipal, west of the main halls. Two stacked drums, an
    # annular sunshade and an inset strip of mechanical plant at the crown.
    c = at(549, 54)
    v.exclude(c, U, 66, 67)
    roof = s.mat("Cubierta · arena", "ac997c", 0.81)
    for radius, a, b, mat in [
        (29.63, -4, 0.72, seam),
        (27.2, 0.66, 10.31, glass[0]),
        (32.04, 9.71, 10.81, roof),
        (27.3, 10.31, 11.42, roof),
        (21.22, 11.39, 16.62, glass[2]),
        (22.3, 16.58, 17.21, roof),
        (17.26, 17.05, 17.55, ash),
    ]:
        s.rod(c + Z * a, c + Z * b, radius, mat, 72)
    for i in range(72):
        u = s.az(i * pi / 36)
        for radius, base, height in [(27.31, 0.54, 9.5), (21.24, 11.36, 5.56)]:
            p = c + u * radius + Z * base
            s.rod(p, p + Z * height, 0.115, zinc, 5)
        if i % 3 == 0:
            p = c + u * 30.05 - Z * 1.11
            s.rod(p, p + Z * 11.21, 0.196, ceramic, 7)
    box(549, 54, 17.8, 25, 18, 0.79, roof)
    roof_plant(542, 50, 18.1, 4)
    box(548, 196, 3.21, 52, 249, 12.61, ceramic)
    v.exclude(at(548, 196), U, 53, 249)
    for j in range(12):
        a = 79 + 20 * j
        box(548, a, 9.59, 52, 1.32, 0.39, seam)
        for dx in (-18, -6, 6, 18):
            box(548 + dx, a, 10.16, 2.3, 14.92, 1.02, ash)
        box(574.31, a, 2.71, 1.11, 13.64, 5.61, seam)
    s.flush("Edificio circular · ampliación occidental")


def build(v, lane):
    galleries(v)
    staff = garages(v)
    divider(v, lane)
    flag(v)
    congress(v)
    tribunas(v)
    plaza(v)
    return staff


def roof(start, end, y0, y1, level, material):
    """The red covers across the grand prix straight run across, not along, the tiers."""
    mid_y = (y0 + y1) / 2
    half = (y1 - y0) / 2
    spans = ceil((end - start) / 6.6)

    def p(x, k):
        return at(x, mid_y + half * (k / 8 - 1), level + 2.55 * sin(k * pi / 16))

    for j in range(spans + 1):
        x = start + (end - start) * j / spans
        for k in range(16):
            a, b = p(x, k), p(x, k + 1)
            s.rod(a, b, 0.093, zinc, 6)
            if j < spans:
                length = U * ((end - start) / spans)
                s.poly([a, b, b + length, a + length], material)
            if j in (0, spans) and 0 < k < 16:
                s.rod(a, at(x, mid_y + half * (k / 8 - 1), level - 0.47), 0.086, ash, 5)
        for k in (0, 16):
            b = p(x, k)
            s.rod(b - Z * 8.65, b, 0.115, ash, 6)
        s.rod(p(x, 0) - Z * 0.47, p(x, 16) - Z * 0.47, 0.12, ash, 6)
    for k in (0, 16):
        s.rod(p(start, k), p(end, k), 0.16, s.white, 6)
    s.flush("Cubierta curva · vigas vistas")


def terrace(v, start, end):
    width = end - start
    center = (start + end) * 0.5
    v.exclude(at(center, -26), U, width, 31)
    box(center, -25, 1.17, width, 26, 7.58, ceramic)
    box(center, -25, 6.38, width, 27, 3.33, s.slate)
    box(center, -25, 8.14, width + 0.35, 28.5, 0.62, ash)
    s.flush("Tribuna · mirador")["support_layer"] = "mirador"
    for y in (-11.24, -38.88):
        for dz in (0.24, 0.69, 1.07):
            box(center, y, 8.45 + dz, width, 0.07, 0.08, zinc)
        for x in range(start, end, 3):
            box(x, y, 8.96, 0.09, 0.08, 1.18, ash)
    for k in range(start, end, 5):
        box(k + 2.51, -11.45, 6.27, 4.85, 0.52, 2.63, glass[k % 4])
        box(k, -11.24, 6.27, 0.15, 0.37, 3.31, ash)
    for k in range(start + 30, end, 60):
        for y in (-12.36, -13.54):
            v.crowd.row(at(k, y, 8.45), U, 58, 0.93, True, "mirador")
        # Alternating covered dining lounges and parasols, visible above T1.
        if k < end - 37 or width <= 60:
            roof(k - 29.88, k + 29.88, -38.64, -11.29, 12.88, claret)
        for x in range(k - 25, k + 29, 6):
            for y in (-17, -23, -29, -35):
                q = at(x, y, 8.45)
                s.rod(q, q + Z * 1.15, 0.09, ash, 6)
                s.rod(q + Z * 1.08, q + Z * 1.21, 1.03, s.cedar, 9)
                for j in range(6):
                    a = q + s.az(j * pi / 3) * 1.48
                    s.rod(a, a + Z * 0.55, 0.3, soot, 6)
                if k >= end - 37 and width > 60:
                    s.rod(q, q + Z * 3.42, 0.055, zinc, 6)
                    s.rod(q + Z * 3.22, q + Z * 3.88, 2.69, s.white, 6, 0.11)
    for side in (-1, 1):
        x = center + side * (width * 0.5 + 0.14)
        box(x, -25, 5.99, 0.36, 27, 3.7, s.blue)
        v.graphics.panel(at(x + side * 0.2, -25, 6), -V * side, 26.7, 3.45, "city", 2)
    s.flush("Terraza · mesas y parasoles")


def tribunas(v):
    s.group("07   /   Afición en la recta")
    for start, x, rows, width in [
        (-178, -112, 21, 128),
        (-45, 24, 27, 134),
        (93, 134, 23, 78),
    ]:
        c = at(x, -12.4)
        v.stand(
            "Recta · tribuna principal",
            0,
            -1,
            12.4,
            width,
            rows,
            deck=2.6,
            rise=0.427,
            banner="watch",
            footprint=(c, U),
        )
        if start < -50:
            roof(x - width / 2, x + width / 2, -32.9, -11.71, 13.81, ceramic)
        elif start < 0:
            roof(x - width / 2, x + width / 2, -37.17, -11.73, 16.41, claret)
    terrace(v, 180, 300)
    terrace(v, 304, 364)
    # The front of the T1 lounge returns around the corner at ground level.
    v.stand(
        "Curva 1 · grada de salida",
        394,
        -1,
        26,
        33,
        11,
        "open",
        deck=2.82,
        footprint=(at(384, -17), U),
        banner="watch",
    )
    for j in range(8):
        v.tent(at(315 + 11 * j, -55), 10.85, 11, U, 3.2)
    s.flush("Zona de invitados")
    for x, y, angle, width in [
        (418, -69, -0.84, 32),
        (452, -75, -0.061, 42),
        (496, -71, 0.23, 40),
        (536, -57, 0.52, 37),
        (570, -34, 0.78, 37),
    ]:
        c = at(x, y)
        u = U * cos(angle) + V * sin(angle)
        c.z = v.floor(c)
        v.stand(
            "Curva 2 · grada exterior",
            460,
            -1,
            25,
            width,
            24,
            deck=1.87,
            footprint=(c, u),
            banner="watch",
        )
    for i in range(4):
        v.tent(at(425 + 13 * i, -112), 12.89, 12, U, 3.36)
    s.flush("Afición · curvas 1 y 2")


def plaza(v):
    # Black triangular apron behind the curved barrier. The race weekend
    # display replaced the red/yellow motif photographed during construction.
    inner = [
        (428, 4),
        (441, -33),
        (450, -41),
        (489, -41),
        (513, -34),
        (532, -26),
        (559, -3),
        (564, 5),
    ]
    vertices = [at(x, y, -0.12 + 0.0074 * (y - 4)) for x, y in inner]
    v.exclude(at(486, -15), U, 114, 39)
    s.solid([p - Z * 2.02 for p in vertices], vertices, ash, soot)
    for a, b in s.ring(vertices):
        s.rod(a, b, 0.089, ceramic, 5)
    v.graphics.quad(
        [at(x, y, -0.079 + 0.0074 * (y - 4)) for x, y in [(488, -31), (457, -31), (457, -4), (488, -4)]],
        "watch",
        0.051,
        0.282,
    )
    for i in range(4):
        a = at(506 + i * 1.26, -31, -0.29)
        s.rod(a, a + V * 32, 0.093, zinc, 5)
    # Video wall on the apex island faces the pit straight.
    for y in (-15, -1):
        for x in (495, 500):
            box(x, y, 7.41, 0.34, 0.34, 17.3, ash)
            for j in range(4):
                a = at(495, y, j * 4)
                b = at(500, y, j * 4)
                s.rod(a, b + Z * 4, 0.11, zinc, 5)
                s.rod(b, a + Z * 4, 0.11, zinc, 5)
    box(494, -8, 8.74, 2.71, 16.62, 14.25, soot)
    v.graphics.panel(at(492.61, -8, 9.78), V, 16.45, 9.29, "video")
    v.graphics.panel(at(495.38, -8, 9.78), -V, 16.45, 9.29, "video")
    s.flush("Curva 1 · pantalla y plaza")
