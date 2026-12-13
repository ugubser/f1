"""Permanent buildings, earthworks and rides beside Suzuka's two road loops."""

from itertools import pairwise
from math import cos, pi, sin

import studio as s
from trackside import Z, fence_uv, footing


def base(v, p, depth=0.12):
    q = p.copy()
    q.z = v.floor(p) - depth
    return q


def overpass(v):
    """Skew crossing of the 130R approach over the exit of Degner 2."""
    s.group("03   /   Degner cutting and West Course bridge")
    r = v.road
    c = r.at(4864)
    u = s.heading(4864, 12)
    v.exclude(c, u, 95, 36)
    # A straight box across the upper road would project its corners into
    # the lower approach. Carry the soffit and edge beam along the surface.
    for i in range(4813, 4915):
        rim = [
            r.at(i, -10.86, -0.12),
            r.at(i, 11.26, -0.12),
            r.at(i + 1, 11.26, -0.12),
            r.at(i + 1, -10.86, -0.12),
        ]
        s.solid([p - Z * 0.69 for p in rim], rim, s.concrete)
        for d in (-1, 1):
            a, b = [r.roadside(j, d, 0.48, -0.94) for j in (i, i + 1)]
            s.panel(a, b, 1.11, s.slate)
    deck = s.flush("130R · skew concrete deck")
    deck["support_layer"] = "bridge"
    feet = []
    for d in (-1, 1):
        for i in range(2479, 2535, 2):
            p = r.at(i, d * 11.43)
            q = r.at(i + 2, d * 11.43)
            b = base(v, p)
            feet.append(b)
            height = 31.49 if 2487 <= i <= 2523 else 27.27 + 4.22 * min((i - 2479) / 8, (2535 - i) / 12)
            for a in (p, q):
                a.z = height
            s.solid(
                [
                    b,
                    base(v, q),
                    base(v, q) + r.right[i] * d * 1.6,
                    b + r.right[i] * d * 1.6,
                ],
                [p, q, q + r.right[i] * d * 1.6, p + r.right[i] * d * 1.6],
                s.concrete,
            )
            s.rod(p - Z * 0.24, q - Z * 0.24, 0.064, s.steel, 6)
    footing(
        s.flush("West Course bridge · abutments and splayed retaining walls"),
        "bridge abutments",
        feet,
    )
    for j in range(-8, 9):
        a = c + r.right[4864] * (j * 1.17) - Z * 1.01
        s.box(a, 41.2, 0.41, 0.43, s.slate, u)
    for d in (-1, 1):
        for i in range(4816, 4915):
            if i % 4 == 0:
                p = r.roadside(i, d, 0.15)
                s.rod(p, p + Z * 3.61, 0.086, s.steel, 6)
                s.rod(p + Z * 3.59, r.roadside(i, d, -0.41, 4.26), 0.072, s.steel, 5)
        for h in (1.25, 3.6):
            for i in range(4816, 4912, 4):
                s.rod(
                    r.roadside(i, d, 0.22, h),
                    r.roadside(i + 4, d, 0.22, h),
                    0.045,
                    s.steel,
                    5,
                )
    s.flush("130R · deck-mounted posts and beams")
    for d in (-1, 1):
        for i in range(4816, 4915):
            for a, b in [(1.02, 3.6), (3.6, 4.26)]:

                def face(j, h, d=d):
                    return r.roadside(j, d, 0.14 if h < 4 else -0.38, h)

                s.poly([face(i, a), face(i, b), face(i + 1, b), face(i + 1, a)], r.cloth)
    fence_uv(s.flush("Mesh fence · 130R"))
    for i in range(4840, 4900):
        a, b = r.roadside(i, 1, 0.86, -0.59), r.roadside(i + 1, 1, 0.86, -0.59)
        v.graphics.quad([a, b, b + Z * 2.17, a + Z * 2.17], "air", (i % 20) / 20, (1 + i % 20) / 20)


# Trackside datum on the falling main straight. V is positive toward the pits.
U = s.unit(s.V((0.6357, -0.77193, 0)))
V = -s.left(U)
ORIGIN = s.line[0]
ivory = s.mat("White powder coat", "e3e6e4", 0.39, 0.31)
cap = s.mat("Folded aluminium", "a0a8a8", 0.37, 0.48)
porcelain = s.mat("Cladding", "f8f6ef", 0.33, 0.21)
tinted = s.mat("Glazing · smoked", "233343", 0.16, 0.38)
shade = s.mat("Glazing · blinds", "476375", 0.19, 0.40)
cherry = s.mat("Vermilion steel", "be162c", 0.4, 0.24)
corn = s.mat("Apron yellow", "f9c300", 0.5, 0.19)


def deck(x, y, h=0):
    return ORIGIN + U * x + V * y + Z * (h - 0.0281 * x)


def block(x, y, h, w, d, t, m):
    s.box(deck(x, y, h), w, d, t, m, U)


