"""Foro Sol and Estadio GNP Seguros · the split stadium at Turns 12–16."""

import itertools
from math import atan2, pi, sin

import studio as s
from trackside import Z, footing

CONCRETE = s.mat("Estadio · precast", "aeaba7", grain=5)
RISER = s.mat("Estadio · rake", "797a79", grain=3)
STEEL = s.mat("Estadio · zinc", "a2aab0", 0.4, 0.34)
WHITE = s.mat("Estadio · chalk", "deddda", 0.37, 0.27)
DARK = s.mat("Estadio · concourse", "34343a", 0.48, 0.1)
BANNER = s.mat("Estadio · fascia", "1d2130")
PANEL = s.mat("Estadio · LED black", "11131a")
TANGERINE = s.mat("Estadio · orange membrane", "e28749", 0.54)
CORAL = s.mat("Estadio · seam", "ce683e", 0.46)
SHADOW = s.mat("Estadio · woven shade", "bb6633", 0.55)
GREY = s.mat("Estadio · seats", "5c635f", 0.5)
JADE = s.mat("Estadio · green bucket", "276349")
YELLOW = s.mat("Estadio · aisles", "efb53c")
GLASS = s.mat("Estadio · box", "344451", 0.17, 0.41)
LENS = s.mat("Estadio · light bank", "f7f2cf", glow=0.38)


def ribs(south):
    """One moving radial frame per bay edge.

    A 3 m radius at the front of each turn becomes 38 m at the back.
    Use the same normals for the concrete, aisles, rear columns and roof
    seams so nothing opens up where the straight rakes meet the corner.
    """
    centre = s.pt(-198.75, 163.7) if south else s.pt(-186.9, 65.05)
    west = s.unit(s.pt(-0.993, -0.121))
    along = s.unit(s.pt(0.969, 0.25) if south else s.pt(0.99998, -0.006))
    n = s.left(along) * (-1 if south else 1)
    sign = -1 if south else 1
    start = atan2(west.y, west.x)
    arc = atan2(west.cross(n).z, west.dot(n))

    def column(u, d=0):
        return centre + u * 3 + s.left(u) * d, u

    short = 33 if south else 36
    long = 101 if south else 105
    sections = [column(west, sign * short * (4 - i) / 4) for i in range(4)]
    sections.extend(column(s.az(start + arc * i / 7)) for i in range(7))
    sections.extend(column(n, -sign * long * i / 13) for i in range(14))
    if south:
        sections.reverse()
    return sections


def point(axis, d, h):
    p, n = axis
    return p + n * d + Z * h


def pair(a, b, d, h):
    return point(a, d, h), point(b, d, h)


def strip(a, b, first, last, mat):
    u, v = pair(a, b, *first)
    r, t = pair(a, b, *last)
    s.poly([u, v, t, r], mat)


def rail(p, q, start=0.0, height=1.08):
    for z in (0.44 * height, height):
        s.rod(p + Z * (start + z), q + Z * (start + z), 0.034, STEEL, 5)
    for j in range(4):
        a = p.lerp(q, j / 4) + Z * start
        s.rod(a, a + Z * height, 0.044, STEEL, 5)


def tread(v, a, b, row, d, h, rise, aisle, upper):
    strip(a, b, (d, h - rise), (d, h), RISER)
    strip(a, b, (d, h), (d + 0.82, h), CONCRETE)
    p, q = pair(a, b, d + 0.41, h)
    u = s.unit(q - p)
    length = (q - p).length
    stair = 1.06 if aisle and length > 4.65 else 0
    if stair:
        edge = p + u * (stair * 0.5)
        s.box(edge - Z * 0.016, stair, 0.82, 0.052, YELLOW, u)
        s.box(edge - s.left(u) * 0.63 - Z * rise * 0.5, stair, 0.42, 0.11, YELLOW, u)
        if row % 3 == 0:
            s.rod(edge, edge + Z * 0.85, 0.031, WHITE, 5)
            if row >= 3:
                s.rod(
                    edge + Z * 0.85,
                    point(a, d + 0.41 - 2.46, h - 3 * rise + 0.85) + u * 0.53,
                    0.031,
                    WHITE,
                    5,
                )
    # Leave open vomitories at the base of each upper block.
    space = 2.1 if upper and row < 5 and aisle else 0
    if space:
        s.box(q - u * 1.06 + Z * 0.032, 2.06, 0.8, 0.065, DARK, u)
    # Shorter groups fit the tapering front rows around the two bends.
    # The usual six-seat instance alone leaves a completely empty wedge.
    available = int((length - stair - space - 0.14) / 0.57)
    c = (p + q) * 0.5 + u * ((stair - space - available * 0.57) * 0.5)
    for block in (6, 3, 1):
        groups, available = divmod(available, block)
        span = groups * block * 0.57
        if groups:
            v.crowd[block].row(c + u * (span * 0.5), u, span, 0.985, layer="foro")
            c += u * span


