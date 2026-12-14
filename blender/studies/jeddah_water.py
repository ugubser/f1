"""The Jeddah Yacht Club, open Corniche and south lagoon."""

from math import ceil
import studio as s
from harbour import boats, pontoons
from jeddah_club import band, rectangle, shell
from jeddah_mosques import build as mosques
from jeddah_paddock import COVE, GLASS, FRAME, ALLOY
from trackside import Z

RUBBER = s.mat("Berth · fender", "263036")
WALL = s.mat("Berth · quay", "c2b7a0", grain=2.8)
EMERALD = s.neon("Spectrum · lagoon lights", "19ec82", 3.37)
ULTRA = s.neon("Spectrum · ultraviolet", "9631ff", 2.61)
STUCCO = s.mat("Edition · stone", "dbcfb3", grain=4.82)
WALNUT = s.mat("Edition · screens", "704c32", grain=2.3)
SEATS = s.mat("Yacht Club · woven fabric", "efe5cb", grain=16)


def hotel(v, lights):
    # The staggered ends step back on successive levels. A projecting
    # rectangular frame carries the roof terrace and penthouse at the top.
    pts = [s.pt(*p) for p in s.data["landmarks"]["1258744123"][:-1]]
    c = sum(pts, s.pt(0, 0)) / 4
    u = s.unit(pts[0] - pts[1])
    w = s.left(u)
    v.exclude(c, u, 104, 36)
    for k in range(5):
        z = 1.09 + k * 4.61
        length = 101 - k * k * 2.34
        mid = c - u * (0.5 * k * k * 2.03)
        s.box(mid + Z * (z - 0.38), length, 33.1, 0.75, STUCCO, u)
        s.box(mid + Z * (z - 0.226), length + 0.41, 33.16, 0.098, COVE, u)
        if k == 0:
            s.box(c - Z * 0.87, 101, 33, 3.1, FRAME, u)
        depth = 23 if k < 3 else 17.4
        s.box(mid - u * 2.11 + Z * (z + 2.06), length - 11.8, depth, 4.18, s.nightglass, u)
        for sign in (-1, 1):
            a = mid + w * sign * 16.27 + Z * z
            s.box(a + Z * 0.61, length - 0.36, 0.162, 1.24, GLASS, u)
            s.box(a + Z * 1.22, length - 0.24, 0.22, 0.088, ALLOY, u)
            n = ceil((length - 13) / 5.8)
            size = (length - 12) / n
            for j in range(n):
                x = mid + u * ((j + 0.5 - n / 2) * size - 2) + Z * z
                p = x + w * sign * depth * 0.5
                s.box(
                    p + Z * 1.94,
                    size - 0.5,
                    0.18,
                    3.44,
                    s.rooms[0 if k % 3 else 1] if (j + 2 * k) % 8 < 3 else GLASS,
                    u,
                )
                s.box(p + u * size * 0.47 + Z * 1.97, 0.284, 4.21, 4.09, STUCCO, u)
                if j % 3 == 0:
                    for m in range(8):
                        s.box(
                            p + w * sign * 0.43 + u * (m - 3.5) * 0.54 + Z * 2.03,
                            0.135,
                            0.29,
                            4.04,
                            WALNUT,
                            u,
                        )
                s.box(x + w * sign * 14.61 + Z * 0.45, 3.42, 1.33, 0.85, STUCCO, u)
                s.box(x + w * sign * 14.61 + Z * 0.97, 3.26, 1.25, 0.34, s.leaf[j % 5], u)
            s.box(a + Z * 2.18 + u * (-length * 0.5 + 1.02), 1.66, 0.74, 4.54, STUCCO, u)
            b = mid + u * sign * (length / 2 - 0.27) + Z * (z + 0.54)
            s.box(b, 0.19, 32.2, 1.08, GLASS, u)
            s.box(b + Z * 0.56, 0.23, 32.4, 0.086, ALLOY, u)
        if k in (2, 3):
            for j in range(18):
                s.box(
                    mid + u * (length / 2 - 7.21) + w * (j - 8.5) * 1.09 + Z * (z + 4.17),
                    12.71,
                    0.3,
                    0.41,
                    WALNUT,
                    u,
                )
    s.box(c - u * 16 + Z * 23.91, 64, 33.3, 0.91, STUCCO, u)
    for j in (-1, 1):
        s.box(c - u * 11 + w * 9.34 * j + Z * 25.64, 36.7, 0.23, 3.16, FRAME, u)
    a = c + u * 36.4
    for j in (-1, 1):
        s.box(a + w * j * 3 + Z * 11, 2.4, 1.73, 23.5, STUCCO, u)
        for d in (-1, 1):
            s.rod(
                a + u * 0.98 * d + w * 2.32 * j + Z * 18.9,
                a + u * 0.98 * d + w * 2.32 * j + Z * 26.51,
                0.14,
                FRAME,
                6,
            )
    for h in range(20, 27, 2):
        s.box(a + Z * h, 2.32, 5.24, 0.25, FRAME, u)
    s.flush("EDITION · terraces and pergola")
    for j in range(5):
        for sign in (-1, 1):
            lights.pool(c + u * (j - 2) * 22 + w * 20 * sign + Z * 9.1, 4.39, 26, (1, 0.65, 0.29), size=9)


