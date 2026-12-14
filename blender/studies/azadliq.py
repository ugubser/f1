"""The 2024 paddock on Freedom Square, between Government House and the bay."""

import studio as s
from trackside import footing, Z
from workshop import Pit, signal_bridge
from icheri import standard
from baku_facades import fanlight, LINTEL, CREAM, SILL

U = s.unit(s.pt(0.9167, -0.3996))
V = s.left(U)
MAROON = s.mat("Airline · plum", "5e1036")
ROOF = s.mat("Tent canvas", "e2e3e4")
RIB = s.mat("Tent seams", "c8cbcd")
WHEAT = s.mat("Civic arcade", "dbc095", grain=6)


def government(v):
    """Three wings around an open court. The towers stand proud of the loggias."""
    s.group("04   /   Hökumət Evi")
    foot = v.floor(V * 128)
    feet = []
    flags = []
    blocks = [
        (3.5, 155, 68, 16.1, 39.2),
        (-37.5, 133.5, 15.6, 30, 37.9),
        (44.8, 133.5, 15.9, 30, 37.9),
        (-38.5, 157, 19.5, 18.9, 44.5),
        (45.6, 157, 19.9, 18.9, 44.5),
        (-37.6, 109.6, 21.4, 20.1, 42.5),
        (44.3, 109.1, 21.6, 20, 42.5),
    ]
    for j, (x, y, width, depth, h) in enumerate(blocks):
        q = U * x + V * y
        v.exclude(q, U, width + 1.3, depth + 1.3)
        ground = v.floor(q) - 0.18
        feet.append(q + Z * ground)
        top = foot + h
        s.box(q + Z * ((ground + top) / 2), width, depth, top - ground, WHEAT, U)
        for z, edge, thick, mat in [
            (2.6, 1.37, 5.4, LINTEL),
            (5.45, 2, 0.54, SILL),
            (14.65, 1.84, 0.43, CREAM),
            (15.13, 2.32, 0.34, SILL),
            (h - 3.5, 1.04, 0.52, SILL),
            (h - 1.1, 1.27, 0.41, CREAM),
            (h - 0.56, 1.95, 0.52, SILL),
            (h, 1.66, 0.46, LINTEL),
            (h + 0.21, -0.42, 0.24, s.slate),
        ]:
            s.box(q + Z * (foot + z), width + edge, depth + edge, thick, mat, U)
        for axis, n, span, offset in [
            (U, -V, width, depth),
            (-U, V, width, depth),
            (V, U, depth, width),
            (-V, -U, depth, width),
        ]:
            if (j == 0 and axis in (V, -V)) or (j in (1, 2) and axis in (U, -U)):
                continue
            center = q + n * (offset * 0.5 + 0.09) + Z * foot
            bays = 11 if span > 40 else (5 if j < 3 else 3)
            pitch = (span - 1.12) / bays
            for i in range(bays):
                b = center + axis * (i - (bays - 1) * 0.5) * pitch
                for floor, tall in [(5.88, 8.04), (15.6, h - 24.6)]:
                    fanlight(b + Z * floor, axis, pitch * 0.73, tall, s.glass, CREAM)
                    for sign in (-1, 1):
                        p = b + axis * (sign * pitch * 0.4) + n * 0.31 + Z * floor
                        s.rod(p, p + Z * (tall - 1.45), 0.285, SILL, 8, 0.231)
                        for z in (0, tall - 1.62):
                            s.box(p + Z * z, 0.67, 0.68, 0.45, LINTEL, axis)
                    for k in range(1, round(tall / 4.4)):
                        s.box(
                            b + n * 0.17 + Z * (floor + k * 4.1),
                            pitch * 0.81,
                            0.46,
                            0.58,
                            WHEAT,
                            axis,
                        )
                for a in (-1, 1):
                    r = b + axis * a * pitch * 0.21
                    for z in (h - 7.4, h - 2.91):
                        p = r + Z * z
                        s.panel(p - axis * 0.58, p + axis * 0.58, 1.46, s.iron)
                for z in (5.95, 15.72, h - 3.7):
                    s.box(b + n * 0.53 + Z * z, pitch, 0.26, 0.22, SILL, axis)
            if j >= 3:
                for sign in (-1, 1):
                    p = center + axis * sign * (span / 2 - 0.7)
                    s.box(p + Z * (h * 0.5), 1.25, 0.89, h + 1, SILL, axis)
        if j >= 3:
            s.box(q + Z * (top + 1.45), width - 6, depth - 6, 2.92, WHEAT, U)
            s.box(q + Z * (top + 3.15), width - 4, depth - 4, 0.72, CREAM, U)
            for dx in (-1, 1):
                for dy in (-1, 1):
                    p = (
                        q
                        + U * dx * (width * 0.5 - 1)
                        + V * dy * (depth * 0.5 - 1)
                        + Z * top
                    )
                    s.box(p + Z * 2.05, 2.34, 2.34, 4.48, SILL, U)
                    s.rod(p + Z * 4.12, p + Z * 6.98, 1.84, WHEAT, 4, 0.61)
                    s.rod(p + Z * 6.86, p + Z * 8.26, 0.13, s.bronze, 5, 0.055)
            if j == 6:
                flags.append(q + Z * (top + 3.43))
    for i in range(11):
        s.box(
            U * 3.5 + V * (140 + 0.64 * i) + Z * (foot + i * 0.16),
            54,
            0.74,
            0.23,
            SILL,
            U,
        )
    footing(
        s.flush("Hökumət Evi · four corner towers and recessed court"),
        "government bases",
        feet,
    )
    for p in flags:
        standard(p, U, 2.33)


