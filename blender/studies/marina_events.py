"""Temporary seating, trackside television and the Padang concert grounds."""

from math import cos, sin, pi

import studio as s
from trackside import Z, attribute, footing

CRIMSON = s.mat("Singapore red", "e51035")
AMBER = s.neon("Spectrum · stage amber", "fa7125")
RED = s.neon("Spectrum · stage red", "f81352")


def standard(p, u, scale=1.0):
    w = s.left(u)
    s.rod(p - Z * 0.16, p + Z * (5.11 * scale), 0.061, s.steel, 7, 0.031)
    s.flush("Singapore · standard")
    uv = []

    def shape(points, ink, depth=0):
        for sign in (-1, 1) if depth else (0,):
            vertices = []
            for x, y in points:
                uv.append((x / 3, y / 2))
                vertices.append(
                    p
                    + scale
                    * (
                        u * x
                        + w * (0.061 * x * sin(3.44 * x + 0.73 * y) + sign * depth)
                        + Z * (5.0 - y - 0.052 * x + 0.02 * x * sin(4.5 * x))
                    )
                )
            s.poly(vertices, ink)

    for i in range(24):
        x = i / 8
        for band in range(8):
            y = band / 4
            shape(
                [(x, y), (x + 0.125, y), (x + 0.125, y + 0.25), (x, y + 0.25)],
                CRIMSON if band < 4 else s.white,
            )
    for i in range(24):

        def moon(j, center, radius, angle):
            theta = pi + (j / 12 - 1) * angle
            return center + radius * cos(theta), 0.5 + radius * sin(theta)

        shape(
            [
                moon(i, 0.613, 0.392, 1.854),
                moon(i + 1, 0.613, 0.392, 1.854),
                moon(i + 1, 0.784, 0.382, 1.409),
                moon(i, 0.784, 0.382, 1.409),
            ],
            s.white,
            0.018,
        )
    for n in range(5):
        a = 2 * n * pi / 5
        x, y = 0.856 + 0.224 * sin(a), 0.504 - 0.224 * cos(a)

        def corner(j):
            rad = 0.096 if not j % 2 else 0.04
            return x + rad * sin(j * pi / 5), y - rad * cos(j * pi / 5)

        for j in range(10):
            shape([(x, y), corner(j), corner(j + 1)], s.white, 0.021)
    attribute(s.flush("Singapore · crescent and five stars"), uv, "Flags")


# Ends describe the front of each bank, station and distance off the race line.
# This keeps the seating square to the park rather than wrapped around a bend.
BANKS = [
    ("Pit", -133, 20, 164, 16, 1, 37, "city"),
    ("Turn 1", 312, 31, 366, 36, 1, 28, "city"),
    ("Turn 2", 369, 36, 441, 23, 1, 28, "city"),
    ("Pit exit", 303, 20, 330, 25, -1, 10, "city"),
    ("Sheares", 375, 24, 422, 23, -1, 15, "city"),
    ("Republic", 891, 17, 933, 16, 1, 18, "energy"),
    ("Raffles", 885, 42, 908, 35, -1, 9, "energy"),
    ("Stamford", 1755, 14, 1855, 12, 1, 31, "depot"),
    ("Padang A", 2185, 13, 2283, 14, -1, 25, "air"),
    ("Padang B", 2386, 14, 2479, 13, -1, 24, "air"),
    ("Orange @ Empress", 2645, 15, 2686, 12, 1, 20, "energy"),
    ("Connaught", 3353, 14, 3455, 13, -1, 15, "tyre"),
    ("Bayfront", 4256, 14, 4290, 12, 1, 9, "time"),
    ("Promenade", 4340, 10, 4411, 11, 1, 13, "time"),
]


