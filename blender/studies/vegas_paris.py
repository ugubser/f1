"""Paris Drive and the Bellagio water frontage, across the Boulevard."""

from itertools import pairwise
from math import cos, pi, sin, tau

import studio as s
from trackside import Z, footing
from vegas_lights import STEEL
from vegas_resorts import BLUE, BRONZE, CORNICE, IVORY, WARM

STEEL_BLUE = s.neon("Spectrum · tricolour", "3739f4", 1.97)
COPPER = s.mat("Tour Eiffel · copper", "ae694a", 0.34, 0.67)
CARMINE = s.neon("Spectrum · tricolour red", "fb1519", 1.7)
JET = s.neon("Champagne spray", "ffd979", 3.18)
WATER = 11.76


def tower(v):
    s.group("09a  /   Paris Las Vegas")
    p = s.pt(-985.68, -284.52, 14.03)
    base = []

    # A corner of the square points towards the road. The legs taper
    # separately before meeting just above the upper restaurant.
    def frame(i, z):
        a = s.az(i * pi * 0.5 + 0.014)
        radius = 2.12 + 27.4 * max(0, 1 - z / 151) ** 5.04 + 8.83 * (1 - z / 151)
        return p + Z * z + a * radius

    levels = [
        0,
        6,
        12,
        18,
        23.7,
        28.2,
        33.4,
        39.2,
        45,
        50.4,
        55.8,
        60,
        65.6,
        71.2,
        76.8,
        82.4,
        88,
        93.6,
        99.2,
        104.8,
        110.4,
        116,
        121.6,
        127.2,
        132.8,
        138.4,
        144,
        149,
    ]
    for i in range(4):
        u = s.az(i * pi * 0.5 + 0.014)
        foot = frame(i, 0)
        foot.z = v.floor(foot) - 0.11
        base.append(foot)
        s.box(foot + Z * 1.42, 7.2, 7.2, 3.12, s.stone, u)
        a, b = frame(i, 3.1), frame(i + 1, 3.1)
        s.arch(a, b, 23.81, 0.68, COPPER)
        s.arch(a + Z * 0.23, b + Z * 0.23, 22.41, 0.151, CARMINE)
        for lo, hi in pairwise(levels):
            color = CARMINE if lo < 43 else IVORY if lo < 99 else STEEL_BLUE
            a = frame(i, lo)
            b = frame(i, hi)
            c = frame(i + 1, lo)
            d = frame(i + 1, hi)
            if lo < 55:
                for direction in [s.left(u), u]:
                    for sign in [-1, 1]:
                        r = direction * sign * (3.16 - lo * 0.035)
                        t = direction * sign * (3.16 - hi * 0.035)
                        s.rod(a + r, b + t, 0.32, COPPER, 6)
                        s.rod(a + r * 0.94, b - t * 0.94, 0.114, color, 5)
                    s.rod(a + r, a - r, 0.13, WARM, 5)
            if lo >= 27:
                s.rod(a, c, 0.22, COPPER, 5)
                s.rod(a, d, 0.133, color, 5)
                s.rod(b, c, 0.128, COPPER, 5)
            s.rod(a, b, 0.57 if lo < 57 else 0.31, COPPER, 7)
            s.rod(a + u * 0.58, b + u * 0.58, 0.107, color, 5)
            s.box(b + u * 0.65, 0.45, 0.45, 0.42, s.pearl)
        if i < 3:
            s.light("Tower flood", foot + Z * 11, 790, 7, (1, 0.1, 0.024))
    footing(s.flush("Eiffel Tower · lattice legs"), "Eiffel piers", base)
    u = s.az(pi * 0.25 + 0.014)
    for h, width in [(28, 35.3), (56, 20.1), (136, 8.7)]:
        c = p + Z * h
        s.box(c, width, width, 3.39, BRONZE, u)
        for shift in (-1.78, 1.76):
            s.box(c + Z * shift, width + 1.12, width + 1.12, 0.34, IVORY, u)
        for direction in (u, s.left(u), -u, -s.left(u)):
            for j in range(13):
                a = c + direction * (width * 0.5 + 0.06) + s.left(direction) * width * (j / 13 - 0.46)
                s.box(a, width / 15, 0.15, 1.82, s.rooms[j % 3], s.left(direction))
            s.rod(c + direction * width * 0.71, c + direction * width * 0.71 + Z * 2.82, 0.14, WARM, 5)
    s.rod(p + Z * 147, p + Z * 153, 1.45, STEEL, 10, 0.24)
    s.rod(p + Z * 152, p + Z * 153.44, 0.31, CARMINE, 6)
    s.flush("Three observation decks")
    v.exclude(p, s.X, 77, 72)


