"""Zandvoort pit straight, looking from the beach towards the infield.

Positions along the straight are relative to the pit trace opposite the
finish line. Positive y goes into the paddock. Levels are relative to the
pit sill. The Tarzan building has its own semicircular end and inset decks.
"""

from itertools import pairwise
from math import cos, pi, sin

import studio as s
from events import palette
from trackside import Z, attribute, footing
from workshop import Pit, signal_bridge, transporters

pit = [s.pt(*q) for q in s.data["pit"]]
P = pit[299].copy()
P.z = 4.86
U = s.unit(pit[417] - pit[202])
V = -s.left(U)

steel = s.mat("Marine aluminium", "a2a8ab", 0.31, 0.41)
enamel = s.mat("Pit roofs · chalk", "e1e5e4", 0.39, 0.21)
coal = s.mat("Dark wall cassette", "25262c", 0.42, 0.17)
slate = s.mat("Pit club structure", "51545a", 0.45, 0.19)
blue = s.mat("Hoofdtribune roof", "284e8b", 0.36, 0.18)
tile = s.mat("Tarzan · fair faced concrete", "aca8a1", 0.68)
ochre = s.mat("Tarzan · larch", "ad8256", 0.62)
glass = [s.mat("Pit glazing", shade, 0.16, 0.49) for shade in ("2e404b", "344650", "455663", "293644", "4b6071")]
red = s.mat("Dutch red", "c82837", 0.67)
orange = s.mat("Oranje", "f4660a", 0.62)
navy = s.mat("Dutch blue", "204385", 0.59)
wrap = s.mat("Event wrap", "321736", 0.67)
magenta = s.mat("Event stripe", "c52e73", 0.53)
TINT = (red, enamel, navy)


def at(x, y, z=0):
    return P + U * x + V * y + Z * z


def box(x, y, z, length, depth, height, finish):
    s.box(at(x, y, z), length, depth, height, finish, U)


def trim(a, b, h=1.08):
    for z in (0.16, 0.66, h):
        s.rod(a + Z * z, b + Z * z, 0.032, steel, 5)
    n = max(1, round((b - a).length / 1.48))
    for j in range(n + 1):
        p = a.lerp(b, j / n)
        s.rod(p, p + Z * h, 0.036, steel, 5)


def flag(p, direction, colours=TINT, size=1.0):
    """A cloth tricolour pinned along the mast for the scenery wind shader."""
    s.rod(p - Z * 0.18, p + Z * (3.56 * size), 0.042 * size, steel, 6)
    with s.local_mesh():
        samples = []
        for i, col in enumerate(colours):
            for j in range(12):
                quad = [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]
                s.poly(
                    [
                        p
                        + size
                        * (
                            Z * (3.49 - 0.36 * b - 0.018 * a)
                            + direction * (a * 0.168)
                            + s.left(direction) * (0.097 * sin(0.83 * a + 0.36 * b))
                        )
                        for a, b in quad
                    ],
                    col,
                )
                samples.extend((a / 12, b / 3) for a, b in quad)
        attribute(s.flush("Flags · dune wind"), samples, "Flags")