def terraces(v, sections, south):
    """Two different slopes separated by a full-width access walk and LED ribbon."""
    feet = []
    for j, (a, b) in enumerate(itertools.pairwise(sections)):
        # Two visitor concourses and the service plinth under the seat deck.
        strip(a, b, (0, -1.7), (0, 2.42), DARK)
        strip(a, b, (0, 2.42), (0.42, 2.42), CONCRETE)
        strip(a, b, (0.42, 1.89), (11.9, 7.33), RISER)
        for i in range(14):
            tread(
                v, a, b, i, 0.42 + i * 0.82, 2.80 + i * 0.415, 0.415, j % 2 == 0, False
            )
        strip(a, b, (11.9, 8.195), (13.52, 8.195), CONCRETE)
        strip(a, b, (13.52, 8.195), (13.52, 9.83), PANEL)
        strip(a, b, (13.52, 9.83), (13.82, 9.83), DARK)
        strip(a, b, (13.82, 9.14), (35.96, 23.21), RISER)
        for i in range(27):
            tread(
                v, a, b, i, 13.82 + i * 0.82, 10.3 + i * 0.518, 0.518, j % 2 == 0, True
            )
        strip(a, b, (35.96, 23.768), (36.48, 23.768), CONCRETE)
        strip(a, b, (36.48, 23.768), (36.48, 25.45), GREY)
        for d, h in [(0.2, 2.42), (12.01, 8.195), (36.17, 23.768)]:
            rail(*pair(a, b, d, h))
        p, q = pair(a, b, 13.475, 9.01)
        v.graphics.panel(
            (p + q) * 0.5,
            s.unit(q - p),
            (q - p).length,
            1.48,
            "ribbon" if j % 4 == 1 else "event",
        )
        # Stair tower, intermediate deck and open bays under the upper rows.
        for z in (4.48, 8.64, 12.8):
            strip(a, b, (22, z), (35.35, z), CONCRETE)
            strip(a, b, (35.35, z), (35.35, z - 0.69), STEEL)
            strip(a, b, (34.92, z + 0.18), (34.92, z + 1.06), DARK)
            rail(*pair(a, b, 35.31, z))
        strip(a, b, (24, -1.8), (24, 13.18), DARK)
        strip(a, b, (32, 6.8), (32, 8.1), GLASS)
        rear, outer = pair(a, b, 36, 0)
        mid = (rear + outer) * 0.5
        v.exclude(
            mid - s.left(s.unit(outer - rear)) * 17,
            s.unit(outer - rear),
            (outer - rear).length + 1,
            39,
        )

    for axis in sections:
        for d, top in [(1.1, 2.67), (10, 6.78), (23, 14.64), (33.63, 21.24)]:
            p = point(axis, d, 0)
            p.z = v.floor(p) - 0.105
            q = point(axis, d, top)
            feet.append(p)
            s.rod(p, q, 0.33 if d > 20 else 0.24, CONCRETE, 8)
        s.rod(point(axis, 12.3, 7.55), point(axis, 35.64, 23.1), 0.31, STEEL, 6)
        s.rod(point(axis, 21.6, 8.76), point(axis, 30.4, 19.22), 0.163, STEEL, 6)
        s.rod(point(axis, 24.6, 15.74), point(axis, 34, 10.31), 0.129, STEEL, 6)
        s.rod(point(axis, 36, 23.22), point(axis, 37.5, 28.49), 0.141, STEEL)
    # The exit exposes both rake ends. Mesh guards follow both flights.
    for axis in (sections[0], sections[-1]):
        for near, far in [((0.39, 2.51), (11.98, 8.39)), ((13.6, 9.83), (36.23, 23.9))]:
            p = point(axis, *near)
            q = point(axis, *far)
            s.poly([p - Z * 0.7, q - Z * 0.7, q + Z * 1.44, p + Z * 1.44], RISER)
            s.rod(p + Z * 1.51, q + Z * 1.51, 0.07, STEEL)
            for i in range(13):
                x = p.lerp(q, i / 12)
                s.rod(x - Z * 0.35, x + Z * 1.5, 0.063, STEEL, 5)
    deck = s.flush("Estadio · tribuna " + ("sur" if south else "norte"))
    deck["support_layer"] = "foro"
    footing(deck, "stadium foundations", feet)