# Door numbers from page 3 of the 2024 FIA circuit and pit-lane drawing.
TEAMS = [
    (7, 10),
    (11, 13),
    (14, 17),
    (18, 20),
    (21, 24),
    (25, 27),
    (28, 31),
    (32, 34),
    (35, 38),
    (39, 41),
]
PITCH = 7.28
FIRST = 211
GAP = 6.8


def axis(number):
    return FIRST + PITCH * (number - 1) + (GAP if number > 20 else 0)


def upper_level(v, lane, a, b):
    """The white outer ridge in the aerial photographs is a continuous gable."""
    length = (b - a + 1) * PITCH
    p = lane(round(axis(a) + length * 0.5), -8.96)
    p.z = 0.28
    base = p + V * 10.63
    v.exclude(base, U, length, 26.3)
    s.box(base - Z * 1.08, length, 21.6, 1.47, s.ground, U)
    s.box(base + V * 4.61 + Z * 2.34, length, 12.71, 4.88, s.plaster, U)
    s.box(base + Z * 4.66, length, 24.06, 0.42, s.white, U)
    s.box(base + V * 0.95 + Z * 6.73, length, 18.2, 3.72, s.glass, U)
    s.box(base + Z * 8.65, length, 24.51, 0.36, s.iron, U)
    s.box(base + V * 1.68 + Z * 10.44, length, 15.46, 3.48, s.glasses[0], U)
    s.flush("Hospitality · lounges")
    for j in range(b - a + 1):
        c = p + U * ((j + 0.5) * PITCH - length / 2)
        s.box(c - V * 0.87 + Z * 6.44, PITCH, 0.18, 2.94, MAROON, U)
        v.graphics.panel(
            c - V * 0.977 + Z * 6.41,
            U,
            PITCH - 0.026,
            2.86,
            "air" if j % 3 else "event",
        )
        s.box(c - V * 0.67 + Z * 8.49, PITCH, 0.28, 0.99, s.white, U)
        v.graphics.panel(c - V * 0.832 + Z * 8.54, U, PITCH - 0.037, 0.94, "city")
        s.box(c - V * 0.45 + Z * 9.44, PITCH, 0.072, 1.03, s.glasses[3], U)
        for h in [8.91, 10]:
            s.box(c - V * 0.49 + Z * h, PITCH, 0.11, 0.091, s.steel, U)
        for q in (-0.5, 0, 0.5):
            offset = c + U * q * PITCH
            s.box(offset - V * 0.38 + Z * 10.71, 0.133, 0.187, 3.8, s.white, U)
            s.box(offset + V * 4.43 + Z * 10.68, 0.17, 0.32, 3.89, s.steel, U)
        # Two runs of shade above the upper gallery.
        for sign in (-1, 1):
            peak = c + V * 10.63 + Z * 14.68
            low = peak + V * sign * 12.75 - Z * 2.14
            s.poly(
                [
                    center + U * dx * PITCH * 0.5
                    for center, dx in [(low, -1), (low, 1), (peak, 1), (peak, -1)]
                ][::-sign],
                ROOF,
            )
            off = U * PITCH * 0.5
            s.rod(peak + off, low + off, 0.073, RIB, 4)
            s.box(low, PITCH, 0.14, 0.37, s.white, U)
    s.flush("Hospitality · pit canopy")
    for k in (-1, 1):
        corner = base + U * k * length * 0.5 + Z * 12.54
        s.poly(
            [corner - V * k * 12.65, corner + V * k * 12.65, corner + Z * 2.15], ROOF
        )
        for z in [6.7, 10.46]:
            for d in [-1, 1]:
                s.box(
                    corner - Z * (12.54 - z) + V * 9.5 * d, 0.31, 1.37, 4.01, s.white, U
                )
    s.flush("Hospitality · gable ends")
    # Real spectator contacts are checked against both decks.
    s.box(base - V * 9.56 + Z * 8.838, length, 3.52, 0.084, s.steel, U)
    s.flush("Paddock Club · sun deck")["support_layer"] = "seats"
    v.crowd.row(base - V * 9.52 + Z * 8.88, U, length - 2.25, 0.72, True)