def grandstand(v):
    """V1 follows the slope. V2 has a shallow projecting roof with white flying ribs."""
    from events import palette

    s.group("04   /   V1, V2 and the commentary suites")
    v.plinth = s.mat("Precast · spectator base", "686962")
    v.crowd.seat = palette("Grandstand V", "d5d6d4 c6cbd0 c8ccc9 868e98 efb81a")
    v.crowd.shirts += [s.red, s.red, s.red, s.navy, s.white, s.white]
    for j in range(12):
        x = 3 + j * 24.48
        v.stand(
            f"V1 · {j+1:02d}",
            round(x),
            -1,
            20.9,
            24.32,
            20,
            deck=1.59,
            rise=0.391,
            occupancy=0.97,
            footprint=(deck(x, -20.9), U),
        )
    for j in range(8):
        v.stand(
            f"V2 · {j+1:02d}",
            round(-20.3 + j * 23.35),
            -1,
            38.5,
            23.22,
            24,
            deck=10.26,
            rise=0.48,
            occupancy=0.97,
            footprint=(deck(-20.3 + j * 23.35, -38.5), U),
        )
    # Top chords, corrugated cladding, vent spaces and structural stays.
    # Step the footings with the spectators, but pitch the roof continuously.
    legs = []
    for i in range(25):
        x = -34.7 + i * 8.0
        a = deck(x, -60.3, 22.9)
        b = deck(x, -32.7, 25.1)
        mast = deck(x, -58.8, 28.6)
        p = base(v, a)
        legs.append(p)
        s.rod(p, mast, 0.30, ivory, 8, 0.21)
        s.rod(a, b, 0.28, ivory, 6, 0.085)
        s.rod(mast, b - U * 0.23, 0.102, ivory, 6)
        s.rod(mast, a.lerp(b, 0.46), 0.084, ivory, 6)
        s.rod(mast, a - V * 4.9 - Z * 6.7, 0.086, s.steel, 6)
        s.rod(a - V * 4.9 - Z * 6.7, a - Z * 8.6, 0.15, ivory, 6)
        if i == 24:
            continue
        f = deck(x + 8, -60.3, 22.9)
        g = deck(x + 8, -32.7, 25.1)
        roof = [a, b, g, f]
        s.solid([q - Z * 0.22 for q in roof], roof, ivory, cap)
        for t in range(1, 9):
            s.rod(a.lerp(f, t / 9) + Z * 0.03, b.lerp(g, t / 9) + Z * 0.03, 0.04, ivory, 4)
        for t in (0.1, 0.3, 0.6, 0.9):
            s.rod(a.lerp(b, t) - Z * 0.34, f.lerp(g, t) - Z * 0.34, 0.091, s.steel, 5)
        for h in (0, 0.31):
            s.rod(b - Z * h, g - Z * h, 0.076, ivory, 6)
        s.rod(a - Z * 2.37, f - Z * 2.37, 0.12, ivory, 6)
        s.rod(a - Z * 2.37, f - Z * 8.15, 0.081, s.steel, 5)
        s.rod(a - Z * 8.15, f - Z * 2.37, 0.081, s.steel, 5)
    footing(s.flush("V2 · cable roof and exposed trusses"), "V2 roof columns", legs)
    # The VIP suites occupy the downhill extension beyond the last roof rib.
    for k in range(5):
        x = 163 + 13.4 * k
        block(x, -51, 6.23, 13.48, 18, 14.9, s.concrete)
        for j in range(2):
            h = 11.64 + j * 3.18
            block(x, -49, h, 13.44, 19.7, 3.02, tinted)
            block(x, -48.5, h - 1.56, 13.48, 23.7, 0.38, ivory)
            for m in range(-3, 4):
                block(x + 1.91 * m, -39.1, h, 0.099, 0.25, 3.16, ivory)
            for t in (0, 0.5, 1):
                block(x, -36.75, h - 1.36 + t, 13.4, 0.077, 0.063, s.chrome)
        block(x, -47, 16.62, 13.64, 27.7, 0.45, ivory)
        block(x, -56.7, 17.94, 9.43, 5.8, 2.23, s.slate)
    for x in (1, 62, 127):
        block(x, -63.6, 9.53, 4.6, 6.8, 21.2, cap)
        block(x, -67.1, 10.2, 3.4, 0.25, 20.3, tinted)
        for j in range(6):
            block(x, -67.35, 2.1 + j * 3.37, 3.7, 0.3, 0.16, ivory)
    v.exclude(deck(194, -49), U, 75, 27)
    s.flush("VIP Suite premium · central commentary and lift shafts")
    # The projecting edge reads against the sky when driving out of the
    # Triangle. The side of V2 carries a broad louvred equipment enclosure.
    for i in range(24):
        x = -30.7 + i * 8
        block(x, -32.62, 24.94, 8.02, 0.21, 0.41, porcelain)
        block(x, -32.68, 24.37, 8.02, 0.19, 0.48, shade)
        for j in range(3):
            block(x + 2.5 * (j - 1), -32.64, 24.60, 0.093, 0.29, 0.95, cap)
    for i in range(8):
        y = -40.3 - 2.36 * i
        h = 10.3 + i * 1.28
        block(-32.0, y, h * 0.5, 1.56, 2.33, h, s.concrete)
        block(-32.87, y, h - 1.58, 0.22, 2.31, 1.37, tinted)
        for j in range(4):
            block(-33.03, y, h - 2.11 + j * 0.34, 0.18, 2.32, 0.098, cap)
    s.flush("V2 · weather edge and side louvres")
    # Visible access road and yellow run-up in front of V1.
    for i in range(-23, 289):
        for d, w, m in [
            (-19.9, 5.94, s.slate),
            (-20.12, 0.2, ivory),
            (-14.24, 0.18, ivory),
        ]:
            s.poly(
                [deck(i, d), deck(i + 1, d), deck(i + 1, d + w), deck(i, d + w)][::-1],
                m,
            )
        if -10 < i < 127:
            s.poly(
                [
                    deck(i, -19.8, 0.015),
                    deck(i + 1, -19.8, 0.015),
                    deck(i + 1, -17.2, 0.015),
                    deck(i, -17.2, 0.015),
                ][::-1],
                corn,
            )
    s.flush("V1 · yellow apron and service road")


