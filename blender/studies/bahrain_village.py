"""The vending area west of the main stand and the two temporary domes."""

from math import cos, pi, sin, tau

import studio as s
from bahrain_paddock import U, V, q
from bahrain_tower import (
    COOL,
    DARK,
    FABRIC,
    IVORY,
    SILVER,
    TINT,
    WHITE,
    tent,
)
from trackside import Z, footing

SKY = s.neon("Spectrum · light wheel", "bcdeff", 2.38)
ROSE = s.neon("Spectrum · fair", "fa254c", 3.1)
GILT = s.mat("Wheel · satin gold", "d3b16d", 0.37, 0.44)


def wheel(v, lights):
    """Seasonal white-and-gold portable wheel with open lattice and level pods."""
    c = s.pt(-109, 104)
    u = s.unit(s.pt(0.98, -0.18))
    w = s.left(u)
    radius = 17.75
    seats = 30
    c.z = v.floor(c) + 20.66
    v.exclude(c, u, 39.86, 17)
    s.scene["wheel"] = [c.x, c.z, -c.y, w.x, w.z, -w.y]
    feet = []
    for d in (-1, 1):
        tip = c + w * d * 2.17
        for sign in (-1, 1):
            a = c + u * sign * 7.04 + w * d * 5.83
            a.z = v.floor(a) - 0.18
            feet.append(a)
            s.box(a + Z * 0.58, 2.64, 2.34, 1.5, WHITE, u)
            for j in range(19):
                p = a.lerp(tip, j / 19)
                b = a.lerp(tip, (j + 1) / 19)
                s.rod(p, b, 0.414, GILT if j % 2 else IVORY, 8)
            s.rod(a + u * sign * 0.433, tip + u * sign * 0.433, 0.088, SKY, 6)
        for r, depth, m in [(1.67, 2.83, WHITE), (1.46, 2.92, SKY), (1.26, 3.11, GILT), (0.64, 3.34, COOL)]:
            s.rod(tip, c + w * d * depth, r, m, 26)
    s.rod(c - w * 2.71, c + w * 2.71, 0.93, SILVER, 18)
    s.box(c - Z * 20.22, 18.6, 11.68, 1.47, IVORY, u)
    for sign in (-1, 1):
        s.box(c - Z * 19.23 + w * sign * 5.11, 14.31, 0.28, 0.89, GILT, u)
    footing(s.flush("Vending area · striped A-frames and boarding deck"), "Ferris wheel piers", feet)

    def at(j, y, r=radius):
        t = j * tau / seats
        return c + (u * cos(t) + Z * sin(t)) * r + w * y

    for j in range(seats):
        for d in (-1, 1):
            a, b = at(j, d * 1.49), at(j + 1, d * 1.49)
            s.rod(a, b, 0.115, IVORY, 6)
            s.rod(at(j, d * 1.61), at(j + 1, d * 1.61), 0.065, SKY, 5)
            s.rod(at(j, d * 1.31, 15.86), at(j + 1, d * 1.31, 15.86), 0.091, SILVER, 5)
            s.rod(a, at(j + 1, d * 1.31, 15.86), 0.047, WHITE, 5)
            s.rod(c + w * d * 1.39, a, 0.099, IVORY, 6)
            s.rod(at(j, d * 1.59, 2.12), at(j, d * 1.59, 15.86), 0.071, SKY, 5)
            s.rod(at(j, d * 1.13, 5.2), at(j + 1, d * 1.34, 14.67), 0.034, SILVER, 4)
            s.rod(at(j, d * 1.11), at(j, d * 1.62), 0.197, GILT, 9)
        s.rod(at(j, -1.31, 15.86), at(j, 1.31, 15.86), 0.073, WHITE, 5)
    s.flush("WheelRim · twin lattice and radial LEDs")
    for j in range(seats):
        p = at(j, 0)
        # The exported bounding-box centre is the bearing. Symmetric roof
        # and floor extents keep the pivot on the two moving stub axles.
        s.rod(p - Z * 1.03, p - Z * 0.45, 1.09, WHITE, 8, 1.16)
        s.rod(p - Z * 0.46, p + Z * 0.76, 1.12, TINT, 8)
        s.rod(p + Z * 0.76, p + Z * 1.03, 1.22, IVORY, 8, 0.95)
        s.rod(p - Z * 0.86, p - Z * 0.73, 1.16, SKY if j % 2 else ROSE, 8)
        for k in range(8):
            a = p + s.az(k * tau / 8) * 1.111
            s.rod(a - Z * 0.51, a + Z * 0.81, 0.051, GILT, 5)
        s.flush("WheelPod · white gondola")
    for sign in [-1, 1]:
        lights.pool(c + w * sign * 7.1 - Z * 12, 4.91, 28, (0.61, 0.78, 1), size=12)


