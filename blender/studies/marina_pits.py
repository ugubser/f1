"""Singapore GP pit building on Republic Boulevard, pit lane and paddock."""

from math import cos, pi, sin

import studio as s
from workshop import Pit, pit_fences
from trackside import Z

# The access passages are an unnumbered bay wide on the pit plan.
TEAMS = [
    (6, 9),
    (10, 13),
    (14, 17),
    (18, 20),
    (21, 24),
    (25, 27),
    (28, 31),
    (32, 34),
    (35, 38),
    (39, 41),
]
PASSAGES = (5, 14, 23, 32)
PITCH = 6.08
ROOF = s.mat("Spandrel · pit building", "293337", 0.48, 0.38)
TILE = s.mat("Pit building · enamel", "ced4d2", 0.54, 0.33)


def number_axis(door):
    return 225.9 + PITCH * (door - 0.5 + sum(door > n for n in PASSAGES))


def garage(v, lane):
    s.group("06b  /   Pit Building · Republic Boulevard")
    pit = Pit(v)
    u = s.unit(lane(495, -9.25) - lane(205, -9.25))
    w = s.left(u)
    c = lane(360, -9.52)
    c.z = 1.116

    def q(j, y=0.0, z=0.0):
        return c + u * (j - 360) + w * y + Z * z

    for n, (a, b) in enumerate(TEAMS):
        start = a
        for last in [j for j in PASSAGES if a <= j < b] + [b]:
            mid = (number_axis(start) + number_axis(last)) * 0.5
            doors = last - start + 1
            pit.garage(n, q(mid), u, PITCH * doors - 0.14, reach=4.68, doors=doors)
            start = last + 1
        station = round((number_axis(a) + number_axis(b)) / 2)
        pit.desk(n, v.road.roadside(station - 327, -1, 0.19), u, 2.78)
        # Stops remain on the recorded service path. These are floor markings.
        a0 = lane(station, -5.67, 0.018)
        s.box(a0, 5.48, 2.27, 0.012, s.iron, u)
        for side in (-1, 1):
            p = a0 + u * 1.79 * side + Z * 0.011
            s.box(p, 0.13, 2.55, 0.008, pit.trim[n], u)
            for d in (-1, 1):
                s.box(p + w * 1.26 * d, 0.86, 0.14, 0.008, s.white, u)
        s.flush(f"Apron · tyre positions {n + 1}")
    for i in range(1, 42):
        j = number_axis(i)
        if i <= 5:
            s.box(q(j, 4.69, 1.6), PITCH, 9.81, 5.51, TILE, u)
            s.box(q(j, -0.22, 1.83), 5.58, 0.17, 3.65, s.steel, u)
            for n in range(14):
                s.box(q(j, -0.31, 0.21 + n * 0.25), 5.56, 0.036, 0.036, s.iron, u)
        a = q(j - PITCH * 0.43, -0.54, 3.62)
        s.box(a, 0.65, 0.18, 0.67, s.black, u)
        s.label(str(i), a - w * 0.118, u, 0.436, s.pearl)
        if i in PASSAGES:
            s.box(q(j + PITCH, 7.78, -0.487), PITCH, 17.26, 0.95, s.concrete, u)
            for y in range(1, 17, 3):
                s.box(q(j + PITCH, y, 4.09), 4.72, 0.31, 0.22, s.tube, u)
        else:
            s.box(q(j, 13.18, 1.78), PITCH, 8.2, 5.36, s.concrete, u)
            s.box(q(j, 17.32, 1.79), 4.91, 0.28, 3.63, s.iron, u)
            s.box(q(j, 17.5, 3.78), 4.85, 0.22, 0.1, s.pearl, u)
    s.flush("Pit garage numbers · pit access routes")
    # Service end with a rounded roof folding under the rear of the block.
    s.box(q(200, 9.67, 1.91), 51.86, 17.82, 5.68, TILE, u)
    for j in range(176, 226, 5):
        s.box(q(j, 0.59, 2.04), 4.16, 0.51, 3.89, s.nightglass, u)
        s.box(q(j, 0.28, 3.89), 4.17, 0.22, 0.14, s.pearl, u)
    s.flush("Control · vehicle access")
    length = 328.32
    first, last = 171.18, 499.5
    mid = (first + last) * 0.5
    v.exclude(q(mid, 7.71), u, length + 0.94, 22.98)
    for j in range(27):
        x = first + (j + 0.5) * PITCH * 2
        s.box(q(x, -1.88, 4.86), 12.16, 0.39, 1.32, s.white, u)
        v.graphics.panel(
            q(x, -2.09, 4.86), u, 12.14, 1.3, "depot" if j % 3 else "event"
        )
        s.box(q(x, -1.86, 4.16), 10.78, 0.33, 0.088, s.tube, u)
    for level, z in enumerate((4.76, 9.46)):
        y = 1.89 + level * 0.66
        s.box(q(mid, 7.74, z - 0.26), length, 19.35, 0.52, TILE, u)
        s.box(
            q(mid, 9.6 + y / 2, z + 2.1),
            length - 0.24,
            19.32 - y,
            4.79,
            s.nightglass,
            u,
        )
        for k in range(54):
            x = first + PITCH * (k + 0.5)
            for d in (-1, 1):
                tint = s.rooms[(k + level + d) % len(s.rooms)]
                s.box(q(x + d * 1.48, y - 0.06, z + 1.96), 2.92, 0.26, 3.34, tint, u)
                s.box(
                    q(x + d * 1.48, y - 0.21, z + 3.26), 2.92, 0.098, 0.082, s.pearl, u
                )
            s.box(q(x, 19.32, z + 2.46), PITCH - 0.38, 0.36, 2.58, s.choice(s.rooms), u)
            s.box(q(x, -1.7, z + 0.52), PITCH - 0.13, 0.09, 1.04, s.glass, u)
            s.box(q(x, -1.7, z + 1.06), PITCH, 0.09, 0.062, s.chrome, u)
            s.box(q(x, -1.03, z + 3.97), 4.74, 0.25, 0.102, s.pearl, u)
        for k in range(55):
            x = first + k * PITCH
            s.box(q(x, -1.66, z + 2.17), 0.29, 0.38, 4.48, TILE, u)
            s.box(q(x, y, z + 2.2), 0.14, 0.64, 4.4, s.steel, u)
            s.rod(q(x, -1.62, z + 2.68), q(x, -2.75, z + 4.28), 0.09, TILE, 6)
        s.flush("Paddock Club · galleries")["support_layer"] = "seats"
        v.crowd.row(q(mid, -0.84, z), u, length - 2.5, 0.86, True)
    s.box(q(mid, 7.45, 14.02), length + 1.58, 21.77, 0.81, ROOF, u)
    for z, m in [(13.59, s.pearl), (14.36, TILE)]:
        s.box(q(mid, -3.46, z), length + 1.78, 0.22, 0.2, m, u)
    for k in range(109):
        x = first + k * PITCH / 2
        s.box(q(x, 7.56, 14.47), 0.1, 21.23, 0.091, s.iron, u)
    for start, stop in [(first - 0.72, 246.68), (246.68, last + 0.72)]:
        for k in range(12):
            a, b = k * pi / 12, (k + 1) * pi / 12

            def curl(x, angle):
                return q(x, 18.06 + 4.97 * sin(angle), 9.45 + 4.97 * cos(angle))

            s.poly([curl(start, a), curl(stop, a), curl(stop, b), curl(start, b)], TILE)
            for x in (start, stop):
                p = curl(x, a)
                r = curl(x, b)
                s.poly([q(x, 18, 9.45), p, r], ROOF)
                s.rod(p, r, 0.125, s.pearl, 5)
    s.flush("Paddock · rolled soffit")
    lights(q, u, w)
    for n in range(10):
        j = 229 + n * 28.62
        base = q(j, 42.76)
        base.z = v.floor(base)
        v.tent(base, 25.72, 15.97, u, 4.73)
        for t in range(-1, 2):
            p = base - w * 8.19 + u * (t * 8.26) + Z * 2.38
            s.box(p, 8.11, 0.54, 4.39, s.glass, u)
            v.graphics.panel(p - w * 0.304 + Z * 1.67, u, 7.88, 0.82, f"team{n}")
            s.box(p - w * 0.45 + Z * 2.3, 8.13, 0.29, 0.11, s.tube, u)
        s.flush("Paddock · hospitality")
    return pit.staff