def pits(v):
    """Ten groups of garage doors, hospitality terraces and the rounded control room."""
    from native import pennants
    from park import reuse
    from workshop import Pit, signal_bridge

    s.group("05   /   Pit Building and Paddock A")
    staff = Pit(v)
    v.exclude(deck(128, 42), U, 360, 45)
    # Group pairs of 4.75 m shutters in the service modules. The fascia
    # and hospitality floor step down towards Turn 1 with the garage sills.
    poles = []
    for j in range(10):
        x = 260 - j * 26.6
        h = 0.078
        staff.garage(j, deck(x, 24.6, h), -U, width=26.5, reach=3.45)
        staff.desk(j, deck(x, 9.63, 0.028), -U, pitch=2.41)
        for side in (-1, 1):
            cx = x + side * 6.65
            block(cx, 42.3, 2.02, 13.32, 19, 6.57, s.slate)
            for opening in (-1, 0, 1):
                col = cx + opening * 4.43
                block(col, 51.89, 1.63, 4.04, 0.14, 3.43, cap)
                for n in range(6):
                    block(col, 52, 0.44 + n * 0.49, 4.12, 0.12, 0.045, s.iron)
                block(col, 24, 3.21, 0.09, 0.45, 0.48, ivory)
            block(cx, 37.5, 6.29, 13.39, 29.3, 3.16, tinted)
            block(cx, 37.5, 8.04, 13.46, 32.2, 0.47, porcelain)
            block(cx, 37.4, 10.15, 13.37, 21.98, 4.1, shade)
            block(cx, 35.9, 12.28, 13.47, 33.23, 0.47, cap)
            block(cx, 19.28, 12.23, 13.54, 0.45, 0.37, porcelain)
            for m in range(-3, 4):
                col = cx + 1.885 * m
                block(col, 22.84, 6.17, 0.134, 0.25, 3.36, ivory)
                block(col, 26.32, 10, 0.12, 0.3, 3.76, ivory)
                a = deck(col, 20, 11.92)
                s.rod(a, a + V * 25, 0.087, s.iron, 5)
                s.rod(a, a + V * 8.65 - Z * 1.46, 0.069, s.iron, 4)
            for z in [4.72, 8.33]:
                block(cx, 21.28, z, 13.38, 0.27, 1.3, corn)
                for h in [0.02, 1.07, 1.29]:
                    block(cx, 21.17, z + h - 0.11, 13.32, 0.067, 0.059, s.chrome)
            for sign in (-1, 1):
                a = deck(cx + 6.4 * sign, 22.12, 4.65)
                s.rod(a, a + Z * 7.43, 0.14, ivory, 7)
            v.graphics.panel(deck(cx, 21.1, 8.38), -U, 13.32, 1.34, "depot")
            v.graphics.panel(deck(cx, 21.1, 4.72), -U, 13.3, 1.25, "team" + str(j))
            block(cx, 45, 12.94, 5.1, 4, 1.08, s.slate)
            for b in range(3):
                block(cx + (b - 1) * 1.61, 45, 13.45, 1.4, 3.72, 0.18, s.steel)
            if side > 0:
                poles.append(deck(cx, 26.92, 17.16))
        s.flush("Hospitality terrace · paired cabins")
        block(x, 23.94, 8.07, 26.7, 5.51, 0.39, cap)
        s.flush("Hospitality terrace · floor")["support_layer"] = "balcony"
        for k in range(17):
            pos = deck(x, 22.1, 8.25) + U * s.uniform(-12.9, 12.9) + V * s.uniform(-0.24, 2.96)
            reuse(
                s.choice(list(staff.staff.values())[2:]),
                pos,
                -U,
                s.uniform(0.88, 1.04),
                "balcony",
            )
    for x in (-27, -13, 281, 295):
        block(x, 39, 2.62, 14.08, 28.9, 7.3, porcelain)
        block(x, 38, 6.46, 14.08, 29, 3.76, tinted)
        block(x, 38, 8.76, 14.19, 31.34, 0.83, ivory)
    # Rounded race-control prow, cantilevered upper gallery and rooftop aerials.
    c = deck(-35, 39.7, 0)
    for z, rad, m in [
        (0, 13.1, s.concrete),
        (4.87, 14.4, porcelain),
        (5.3, 14.37, tinted),
        (7.06, 14.64, porcelain),
        (8.08, 14.57, ivory),
        (8.54, 11.43, tinted),
        (11.81, 14.2, ivory),
    ]:
        n = 42
        ring = [c + s.az(j * 2 * pi / n) * rad + Z * (z - 0.38) for j in range(n)]
        height = 5.13 if not z else 3.45 if z == 8.54 else 1.98 if m == tinted else 1.04
        s.solid(ring, [p + Z * height for p in ring], m)
    for j in range(7):
        p = deck(-28 + 4 * j, 37.1 + s.uniform(0, 5), 6.8)
        s.rod(p, p + Z * s.uniform(6.8, 14), 0.056, s.iron)
    s.flush("Race control · curved medical centre and gallery")
    pennants(s, poles, [s.red, s.white, s.red, s.navy])
    signal_bridge(v, 284, spans=(13.52, 9.76))
    return staff.staff


