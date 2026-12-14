"""Imola GP facilities in the north paddock and along the access lanes."""

import autodrome
import studio as s
from equipment import Visitors
from imola_paddock import CREAM, PANES, ROSSO, ZINC
from palazzina import flag, rail
from trackside import Z, footing


def tents(v, p, u, count, size):
    for j in range(count):
        q = p + u * (j - (count - 1) * 0.5) * (size + 0.49)
        if v.occupied(q, size * 0.61) or not v.road.outside(q, size * 0.84):
            continue
        n = s.left(u)
        z = [
            v.floor(q + (u * i + n * y) * (size * 0.5))
            for i in (-1, 1)
            for y in (-1, 1)
        ]
        if max(z) - min(z) > 1.07:
            continue
        q.z = min(z)
        v.tent(q, size, size, u, height=3.28)
        s.box(q + Z * 1.89 - n * size * 0.5, size - 0.76, 0.12, 1.74, PANES[3], u)
        s.box(
            q + Z * 2.94 - n * size * 0.51,
            size - 0.21,
            0.25,
            0.224,
            ROSSO if j % 3 else ZINC,
            u,
        )
    s.flush("Villaggio · gazebo")


def hospitality(v):
    """Temporary double-storey motorhomes along the river side of the paddock."""
    u = s.unit(s.pt(-0.933, 0.36))
    n = s.left(u)
    for j in range(10):
        p = s.pt(491, -195) + u * j * 27.4
        if v.occupied(p, 15):
            continue
        v.exclude(p, u, 24.5, 16)
        feet = []
        p.z = max(v.floor(p + u * i + n * y) for i in (-11, 11) for y in (-7, 7)) + 0.21
        trim = (ROSSO, s.navy, CREAM, s.slate, s.azure, ZINC)[j % 6]
        for i in (-11, 0, 11):
            for y in (-6.7, 6.7):
                q = p + u * i + n * y
                a = q.copy()
                a.z = v.floor(q) - 0.22
                feet.append(a)
                s.rod(a, q, 0.19, ZINC, 6)
        s.box(p + Z * 1.66, 22.95, 14.21, 3.41, trim, u)
        s.box(p + Z * 4.72 + n * 1.61, 22.71, 10.47, 3.24, PANES[j % 5], u)
        for level in (0, 3.18, 6.35):
            s.box(p + Z * level, 23.22, 14.47, 0.276, CREAM, u)
        for i in range(-4, 5):
            q = p + u * i * 2.61
            s.box(q + Z * 1.74 - n * 7.114, 2.29, 0.164, 2.37, PANES[2], u)
            s.box(q + Z * 3.11 - n * 6.97, 0.12, 0.18, 6.3, ZINC, u)
        balcony = p + Z * 3.27 - n * 7.11
        rail(balcony - u * 11.39, balcony + u * 11.39)
        flag(p + u * 10 - n * 6 + Z * 6.44, u, 1.15, j == 2)
        footing(s.flush("Paddock · motorhome"), "hospitality piers", feet)


def build(v, staff):
    s.group("07   /   Gran Premio, servizi e pubblico")
    kit = autodrome.equipment(
        v,
        staff,
        [
            (310, -1),
            (527, -1),
            (698, -1),
            (810, 1),
            (876, -1),
            (942, 1),
            (1073, -1),
            (1182, 1),
            (1315, 1),
            (1454, -1),
            (1579, -1),
            (1619, 1),
            (1743, -1),
            (1834, 1),
            (1898, -1),
            (2022, 1),
            (2154, -1),
            (2306, -1),
            (2446, 1),
            (2510, -1),
            (2578, 1),
            (2675, -1),
            (2793, 1),
            (2909, -1),
            (2967, 1),
            (3039, -1),
            (3138, 1),
            (3282, -1),
            (3444, 1),
            (3504, -1),
            (3566, 1),
            (3642, -1),
            (3822, -1),
            (3983, 1),
            (4060, -1),
            (4187, 1),
            (4278, 1),
            (4334, -1),
            (4393, 1),
            (4523, -1),
            (4709, -1),
            (4830, -1),
        ],
        [
            (433, -1),
            (809, -1),
            (893, 1),
            (1020, -1),
            (1510, 1),
            (1819, -1),
            (1919, 1),
            (2380, 1),
            (2584, -1),
            (2784, -1),
            (2960, -1),
            (2989, 1),
            (3210, -1),
            (3466, 1),
            (3542, -1),
            (3616, 1),
            (3881, -1),
            (4098, 1),
            (4297, -1),
            (4409, 1),
            (4551, -1),
            (4826, -1),
        ],
        [
            (712, -1, 11.4),
            (1036, -1, 8.38),
            (1598, 1, 10.3),
            (1933, -1, 8.38),
            (2488, 1, 12.6),
            (2874, -1, 9.44),
            (3547, -1, 8.85),
            (4287, 1, 6.74),
        ],
    )
    for k, side in (
        (731, -1),
        (887, 1),
        (1062, -1),
        (1574, 1),
        (1797, 1),
        (2475, 1),
        (2954, -1),
        (3335, -1),
        (3512, 1),
        (3557, -1),
        (4210, -1),
        (4342, 1),
    ):
        for delta in (0, -10, 10, 21, -21):
            p = v.road.roadside(k + delta, side, 7.93)
            if kit.place(kit.hoist, p, s.heading(k + delta), 11.42, 4.18):
                break
    hospitality(v)
    tents(v, s.pt(-157, 27), s.unit(s.pt(-1, -0.23)), 8, 7.2)
    tents(v, s.pt(-124, 45), s.X, 4, 6.34)
    tents(v, s.pt(-49, 45), s.X, 5, 6.02)
    tents(v, s.pt(213, -66), s.X, 5, 7.3)
    tents(v, s.pt(289, -81), s.unit(s.pt(-1, 0.38)), 5, 8.0)
    tents(v, s.pt(173, 406), s.unit(s.pt(-1, 0.46)), 13, 7.43)
    tents(v, s.pt(261, 366), s.unit(s.pt(-1, 0.46)), 7, 7.18)
    visitors = Visitors(v)
    for c, u, columns, rows in (
        (s.pt(-213, 7), s.unit(s.pt(1, 0.23)), 28, 1),
        (s.pt(-102, 68), s.X, 20, 2),
        (s.pt(64, -68), s.X, 73, 1),
        (s.pt(197, -103), s.unit(s.pt(1, -0.37)), 33, 2),
        (s.pt(362, -146), s.unit(s.pt(1, -0.38)), 63, 2),
        (s.pt(484, -168), s.unit(s.pt(1, -0.39)), 23, 1),
        (s.pt(22, 438), s.X, 21, 2),
    ):
        visitors.field(c, u, columns, rows)