def dome(v, lights, c, r):
    """A faceted membrane over a triangulated hemispheric lattice."""
    v.exclude(c, s.X, 2 * r + 2, 2 * r + 2)
    c.z = v.floor(c) + 0.47
    ring = 48
    arcs = 12

    def point(i, j):
        pitch = j * pi / (2 * arcs)
        return c + r * (s.az((i + 0.5 * (j % 2)) * tau / ring) * cos(pitch) + Z * 0.885 * sin(pitch))

    anchors = []
    for i in range(ring):
        p = point(i, 0)
        foot = p.copy()
        foot.z = v.floor(p) - 0.27
        anchors.append(foot)
    s.solid(anchors, [point(i, 0) for i in range(ring)], IVORY)
    footing(s.flush("Dome · draped plinth"), "Dome foundations", anchors)
    for i in range(ring):
        for j in range(arcs):
            a, b = point(i, j), point(i + 1, j)
            d, e = point(i, j + 1), point(i + 1, j + 1)
            if j % 2:
                s.poly([a, b, e], FABRIC)
                if j < arcs - 1:
                    s.poly([a, e, d], FABRIC)
                s.rod(a, e, 0.023, WHITE, 4)
            else:
                s.poly([a, b, d], FABRIC)
                s.poly([b, e, d], FABRIC)
                s.rod(b, d, 0.023, WHITE, 4)
            s.rod(a, b, 0.024, IVORY, 4)
            s.rod(a, d, 0.021, WHITE, 4)
        if i % 6 == 0:
            a = c + s.az(i * tau / ring) * (r + 1)
            a.z = v.floor(a)
            s.box(a + Z * 0.13, 0.49, 0.52, 0.45, DARK)
            s.box(a + Z * 0.36, 0.46, 0.48, 0.074, COOL)
            lights.pool(a + Z * 1.15, 3.9, r * 0.88, (1, 0.898, 0.782), size=3.7)
    s.flush("The Dome · porcelain gore lattice")
    doors = c - V * (r - 0.4)
    s.box(doors + Z * 2.42, 9.21, 2.56, 4.87, TINT, U)
    for x in (-4, -2, 0, 2, 4):
        s.box(doors + Z * 2.43 + U * x - V * 1.34, 0.131, 0.22, 4.9, WHITE, U)
    s.box(doors + Z * 4.97 - V * 1.16, 10.24, 4.04, 0.23, IVORY, U)
    v.graphics.panel(doors - V * 1.47 + Z * 4.05, U, 8.73, 1.52, "event")
    s.flush("Dome · glazed entrance")


def village(v, lights):
    # The onboard passes the larger of the two domes first.
    s.group("06   /   Vending area and hospitality")
    dome(v, lights, s.pt(-85.46, 362.1), 24.7)
    dome(v, lights, s.pt(-66.31, 313.72), 13.19)
    for x, y in [(-81, 396), (-70, 396), (-113, 329), (-102, 329), (-97, 309), (-90, 299), (-80, 290)]:
        p = s.pt(x, y)
        p.z = v.floor(p)
        v.tent(p, 7.33, 7.29, V)
    s.flush("Dome · gate tents")
    wheel(v, lights)
    # Shops, bag checks and hospitality kiosks behind the main stand.
    for y in (-77, -128):
        for k in range(-44, 374, 10):
            p = q(k, y)
            if v.occupied(p, 6.74):
                continue
            p.z = v.floor(p)
            v.tent(p, 9.83, 9.91, U, height=3.29)
            for sign in (-1, 1):
                b = p + V * sign * 4.92
                s.box(b + Z * 1.43, 8.34, 0.22, 2.54, TINT, U)
                s.box(b + Z * 2.68, 9.57, 0.23, 0.17, ROSE if k % 30 == 6 else SKY, U)
            if k % 40 == 36:
                lights.pool(p + Z * 6.81, 3.63, 26, (1, 0.65, 0.38), size=15)
        s.flush("BIC · vending street")
    for x, y in [(-102, -202), (-105, -146), (-105, -92)]:
        c = s.pt(x, y)
        c.z = v.floor(c)
        v.exclude(c, U, 30.6, 22.82)
        for side in (-1, 1):
            for d in (-1, 1):
                p = c + U * side * 14.84 + V * d * 10.86
                s.rod(p - Z * 1.61, p + Z * 7.58, 0.18, IVORY, 7)
        tent(c + Z * 7.61, U, 29.75, 21.77, 4.83)
        s.box(c + Z * 0.42, 19.8, 9.36, 1.69, DARK, U)
        s.box(c + Z * 4.39 + V * 4.1, 16.63, 0.46, 6.24, TINT, U)
        v.graphics.panel(c + Z * 4.39 + V * 3.87, U, 16.43, 5.96, "event")
        lights.pool(c + Z * 6.35, 7.17, 24, (0.2, 0.47, 1))
        s.flush("BIC · entertainment stage")