def wheel(v):
    """Circuit Wheel. The rim rotates separately from its 36 level cabins."""
    s.group("06   /   GP Field, wheel and rides")
    c = s.pt(-129, -295, 52)
    u = s.unit(s.V((0.595, -0.804, 0)))
    w = s.left(u)
    v.exclude(c, u, 52, 27)
    leg = []
    for d in (-1, 1):
        hub = c + w * (d * 4.63)
        for a in (-1, 1):
            p = base(v, c + u * (a * 10.76) + w * (d * 7.66))
            leg.append(p)
            s.box(p + Z * 0.46, 2.88, 3.54, 1.42, s.concrete, u)
            for sign in (-1, 1):
                s.rod(
                    p + u * (sign * 0.73),
                    hub + u * (sign * 0.46),
                    0.24,
                    cherry,
                    8,
                    0.15,
                )
            for i in range(13):
                q = p.lerp(hub, i / 13)
                end = p.lerp(hub, (i + 1) / 13)
                radius = 0.73 - 0.27 * i / 13
                s.rod(
                    q + u * (radius * (-1) ** i),
                    end - u * (radius * (-1) ** i),
                    0.085,
                    cherry,
                    6,
                )
            s.rod(p, c + w * (d * 6.4) - Z * 12.56, 0.15, cherry)
            s.rod(p, c + w * (d * 7.24) - Z * 18.5 - u * (a * 5.96), 0.11, cherry)
        for t in (0.26, 0.55):
            p = c + w * (d * (7.66 - 3 * t)) - Z * (26 * (1 - t))
            s.rod(p - u * (10.76 * (1 - t)), p + u * (10.76 * (1 - t)), 0.134, cherry)
        s.rod(hub - w * (d * 1.34), hub + w * (d * 0.94), 2.84, cherry, 32)
        s.rod(hub + w * (d * 0.96), hub + w * (d * 1.04), 2.21, porcelain, 32)
        s.rod(hub + w * (d * 1.04), hub + w * (d * 1.17), 1.32, cherry, 24)
    s.rod(c - w * 5, c + w * 5, 1.44, cherry, 18)
    s.box(c - Z * 25.4, 28, 17, 1.64, cap, u)
    for d in (-1, 1):
        s.box(c + w * (d * 5.38) - Z * 23, 20.44, 3.7, 3.8, tinted, u)
        s.box(c + w * (d * 5.38) - Z * 20.84, 20.62, 4, 0.38, cherry, u)
    footing(s.flush("GP Field · A-frames and boarding station"), "wheel legs", leg)

    def spoke(t, rad=23.53, z=0):
        return c + (u * cos(t) + Z * sin(t)) * rad + w * z

    for j in range(72):
        a, b = j * pi / 36, (j + 1) * pi / 36
        for d in (-1, 1):
            for radius in [22.21, 23.53]:
                s.rod(
                    spoke(a, radius, d * 1.46),
                    spoke(b, radius, d * 1.46),
                    0.092,
                    cherry if j // 9 % 2 else ivory,
                    6,
                )
            s.rod(spoke(a, 22.21, d * 1.46), spoke(b, 23.53, d * 1.46), 0.046, ivory, 4)
            s.rod(spoke(a, 23.53, d * 1.46), spoke(a, 22.21, d * 1.46), 0.065, cherry, 5)
            if j % 2 == 0:
                s.rod(c + w * d * 2.5, spoke(a, 23.53, d * 1.46), 0.053, ivory, 5)
                s.rod(spoke(a, 11, d * 1.95), spoke(b, 22.21, d * 1.46), 0.043, s.steel, 5)
                s.rod(
                    spoke(a, 11, d * 1.95),
                    spoke(a + pi / 18, 11, d * 1.95),
                    0.069,
                    cherry,
                    5,
                )
        s.rod(spoke(a, 23.53, -1.46), spoke(a, 23.53, 1.46), 0.084, cherry, 6)
    s.flush("WheelRim")
    for j in range(36):
        a = j * pi / 18
        p = spoke(a)
        paint = cherry if j % 2 == 0 else ivory
        s.box(p, 1.93, 1.97, 1.28, tinted, u)
        s.box(p + Z * 0.72, 2.01, 2.01, 0.28, paint, u)
        s.box(p - Z * 0.72, 2.01, 2.01, 0.28, paint, u)
        for d in (-1, 1):
            s.rod(p + w * d * 0.95, p + w * d * 1.51, 0.102, cap, 6)
            for side in (-1, 1):
                a = p + w * d * 0.985 + u * side * 0.963
                s.rod(a - Z * 0.65, a + Z * 0.65, 0.058, paint, 5)
            s.rod(
                p + w * d * 0.986 - Z * 0.65,
                p + w * d * 0.986 + Z * 0.65,
                0.035,
                ivory,
                4,
            )
        s.flush("WheelPod")