def clubhouse(v, lights):
    c = s.pt(-553, -2210)
    u = s.az(1.555)
    w = s.left(u)
    v.exclude(c, u, 116, 46)
    for j in (-1, 0, 1):
        mid = c + u * j * 31 + w * (4 - j * j * 5.7)
        for k in range(2 + (j == 0)):
            z = k * 4.62
            a = rectangle(mid, u, 33.41, 29.4, 6.91)
            b = rectangle(mid, u, 31.84, 28.27, 6.43)
            if k == 0:
                shell(a, -3.9, 4.28, WALL)
            shell(rectangle(mid, u, 30, 20.64, 5.34), z + 0.34, 4.28, s.nightglass)
            band(b, z + 0.31, 1.28, GLASS)
            band(b, z + 1.52, 0.077, ALLOY)
            shell(a, z + 4.42, 0.58, SEATS)
            band(a, z + 4.36, 0.102, COVE)
            for sign in (-1, 1):
                for p in range(-4, 5):
                    q = mid + u * p * 3.16 + w * sign * 11.53 + Z * (z + 2.32)
                    s.box(q, 0.146, 1.7, 4.63, SEATS, u)
                    s.box(
                        q + u * 1.5 - w * sign * 1.20,
                        2.76,
                        0.18,
                        3.47,
                        s.rooms[(p + 3) % 3] if p % 3 else GLASS,
                        u,
                    )
        lights.pool(mid + Z * 17.7, 4.95, 46, (1, 0.8, 0.58), size=20)
    s.flush("Yacht Club · harbour terraces")


def basin(v, lights):
    centre = s.pt(-105, 205, 0.067)
    u = s.unit(s.pt(0.39, 0.924))
    w = s.left(u)
    for i, ch in enumerate("SAUDIA"):
        p = centre + u * (i - 2.5) * 22.3
        s.box(p - Z * 0.62, 20.64, 21.7, 1.16, s.black, u)
        ob = s.label(ch, p, u, 24, s.pearl)
        ob.rotation_euler = s.Matrix([u, w, Z]).transposed().to_euler()
    s.flush("Floating sign · lagoon pontoons")
    points = [s.pt(*x, 0.276) for x in s.data["lagoon"]]
    for j, (p, q) in enumerate(s.ring(points)):
        if (q - p).length < 0.08:
            continue
        s.span(p - Z * 1.67, q - Z * 1.67, 1.36, 3.49, WALL)
        s.span(p + Z * 0.157, q + Z * 0.157, 1.51, 0.18, ALLOY)
        s.rod(p + Z * 0.29, p + Z * 0.499, 0.216, EMERALD, 7)
        if j % 4 == 0:
            s.rod(p + Z * 0.246, q + Z * 0.246, 0.067, EMERALD, 5)
        if j % 11 == 0:
            lights.pool(p + Z * 1.77, 3.63, 16, (0.023, 0.99, 0.32), size=4)
    s.flush("Lagoon · green edge lights")


def shore(v, lights):
    # The coloured ribbon along the open sea ends at the marina breakwater.
    mosque = s.pt(*s.data["mosques"]["539501874"])
    for outline in s.data["quays"]:
        for j, (a, b) in enumerate(zip(outline, outline[1:])):
            p, q = s.pt(*a, 0.22), s.pt(*b, 0.22)
            if (p - q).length < 0.09 or min((p - mosque).length, (q - mosque).length) < 24:
                continue
            s.span(p - Z * 1.65, q - Z * 1.65, 1.21, 3.36, WALL)
            s.span(p, q, 1.42, 0.22, ALLOY)
            hue = ULTRA if 1830 > p.y > -612 else COVE
            s.rod(p + Z * 0.16, q + Z * 0.16, 0.079, hue)
            if j % 2 == 0:
                s.rod(p, p + Z * 0.86, 0.086, FRAME, 5)
                s.rod(p + Z * 0.86, p + Z * 1.11, 0.102, hue, 6)
            if j % 10 == 0:
                color = (0.51, 0.064, 1) if 1830 > p.y > -612 else (0.88, 0.71, 0.55)
                lights.pool(p + Z * 2.1, 4.47, 23, color, size=9)
    s.flush("Promenade · Red Sea seawall")
    pontoons(WALL, RUBBER)
    boats("Jeddah")


def build(v, lights):
    s.group("09   /   Old Corniche, lagoon and yacht basin")
    shore(v, lights)
    basin(v, lights)
    hotel(v, lights)
    clubhouse(v, lights)
    mosques(v, lights)