def lights(q, u, w):
    """Nine banks of bulbs facing the helicopter camera above the straight."""
    pixels = {
        "S": (15, 16, 16, 14, 1, 1, 30),
        "I": (31, 4, 4, 4, 4, 4, 31),
        "N": (17, 25, 25, 21, 19, 19, 17),
        "G": (15, 16, 16, 23, 17, 17, 15),
        "A": (14, 17, 17, 31, 17, 17, 17),
        "P": (30, 17, 17, 30, 16, 16, 16),
        "O": (14, 17, 17, 17, 17, 17, 14),
        "R": (30, 17, 17, 30, 20, 18, 17),
        "E": (31, 16, 16, 30, 16, 16, 31),
    }
    for n, ch in enumerate("SINGAPORE"):
        for row, bits in enumerate(pixels[ch]):
            for col in range(5):
                if not bits & (16 >> col):
                    continue
                x = 195.27 + n * 35.61 + (col - 2) * 2.87
                c = q(x, 7.19 + (3 - row) * 2.58, 14.56)
                s.box(c, 2.76, 2.53, 0.18, s.ivory, u)
                for dx in (-0.61, 0.61):
                    for dy in (-0.59, 0.59):
                        p = c + u * dx + w * dy
                        s.rod(p, p + Z * 0.23, 0.504, s.pearl if dy > 0 else s.gold, 7)
    s.flush("SINGAPORE · illuminated roof letters")


def exits(v, lane):
    r = v.road
    pit_fences(
        v,
        [
            (
                [r.roadside(4530, -1)]
                + [lane(j, -max(3.54, 9.26 - (j - 9) * 0.147)) for j in range(9, 170)],
                "city",
            ),
            (
                [lane(j, -3.54) for j in range(552, 720)]
                + [
                    lane(j, -min(15.34, 3.54 + (j - 719) * 0.39))
                    for j in range(720, 762)
                ]
                + [r.roadside(446, -1)],
                "city",
            ),
        ],
    )
    for j in (557, 635):
        u = s.unit(lane(j + 1, 0) - lane(j - 1, 0))
        p = lane(j, -3.66)
        s.rod(p, p + Z * 4.27, 0.097, s.steel, 6)
        s.box(p + Z * 3.46, 0.83, 0.45, 1.46, s.iron, u)
        for z in (3.13, 3.81):
            s.rod(
                p + Z * z, p - u * 0.47 + Z * z, 0.255, s.glass if z > 3.5 else s.ice, 8
            )
    s.flush("Pit exit · release lights")