def rides(v):
    """Small park gallery and the raised rails of the GP Racers ride."""
    p = s.pt(-83, -275)
    p.z = v.floor(p)
    v.exclude(p, U, 38, 37)
    s.box(p + Z * 4, 32.2, 30.5, 10.68, s.iron, U)
    s.box(p + Z * 9.49, 33.3, 31.7, 0.45, cap, U)
    for j in range(6):
        s.box(p + U * (j * 3.86 - 9.68) + Z * 9.81, 2.1, 19, 0.34, shade, U)
        s.box(p + U * (j * 4.7 - 11.84) - V * 15.31 + Z * 6.14, 4.3, 0.21, 1.69, shade, U)
    s.flush("Honda Racing Gallery")
    track = s.mat("Attraction · rail", "464d57", 0.39, 0.5)
    blue = s.mat("Attraction · painted asphalt", "1283b9")
    control = [
        (-102, -323, 3),
        (-95, -312, 6),
        (-86, -303, 12),
        (-72, -294, 17),
        (-62, -289, 14),
        (-58, -279, 10),
        (-58, -266, 8),
        (-51, -258, 7.6),
        (-44, -263, 6.2),
        (-43, -274, 4),
        (-51, -298, 4.8),
        (-71, -313, 7.5),
        (-80, -320, 6),
        (-85, -333, 5),
        (-84, -345, 4.2),
        (-91, -355, 4.6),
        (-103, -355, 3.8),
        (-108, -343, 3.1),
    ]
    poly = [s.pt(*pt) for pt in control]
    path = []
    for j in range(len(poly)):
        a, b, c, d = [poly[(j + i) % len(poly)] for i in (-1, 0, 1, 2)]
        for m in range(6):
            t = m / 6.0
            p = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            p.z += v.floor(p)
            path.append(p)
    foot = []
    for j, p in enumerate(path):
        q = path[(j + 1) % len(path)]
        u = s.unit(q - path[j - 1])
        w = s.left(u)
        w2 = s.left(s.unit(path[(j + 2) % len(path)] - p))
        for side in (-1, 1):
            a = p + w * side * 1.36
            b = q + w2 * side * 1.36
            s.rod(a, b, 0.083, track)
            s.rod(a - Z * 0.26, b - Z * 0.26, 0.065, cherry)
            s.rod(p, a, 0.063, s.steel)
            t = a + w * side * 0.62
            s.rod(t, t + Z * 0.79, 0.033, ivory, 4)
            s.rod(t + Z * 0.79, b + w2 * side * 0.62 + Z * 0.79, 0.04, ivory, 4)
        s.box(p, 1.5, 4.4, 0.17, track, u)
        s.rod(p, q, 0.134, s.slate)
        if j % 3 == 0:
            b = base(v, p)
            foot.append(b)
            s.rod(b, p, 0.21, ivory, 6, 0.13)
            s.rod(b.lerp(p, 0.74), p - w * 1.45, 0.082, ivory, 5)
            s.rod(b.lerp(p, 0.74), p + w * 1.45, 0.082, ivory, 5)
            v.exclude(b, u, 6.3, 6.3)
    footing(s.flush("GP Racers · elevated ride"), "ride piers", foot)
    for x, y in [
        (-95, -331),
        (-114, -361),
        (-141, -368),
        (-159, -377),
        (-155, -404),
        (-132, -415),
    ]:
        a = s.pt(x, y)
        a.z = v.floor(a)
        v.exclude(a, U, 22, 12)
        s.box(a, 20, 12, 0.31, blue, U)
        for w in (-4, 0, 4):
            s.box(a + V * w + Z * 0.16, 19.66, 0.26, 0.05, ivory, U)
    s.flush("GP Field · painted lanes")


