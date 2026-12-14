"""The two mapped mosques on the seaward edge, modeled from shore and race photographs."""

from math import cos, pi, sin, tau

import studio as s
from trackside import Z

WHITE = s.mat("Arcade · white stone", "f5f1df", grain=2.3)
BLUE = s.mat("Arcade · glazed turquoise", "56aeb8", 0.29, 0.32)
DOME = s.mat("Arcade · pewter", "887e70", 0.39, 0.36)
WARM = s.neon("Spectrum · alabaster", "ffe8c8", 1.61)
GOLD = s.mat("Arcade · brass", "d6ac68", 0.37, 0.67)


def bell(p, r, h, mat, ribs=0):
    n = max(12, ribs * 2)
    rows = []
    for j in range(8):
        a = j * pi / 16
        points = [p + s.az(k * tau / n) * (r * cos(a)) + Z * (h * sin(a)) for k in range(n)]
        if rows:
            for k, ((x, y), (u, v)) in enumerate(zip(s.ring(rows), s.ring(points))):
                s.poly([x, y, v, u], mat)
                if ribs and k % 2 == 0:
                    s.rod(x, u, 0.045, WHITE, 5)
        rows = points
    s.poly(rows, mat)
    if ribs:
        for j in range(3):
            s.rod(p + Z * (h + j * 0.19), p + Z * (h + j * 0.19 + 0.18), 0.33 - j * 0.087, GOLD, 10)
        s.rod(p + Z * h, p + Z * (h + 1.84), 0.17, GOLD, 8, 0.026)


def spire(p, height):
    # Gallery, pierced lantern, corbels, conical crown and finial.
    h = height
    for lo, hi, r1, r2, m in (
        (-2, 0.23 * h, 2.21, 1.79, WHITE),
        (0.23 * h, h * 0.69, 1.55, 1.05, WHITE),
        (0.28 * h - 0.53, 0.28 * h, 1.88, 2.03, GOLD),
        (0.28 * h, 0.28 * h + 0.39, 2.1, 1.75, WARM),
        (0.65 * h, 0.70 * h, 1.38, 2.03, WHITE),
        (0.70 * h, h * 0.72, 2.17, 2.18, WARM),
        (0.72 * h, 0.84 * h, 0.74, 0.74, s.nightglass),
        (0.84 * h, 0.855 * h, 1.81, 1.82, GOLD),
        (0.855 * h, 0.87 * h, 1.93, 1.75, WARM),
        (0.87 * h, 0.92 * h, 1.26, 0.94, WHITE),
        (0.92 * h, 0.982 * h, 0.98, 0.118, GOLD),
        (0.97 * h, h, 0.121, 0.051, GOLD),
    ):
        s.rod(p + Z * lo, p + Z * hi, r1, m, 16, r2)
    for k in range(12):
        u = s.az(k * tau / 12)
        s.rod(p + Z * h * 0.72 + u * 1.31, p + Z * h * 0.84 + u * 1.31, 0.128, WHITE, 6)
        s.rod(p + Z * h * 0.62 + u * 1.05, p + Z * h * 0.70 + u * 2.06, 0.114, WHITE, 6)
        if k % 2 == 0:
            s.rod(p + Z * h * 0.31 + u * 1.49, p + Z * h * 0.57 + u * 1.18, 0.045, WARM, 5)


def colonnade(a, b, count, rise, radius=0.31):
    u = s.unit(b - a)
    r = (b - a).length / count / 2
    for k in range(count + 1):
        x = a.lerp(b, k / count)
        s.rod(x - Z * 0.29, x + Z * rise, radius, WHITE, 8)
        s.rod(x + Z * (rise - 0.4), x + Z * rise, radius, WHITE, 8, radius * 1.86)
        if k == count:
            continue
        prev = None
        for j in range(13):
            angle = j * pi / 12
            p = x + u * (r * (1 - cos(angle))) + Z * (rise + r * sin(angle))
            q = p + Z * (r * (1 - sin(angle)) + 0.18)
            if prev:
                s.poly([prev[0], p, q, prev[1]], WHITE)
                s.rod(prev[0], p, radius * 0.61, WHITE, 6)
            prev = p, q


