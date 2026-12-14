"""The six start blocks, North, T2 elbow, T3, T16 and the elevated lawns."""

from math import cos, sin, tau

import studio as s
from events import enclosure
from floodlights import bank
from lusail_paddock import AMBER, BONE, DARK, SILVER, STONE, TINT, U, V, banner, parasol, q
from trackside import Z, footing

MOSS = s.mat("Hill · irrigated grass", "497332", grain=4)
GOLDEN = s.mat("Hill · fountain grass", "c8ae77")
RAIL = s.mat("Terrace · grey aluminium", "76787b", 0.41, 0.52)


def straight(v, lights):
    s.group("05   /   Main and North")
    # The main roof shelters the back rows. The much lower North
    # bank continues towards the 150 m board, with an aisle between.
    v.plinth = STONE
    for j, letter in enumerate("FEDCBA"):
        k = -37 + j * 69.42
        p = q(k, -23.3, s.line[round(k) % s.N].z)
        c, u, w = v.stand(
            f"Main {letter}",
            0,
            -1,
            0,
            68.31,
            21,
            "partial",
            rise=0.405,
            deck=3.21,
            footprint=(p, -U),
            banner="air",
        )
        for offset in [-25.34, -8.45, 8.45, 25.34]:
            t = c + u * offset + w * 7.3 + Z * 14.26
            s.rod(t - Z * 0.42, t + Z * 0.76, 0.107, SILVER, 6)
            bank(t + Z * 0.73, -w, cols=5)
            s.box(t - Z * 0.481, 9.86, 0.36, 0.12, s.pearl, u)
        for i in range(-33, 34, 3):
            a = c + u * i - w * 0.61 + Z * 2.88
            s.rod(a - Z * 2.1, a + Z * 1.58, 0.061, SILVER, 5)
            s.box(a + Z * 1.55, 3.01, 0.18, 0.11, SILVER, u)
        v.graphics.panel(c + w * 18.03 + Z * 9.46, -u, 67.53, 2.32, "city", 6)
        s.flush(f"Main {letter} · lighting cassettes")
        lights.pool(c + w * 8 + Z * 15.1, 5.74, 35.0, (1.0, 0.913, 0.81), size=19)
    v.plinth = None
    for j in range(3):
        k = 396 + 74 * j
        c, u, w = v.stand(
            f"North {j + 1}",
            0,
            -1,
            0,
            72,
            22,
            rise=0.41,
            deck=2.25,
            footprint=(q(k, -22.4, s.line[k].z), -U),
            banner="city",
        )
        lights.pool(c + w * 2.51 + Z * 13.71, 4.63, 33.0, size=17)
        for i in [-28, 0, 28]:
            a = c + u * i + w * 0.32 + Z * 2.16
            s.rod(a, a + Z * 11.71, 0.11, SILVER)
            bank(a + Z * 11.45, w, cols=4)
    s.flush("North · light banks")
    # Temporary television monitors between the reserved sections.
    for k in (12, 116, 213, 299):
        p = q(k, -18.6)
        p.z = v.floor(p) - 0.16
        s.rod(p, p + Z * 8.91, 0.193, s.iron)
        head = p + Z * 7.3
        s.box(head, 7.23, 0.42, 4.12, s.slate, U)
        v.graphics.panel(head - V * 0.225, U, 7.04, 3.96, "video")
        footing(s.flush("Main · spectator screen"), "screen posts", [p])
        v.exclude(p, U, 8, 1.1)