def garages(v, staff):
    """Three doors per team, three official boxes, FOM and the through-aisle."""
    slots = ["00", "0", "01", *range(2, 27), None, *range(27, 33)]
    teams = (0, 1, 2, 3, 4, 5, 7, 6, 8, 9)
    allocation = dict(
        zip([*range(2, 14), *range(15, 33)], [team for team in teams for _ in range(3)], strict=True)
    )
    pitch = 4.56
    offset = -40.61

    def middle(i):
        return offset + (i + 0.5) * pitch

    for j, team in enumerate(teams):
        doors = [i for i, n in enumerate(slots) if allocation.get(n) == team]
        x = middle(doors[1])
        staff.garage(team, at(x, 10.68), -U, width=pitch * 3 - 0.068, reach=4.2, doors=3)
        k = s.N - 143 + j * 12
        staff.desk(team, v.road.roadside(k, 1, 0.21), -s.heading(k), pitch=2.17)

    for i, n in enumerate(slots):
        x = middle(i)
        if n is None:
            for d in (-1, 1):
                box(x + d * 2.15, 21, 2.26, 0.25, 23, 4.97, slate)
            for j in range(6):
                box(x, 11.8 + j * 3.53, 4.08, 2.86, 0.18, 0.15, s.lamp)
            continue
        box(x, 26.1, 1.04, pitch, 13.71, 6.55, slate)
        for j in range(8):
            box(x, 33.01, 0.18 + j * 0.486, pitch - 0.48, 0.12, 0.423, steel)
        if n not in allocation:
            box(x, 14, 1.7, pitch, 9.34, 5.49, coal)
            for j in range(10):
                box(x, 9.26, 0.17 + j * 0.37, pitch - 0.34, 0.11, 0.322, slate)
            s.label("FOM" if n == 14 else "FIA", at(x, 9.16, 2.8), -U, 0.81, enamel)
        box(x, 9.84, 4.52, pitch, 2.6, 0.69, coal)
        box(x, 8.61, 4.18, pitch - 0.02, 0.28, 0.86, slate)
        box(x, 8.39, 4.13, 1.04, 0.18, 0.95, enamel)
        s.label(str(n), at(x, 8.27, 4.13), -U, 0.68, coal)
        box(x, 8.42, 3.77, pitch - 0.14, 0.11, 0.108, staff.trim[allocation[n]] if n in allocation else enamel)
    s.flush("FIA allocation · doors, through-route and service shutters")
    v.exclude(at(39, 21.2), U, 161.7, 24.1)
    # Recessed glass hospitality strip between the sill and the white tent.
    for z in (4.89, 8.71):
        box(39.21, 21.01, z - 0.18, 160.42, 25.94, 0.36, enamel)
        s.flush("Pitgebouw · gallery floor")["support_layer"] = "pit suites"
        trim(at(-40.72, 8.12, z), at(119.11, 8.12, z))
        v.crowd.row(at(39.21, 8.87, z), -U, 158.9, 0.75, True, "pit suites")
        box(39.21, 12.72, z + 1.57, 159.28, 2.99, 3.27, coal)
        box(39.21, 23.82, z + 1.53, 159.34, 19.36, 3.09, slate)
        for j in range(54):
            x = 39.21 + (j - 26.5) * 2.947
            box(x, 11.12, z + 1.67, 2.86, 0.152, 3.11, glass[(j * 7 + j // 5) % 5])
            box(x - 1.46, 10.92, z + 1.66, 0.102, 0.36, 3.37, steel)
            if j % 3 == 0:
                box(x, 8.35, z + 1.74, 0.213, 0.34, 3.58, enamel)
                s.rod(at(x, 8.41, z + 2.53), at(x, 7.36, z + 3.61), 0.07, steel, 5)
        box(39.21, 8.19, z + 3.38, 160.17, 1.8, 0.43, coal)
        s.flush("Pitgebouw · hospitality suites")
    v.graphics.panel(at(39.2, 7.218, 8.42), -U, 159.79, 1.11, "depot", 13)
    for j in range(16):
        x = -40.75 + j * 10
        for d in (-1, 1):
            a = at(x, 20.71 + d * 13.71, 12.34)
            b = at(x, 20.71, 15.27)
            s.poly([a, a + U * 10, b + U * 10, b][::-d], enamel)
            s.rod(a, b, 0.073, steel, 5)
            s.rod(a, a + U * 10, 0.081, enamel, 5)
            for k in range(1, 5):
                s.rod(a + U * k * 2, b + U * k * 2, 0.029, enamel, 4)
    for x in (-40.75, 119.25):
        s.poly([at(x, 7, 12.31), at(x, 34.42, 12.31), at(x, 20.71, 15.27)], enamel)
        for j in range(9):
            box(x, 8.37 + 3 * j, 8.13, 0.47, 0.31, 7.8, enamel)
    s.flush("Paddock Club · long white tent and seams")
    # Numbered stop markings sit beside, never over, the telemetry trace.
    for j in range(10):
        x = -23.6 + j * 14.71
        for side in (-1, 1):
            for y in (4.8, 6.16):
                z = pit[299 + round(x)].z - P.z + 0.028
                box(x + side * 2.8, y, z, 0.13, 1.34, 0.013, enamel)
                box(x + side * 2.22, y, z, 1.13, 0.14, 0.013, enamel)
    s.flush("Pit stop corners")
    transporters(
        v,
        staff,
        [(t, at(-28 + 14.23 * i + d, 44.05), V) for i, t in enumerate(teams) for d in (-4.7, -0.94, 2.83)],
    )


def tarzan(v):
    """Three tiers and continuous balcony around the inside of the first corner."""
    center = at(237.65, 32.79)
    start = 181.7
    segments = 28

    def rim(radius, z):
        arc = [
            center
            + U * (radius * cos(k * pi / segments - pi / 2))
            + V * (radius * sin(k * pi / segments - pi / 2))
            + Z * z
            for k in range(segments + 1)
        ]
        return [at(start, 32.79 - radius, z), *arc, at(start, 32.79 + radius, z)]

    v.exclude(at(219, 32.8), U, 79, 42)
    feet = []
    for i, p in enumerate(rim(17.1, 0.26)):
        if i > 1 and i < segments + 1 and i % 3:
            continue
        base = p.copy()
        base.z = v.floor(p) - 0.12
        feet.append(base)
        s.rod(base, p + Z * 11.64, 0.214, tile, 9)
    footing(s.flush("Tarzan · lower gallery columns"), "Tarzan columns", feet)
    s.solid(rim(16, -2)[::-1], rim(16, 0.47)[::-1], slate)
    levels = (0.5, 4.61, 8.64)
    for level, h in enumerate(levels):
        r = 19.31 - level * 0.15
        s.solid(rim(r, h - 0.367)[::-1], rim(r, h)[::-1], enamel if level else tile)
        s.flush(f"Tarzan · club deck {level + 1}")["support_layer"] = "Tarzan"
        for side in (-1, 1):
            v.crowd.row(at(209.4, 32.79 + (r - 0.84) * side, h), U * side, 53.9, 0.75, True, "Tarzan")
        inside = rim(r - 3.24, h)
        outside = rim(r - 0.12, h)
        for i, ((p, q), (b, c)) in enumerate(zip(pairwise(inside), pairwise(outside), strict=True)):
            length = (q - p).length
            n = max(1, round(length / 2.34))
            for j in range(n):
                x = p.lerp(q, j / n)
                y = p.lerp(q, (j + 1) / n)
                u = s.unit(y - x)
                s.box(
                    (x + y) * 0.5 + Z * 1.86, (x - y).length - 0.075, 0.15, 3.71, glass[(i + j * 3 + level) % 5], u
                )
                s.rod(x, x + Z * 3.86, 0.084, steel, 5)
                if not j % 3:
                    mid = b.lerp(c, j / n)
                    s.rod(mid, mid + Z * 3.92, 0.12, enamel, 7)
                    s.rod(mid + Z * 2.86, x + Z * 3.74, 0.068, steel, 5)
            s.span(p + Z * 0.19, q + Z * 0.19, 0.33, 0.38, coal)
            s.span(p + Z * 3.54, q + Z * 3.54, 0.42, 0.44, coal)
            s.span(b + Z * 0.268, c + Z * 0.268, 0.15, 0.56, slate if level == 1 else enamel)
            trim(b, c, 1.13)
            if level == 1 and i % 2 and 1 <= i < segments:
                v.graphics.panel((b + c) * 0.5 + Z * 0.405, -s.unit(c - b), (c - b).length, 0.83, "zero")
        s.panel(inside[-1], inside[0], 3.91, slate)
        s.flush("Tarzan · continuous rails and glazing")
    # Roof ribs run across the straight portion and fan out around the end.
    s.solid(rim(20.4, 12.41)[::-1], rim(20.4, 12.67)[::-1], enamel)
    for i in range(12):
        x = start + i * (237.65 - start) / 11
        for side in (-1, 1):
            s.rod(at(x, 32.79 + side * 20.4, 12.69), at(x, 32.79 + side * 16, 13.82), 0.084, steel, 5)
            s.rod(at(x, 32.79 + side * 16, 13.82), at(x, 32.79, 14.35), 0.068, steel, 5)
    for inner, outer in [(16.0, 20.4), (0.07, 16.0)]:
        top = 14.34 if inner < 1 else 13.81
        edge = 13.81 if outer < 17 else 12.68
        for (a, b), (c, d) in zip(pairwise(rim(inner, top)), pairwise(rim(outer, edge)), strict=True):
            s.poly([a, b, d, c], enamel)
            s.rod(a, c, 0.045, steel, 5)
    s.flush("Tarzan · radial tent roof")


def race_control(v):
    """The black race-control terrace and its narrow timber lift core."""
    v.exclude(at(149, 28), U, 58.7, 34)
    box(150, 26.21, 1.41, 55.48, 28, 6.25, slate)
    for x in range(124, 174, 6):
        box(x, 12.13, 1.51, 2.56, 0.15, 2.99, coal)
        box(x, 12.01, 1.54, 0.08, 0.08, 3.04, steel)
        box(x, 12.07, 3.15, 2.99, 0.28, 0.31, steel)
    box(150, 26.21, 4.5, 56, 29.15, 0.4, coal)
    box(148, 30, 6.81, 43.12, 19.2, 4.29, coal)
    for i in range(19):
        x = 127.52 + 2.192 * i
        box(x, 20.18, 6.82, 2.097, 0.13, 3.46, glass[i % 5])
        box(x - 1.08, 20, 6.9, 0.1, 0.31, 3.91, steel)
    box(148, 29.2, 9, 44.52, 21.1, 0.29, coal)
    box(171, 19.34, 5.92, 8.23, 11.12, 12.59, ochre)
    for j in range(23):
        box(167.18 + j * 0.348, 13.74, 6, 0.073, 0.16, 12.1, slate if j % 3 else tile)
    box(170.88, 13.55, 7.6, 1.91, 0.32, 8.94, glass[2])
    for j in range(4):
        box(170.88, 13.38, 4.25 + j * 2.22, 2.02, 0.1, 0.17, slate)
    trim(at(122.4, 11.84, 4.71), at(177.7, 11.84, 4.71))
    trim(at(126, 18.81, 9.17), at(169, 18.81, 9.17))
    s.flush("Race control · terrace and lift")
    for i in range(4):
        box(132.1 + i * 4.21, 27, 9.92, 3, 3.2, 1.71, steel)
        for j in range(5):
            box(132.1 + i * 4.21, 25.35, 9.44 + j * 0.21, 2.71, 0.09, 0.12, slate)
    s.flush("Race control · air handling")


def main_roof():
    """The blue steel cantilever rises towards its white leading edge."""
    run = 79.4
    for i in range(11):
        x = -112.12 + i * run / 10
        end = at(x, -58.87, 15.92)
        front = at(x, -28.22, 19.57)
        leg = at(x, -57.27, 12.75)
        s.rod(leg, end, 0.21, coal, 8)
        s.rod(leg, front, 0.143, coal, 6)
        s.rod(end, front, 0.18, steel, 6)
        for j in range(13):
            a, b = j / 13, (j + 1) / 13
            s.rod(leg.lerp(front, a), end.lerp(front, b), 0.08, coal, 5)
            s.rod(end.lerp(front, b), leg.lerp(front, b), 0.061, coal, 5)
        if i == 10:
            continue
        length = U * run / 10
        for j in range(6):
            a = end.lerp(front, j / 6)
            b = end.lerp(front, (j + 1) / 6)
            s.poly([a, a + length, b + length, b][::-1], blue)
            s.rod(a, a + length, 0.081, coal, 6)
            for k in range(1, 7):
                s.rod(a + length * k / 7, b + length * k / 7, 0.022, steel, 4)
        s.span(front, front + length, 0.49, 0.45, enamel)
        s.span(front - Z * 0.31, front + length - Z * 0.31, 0.46, 0.18, red)
    s.flush("Hoofdtribune · blue cantilever and lattice")


def stand_back(v, name, x1, x2, colour, height):
    """Temporary cladding is visible from the seafront and from above."""
    c = at((x1 + x2) / 2, -62.86, height / 2 + 0.37)
    width = x2 - x1
    s.box(c, width, 0.14, height, colour, U)
    for j in range(round(width / 6) + 1):
        x = x1 + width * j / round(width / 6)
        s.box(at(x, -63.01, height / 2 + 0.37), 0.077, 0.17, height + 0.63, steel, U)
    if name == "BEN PON":
        for i in range(96):

            def curve(t, h):
                return at(x1 + t * width, -63.08, 7.51 + sin(9.3 * t - 2) * 4.24 + h)

            a, b = i / 96, (i + 1) / 96
            for delta, thick, col in [
                (-2.67, 0.16, blue),
                (-2.19, 0.75, navy),
                (-1.05, 0.88, magenta),
                (0.19, 0.46, red),
                (1.2, 0.1, steel),
                (2.42, 0.31, navy),
            ]:
                s.poly([curve(a, delta), curve(b, delta), curve(b, delta + thick), curve(a, delta + thick)], col)
        s.label("PON", at(x2 - 21, -63.13, 8.14), -U, 3.88, enamel)
    elif name == "TARZAN":
        for x in (17, 66, 115, 164, 211):
            s.label("JACK'S.NL", at(x, -63.13, 8.17), -U, 2.37, enamel)
    for dy, word in [(1.12, name), (-1.12, "GRANDSTAND")]:
        s.label(word, at(x1 + 15, -63.17, 9.08 + dy), -U, 2.66, enamel)
    s.flush(name + " · seafront wrap")


def straight(v):
    v.crowd.shirts += palette("Orange army", "f65309 ff6e16 f96d0b ff7c23 ed6015 e6560a f0871d") * 4
    for name, x1, x2, rows, y, deck, rise, permanent in [
        ("Ben Pon", -275, -115, 38, -30.14, 1.37, 0.393, False),
        ("Hoofdtribune", -110.9, -33.6, 33, -30.35, 1.82, 0.376, True),
        ("Pit", -24, 132, 35, -33.25, 1.96, 0.401, False),
        ("Tarzan", 134, 250, 35, -33.25, 2.09, 0.414, False),
        ("Tarzan end", 251, 285, 35, -33.25, 2.09, 0.414, False),
    ]:
        mid = (x1 + x2) / 2
        v.plinth = tile if permanent else None
        v.stand(
            name,
            0,
            -1,
            0,
            x2 - x1,
            rows,
            deck=deck,
            rise=rise,
            occupancy=0.966,
            banner="city" if permanent else "zero",
            footprint=(at(mid, y), U),
        )
    v.plinth = None
    main_roof()
    stand_back(v, "BEN PON", -275, -115, wrap, 15.87)
    stand_back(v, "TARZAN", -24, 285, red, 16.73)
    for x in [*range(-270, -111, 11), *range(-22, 282, 11)]:
        flag(at(x, -62.68, 16.34 if x >= -24 else 15.56), U, TINT if x % 3 else (orange,) * 3, 1.17)
    s.flush("Drapeaux · seafront terraces")
    # The bridge shown on the pole lap is immediately past the timing line.
    signal_bridge(v, 15, spans=(15.32, 5.56), height=7.98)
    v.graphics.panel(v.road.at(15, -4.89, 8.49) - s.heading(15) * 0.92, v.road.right[15], 21.12, 2.41, "zero", 2)
    v.graphics.panel(v.road.at(15, -4.89, 8.49) + s.heading(15) * 0.93, -v.road.right[15], 21.12, 2.41, "city", 2)
    # Hospitality Lane, behind the outside stands.
    for x, width in [(-151, 71), (-16, 102), (104, 57), (161, 53)]:
        c = at(x, -84)
        c.z = v.floor(c)
        v.tent(c, width, 21.45, U, 6.8)
        box(x, -84, 3.02, width - 0.22, 20.93, 5.63, slate)
        for i in range(round(width / 3)):
            dx = x - width / 2 + 1.61 + i * 3
            box(dx, -73.4, 3.5, 2.87, 0.16, 4.52, glass[i % 5])
            box(dx, -73.25, 3.17, 0.062, 0.27, 4.87, enamel)
        v.exclude(c, U, width, 21.45)
    s.flush("Hospitality Lane")
    # The modular offices just inside the pit entry.
    for j in range(3):
        box(-235.8, 22.77, 1.19 + 2.86 * j, 53.96, 8.15, 2.81, enamel)
        for k in range(24):
            box(-261.46 + k * 2.21, 18.61, 1.64 + 2.86 * j, 1.24, 0.17, 1.28, glass[(k + j) % 5])
        box(-235.8, 18.52, 2.53 + 2.86 * j, 54.12, 0.24, 0.21, red)
    for x in (-262.9, -208.76):
        for d in (-1, 1):
            s.rod(at(x, 22 + d * 4, -1.2), at(x, 22 + d * 4, 8.41), 0.092, steel, 5)
    v.exclude(at(-235.8, 22.77), U, 54, 9.1)
    s.flush("Pit entry · event offices")


def build(v):
    s.group("03   /   Pitgebouw and the Tarzan hospitality decks")
    staff = Pit(v)
    garages(v, staff)
    tarzan(v)
    race_control(v)
    straight(v)
    paddock(v, staff)
    return staff


def paddock(v, staff):
    """The narrow delivery court opens out behind the pit offices."""
    from park import reuse
    from equipment import Visitors

    def suite(x, y, w, depth, team, storeys):
        c = at(x, y)
        colour = staff.trim[team]
        points = [c + U * i * (w * 0.5) + V * j * (depth * 0.5) for i in (-1, 1) for j in (-1, 1)]
        if any(v.occupied(p, 0.6) or not v.road.outside(p, 1.24) for p in [c, *points]):
            return
        for p in points:
            p.z = v.floor(p) - 0.14
        floor = max(p.z for p in points) + 0.33
        v.exclude(c, U, w, depth)
        end = round(w / 2.83)
        for p in points:
            s.rod(p, p + Z * (floor - p.z), 0.091, steel, 6)
        c.z = floor
        for level in range(storeys):
            p = c + Z * (level * 3.22)
            s.box(p - Z * 0.16, w + 0.18, depth + 0.2, 0.53, coal, U)
            s.box(p + Z * 1.58, w - 0.17, depth - 0.13, 3.12, slate if team % 3 else enamel, U)
            for i in (-1, 1):
                b = p + V * (i * depth * 0.5)
                for j in range(end):
                    a = b + U * (w * ((j + 0.5) / end - 0.5))
                    s.box(a + Z * 1.41, w / end - 0.13, 0.16, 2.23, glass[(j + level) % 5], U)
                    s.box(a + Z * 1.41, 0.063, 0.2, 2.29, steel, U)
                s.box(b + Z * 2.87, w + 0.16, 0.27, 0.23, colour, U)
                if level == 0:
                    s.box(p + V * (i * (depth * 0.5 + 0.68)) + Z * 2.64, 5.84, 1.71, 0.15, enamel, U)
            for side in (-1, 1):
                b = p + U * (side * w * 0.5)
                s.box(b + Z * 1.42, 0.26, depth * 0.7, 2.31, glass[2], U)
                s.box(b + Z * 2.88, 0.21, depth + 0.14, 0.24, colour, U)
        p = c + Z * (storeys * 3.22)
        s.box(p, w + 0.42, depth + 0.43, 0.32, enamel, U)
        for j in (-1, 1):
            a = p + U * (j * w * 0.22)
            s.box(a + Z * 0.65, 3.67, 1.84, 1.16, steel, U)
            for i in range(5):
                s.box(a + V * (i * 0.29 - 0.62) + Z * 1.24, 3.32, 0.17, 0.069, slate, U)
        footing(s.flush("Team compounds · service court"), "hospitality legs", points)

    for j, (x, y, w, d, h) in enumerate(
        [
            (-59, 24, 24, 13, 2),
            (-86, 15.26, 19, 6.45, 2),
            (-169, 25.57, 26, 10.38, 2),
            (-197, 40.26, 24, 12, 2),
            (-169, 50.21, 24, 14.87, 2),
            (-224, 48.28, 23, 15, 2),
            (-249, 49, 22, 14, 1),
            (-280, 32.02, 25, 12.74, 2),
            (-303, 53, 17, 11.58, 2),
            (-179, 72, 28, 9, 1),
        ]
    ):
        suite(x, y, w, d, j, h)

    # Catering, technical trucks and the portable team offices sit away
    # from the pit apron along a dedicated access lane.
    transporters(
        v,
        staff,
        [
            (k % 10, at(x, y), V)
            for k, (x, y) in enumerate(
                [(x, 16.26) for x in (-140, -136, -132, -128, -124, -120)]
                + [(x, 65.72) for x in range(-271, -224, 4)]
                + [(x, 85.47) for x in range(-377, -346, 4)]
            )
        ],
    )
    for x, y, w, d in [
        (-303, 81, 19, 10),
        (-322, 84, 17, 12),
        (-411, 79, 28, 15),
        (-288, 106, 13, 8),
        (-231, 82, 18, 8),
        (-272, 90, 19, 7),
    ]:
        p = at(x, y)
        p.z = v.floor(p)
        if v.occupied(p, 3) or not v.road.outside(p, 16):
            continue
        v.tent(p, w, d, U, 4.11)
    s.flush("Media and catering tents")
    for a, b, y in [(-316, -190, 32), (-157, -132, 61), (-29, 92, 53), (-365, -200, 114)]:
        for x in range(a, b, 3):
            p = at(x + s.uniform(-1, 1), y + s.uniform(-1.1, 1.1))
            if v.occupied(p, 0.81) or not v.road.outside(p, 4) or s.rng.random() > 0.68:
                continue
            p.z = v.floor(p) - 0.019
            reuse(s.choice(list(staff.staff.values())), p, s.az(s.uniform(0, 2 * pi)), s.uniform(0.91, 1.03))
    lot = Visitors(v)
    for x, y, w, n in [
        (-335, -97, 17, 2),
        (-399, -81, 19, 3),
        (-265, -93, 17, 1),
        (-91, -107, 28, 1),
        (89, -113, 39, 1),
    ]:
        lot.field(at(x, y), U, w, n, 0.83)