def al_rahma(v, lights):
    c = s.pt(*s.data["mosques"]["539501874"], 1.52)
    v.exclude(c, s.X, 49, 48)
    s.rod(c - Z * 0.71, c, 21.68, WHITE, 32)
    s.rod(c - Z * 0.22, c, 21.89, WARM, 32)
    for j in range(24):
        a = s.az(tau * j / 24)
        for r in [13, 20.1]:
            s.rod(c + a * r - Z * 6, c + a * r, 0.52, s.concrete, 9)
    s.rod(c, c + Z * 7.75, 15.86, WHITE, 12)
    s.rod(c + Z * 7.47, c + Z * 7.86, 16.31, WARM, 24)
    for j in range(12):
        u = s.az((j + 0.5) * pi / 6)
        w = s.left(u)
        p = c + u * 15.36
        s.box(p + Z * 3.97, 0.34, 6.66, 6.28, s.ivory, u)
        for a in (-1, 1):
            q = p + w * a * 3.115
            s.box(q + Z * 4.04, 0.58, 1.15, 5.78, s.nightglass, u)
            bell(q + Z * 6.89, 0.62, 0.66, s.nightglass)
        for i in range(10):
            s.box(p + u * 0.21 + w * (i - 4.5) * 0.491 + Z * 3.93, 0.222, 0.17, 5.82, WHITE, u)
    s.rod(c + Z * 7.63, c + Z * 10.11, 12.19, s.nightglass, 56)
    for j in range(56):
        u = s.az(tau * j / 56)
        s.box(c + u * 12.24 + Z * 9.04, 0.156, 1.12, 1.53, s.rooms[j % 5], u)
        s.box(c + u * 12.28 + s.left(u) * 0.673 + Z * 9.11, 0.33, 0.162, 1.92, WHITE, u)
    bell(c + Z * 9.8, 12.67, 5.84, BLUE, 28)
    # Low canopies and the long return promenade on the north shore.
    for j in range(23):
        a = s.az(j * pi / 23 - 0.101)
        b = s.az((j + 1) * pi / 23 - 0.101)
        p = c + a * 21.36
        q = c + b * 21.36
        colonnade(p, q, 1, 3.82, 0.236)
        s.poly([p + Z * 5.44, q + Z * 5.44, c + b * 15.61 + Z * 5.44, c + a * 15.61 + Z * 5.44], WHITE)
        for k in (17.17, 19.89):
            bell(c + (a + b) * k / 2 + Z * 5.42, 1.3, 0.73, WHITE)
    spire(c + s.pt(14.17, -10.6), 33.7)
    a = c + s.pt(14, -12.3)
    b = s.pt(-385, -1991, 1.52)
    u = s.unit(b - a)
    w = s.left(u)
    s.span(a - Z * 0.37, b - Z * 0.37, 6.82, 0.82, WHITE)
    for j in range(6):
        p = a.lerp(b, (j + 0.5) / 6)
        bell(p + Z * 6.51, 3.14, 1.47, WHITE)
        s.rod(p - Z * 5.73, p, 0.72, s.concrete, 9)
    for d in (-1, 1):
        colonnade(a + w * 2.81 * d, b + w * 2.81 * d, 6, 3.19)
    s.span(a + Z * 6.39, b + Z * 6.39, 6.39, 0.29, WHITE)
    s.flush("Al-Rahma · drum and covered passage")
    for x, y, h in [(14, -13, 26), (-11, 13, 14), (4, 19, 15), (13, 0, 20)]:
        lights.pool(c + s.pt(x, y, h), 2.37, 37, (0.72, 0.91, 1), size=14)


def corniche(v, lights):
    c = s.pt(*s.data["mosques"]["608700976"], 1.03)
    u = s.az(0.78)
    w = s.left(u)
    v.exclude(c, u, 57, 54)
    s.box(c - Z * 1.21, 54.3, 47.8, 2.48, s.stone, u)
    s.box(c, 53.6, 47.12, 0.21, s.ground, u)
    p = c + w * 3.11
    s.box(p + Z * 4.96, 19.6, 21.48, 9.82, WHITE, u)
    s.box(p + Z * 9.76, 20.18, 21.91, 0.48, s.ivory, u)
    s.rod(p + Z * 9.89, p + Z * 10.82, 6.68, WHITE, 24)
    bell(p + Z * 10.64, 6.57, 5.79, DOME, 16)
    for k in (-1, 0, 1):
        q = p + u * k * 5.16 + w * 8.56
        bell(q + Z * 9.96, 2.48, 1.64, DOME)
    for d in (-1, 1):
        a = p + w * d * 10.79
        for k in range(-3, 4):
            s.box(a + u * k * 2.51 + Z * 4.93, 1.48, 0.23, 5.12, s.nightglass, u)
        colonnade(a - u * 9.78 + w * d * 0.25, a + u * 9.78 + w * d * 0.25, 7, 6.19)
        s.box(a + Z * 8.74, 20, 0.31, 0.14, WARM, u)
    spire(p - u * 8.43 + w * 9.53, 25.6)
    for d in (-1, 1):
        a = c + u * 24.01 * d - w * 21
        b = c + u * 24.01 * d + w * 21
        colonnade(a, b, 9, 4.12)
        colonnade(a - u * d * 6.12, b - u * d * 6.12, 9, 4.12)
        s.span(a - u * d * 3.06 + Z * 6.73, b - u * d * 3.06 + Z * 6.73, 6.91, 0.33, WHITE)
        s.span(a - u * d * 3.06 + Z * 6.96, b - u * d * 3.06 + Z * 6.96, 6.02, 0.07, s.slate)
        for j in (-1, 1):
            light = c + u * 14.81 * d + w * j * 16.4
            s.rod(light, light + Z * 6.51, 0.072, s.chrome)
            s.rod(light + Z * 6.47, light + Z * 6.79, 0.43, s.tube, 8)
            lights.pool(light + Z * 9.47, 4.16, 29, (1, 0.93, 0.81), size=10)
    lights.pool(p + Z * 19.3, 6.74, 32, size=16)
    s.flush("Corniche mosque · domed prayer hall and courtyard")


def build(v, lights):
    al_rahma(v, lights)
    corniche(v, lights)