def banks(v):
    """Grandstand frontage from the mapped V to Q footprints, with grass terraces on the ridges."""
    from autodrome import bleachers

    s.group("07   /   East Course and West Course banks")
    v.plinth = s.mat("Spectator retaining wall", "54514a")
    v.crowd.shirts += [s.navy, s.white, s.red]
    # The outer stands at Turn 1 have an open lower bank and a separate
    # elevated row behind it which follows the run-off at Turn 2.
    for k in (349, 404):
        v.stand("A1", k, -1, 20.1, 54.5, 18, deck=2.58)
    for k, run, offset in [
        (688, 53, 41),
        (731, 41, 52),
        (772, 48, 50),
        (817, 49, 48),
        (852, 41, 43),
    ]:
        v.stand("B1", k, -1, offset, run, 13, deck=2.12, banner="energy")
        v.stand(
            "B2",
            k,
            -1,
            offset + 12.5,
            run + 3,
            23,
            deck=8.45,
            rise=0.5,
            banner="energy",
        )
    bleachers(
        v,
        "C · Esses",
        [(140, 484), (-26, 337)],
        19,
        banner="energy",
        sections=6,
        lift=1.95,
    )
    bleachers(v, "D5", [(-102, 226), (-162, 197)], 14)
    bleachers(v, "D4", [(-175, 143), (-262, 135)], 16, sections=3, lift=2.3)
    bleachers(v, "D2", [(-262, 135), (-308, 113)], 16, sections=2, lift=2.3)
    bleachers(v, "D1", [(-324, 78), (-334, 17)], 14, sections=2)
    bleachers(v, "E1", [(-347, -30), (-322, -97)], 17, sections=2)
    bleachers(v, "E2", [(-326, -129), (-376, -160)], 13, sections=2)
    v.embankment(1050, 1220, -1, 6, 6.2, 11)
    v.embankment(1900, 2033, 1, 6, 5.4)
    v.embankment(2290, 2421, -1, 7, 3.8)
    bleachers(v, "G · crossing", [(-879, -104), (-850, -214)], 12, sections=3, banner="air")
    bleachers(v, "G · 130R", [(-819, -97), (-716, -140)], 14, sections=3)
    bleachers(v, "H", [(-905, -247), (-880, -345)], 17, sections=3)
    for k, run, offset, rows in [
        (2846, 47, 28, 15),
        (2885, 48, 30, 21),
        (2922, 47, 29, 20),
    ]:
        v.stand("I · hairpin", k, 1, offset, run, rows, banner="zero", deck=3.2)
    bleachers(v, "I · exit", [(-969, -396), (-1025, -299)], 11, sections=3, banner="zero")
    v.embankment(3105, 3200, 1, 5, 4.3, 7.4)
    bleachers(v, "L · Spoon", [(-1424, -466), (-1497, -596)], 10, sections=4, fill=0.65)
    bleachers(v, "M · Spoon", [(-1700, -586), (-1716, -490)], 11, sections=2, fill=0.65)
    bleachers(v, "N · west bank", [(-1707, -465), (-1681, -393)], 12, sections=2, fill=0.65)
    v.embankment(3797, 3893, 1, 7, 4.1)
    bleachers(v, "O", [(-1234, -171), (-1072, -112)], 9, sections=4, fill=0.65)
    bleachers(v, "P", [(-699, -146), (-590, -240)], 14, sections=4, banner="tyre")
    for a, b in [
        ((-492, -313), (-456, -326)),
        ((-453, -330), (-415, -340)),
        ((-411, -341), (-373, -345)),
    ]:
        bleachers(v, "Q2 · triangle", [a, b], 23, lift=6.9, rise=0.46, banner="tyre")
    bleachers(v, "Q1", [(-396, -329), (-330, -330)], 10, lift=1.8)
    bleachers(v, "R", [(-323, -329), (-225, -315)], 21, sections=3, banner="tyre")
    bleachers(v, "S", [(-213, -309), (-171, -263)], 17, sections=2, banner="sea")


def pylons(v):
    """Tapered lattice towers along the overhead line around the outside of Spoon."""
    # OSM ways 922783876 and 922783878-81. Heights and the catenary are illustrative.
    route = [
        s.pt(*xy)
        for xy in [
            (-1496.58, -930.85),
            (-1581.81, -660.35),
            (-1740.39, -537.40),
            (-1730.13, -356.93),
            (-1761.78, -85.49),
            (-1906.15, 299.29),
        ]
    ]
    terminals, feet = [], []
    ceramic = s.mat("Insulators", "acc4b9", 0.23)
    for j, point in enumerate(route):
        u = s.unit(route[min(j + 1, len(route) - 1)] - route[max(0, j - 1)])
        w = s.left(u)
        p = base(v, point)
        v.exclude(p, u, 10, 10)
        corners = [u + w, -u + w, -u - w, u - w]
        prev = [base(v, point + d * 3.75) for d in corners]
        for a in prev:
            s.box(a + Z * 0.21, 1.32, 1.32, 0.65, s.concrete, u)
        feet += prev
        for k in range(1, 12):
            ring = [p + d * (0.76 + 2.99 * (1 - min(k / 8, 1)) ** 1.42) + Z * (4.12 * k) for d in corners]
            for i, b in enumerate(ring):
                s.rod(prev[i], b, 0.101, cap, 5)
                s.rod(b, ring[i - 1], 0.064, cap, 4)
                s.rod(prev[i], ring[i - 1], 0.043, s.steel, 4)
                s.rod(prev[i - 1], b, 0.043, s.steel, 4)
            prev = ring
        tips = []
        for k, reach in enumerate((7.3, 6.6, 5.4)):
            center = p + Z * (31.5 + k * 6.3)
            for side in (-1, 1):
                end = center + w * (side * reach)
                for e in (1, -1):
                    a = center + u * (e * 0.76)
                    s.rod(a, end, 0.08, cap, 5)
                    s.rod(a + Z * 2.24, end, 0.076, cap, 5)
                s.rod(end, end - Z * 1.74, 0.116, ceramic, 6)
                tips.append(end - Z * 1.74)
        terminals.append(tips)
    footing(s.flush("Spoon · transmission towers"), "pylons", feet)
    for left, right in pairwise(terminals):
        for a, b in zip(left, right):
            prev = a
            for k in range(1, 17):
                f = k / 16
                q = a.lerp(b, f) - Z * (0.12 * (a - b).length * f * (1 - f))
                s.rod(prev, q, 0.023, s.iron, 4)
                prev = q
    s.flush("Spoon · suspended conductors")