def seating(v):
    s.group("07   /   Grandstands · the four zones")
    r = v.road
    for name, a, x, b, y, d, rows, tile in BANKS:
        left, right = r.at(a, d * x), r.at(b, d * y)
        center = (left + right) * 0.5
        length = (right - left).xy.length
        u = s.unit(left - right) * d
        w = s.left(u)
        deck = 2.54 if rows > 20 else 1.56
        swell = 0.389
        v.stand(
            name,
            a,
            d,
            x,
            length,
            rows,
            rise=swell,
            deck=deck,
            banner=tile,
            footprint=(center, u),
        )
        top = center + w * (rows * 0.84) + Z * (deck + rows * swell)
        # Pit and T1 suites are stacked behind the uppermost seats.
        if name in ("Pit", "Turn 1", "Turn 2"):
            count = round(length / 11.66)
            width = length / count
            v.exclude(top + w * 5.9, u, length, 11.8)
            feet = []
            for n in range(count + 1):
                p = top + u * ((n - count * 0.5) * width)
                for dist in (0.96, 10.47):
                    a0 = p + w * dist
                    f = a0.copy()
                    f.z = v.floor(f) - 0.09
                    feet.append(f)
                    s.box((a0 + f) * 0.5, 0.66, 0.66, a0.z - f.z, s.steel, u)
                    if n < count:
                        s.rod(f, a0 + u * width, 0.109, s.iron, 5)
                        s.rod(f + u * width, a0, 0.109, s.iron, 5)
                s.box(p + w * 0.81 + Z * 1.48, 0.19, 0.24, 3.74, s.white, u)
            footing(s.flush("Sky Suite · towers"), "suite supports", feet)
            s.box(top + w * 5.69 - Z * 0.12, length, 11.1, 0.45, s.slate, u)
            s.flush("Sky Suite · viewing platform")["support_layer"] = "seats"
            v.crowd.row(top + w * 0.82 + Z * 0.105, u, length - 1.73, 0.86, True)
            s.box(top + w * 0.14 + Z * 0.99, length, 0.12, 0.092, s.chrome, u)
            for n in range(count):
                p = top + u * ((n - (count - 1) * 0.5) * width)
                s.box(
                    p + w * 6.47 + Z * 1.63, width - 0.04, 8.88, 3.55, s.nightglass, u
                )
                for j in range(5):
                    win = p + u * (j - 2) * width / 5 + w * 2.01
                    s.box(
                        win + Z * 1.62,
                        width / 5 - 0.13,
                        0.26,
                        2.47,
                        s.choice(s.rooms),
                        u,
                    )
                s.box(p + w * 5.31 + Z * 3.54, width, 12.42, 0.32, s.white, u)
                s.box(p - w * 0.94 + Z * 3.55, width, 0.12, 0.112, s.gold, u)
                s.box(p + w * 0.83 + Z * 3.36, width * 0.89, 0.31, 0.13, s.pearl, u)
            s.flush("Sky Suite · guest pavilion")
            for k in range(1, count, 3):
                standard(
                    top + w * 1.48 + u * (k * width - length / 2) + Z * 3.72, u, 0.9
                )
        else:
            s.box(top + Z * 0.24, length, 0.24, 0.69, s.navy, u)
            for n in range(0, int(length), 5):
                p = top + u * (n - length * 0.5)
                s.rod(p - Z * 0.53, p + Z * 1.02, 0.055, s.steel, 6)
            s.box(top + Z * 1.01, length, 0.082, 0.06, s.chrome, u)
            s.flush(name + " · rear rail")
            if name in ("Padang A", "Padang B", "Stamford", "Connaught"):
                for bias in (-0.45, -0.22, 0, 0.22, 0.45):
                    standard(top + u * (bias * length) - w * 0.12, u, 0.8)
    v.hospitality("Turn 3 · lounge", 480, 1, 18, 59, levels=3, sign="sea")
    v.hospitality("Twenty3", 4677, 1, 29, 62, levels=2, sign="event")
    for k, side, distance, width, angle in [
        (302, -1, 39, 12.4, 0.09),
        (352, -1, 27, 12, 0.23),
        (419, 1, 59, 15.5, 0.5),
        (511, -1, 27, 9.5, 0.62),
        (884, -1, 20, 9.5, 0.71),
        (1796, -1, 11, 11.4, 0.1),
        (1924, 1, 15, 8.5, 0.38),
        (2330, -1, 13, 12.1, 0.15),
        (2681, -1, 17, 8.3, 0.1),
        (3449, -1, 30, 9.1, 0.98),
        (4407, -1, 17.5, 9, 0.13),
        (4739, 1, 37.0, 10, 0.11),
    ]:
        v.screen(k, side, distance, width, angle)


def padang(v):
    # The concert stage faces into the park, with a black rear wall behind the screen.
    u = -s.heading(2330, 19)
    w = s.left(u)
    c = v.road.at(2330, -35.6)
    c.z = v.floor(c)
    v.exclude(c, u, 52.4, 29)
    s.box(c + Z * 1.1, 47, 27.6, 2.76, s.black, u)
    s.box(c + w * 11.5 + Z * 10, 42, 2.8, 17.4, s.meshblack, u)
    s.box(c + Z * 19.18, 48, 28.4, 1.11, s.iron, u)
    for d in (-1, 1):
        for side in (-1, 1):
            p = c + u * (22.4 * side) + w * (13.27 * d)
            s.box(p + Z * 10.4, 1.44, 1.26, 18.1, s.iron, u)
            for j in range(11):
                t = p + Z * (2.24 + j * 1.52)
                s.rod(
                    t - u * 0.78 - w * 0.67,
                    t + u * 0.78 - w * 0.67 + Z * 1.52,
                    0.072,
                    s.steel,
                    5,
                )
        s.box(c + u * (17.36 * d) - w * 11.37 + Z * 11.23, 7.3, 1.03, 14.87, RED, u)
    for j in range(25):
        angle = j * pi / 24
        s.rod(
            c + w * 9.9 + Z * 6,
            c + w * 9.9 + Z * (6 + 10.7 * sin(angle)) + u * (13.4 * cos(angle)),
            0.116,
            AMBER if j % 2 else RED,
            5,
        )
    s.flush("Padang · stage and projection towers")
    for i in range(2):
        for j in range(9):
            p = c - w * (86 + i * 15.18) + u * ((j - 4) * 11.2)
            p.z = v.floor(p)
            v.tent(p, 10.3, 12.7, u)
    s.flush("Padang · festival tents")