# Control points through the rolled outer edge and cantilever. Height
# and offset are independent of the turn radius of each individual bay.
ARCH = [
    (32.9, 13.3),
    (36.1, 13.93),
    (38.87, 15.64),
    (40.87, 18.28),
    (41.89, 21.42),
    (41.86, 24.61),
    (40.81, 27.86),
    (38.81, 30.48),
    (35.98, 32.3),
    (32.82, 33.36),
    (29.32, 34.18),
    (25.79, 34.77),
    (22.12, 35.14),
    (18.41, 35.26),
    (14.66, 35.18),
    (11.3, 34.91),
]
CHORD = [
    (32.9, 13.3),
    (35.74, 14.42),
    (37.66, 16.34),
    (38.79, 18.93),
    (39.17, 21.63),
    (38.9, 24.24),
    (38.11, 26.44),
    (36.48, 28.75),
    (34.55, 30.27),
    (32.11, 31.48),
    (29.06, 32.41),
    (25.64, 33.18),
    (22.1, 33.83),
    (18.56, 34.26),
    (14.71, 34.54),
    (11.3, 34.91),
]


def hood(sections):
    """Rolling steel trusses and individually tensioned translucent orange lobes."""
    for axis in sections:
        upper = [point(axis, *p) for p in ARCH]
        lower = [point(axis, *p) for p in CHORD]
        for j in range(1, len(ARCH)):
            s.rod(upper[j - 1], upper[j], 0.146, STEEL, 7)
            s.rod(lower[j - 1], lower[j], 0.12, WHITE, 7)
            if j % 2:
                s.rod(upper[j - 1], lower[j], 0.088, STEEL, 6)
            else:
                s.rod(lower[j - 1], upper[j], 0.088, STEEL, 6)
            if j in (3, 6, 8, 11, 13):
                s.rod(upper[j], lower[j], 0.079, STEEL, 6)
        s.rod(point(axis, 32.54, 20.96), lower[6], 0.172, WHITE)
        s.rod(point(axis, 36.54, 24.83), lower[10], 0.107, STEEL)
        s.rod(point(axis, 36.54, 24.83), lower[7], 0.086, STEEL)
    s.flush("GNP · rolled steel cantilevers")
    for a, b in itertools.pairwise(sections):

        def skin(i, t, a=a, b=b):
            d, h = ARCH[i]
            bulge = sin(pi * t) * (0.62 + 0.25 * sin((i - 4) * 0.35))
            d += bulge * max(0, 1 - (i - 5) * 0.19)
            h += bulge * min(1, (i - 5) / 4)
            return point(a, d, h).lerp(point(b, d, h), t)

        for k in range(8):
            x = k / 8
            y = (k + 1) / 8
            for i in range(5, len(ARCH) - 1):
                p, q, r, t = skin(i, x), skin(i, y), skin(i + 1, y), skin(i + 1, x)
                s.poly([t, r, q, p], TANGERINE if k not in (0, 7) else CORAL)
                if i >= 7:
                    s.poly([x - Z * 0.063 for x in (p, q, r, t)], SHADOW)
                if i in (5, len(ARCH) - 2):
                    s.rod(p if i == 5 else t, q if i == 5 else r, 0.104, WHITE, 6)
        for i in (4, 6, 9, 12, 14):
            s.rod(*pair(a, b, *CHORD[i]), 0.087, STEEL, 5)
        p, q = pair(a, b, *CHORD[-2])
        u = s.unit(q - p)
        edge = (p + q) * 0.5
        s.rod(edge, edge - Z * 0.63, 0.053, DARK)
        s.box(edge - Z * 0.61, 1.74, 0.72, 0.4, DARK, u)
        for dx in (-0.59, 0, 0.59):
            s.box(edge + u * dx - Z * 0.836, 0.52, 0.63, 0.07, LENS, u)
    s.flush("GNP · tangerine panels and lighting bars")


