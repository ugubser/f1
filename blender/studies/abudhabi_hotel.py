"""The two hotel wings, luminous steel-and-glass grid and glazed track bridge."""

from math import ceil, cos, sin

import abudhabi_shell as shell
import studio as s
from trackside import Z

ALLOY = s.mat("Hotel · brushed aluminium", "cecdd4", 0.28, 0.54)
SNOW = s.mat("Hotel · white composite", "e3e5e2", 0.39, 0.2)
GRAPHITE = s.mat("Hotel · anodised", "28293b", 0.46, 0.5)
TINT = s.mat("Glazing · W", "354166", 0.13, 0.57)
WATER = s.neon("Spectrum · plunge pool", "13bdbd", 0.75)
EDGE = s.neon("Spectrum · W LED", "e6eeff", 1.31)
BLUE = s.neon("Spectrum · W bar", "3437ff", 1.61)
FROST = [
    s.neon(f"Gridshell {j}", c, 1.37)
    for j, c in enumerate(["4245d8", "9168e5", "724ae1", "4e77de", "79a0fb", "617ddd", "6864ec", "5346c9"])
]


def shell_wing(east):
    nodes = {
        (i, j): s.pt(*shell.point(east, i, j))
        for j in range(shell.UP + 1)
        for i in range(j % 2, shell.AROUND, 2)
    }
    name = "Marina" if east else "Main"
    bars = set()
    for face in shell.panels():
        verts = [nodes[k] for k in face]
        center = sum(verts, s.V((0, 0, 0))) / len(verts)
        for a, b in s.ring(face):
            bars.add(tuple(sorted((a, b))))
        # Narrow open joints between individually tilted diamond panes.
        # A slower colour wave runs across these tints in the native view.
        col = (sin(0.055 * center.x - 0.08 * center.z) + cos(0.07 * center.y) + 2) * 1.58
        shade = round(col + s.uniform(-0.66, 0.66)) % len(FROST)
        s.poly([center.lerp(p, 0.83) for p in verts], FROST[shade])
    s.flush(f"{name} · fritted glass diamonds")
    for a, b in sorted(bars):
        rim = a[1] == b[1]
        if east and rim and a[1] == 0 and b[0] <= 4 * shell.BAY:
            continue
        s.rod(nodes[a], nodes[b], 0.19 if rim else 0.079, ALLOY, 5 if rim else 4)
    for (i, j), p in nodes.items():
        if j == 0 or (i + 5 * j) % 6 == 0:
            s.rod(p - Z * 0.112, p + Z * 0.115, 0.144, EDGE if (i + 3 * j) % 8 == 0 else GRAPHITE, 5)
    s.flush(f"{name} · steel lattice and node lights")
    # Radial struts run from the lower edge back to the load-bearing wings.
    center = s.pt(141, 273) if east else s.pt(23, 292)
    for i in range(36, shell.AROUND - 2, 6):
        p = nodes[i, 0]
        end = p.lerp(center, 0.33)
        end.z = 9.1
        if abs(end.x - 107) < 11:
            continue
        for j in (-2, 2):
            s.rod(end, nodes[(i + j) % shell.AROUND, 0], 0.148, SNOW, 6)
    s.flush(f"{name} · branching ribs")


def outline(key):
    pts = [s.pt(*xy) for xy in s.data["landmarks"][str(key)][:-1]]
    if sum(a.cross(b).z for a, b in s.ring(pts)) < 0:
        pts.reverse()
    return pts


def ring_form(pts, origin, z, scale=1.0):
    return [origin.lerp(p, scale) + Z * z for p in pts]


def floor_glass(ring, h, index):
    for a, b in s.ring(ring):
        n = max(1, ceil((b - a).length / 4.24))
        for j in range(n):
            x, y = a.lerp(b, j / n), a.lerp(b, (j + 1) / n)
            panel = TINT if s.rng.random() < 0.67 else s.choice(s.rooms)
            s.poly([x, y, y + Z * h, x + Z * h], panel)
            s.rod(x, x + Z * h, 0.068, ALLOY, 4)
            if panel != TINT or index < 3:
                s.rod(x + Z * 1.1, y + Z * 1.1, 0.04, GRAPHITE, 4)