def balloon(v):
    # The balloon stands south of the Eiffel Tower at the second driveway.
    p = s.pt(-1019, -167.6, 51.45)
    b = p.copy()
    b.z = v.floor(b) - 0.13
    v.exclude(p, s.X, 29, 28)
    s.rod(b, p - Z * 14, 3.08, BRONZE, 16)
    a = p - Z * 21.04
    s.box(a, 13.47, 13.47, 9.76, s.iron, s.az(0.025))
    for i in range(4):
        u = s.az(i * pi / 2 + 0.025)
        w = s.left(u)
        panel = a - w * 6.85
        s.box(panel, 13.51, 0.11, 9.21, BLUE, u)
        for h in (-4.7, 4.7):
            s.box(panel + Z * h, 13.74, 0.37, 0.43, WARM, u)
        v.graphics.panel(panel - w * 0.11, u, 12.88, 4.19, ("strip", "neon", "city", "wing")[i])
    footing(s.flush("Paris · covered pylon"), "balloon base", [b])
    for k in range(23):
        for j in range(48):

            def point(i, t):
                phi = (t / 23 - 0.5) * pi
                return p + s.az(i * tau / 48) * (cos(phi) * 12.06) + Z * (sin(phi) * 15.82)

            a, c, d, e = point(j, k), point(j + 1, k), point(j + 1, k + 1), point(j, k + 1)
            color = STEEL_BLUE if j % 2 else s.navy
            s.poly([a, c, d, e], color)
            if j % 3 == 0:
                s.rod(a, e, 0.134, WARM, 5)
            if k in (5, 9, 14, 18):
                s.rod(a, c, 0.164, s.ice if k in (5, 18) else WARM, 5)
            if k in (7, 16):
                s.rod(a, c + Z * ((-1) ** j * 0.94), 0.17, CARMINE, 5)
    for i in range(5):
        s.rod(p - Z * (15.23 + 0.39 * i), p - Z * (15.37 + 0.39 * i), 6.34 - 0.21 * i, WARM, 16)
    for direction in [-s.Y, s.Y]:
        a = p - s.left(direction) * 12.36
        s.label("Paris", a, direction, 6.4, s.pearl)
    s.flush("Paris balloon · blue enamel, scallops and gold braid")