def hills(v):
    from architecture import city
    from autodrome import forests

    s.group("09   /   Shiroko foothills, paddock and industrial fringe")
    pylons(v)
    city(
        v,
        omit=[184422099, 183394522, 466813342],
        replacements=[(s.pt(-83, -275), 33), (s.pt(-129, -295), 32)],
    )
    s.group("10   /   East Course planting, valley groves and Spoon woods")
    park = forests(
        v,
        [
            (378, 610, -1, 38, 8, 8.4),
            (559, 744, -1, 54, 8, 10),
            (823, 1036, -1, 57, 7, 9.3),
            (1050, 1247, -1, 32, 6, 9.6),
            (1083, 1318, 1, 12, 8, 8),
            (1400, 1690, -1, 28, 7, 10),
            (1600, 2014, 1, 22, 8, 9),
            (1686, 1820, -1, 37, 7, 12),
            (1877, 2196, -1, 8, 6, 12),
            (1892, 2208, -1, 14, 6, 13),
            (2212, 2440, 1, 7, 6, 9.4),
            (2260, 2410, -1, 18, 6, 11.7),
            (2570, 2766, 1, 22, 6, 14),
            (2608, 2736, -1, 26, 6, 13),
            (1938, 2216, 1, 37, 7, 9.6),
            (2220, 2420, -1, 33, 6, 11.7),
            (2544, 2735, -1, 10, 7, 11.8),
            (2737, 2883, 1, 37, 8, 12),
            (2884, 3201, 1, 31, 6, 9.2),
            (3205, 3584, 1, 12, 6, 11.6),
            (3065, 3315, -1, 9, 6, 10.2),
            (3460, 4010, 1, 34, 5, 13.5),
            (3600, 4010, 1, 24, 5, 10.3),
            (3654, 4010, 1, 19, 5, 10.8),
            (3620, 4006, 1, 38, 5, 10.8),
            (3183, 3498, -1, 15, 5, 11.6),
            (3556, 3916, -1, 18, 7, 10.2),
            (3980, 4326, 1, 17, 6, 9.4),
            (4020, 4260, -1, 12, 6, 8.1),
            (4127, 4326, -1, 19, 6, 9.3),
            (4404, 4560, -1, 7, 8, 10.3),
            (4474, 4810, 1, 22, 7, 10.1),
            (4780, 4811, -1, 12, 7, 10.2),
            (4908, 5106, -1, 32, 6, 8.3),
            (5043, 5268, 1, 13, 6, 10.1),
            (5230, 5499, -1, 46, 7, 10.1),
            (5050, 5270, -1, 26, 6, 9.6),
            (5470, 5517, 1, 23, 8, 6.8),
            (5522, 5630, -1, 53, 9, 7.7),
        ],
        patches=[
            (-775, 114, 220, 70, 286),
            (-1370, -29, 190, 105, 336),
            (-950, -651, 120, 57, 180),
            (-869, -243, 44, 44, 116),
            (-590, -323, 186, 62, 174),
            (-1707, -576, 174, 102, 304),
            (-1398, -650, 121, 83, 176),
            (-46, 484, 155, 77, 232),
            (-447, 66, 155, 105, 282),
            (135, -302, 72, 172, 227),
            (438, 307, 89, 276, 304),
            (-289, -550, 155, 118, 242),
            (-1679, -255, 82, 114, 221),
            (-1416, -387, 84, 102, 243),
        ],
        low=6.1,
        high=13.74,
    )
    # Low scrub at the base of the coarse woodland crowns.
    for a, b, side, far in [
        (1076, 1412, -1, 16),
        (1580, 2010, 1, 11),
        (1950, 2250, -1, 8),
        (2530, 2760, 1, 11),
        (3600, 4019, 1, 16),
        (4050, 4333, -1, 7),
        (4025, 4350, 1, 8),
        (4880, 5205, -1, 12),
    ]:
        for k in range(4, far, 2):
            park.undergrowth(a + k, b, side, k, 3)


