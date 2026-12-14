"""Folded walkway at Central and the patterned gold gate over the home straight."""

from math import ceil, cos, sin
import studio as s
from jeddah_paddock import ALLOY, FRAME
from trackside import Z, footing

SAND = s.mat("Promenade · champagne perforated metal", "c89455", 0.37, 0.54)
LINER = s.mat("Promenade · smoke glass", "393031", 0.28, 0.45)
DIODE = s.neon("Spectrum · honeycomb", "ffc574", 3.4)


def stair(v, p, u):
    w = s.left(u)
    a = p + u * 2.55
    b = p + u * 15.9
    b.z = v.floor(b) - 0.12
    s.box(a - u * 1.59 - Z * 0.21, 3.39, 4.18, 0.48, ALLOY, u)
    n = 39
    for j in range(n):
        s.box(a.lerp(b, (j + 0.5) / n) - Z * 0.1, 0.362, 3.92, 0.237, s.steel, u)
    feet = []
    for d in (-1, 1):
        x = a + w * d * 1.92
        y = b + w * d * 1.92
        s.rod(x - Z * 0.41, y - Z * 0.39, 0.23, FRAME, 6)
        s.rod(x + Z * 1.06, y + Z * 1.06, 0.062, ALLOY, 6)
        for j in range(0, n + 1, 3):
            mark = x.lerp(y, j / n)
            s.rod(mark - Z * 0.18, mark + Z * 1.07, 0.058, ALLOY, 6)
        for j in (0.5, 1):
            mark = x.lerp(y, j)
            foot = mark.copy()
            foot.z = v.floor(foot) - 0.19
            feet.append(foot)
            s.rod(foot, mark, 0.134, s.steel, 6)
    v.exclude((a + b) * 0.5, u, 18, 5.2)
    footing(s.flush("Crossing · steps and handrails"), "bridge stairs", feet)


def pillars(v, path, u):
    feet = []
    for p in path:
        a = p.copy()
        a.z = v.floor(a) - 0.24
        feet.append(a)
        s.box(a + Z * 0.46, 3.78, 3.79, 1.08, s.concrete, u)
        s.rod(a, p, 1.14, s.concrete, 12, 1.41)
        s.box(p - Z * 0.79, 2.61, 4.98, 0.58, ALLOY, u)
        v.exclude(p, u, 6.5, 6.2)
    footing(s.flush("Crossing · foundations"), "bridge piers", feet)


def link(v, lights):
    """Articulated steel truss with folded, light-filtering side panels."""
    path = [s.pt(x, y, 7.89) for x, y in s.data["central_link"]]
    pillars(v, (path[0], path[2], path[-1]), s.X)
    for a, b in zip(path, path[1:]):
        u = s.unit(b - a)
        w = s.left(u)
        length = (b - a).length
        n = ceil(length / 2.48)
        v.exclude((a + b) / 2, u, length, 6.45)
        s.box((a + b) / 2 - Z * 0.31, length + 0.36, 5.41, 0.62, FRAME, u)
        s.box((a + b) / 2 - Z * 0.604, length + 0.2, 4.94, 0.164, ALLOY, u)
        for j in range(n):
            x = a.lerp(b, j / n)
            y = a.lerp(b, (j + 1) / n)
            for d in (-1, 1):
                outer = x + w * d * 2.67
                top = x + Z * 4.8
                s.rod(outer, outer + Z * 3.42, 0.118, FRAME, 6)
                s.rod(outer + Z * 3.42, top, 0.117, FRAME, 6)
                s.poly([outer + Z * 3.44, top, y + Z * 4.8, y + w * d * 2.67 + Z * 3.44][::-d], s.steel)
                s.panel(outer, y + w * d * 2.67, 3.41, s.steel)
                for k in range(6):

                    def fold(p, z):
                        return p + w * d * (2.706 + 0.19 * (z % 2)) + Z * (z * 0.566)

                    edge = x.lerp(y, 0.28 if k % 2 else 0.74)
                    s.poly(
                        [fold(x, k), fold(edge, k), fold(edge, k + 1), fold(x, k + 1)],
                        ALLOY if k % 2 else FRAME,
                    )
            s.rod(x - w * 2.6 - Z * 0.65, x + w * 2.6 - Z * 0.65, 0.097, s.steel, 5)
            if j % 3 == 0:
                s.box(x - Z * 0.72, 0.13, 4.59, 0.129, s.pearl, u)
        lights.pool((a + b) * 0.5 - Z * 1.06, 3.44, 17, size=8)
    s.flush("Central · dogleg across the two straights")
    for p in [path[0], path[2], path[-1]]:
        stair(v, p, -s.Y)


def gold(v, lights):
    """Paired perforated screens. The crests rise over the two landings."""
    r = v.road
    p = r.at(5786, 0, 7.14)
    u = r.right[5786]
    w = s.left(u)
    left = 44
    right = 53
    v.exclude(p + u * 4.5, u, left + right, 8.75)

    def q(x, side=0, h=0):
        return p + u * x + w * side + Z * h

    def crest(x):
        return 4.63 + 2.67 * (max(0, abs(x) - 7) / 45) ** 1.78 + 0.47 * cos(x / 11)

    s.box(q(4.5, 0, -0.26), 97.43, 6.65, 0.55, LINER, u)
    for d in (-1, 1):
        for i in range(-left, right):
            x = i + 0.5
            mid = 3.29 + 0.32 * sin(x / 15)
            s.poly(
                [q(a, mid * d, h) for a, h in [(i, 0), (i + 1, 0), (i + 1, crest(i + 1)), (i, crest(i))]][
                    ::-d
                ],
                LINER,
            )
            s.rod(q(i, mid * d, crest(i)), q(i + 1, mid * d, crest(i + 1)), 0.097, SAND, 6)
            # Alternating concave and convex facets, with a bright bead in
            # the top of every other diamond. Leave dark gaps between rows.
            for j in range(7):
                a = i + (j % 2) * 0.5
                height = crest(a) / 7
                y = (mid + 0.081) * d
                c = q(a, y + 0.181 * d, (j + 0.5) * height)
                points = [
                    q(a + dx, y, (j + 0.5 + dz) * height)
                    for dx, dz in ((-0.51, 0), (0, -0.501), (0.51, 0), (0, 0.501))
                ]
                for k, (one, two) in enumerate(s.ring(points)):
                    s.poly([one, two, c][::-d], SAND if k in (0, 2) else s.bronze)
                if (i + j) % 2 == 0:
                    s.box(c + w * d * 0.046, 0.19, 0.08, 0.154, DIODE, u)
            if i % 3 == 0:
                s.rod(q(i, 3.17 * d, 0), q(i, 3.17 * d, crest(i)), 0.153, s.steel, 6)
        s.box(q(4.5, 3.38 * d, -0.27), 97.46, 0.25, 0.15, DIODE, u)
    for x in range(-left, right, 3):
        s.box(q(x, 0, -0.6), 0.276, 6.53, 0.139, SAND, u)
        s.box(q(x, 0, -0.686), 0.131, 4.32, 0.075, s.pearl, u)
    s.flush("Lagoon · golden screen")
    pillars(v, [q(x) for x in (-43, -20, 18, 51)], u)
    stair(v, q(-42), w)
    stair(v, q(51), -w)
    for k in (-35, -19, 0, 17, 38):
        lights.pool(q(k, 0, -1), 4.31, 22, (1, 0.71, 0.31), size=8)


def build(v, lights):
    s.group("07   /   Pedestrian bridges")
    link(v, lights)
    gold(v, lights)