def arch(v):
    # Arc de Triomphe, two short wings over the porte cochère and
    # repeated dormers below the hotel on the east side of Paris Drive.
    c = s.pt(-935.14, -189.38, 13.09)
    u = s.az(pi * 0.5)
    w = s.left(u)
    for side in [-1, 1]:
        p = c + u * side * 10.28
        s.box(p + Z * 9.34, 8.45, 13.62, 24.58, CORNICE, u)
        for d in (-1, 1):
            a = p + w * 6.88 * d
            for t in [-3.67, -2.96, 2.96, 3.67]:
                q = a + u * t
                s.rod(q, q + Z * 20.17, 0.4, CORNICE, 8)
                s.rod(q + w * 0.46 * d, q + w * 0.46 * d + Z * 20.17, 0.068, IVORY, 5)
            s.box(a + Z * 7.21, 5.26, 0.53, 10.74, BRONZE, u)
            s.box(a + Z * 15.24, 5.37, 0.54, 4.12, s.stone, u)
        a = c + w * 6.8 * side + Z * 13.39
        s.arch(a - u * 6.36, a + u * 6.36, 6.71, 0.71, CORNICE)
        s.arch(a - u * 5.87 + w * 0.74 * side, a + u * 5.87 + w * 0.74 * side, 6.21, 0.142, IVORY)
    for i in range(12):
        x = -5.5 + i
        h = 13.55 + max(0, 6.21**2 - x**2) ** 0.5
        s.box(c + u * x + Z * ((21.77 + h) * 0.5), 1.01, 13.46, 21.78 - h, CORNICE, u)
    s.box(c + Z * 23.91, 29.12, 13.74, 5.83, CORNICE, u)
    for j in (20.2, 22.6, 25.59, 26.9):
        s.box(c + Z * j, 30.01, 14.15, 0.48, IVORY, u)
    for i in range(26):
        s.box(c + u * (i - 12.5) * 1.05 - w * 7.13 + Z * 24.17, 0.53, 0.27, 1.61, BRONZE, u)
    for c0 in [s.pt(-1002, -311, 13.1), s.pt(-990, -235, 13.1)]:
        s.box(c0 + Z * 7.31, 46, 31, 18.47, CORNICE, u)
        s.box(c0 + Z * 16.85, 47, 32, 0.77, WARM, u)
        for d in (-1, 1):
            q = c0 + w * 15 * d
            for j in range(8):
                a = q + u * (j - 3.5) * 5.63
                s.box(a + w * d * 0.61 + Z * 7.82, 4.49, 0.3, 11.94, BRONZE, u)
                s.arch(
                    a - u * 2.23 + Z * 11.44 + w * d * 0.88,
                    a + u * 2.23 + Z * 11.44 + w * d * 0.88,
                    2.8,
                    0.16,
                    IVORY,
                )
                s.box(a + Z * 18.82, 3.36, 1.44, 3.64, s.iron, u)
            s.cupola(q + Z * 17, 6.72, BLUE)
    s.flush("Paris Drive · arches, copper roof and dormers")