def signals(v, staff):
    from autodrome import equipment, facing_rail, guard_rail

    s.group("08   /   Timing tower, race signs and course staff")
    r = v.road
    v.bridge(11, "sea", 2.93, 6.51, spans=(14.35, 10.06))
    v.bridge(4395, "time", 2.2, 5.81)
    v.bridge(4515, "time", 2.2, 5.93)
    v.bridge(5272, "tyre", 2.8, 6.5)
    r.graphics.panel(
        r.at(284, -1.84, 8.12) - s.heading(284) * 0.89,
        r.right[284],
        23.21,
        1.21,
        "sea",
        3,
    )
    # Freestanding black timing pylon just beyond the last garage.
    p = base(v, deck(325, 32.4))
    v.exclude(p, U, 7, 6.1)
    s.box(p + Z * 0.62, 5.6, 4.8, 1.54, s.concrete, U)
    s.box(p + Z * 12.7, 3.27, 3.14, 25.36, s.iron, U)
    for j in range(4):
        u = s.az(j * pi * 0.5 - 0.88)
        w = s.left(u)
        a = p - w * 1.66
        s.box(a + Z * 14.9, 3.31, 0.15, 18.84, s.black, u)
        for k in range(20):
            q = a + Z * (5.97 + k * 0.9) - w * 0.103
            s.box(q, 0.051, 0.1, 0.7, cap, u)
            s.box(q - u * 0.88, 0.53, 0.055, 0.47, s.slate, u)
            s.box(q + u * 0.72, 0.88, 0.055, 0.37, s.slate, u)
        s.box(a + Z * 24.12, 3.67, 0.5, 3.53, v.road.green, u)
        r.graphics.panel(a + Z * 24.18 - w * 0.286, u, 3.53, 3.37, "time")
    footing(s.flush("Timing pylon · T1"), "timing tower", [p])
    for station, d in [
        (351, 1),
        (801, -1),
        (1626, 1),
        (2573, 1),
        (2774, -1),
        (2914, 1),
        (3614, 1),
        (4918, 1),
        (5209, -1),
    ]:
        v.screen(
            station,
            d,
            r.barrier(station, d) + (18.24 if station == 351 else 5.4),
            10.57,
        )
    for i, d, tag in [
        (1932, -1, "computer"),
        (2709, -1, "zero"),
        (3071, 1, "zero"),
        (4777, 1, "time"),
    ]:
        q = base(v, r.roadside(i, d, 7.4))
        u = r.right[i]
        s.box(q + Z * 4.04, 2.21, 1.72, 8.53, s.slate, u)
        r.graphics.panel(q + Z * 5.6 - s.heading(i) * 0.89, u, 2.17, 4.93, tag)
        s.box(q + Z * 8.5, 2.45, 2, 0.44, cap, u)
        footing(s.flush("Sector post"), "light towers", [q])
    # A green/white/red nose and an ochre cushion separate the pit fork.
    for i in range(5584, 5590):
        p = r.roadside(i, 1, 0, 0.52)
        s.box(p, 1.28, 1.76, 1.24, corn, s.heading(i))
    for a, b, d, tag in [
        (297, 315, 1, "event"),
        (494, 548, 1, "zero"),
        (2752, 2830, 1, "zero"),
        (2852, 2956, 1, "zero"),
        (4945, 5060, 1, "tyre"),
        (5350, 5412, -1, "bridge"),
        (5423, 5452, 1, "tyre"),
    ]:
        for i in range(a, b, 9):
            u = -s.heading(i) * d
            p = r.roadside(i, d, 1.2, 1.77)
            s.box(p, 9.04, 0.23, 1.64, s.slate, u)
            r.graphics.panel(p - s.left(u) * 0.134, u, 8.98, 1.58, tag)
            for t in (-1, 1):
                f = p + u * t * 3.7
                s.rod(base(v, f), f, 0.06, s.steel, 5)
    s.flush("Raised boards at the Hairpin and Casio Triangle")
    facing_rail(r, [(353, 599, -1), (3210, 3400, 1), (4416, 4722, -1), (4420, 4708, 1)], ivory)
    guard_rail(
        v,
        [
            (365, 601, -1),
            (1760, 1940, -1),
            (3257, 3643, 1),
            (4200, 4380, 1),
            (4404, 4778, -1),
            (4414, 4759, 1),
            (5551, 5643, -1),
        ],
    )
    kit = equipment(
        v,
        staff,
        [
            (421, -1),
            (581, -1),
            (744, -1),
            (933, 1),
            (1220, 1),
            (1473, -1),
            (1764, -1),
            (1926, -1),
            (2114, -1),
            (2312, -1),
            (2608, 1),
            (2773, -1),
            (2904, 1),
            (3149, 1),
            (3436, 1),
            (3711, 1),
            (3893, 1),
            (4160, 1),
            (4406, 1),
            (4630, 1),
            (4780, 1),
            (5030, -1),
            (5203, 1),
            (5367, -1),
            (5446, 1),
            (5644, -1),
        ],
        [
            (294, -1),
            (567, 1),
            (910, -1),
            (1245, -1),
            (1512, -1),
            (1968, 1),
            (2354, -1),
            (2630, -1),
            (2866, 1),
            (3358, 1),
            (3766, 1),
            (3921, 1),
            (4954, 1),
            (5388, -1),
            (5551, -1),
        ],
        [
            (453, 1, 16),
            (792, 1, 19),
            (1230, 1, 15),
            (1756, 1, 20),
            (2126, -1, 8),
            (2319, -1, 15),
            (2786, -1, 18),
            (3007, 1, 9),
            (3634, -1, 8),
            (3844, 1, 18),
            (4398, 1, 9),
            (4630, 1, 10),
            (5098, 1, 14),
            (5398, 1, 15),
        ],
    )
    # White hospitality tents, office wings and service vehicles behind the garage row.
    for i in range(22):
        x = -24 + i * 14
        kit.place(s.choice(kit.vans), deck(x, 67), U, 6, 2.75)
        p = deck(x, 75.6)
        p.z = v.floor(p)
        v.tent(p, 11.25, 10.7, U, 3.2)
    s.flush("Pit paddock · team tents")