def corner_seating(v, lights):
    s.group("06   /   Corner grandstands")
    # The seats at T2 wrap round the inside of the left-hander. The
    # audience on the back row of T3 can look back over Turn 1.
    guide = [
        ("T2 west", (-37, -470), (29, -424), 17, 2.2),
        ("T2 elbow", (42, -418), (66, -418), 15, 2.2),
        ("T2 east", (74, -437), (77, -500), 17, 2.2),
        ("T3", (65, -520), (64, -645), 22, 2.35),
        ("T16", (432, 606), (373, 714), 23, 2.79),
    ]
    for name, a, b, rows, deck in guide:
        a, b = s.pt(*a), s.pt(*b)
        c = (a + b) * 0.5
        c.z = v.floor(c) + 0.46
        u = s.unit(b - a)
        _, _, w = v.stand(
            name,
            0,
            -1,
            0,
            (a - b).length,
            rows,
            deck=deck,
            banner="air" if name.startswith("T2") else "tyre" if name == "T16" else "cloud",
            footprint=(c, u),
        )
        lifts = max(1, round((b - a).length / 45))
        for j in range(lifts):
            p = c + u * (((j + 0.5) / lifts - 0.5) * (b - a).length) - w * 5
            p.z = v.floor(p) - 0.09
            s.rod(p, p + Z * 14.1, 0.15, SILVER)
            bank(p + Z * 14, w, cols=4)
            footing(s.flush("Corner · front mast"), "corner lights", [p])
            lights.pool(p + Z * 14.0 + w * 7, 4.71, 31.2, size=15.84)
            v.exclude(p, u, 1, 1)
    for k, d, off, width, angle in [
        (1039, 1, 104, 14, 0.21),
        (1244, 1, 68, 15, 0.23),
        (4830, 1, 29, 14, 0.04),
    ]:
        v.screen(k, d, off, width, angle)


def hillside(v, lights):
    s.group("07   /   Lusail Hill")
    for j, (a, b) in enumerate(
        [((-311, -539), (-224, -588)), ((-219, -593), (-185, -593)), ((-181, -592), (-93, -532))]
    ):
        a, b = s.pt(*a), s.pt(*b)
        length = (a - b).length
        u = s.unit(b - a)
        w = s.left(u)
        c = (a + b) * 0.5
        c.z = 0.9
        # Four grassy landings with lit steps, access paths and planted aisles.
        for i in range(28):
            h = i * 0.31
            tone = STONE if i % 7 == 0 else MOSS
            s.box(c + w * i + Z * (h * 0.5 - 1.94), length, 1.01, h + 3.88, tone, u)
        bench = enclosure(s.flush("Lusail Hill · grass terraces"), c + w * 13.5, u, length, 28)
        bench["support_layer"] = "seats"
        v.exclude(c + w * 13.5, u, length, 28.8)
        for i in range(1, 28):
            if i % 7 in (1, 2, 4, 5):
                for d in [-1, 1]:
                    v.crowd.row(
                        c + w * i + Z * (i * 0.31) + u * (length * 0.25 * d),
                        u,
                        length * 0.5 - 2.47,
                        0.66,
                        True,
                    )
            if i % 7 == 0:
                for k in range(int(length * 0.58)):
                    p = c + w * i + u * s.uniform(-0.48, 0.48) * length + Z * (i * 0.31)
                    for b in range(6):
                        f = s.az(b * 2.4)
                        tip = p + Z * s.uniform(0.42, 1.2) + f * 0.32
                        s.poly([p - u * 0.07, p + u * 0.07, tip], GOLDEN if b % 2 else MOSS)
            s.box(c + w * (i - 0.22) + Z * (i * 0.31 - 0.06), 1.46, 0.74, 0.2, BONE, u)
            s.box(c + w * (i - 0.55) + Z * (i * 0.31 - 0.084), 1.41, 0.08, 0.083, AMBER, u)
        s.flush("Hill · walkway and grasses")
        for x in [-0.32, 0.32] if length > 50 else [0.0]:
            p = c + w * 27 + u * length * x + Z * 8.34
            s.rod(p, p + Z * 7.18, 0.103, SILVER, 7)
            s.flush("Hill · flagstaff")
            banner(p + Z * 7.1, 2.33)
            lights.pool(p + Z * 6.43 - w * 14, 4.32, 34.31, (1, 0.872, 0.71), size=15.41)
    v.screen(751, -1, 124, 16, -0.13)
    v.screen(859, -1, 56, 12, 0.81)