def floodlights(sections):
    # The open-air bleacher crest and banks of square luminaires predate the membrane.
    for i, (a, b) in enumerate(itertools.pairwise(sections)):
        p, q = pair(a, b, 36.43, 25.3)
        u = s.unit(q - p)
        s.rod(p + Z * 2.68, q + Z * 2.68, 0.055, STEEL, 6)
        for dx in (0, 0.5):
            leg = p.lerp(q, dx)
            s.rod(leg - Z * 1.12, leg + Z * 3.18, 0.077, DARK)
        if i % 3 == 1:
            c = (p + q) * 0.5
            for d in (-1.65, 1.65):
                x = c + u * d
                s.rod(x - Z * 1.45, x + Z * 4.45, 0.129, DARK)
                s.rod(x - Z * 0.08, x + Z * 3.21 + u * (-d), 0.069, DARK)
            s.box(c + Z * 4.2, 6.4, 0.51, 2.08, DARK, u)
            for k in range(8):
                for j in range(3):
                    s.box(
                        c
                        + u * ((k - 3.5) * 0.776)
                        + Z * (3.56 + j * 0.64)
                        - s.left(u) * 0.29,
                        0.61,
                        0.14,
                        0.43,
                        LENS,
                        u,
                    )
    s.flush("Foro Sol · open crest and floodlights")


def walls(r, classic):
    for start, stop, d, old, new in [
        (3664, 3712, 1, "zero", "event"),
        (3712, 3752, 1, "tag", "event"),
        (3752, 3832, 1, "tag", "event"),
        (3676, 3864, -1, "tag", "event"),
        (3864, 4008, -1, "air", "sea"),
        (3832, 4052, 1, "air", "sea"),
    ]:
        for i in range(start, stop):
            a, b = (i, i + 1) if d < 0 else (i + 1, i)
            x = (i % 4 if d < 0 else 3 - i % 4) / 4
            r.graphics.quad(
                [
                    r.roadside(j, d, -0.014, z)
                    for j, z in [(a, 0.026), (b, 0.026), (b, 1.015), (a, 1.015)]
                ],
                old if classic else new,
                x,
                x + 0.25,
            )


def build(v):
    from events import Crowd

    s.group("04   /   Estadio · tribunas")
    v.graphics.flush("Paddock and circuit lettering")
    supporters = v.crowd
    v.crowd = {n: Crowd() for n in (6, 3, 1)}
    for size, crowd in v.crowd.items():
        crowd.COUNT = size
        crowd.seat = [STEEL, GREY, GREY, JADE]
        crowd.shirts.extend([s.black, s.navy, JADE, s.white, s.white])
    arcs = [ribs(False), ribs(True)]
    for i, deck in enumerate(arcs):
        terraces(v, deck, i == 1)
    v.crowd = supporters
    v.graphics.flush("Central LED fascia")
    for classic in [True, False]:
        s.group(
            "04   /   2023 · Foro Sol"
            if classic
            else "04   /   2024 · Estadio GNP Seguros"
        )
        group = s.coll
        group["era"] = "classic" if classic else "modern"
        for deck in arcs:
            if classic:
                floodlights(deck)
            else:
                hood(deck)
        walls(v.road, classic)
        v.graphics.flush("Peraltada and stadium boards")
        for obj in group.objects:
            obj["era"] = group["era"]
        if classic:
            s.bpy.context.view_layer.update()
            group.hide_render = True
            s.bpy.context.view_layer.layer_collection.children[
                group.name
            ].hide_viewport = True
    s.group("05   /   Salida del estadio")