def garages(v, lane):
    s.group("05   /   Azadlıq · pit lane")
    pit = Pit(v)
    for k, (a, b) in enumerate(TEAMS):
        p = lane(round(axis(a) + PITCH * (b - a + 1) * 0.5), -8.96)
        pit.garage(k, p, U, (b - a + 1) * PITCH - 0.56, reach=4.74, doors=b - a + 1)
        i = round(axis(a) + PITCH * (b - a + 1) * 0.5) - 340
        pit.desk(k, v.road.roadside(i, -1, 0.17), U, 2.79)
        for door in range(a, b + 1):
            q = lane(round(axis(door) + PITCH * 0.5), -8.96)
            s.box(q - U * 2.8 - V * 0.57 + Z * 3.66, 0.69, 0.17, 0.74, s.black, U)
            s.label(str(door), q - U * 2.8 - V * 0.69 + Z * 3.66, U, 0.43, s.white)
            s.box(q - U * 3.32 - V * 3.84 + Z * 0.024, 0.11, 6.76, 0.019, s.white, U)
        s.flush("Box numbers · team %02d" % (k + 1))
    for j in [1, 2, 3, 4, 5, 6, 42, 43, 44]:
        p = lane(round(axis(j) + PITCH * 0.5), -8.96)
        s.box(p + V * 4.38 + Z * 1.95, PITCH, 9.24, 5.45, s.white, U)
        s.box(p - V * 0.26 + Z * 1.86, PITCH - 0.39, 0.18, 3.71, s.steel, U)
        for z in range(14):
            s.box(
                p - V * 0.35 + Z * (z * 0.26 + 0.12),
                PITCH - 0.43,
                0.072,
                0.025,
                s.iron,
                U,
            )
        v.graphics.panel(p - V * 0.36 + Z * 4.14, U, PITCH - 0.26, 0.79, "event")
    s.flush("Race control and tyre bays")
    upper_level(v, lane, 1, 20)
    upper_level(v, lane, 21, 44)
    return pit.staff