def hotel(v):
    s.group("09b  /   Bellagio · water gardens")
    # Lace the base of the three-wing tower with colonnades, the copper
    # roofs of the restaurant pavilions and the arc of the upper terraces.
    for i in range(15):
        a = (i - 7) * 0.121
        f = s.az(a)
        u = s.left(f)
        p = s.pt(-1453, -329, 13.03) + f * 185
        s.box(p + Z * 5.92, 23.49, 80.69, 18.49, CORNICE, u)
        s.box(p + Z * 15.08, 24.9, 81.94, 0.96, IVORY, u)
        steps = 23 if i in [0, 1, 6, 7, 8, 13, 14] else 17
        s.box(p + Z * (steps * 0.49), 23.91, 54.35, steps + 1, CORNICE, u)
        s.box(p + Z * steps, 24, 55, 0.47, BRONZE, u)
        q = p + f * 40.4
        for j in range(-2, 3):
            b = q + u * 4.54 * j
            for h in [1.16, 7.91]:
                s.box(b + Z * (h + 2.68), 3.82, 0.56, 5.61, BLUE, u)
                for side in (-1, 1):
                    c = b + Z * h + u * (side * 2.13) + f * 0.19
                    s.rod(c, c + Z * 4.61, 0.25, s.ivory, 7)
                s.arch(
                    b - u * 2 + Z * (h + 4.19) + f * 0.41, b + u * 2 + Z * (h + 4.19) + f * 0.41, 1.76, 0.169, WARM
                )
                s.rod(b - u * 2.14 + Z * h + f * 0.45, b + u * 2.14 + Z * h + f * 0.45, 0.11, IVORY, 5)
        if steps > 21:
            c = p + f * 24
            s.box(c + Z * 18, 14, 14, 15, CORNICE, u)
            s.box(c + Z * 25, 14.64, 14.64, 0.51, WARM, u)
            s.cupola(c + Z * 25.46, 6.42, BRONZE)
        s.light("Garden uplighting", q + Z * 9, 750, 8, (1, 0.49, 0.16))
    s.flush("Bellagio restaurants · arcades")
    # The 2024 pylon is visible immediately after the lake at Bellagio Drive.
    p = s.pt(-1116, -92.83, 14.21)
    feet = []
    for sign in [-1, 1]:
        a = p + s.X * 15.78 * sign
        a.z = v.floor(a) - 0.15
        feet.append(a)
        s.box(a + Z * 21.67, 4.75, 7.25, 43.44, CORNICE)
        for z in range(0, 45, 7):
            s.box(a + Z * z, 4.93, 7.47, 0.41, WARM)
    s.box(p + Z * 32.13, 31.1, 6.81, 25.13, s.iron)
    for d in (-1, 1):
        u = d * s.X
        a = p - s.left(u) * 3.51
        s.screen(a + Z * 41.23, u, 31.26, 5.46, "B E L L A G I O", WARM, BRONZE)
        s.box(a + Z * 29.34, 26.38, 0.21, 14.7, BLUE, u)
        v.graphics.panel(a + Z * 29.34 - s.left(u) * 0.135, u, 26.38, 6.36, "club")
    s.rod(p + Z * 43, p + Z * 54, 7.35, CORNICE, 8)
    for j in range(8):
        f = s.az(j * pi / 4)
        u = s.left(f)
        a = p + f * 7.19 + Z * 45.35
        s.box(a + Z * 3.16, 4.05, 0.72, 6.71, BLUE, u)
        s.arch(a - u * 2.1 + Z * 5.2 + f * 0.43, a + u * 2.1 + Z * 5.2 + f * 0.43, 2.16, 0.18, WARM)
    s.rod(p + Z * 53.81, p + Z * 54.35, 8.37, IVORY, 8)
    s.cupola(p + Z * 54.41, 7.63, BLUE)
    footing(s.flush("Bellagio · tower and double-sided marquee"), "driveway bases", feet)
    v.exclude(p, s.X, 38, 13)


def fountains():
    # The show is an original sequence. The shader compresses each jet
    # about the same waterline as the reconstructed lake mesh on seek.
    springs = []
    for i in range(159):
        t = i / 158
        a = pi * t
        c = s.pt(-1117.1 + 9.12 * sin(a), -194 - t * 247, WATER)
        h = 5.84 + 4.39 * sin(a * 11) ** 4 + 38.8 * sin(a * 3) ** 16
        springs.append((c, h))
    for r, n in [(13, 38), (23, 70), (37.3, 122)]:
        for i in range(n):
            a = tau * i / n
            c = s.pt(-1163, -323, WATER) + s.az(a) * r
            springs.append((c, 5.84 + 2.37 * cos(a * 5.0) ** 2 + (36 - r) * 0.84))
    for i, (c, h) in enumerate(springs):
        u = s.az(i * 2.15)
        bend = u * (0.32 + 0.048 * h)
        previous = c
        radius = 0.18 + h * 0.0032
        for j in range(1, 5):
            t = j * 0.25
            tip = c + Z * h * t + bend * (t * t)
            s.rod(previous, tip, radius, JET, 5, radius + 0.083)
            if j == 4:
                s.rod(tip, tip + u * 0.4 + Z * 0.9, 0.26, s.pearl, 5, 0.045)
            radius += 0.072
            previous = tip
    s.flush("Fountain pool · rings and shooters")
    for j in range(0, len(springs), 5):
        c, h = springs[j]
        s.rod(c - Z * 0.09, c + Z * 0.068, 1.17, s.gold, 7)
        if j % 20 == 0:
            s.light("Water reflection", c + Z * 4, 480, 6, (1, 0.6, 0.17))
    s.flush("Lake lights and water nozzles")