def wing(east):
    name, key, c, u, height = (
        ("Marina", 520940413, s.pt(140.76, 273.36), s.unit(s.pt(0.123, 1)), 46.77)
        if east
        else ("Main", 1228229328, s.pt(24.8, 292.28), s.unit(s.pt(1, -0.14)), 44.6)
    )
    pts = outline(key)

    def core(z, scale):
        return ring_form(pts, c, z, scale)

    s.solid(core(-3, 0.86), core(5.38, 0.91), TINT)
    s.solid(core(5.38, 0.95), core(6.1, 1), SNOW)
    s.solid(core(6.1, 0.88), core(9.1, 0.88), s.nightglass)
    for j in range(11):
        z = 9.1 + j * (height - 9.1) / 11
        step = (height - 9.1) / 11
        scale = 1.0 - 0.0041 * max(0, j - 6) ** 2
        edge = core(z, scale)
        s.solid(edge, core(z + 0.39, scale), SNOW)
        floor_glass(core(z + 0.33, scale - 0.055), step - 0.33, j)
        for a, b in s.ring(edge):
            s.rod(a + Z * 1.37, b + Z * 1.37, 0.045, ALLOY, 4)
            if j % 3 == 0:
                s.rod(a + Z * 0.13, b + Z * 0.13, 0.039, EDGE, 4)
    s.solid(core(height, 0.943), core(height + 0.49, 0.943), ALLOY, s.cedar)
    s.flush(f"{name} · balcony ribbons and suites")
    # The open central slot looks down onto the roof terrace and pool.
    v = s.left(u)
    p = c + Z * (height + 0.54)
    s.ellipse(p, 30.4, 7.3, SNOW, 60, u)
    s.ellipse(p + Z * 0.065, 29.64, 6.65, WATER, 60, u)
    for j in range(14):
        for side in (-1, 1):
            q = p + u * (j - 6.5) * 3.96 + v * side * 8.09
            s.box(q + Z * 0.31, 1.93, 0.87, 0.31, SNOW, v)
            s.box(q + Z * 0.53 + v * 0.72 * side, 0.54, 0.84, 0.21, s.cedar, v)
    s.flush(f"{name} · infinity deck")


def bridge():
    pts = outline(1387292013)
    center = s.pt(108, 278)
    # Multilevel lounge suspended over the narrow stretch. Curved
    # cladding, recessed glazing and a blue soffit above the camera.
    for a, b, d, e, m in [
        (9.02, 9.74, 0.76, 0.9, GRAPHITE),
        (9.74, 10.61, 0.9, 1, SNOW),
        (10.61, 10.75, 1, 1, BLUE),
        (10.75, 14.87, 0.97, 1, TINT),
        (14.87, 15.33, 1, 1, GRAPHITE),
        (15.33, 18.44, 1, 0.94, TINT),
        (18.44, 19.46, 0.95, 0.86, SNOW),
    ]:
        s.solid(ring_form(pts, center, a, d), ring_form(pts, center, b, e), m)
    for j in range(20):
        x = 88.8 + j * 2
        s.box(s.pt(x, 278 - 0.213 * (x - 108), 9.43), 0.19, 24, 0.29, GRAPHITE, s.unit(s.pt(1, -0.213)))
        for side in (-1, 1):
            y = 278 + side * 9.34 - 0.213 * (x - 108)
            s.box(s.pt(x, y, 9), 1.81, 0.13, 0.105, BLUE if j % 4 else EDGE, s.unit(s.pt(1, -0.213)))
    for a, b in s.ring(ring_form(pts, center, 10.77, 1)):
        count = max(1, ceil((b - a).length / 2.74))
        for j in range(count):
            p = a.lerp(b, j / count)
            s.rod(p, p + Z * 7.59, 0.083, ALLOY, 4)
        s.rod(a + Z * 4.36, b + Z * 4.36, 0.1, EDGE, 5)
    s.flush("T13–14 · track bridge")


def build(v, lights):
    s.group("05   /   Yas Island hotel")
    v.exclude(s.pt(21, 291), s.unit(s.pt(1, -0.14)), 149, 64)
    v.exclude(s.pt(141, 274), s.unit(s.pt(0.124, 1)), 154, 50)
    p = outline(1387292014)
    s.solid([x - Z * 2 for x in p], [x + Z * 6.08 for x in p], s.ivory, SNOW)
    s.flush("Hotel · podium")
    for east in (False, True):
        wing(east)
        shell_wing(east)
    bridge()
    s.label("W", s.pt(87, 314, 8.81), s.unit(s.pt(1, -0.22)), 6.04, EDGE)
    for p in [
        s.pt(-15, 330, 19),
        s.pt(80, 320, 22),
        s.pt(139, 358, 23),
        s.pt(176, 267, 26),
        s.pt(126, 212, 18),
        s.pt(63, 240, 21),
    ]:
        lights.pool(p, 15.72, 69, (0.269, 0.267, 1), size=23)
    for k in (4458, 4483, 4507):
        lights.pool(v.road.at(k, 0, 6.44), 2.24, 18.1, (0.584, 0.692, 1), size=9)