def paddock(v, lane):
    """Teams' awnings and the safety-car apron beyond the last garage."""
    from mathutils import Matrix

    y = (V * 12.75 + Z * 2.14).normalized()
    gable = Matrix([U, y, U.cross(y)]).transposed().to_euler()
    for k, letter in enumerate("AZERBAIJAN"):
        # The letter joins are offset across the gap in the real roof.
        j = 227 + k * 32
        a, b = (1, 20) if k < 4 else (21, 44)
        p = lane(round(axis(a) + (b - a + 1) * PITCH * 0.5), -8.96)
        p += U * (lane(j, 0) - p).dot(U) + V * 4.1
        p.z = 0.28 + 14.68 - 6.53 * 2.14 / 12.75 + 0.056
        s.label(letter, p, U, 11.92, s.navy)
        s.coll.objects[-1].rotation_euler = gable
    for j in range(10):
        x = -174 + j * 25.9
        p = U * x + V * 75.2
        p.z = v.floor(p)
        v.tent(p, 24.23, 16.2, U, 4.77)
        for a in [-8, 0, 8]:
            q = p - V * 8.16 + U * a
            s.box(q + Z * 2.4, 7.93, 0.28, 4.39, s.glass, U)
            v.graphics.panel(q - V * 0.17 + Z * 4.47, U, 7.87, 0.55, f"team{j}")
            s.box(q - V * 13.26 + Z * 1.43, 6.61, 2.92, 3.22, s.white, U)
        s.flush("Hospitality · gazebos and offices")
    r = v.road
    signal_bridge(v, 83, spans=(7.16, 9.29), height=7.52)
    p = r.at(83, 1.05, 8.97) - U * 1.08
    s.box(p, 16.91, 0.371, 3.16, MAROON, -V)
    v.graphics.panel(p - U * 0.2, -V, 16.85, 3.09, "air")
    s.flush("Start gantry · airline")
    # A smaller bridge at the start of the controlled lane.
    for j in [200, 548]:
        u = s.unit(lane(j + 1, 0) - lane(j - 1, 0))
        w = -s.left(u)
        p = lane(j, -1.24, 6.74)
        for side in (-1, 1):
            b = p + w * side * 4.69
            s.box(b - Z * 3.42, 0.41, 0.44, 7.15, s.steel, u)
        s.box(p, 9.83, 1.37, 1.8, s.iron, w)
        v.graphics.panel(p - u * 0.7, w, 9.8, 1.77, "zero")
        s.flush("Pit speed limit · gate")
    for start, end in [(81, 199), (549, 701)]:
        for j in range(start, end, 3):
            a = lane(j, -3.44)
            b = lane(min(end, j + 3), -3.44)
            s.span(a + Z * 0.29, b + Z * 0.29, 0.36, 1.5, s.concrete)
            s.rod(a - Z * 0.093, a + Z * 3.41, 0.071, s.steel, 6)
            for h in (1.07, 2.22, 3.29):
                s.rod(a + Z * h, b + Z * h, 0.036, s.steel, 5)
            v.graphics.panel(
                (a + b) * 0.5 + Z * 0.53 - s.left(s.unit(b - a)) * 0.19,
                s.unit(b - a),
                (a - b).length,
                0.91,
                "city",
            )
    s.flush("Pit lane · left divider")
    for k in (582, 683):
        p = lane(k, -3.46)
        s.rod(p, p + Z * 4.47, 0.092, s.slate, 7)
        s.box(p + Z * 3.62, 0.89, 0.47, 1.41, s.iron, U)
        for z in (3.28, 3.96):
            s.rod(p + Z * z, p + Z * z - U * 0.47, 0.234, s.glass, 8)
    s.flush("Pit exit · signal housings")


def merging_barriers(v, lane):
    """Carry the outside fence around each opening in the racing wall."""
    from trackside import fence_uv

    r = v.road
    # Meet the surveyed wall on both approaches and carry the race
    # sponsor right up to the angled end of the divider.
    paths = [
        (
            [r.roadside(5650, -1)]
            + [lane(j, -max(3.47, 6.42 - (j - 26) * 0.128)) for j in range(27, 82)],
            "air",
        ),
        ([lane(j, -3.44) for j in range(701, 789)] + [r.roadside(465, -1)], "air"),
    ]
    for points, tile in paths:
        for j, (a, b) in enumerate(zip(points, points[1:])):
            normal = s.left(s.unit(b - a))
            s.poly([a - Z * 0.54, a + Z * 1.04, b + Z * 1.04, b - Z * 0.54], s.concrete)
            x = (j % 4) / 4
            v.graphics.quad(
                [
                    p + Z * h - normal * 0.024
                    for p, h in [(a, 0.035), (b, 0.035), (b, 1.013), (a, 1.013)]
                ],
                tile,
                x,
                x + 0.25,
            )
        outer = s.flush("Pit merge · outer wall")
        outer["barrier"] = True
        outer["strip_lengths"] = [len(points) - 1]
        for a, b in zip(points, points[1:]):
            normal = s.left(s.unit(b - a))
            for h, k, off in [(1.04, 3.6, 0), (3.6, 4.28, -0.57)]:
                s.poly(
                    [
                        a + Z * h,
                        a + Z * k + normal * off,
                        b + Z * k + normal * off,
                        b + Z * h,
                    ],
                    r.cloth,
                )
        fence_uv(s.flush("Mesh fence · pit spur"))
        feet = []
        for j in range(0, len(points) - 1, 4):
            p = points[j]
            n = s.left(s.unit(points[j + 1] - p))
            base = p + n * 0.1
            base.z = v.floor(base) - 0.11
            feet.append(base)
            s.rod(base, p + Z * 3.61, 0.081, s.steel, 6)
            s.rod(p + Z * 3.61, p + Z * 4.29 - n * 0.58, 0.059, s.steel, 5)
        footing(s.flush("Pit merge · fence posts"), "fence posts", feet)