def shade(v, c, u, w, width, depth, base, top):
    """The perforated oval with a double edge and branching Y frames."""
    for x in (-0.72, 0.72):
        for y in (-0.62, 0.62):
            p = c + u * (x * width * 0.5) + w * (y * depth * 0.5)
            a = p + Z * base
            b = p + Z * (top - 5.1)
            s.rod(a, b, 0.38, BONE, 8, 0.32)
            for d in (-1, 1):
                s.rod(b, p + u * (d * 4.75) + Z * top, 0.255, BONE, 7, 0.146)
    center = c + Z * top
    rings = []
    for f, n in [(0.25, 18), (0.51, 36), (0.77, 72), (1.0, 72)]:
        course = [
            center + f * 0.5 * (u * width * cos(tau * i / n) + w * depth * sin(tau * i / n)) for i in range(n)
        ]
        for j, (a, b) in enumerate(s.ring(course)):
            s.rod(a, b, 0.168, BONE, 5)
            if rings:
                near = rings[-1]
                s.rod(a, near[j * len(near) // n], 0.109, BONE, 5)
                s.rod(a, near[(j * len(near) // n + 1) % len(near)], 0.073, BONE, 5)
            else:
                s.rod(a, center, 0.074, BONE, 5)
            if f == 1:
                s.panel(a - Z * 0.14, b - Z * 0.14, 0.68, BONE)
                s.rod(a - Z * 0.17, b - Z * 0.17, 0.093, AMBER, 5)
                s.poly([center + Z * 0.31, a + Z * 0.31, b + Z * 0.31], STONE)
        rings.append(course)
    s.flush("Turn 1 · screened shade")


def majlis(v, lights):
    """Stepped limestone pavilion and the planted terrace inside Turn 1."""
    s.group("07b   /   Turn 1 · viewing pavilion")
    c = s.pt(-155, -418)
    v.exclude(c, U, 57, 52)
    base = v.floor(c)
    for x, y, width, depth, floors in [(-4, 0, 40, 34, 2), (4, 12, 30, 21, 3), (14, -9, 14, 12, 2)]:
        p = c + U * x + V * y
        s.box(p + Z * (base + 0.46), width, depth, 4.73, STONE, U)
        for i in range(floors):
            h = base + 2.86 + i * 5.44
            s.box(p + Z * (h + 2.08), width - 0.69, depth - 0.71, 4.44, TINT, U)
            s.box(p + Z * (h + 4.94), width, depth, 1.49, STONE, U)
            s.box(p + Z * (h + 4.14), width + 0.09, depth + 0.09, 0.087, AMBER, U)
            for j in range(int(width / 2.5)):
                a = p + U * (j * 2.5 - width * 0.5 + 1.15) - V * (depth * 0.5 - 0.29)
                s.box(a + Z * (h + 2.01), 0.093, 0.17, 4.33, DARK, U)
    # Screen and illuminated service stairs on the northward approach.
    s.box(c + U * 20 + Z * 8, 14.31, 0.49, 7.52, DARK, V)
    v.graphics.panel(c + U * 20.26 + Z * 8, V, 13.91, 7.22, "video")
    for j in range(28):
        p = c + U * (21 - j * 0.25) + V * 2.0 + Z * (base + j * 0.212)
        s.box(p - Z * 0.38, 1.23, 5.68, 0.76, BONE, U)
        s.box(p + U * 0.59, 0.17, 5.61, 0.127, AMBER, U)
    s.flush("Turn 1 · limestone gallery")
    shade(v, c, U, V, 66, 65, base + 13.44, base + 23.9)
    for d in [-1, 1]:
        p = c + U * 19.1 + V * 10.3 * d + Z * (base + 20.53)
        lights.pool(p, 5.62, 41, (1, 0.815, 0.58), size=15)
        p = c - U * 16.4 + V * (d * 12.85) + Z * (base + 24.47)
        s.rod(p - Z * 0.61, p + Z * 1.44, 0.18, SILVER)
        bank(p + Z * 1.16, -U, cols=7)
    s.flush("Hill · roof spots")
    for k in (471, 500, 555, 590):
        parasol(v, q(k, 44), 11.2, 14.8, lights)


def build(v, lights):
    straight(v, lights)
    corner_seating(v, lights)
    hillside(v, lights)
    majlis(v, lights)
