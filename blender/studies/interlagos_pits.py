"""Interlagos · two parallel workshop ranges under the tensile paddock roof."""

from math import pi, sin, sqrt

import studio as s
from trackside import Z, footing
from workshop import Pit, pit_fences

# Along the fast lane and left towards the park. Use the level garage
# terrace in the point cloud, independent of the climb on the start grid.
U = s.unit(s.pt(0.24645, 0.96916))
V = s.left(U)
ORIGIN = s.pt(6.38, -32.87, 40.81)
PITCH = 279 / 25
STEEL = s.mat("Clube · steel", "cdd3d7", 0.34, 0.37)
SHELL = s.mat("Membrane · warm white", "f6f3e9", 0.63)
TAR = s.mat("Clube · anthracite", "21242b")
INDIGO = s.mat("Clube · façade", "23304a")
BONE = s.mat("Clube · precast", "c2bfb6", grain=4)
TILE = s.mat("Clube · roof", "68696f", grain=5)
PANEL = s.mat("Clube · solar cell", "233048", 0.19, 0.41)
GLASS = [s.mat("Clube · suite", c, 0.16, 0.58) for c in ("46576b", "2b3443", "353e46", "526379")]
FERN = s.mat("Pit markings", "008750")
LAMP = s.mat("Pit signal · green", "4af875", glow=1.35)


def pt(x, y=0, z=0):
    return ORIGIN + U * x + V * y + Z * z


def box(x, y, z, w, d, h, material):
    s.box(pt(x, y, z), w, d, h, material, U)


def door(j):
    # FIA 00, two per team with a passage before Alpine, then Pirelli.
    return 9.74 + PITCH * (j + 0.5 + (j > 10))


def workshops(v, pit):
    for team in range(10):
        x = door(team * 2 + 1) + PITCH * 0.5
        pit.garage(team, pt(x, 10.83), U, 2 * PITCH, reach=5.57)
        k, _ = s.nearest(pt(x))
        pit.desk(team, v.road.roadside(k, -1, 0.34), s.heading(k), 2.28)
    for j in range(24):
        x = door(j)
        if j == 0 or j >= 21:
            box(x, 15.33, 1.6, PITCH, 9, 5.8, TAR)
            for t in range(13):
                box(x, 10.71, 0.128 + 0.259 * t, PITCH - 0.94, 0.27, 0.22, STEEL)
            if j:
                v.graphics.panel(pt(x, 10.56, 3.82), U, 6.5, 0.91, "tyre")
            else:
                s.label("FIA", pt(x, 10.5, 3.82), U, 0.86)
        jamb = x - PITCH * 0.5
        box(jamb, 10.45, 1.87, 0.56, 1.18, 5.2, BONE)
        box(jamb, 9.81, 3.28, 0.68, 0.28, 1.05, INDIGO)
        a, b = U * 0.302, Z * 0.484
        p = pt(jamb, 9.656, 3.28)
        v.graphics.quad([p - a - b, p + a - b, p + a + b, p - a + b], "number", j / 24, (j + 1) / 24)
        for shift, paint in ((0, s.white), (0.31, FERN)):
            box(jamb + shift, 7.48, 0.037, 0.13, 4.38, 0.017, paint)
        box(x, 24, 1.61, PITCH, 10.5, 5.7, BONE)
        box(x, 29.32, 2.22, 8.3, 0.33, 4.31, TILE)
        box(x, 29.58, 3.68, 8.18, 0.12, 0.96, STEEL)
    box(9.74 + PITCH * 11.5, 19, -0.45, PITCH, 21.2, 0.9, BONE)
    box(149.25, 20.06, 4.65, 279, 20.41, 0.76, BONE)
    s.flush("Boxes 00–23 · numbered bays and passage")


def canopy(v):
    """Paired saddle membranes with a curved trellis at each forward neck."""
    v.exclude(pt(149, 31.1), U, 281, 47)
    box(149.25, 16.8, 4.9, 279.16, 25.66, 0.76, INDIGO)
    box(149.25, 19.1, 5.24, 279.12, 30.46, 0.18, BONE)
    s.flush("Paddock Club · deck")["support_layer"] = "suites"
    for j in range(25):
        a = 9.74 + PITCH * j
        x = a + PITCH * 0.5
        for y, h in [(4.56, 1.12), (27.04, 0.91)]:
            box(x, y, 5.33 + h, PITCH, 0.091, 0.087, STEEL)
            for k in range(6):
                box(a + k * PITCH / 6, y, 5.88, 0.052, 0.063, 1.11, STEEL)
        box(x, 3.88, 4.96, PITCH, 0.23, 0.88, INDIGO)
        v.graphics.panel(pt(x, 3.752, 4.96), U, PITCH - 0.032, 0.849, "phone", 2)
        for y, alpha in [(5.15, 0.96), (6.37, 0.83), (8.1, 0.76)]:
            v.crowd.row(pt(x, y, 5.33), U, PITCH - 0.34, alpha, True, "suites")
        for k in range(5):
            xx = a + (k + 0.5) * PITCH / 5
            box(xx, 11.86, 7.66, 2.21, 0.13, 4.67, GLASS[(k + j) % 4])
            box(xx + 1.09, 11.72, 7.69, 0.116, 0.21, 4.69, STEEL)
        for y in [12.2, 24.21]:
            box(a, y, 7.44, 0.28, 0.35, 5.73, BONE)
        if j in (3, 11, 21):
            box(x, 5.56, 8.33, 5.49, 0.39, 3.36, TAR)
            v.graphics.panel(pt(x, 5.343, 8.33), U, 5.28, 3.15, "video")

        # Front edge sweeps down into a shared column. The fabric rises
        # again at the rear, where a much wider tent covers the suites.
        def sail(t, b, a=a):
            ridge = sin(pi * t)
            height = 10.22 + 1.52 * ridge - 0.64 * b + 0.83 * sin(pi * b)
            return pt(a + t * PITCH, 3.53 + b * 11.2 - 0.52 * ridge, height)

        for i in range(12):
            t, u = i / 12, (i + 1) / 12
            for k in range(4):
                f, g = k / 4, (k + 1) / 4
                s.poly([sail(t, f), sail(u, f), sail(u, g), sail(t, g)], SHELL)
            p, q = sail(t, 0), sail(u, 0)
            s.rod(p, q, 0.077, STEEL, 6)
            s.poly([p - Z * 0.31, q - Z * 0.31, q, p], SHELL)
        for side in [-1, 1]:
            low = pt(a, 5.18, 7.77)
            for k in range(8):
                t = k / 8
                tip = pt(a + side * 3.82 * t**2, 5.18 - 1.91 * t, 7.77 + 3.52 * sqrt(t))
                if k:
                    s.poly([low, tip, pt(a, 4.21, 10.74)], SHELL)
                    s.rod(low, tip, 0.086, STEEL, 5)
                low = tip
        s.rod(pt(a, 5.18, 5.2), pt(a, 4.48, 10.95), 0.143, SHELL, 10)
        mast = pt(a, 6.69, 14.56)
        s.rod(pt(a, 6.69, 5.3), mast, 0.087, STEEL, 6)
        s.rod(mast, sail(0, 0), 0.035, STEEL, 4)
        s.rod(mast, sail(0.5, 0.28), 0.041, STEEL, 4)
        s.rod(mast, sail(0.5, 0.86), 0.041, STEEL, 4)
    # Rectangular fabric sails with high corners on the paddock side.
    for i in range(10):
        x = 9.74 + 27.9 * i

        def surface(a, b, x=x):
            h = 12.14 + 0.91 * (a - 0.52) ** 2 * 4 + 1.4 * (b - 0.45) ** 2 * 4 - b * 2.91
            return pt(x + 27.9 * a, 10.25 + 22.5 * b, h)

        for j in range(8):
            p, q = j / 8, (j + 1) / 8
            for k in range(6):
                f, g = k / 6, (k + 1) / 6
                s.poly([surface(p, f), surface(q, f), surface(q, g), surface(p, g)], SHELL)
            s.rod(surface(p, 1), surface(q, 1), 0.095, STEEL, 6)
        for a in [0, 1]:
            top = surface(a, 1)
            s.rod(pt(x + 27.9 * a, 28.34, 5.28), top, 0.24, BONE)
            s.rod(surface(a, 0), top, 0.08, STEEL, 6)
        s.rod(pt(x + 13.95, 22, 5.27), surface(0.5, 0.5), 0.24, BONE)
    s.flush("Paddock Club · scalloped canopy and sail stays")


def paddock(v):
    """Second garage row, glazed control rooms and photovoltaic end walls."""
    box(141, 44.9, -1.66, 295.5, 17.9, 12.11, BONE)
    box(141, 44.9, 4.3, 296.2, 18.1, 0.38, SHELL)
    for j in range(32):
        x = -1.78 + j * 9.2
        for d in [-1, 1]:
            box(x, 44.9 + d * 9.01, 1.84, 8.21, 0.16, 3.97, TILE)
            box(x, 44.9 + d * 9.11, 3.12, 7.97, 0.14, 0.72, STEEL)
            box(x, 44.9 + d * 9.21, 3.54, 7.9, 0.21, 0.082, TAR)
        if 4 <= j < 25:
            box(x, 44.9, 6.57, 9.2, 16.76, 4.3, BONE)
            for side in [-1, 1]:
                for k in range(4):
                    box(x + (k - 1.5) * 2.3, 44.9 + side * 8.45, 6.68, 2.12, 0.165, 3.52, GLASS[(k + j) % 4])
            box(x, 44.9, 8.8, 9.21, 17.9, 0.3, STEEL)
            if not j % 2:
                box(x, 46.2, 9.58, 5.1, 3.13, 1.32, TILE)
                for k in range(7):
                    box(x, 44.61, 9.1 + k * 0.14, 4.78, 0.18, 0.06, STEEL)
    # The dark face and blue stair flights are visible through both
    # parts of the S. Build down to the sloping retaining wall.
    box(286, 29.3, -0.54, 5.17, 47.4, 9.12, INDIGO)
    for j in range(26):
        y = 6.65 + j * 1.78
        a, b = pt(289.18, y, 3.96), pt(290.66, y, 1.35)
        for i in range(4):
            p, q = a.lerp(b, i / 4), a.lerp(b, (i + 1) / 4)
            s.poly([p, q, q + V * 1.72, p + V * 1.72], PANEL)
            s.rod(p, p + V * 1.77, 0.018, STEEL, 4)
        s.rod(a, b, 0.036, STEEL, 4)
    for j in range(24):
        box(291.62, 37.2 + 0.31 * j, -0.58 + 0.227 * j, 1.55, 0.34, 0.207, INDIGO)
    for x in [290.85, 292.41]:
        s.rod(pt(x, 37, 0.4), pt(x, 44.5, 5.86), 0.061, STEEL)
        s.rod(pt(x, 37, -0.7), pt(x, 44.5, 4.76), 0.16, INDIGO)
    box(-12, 22.9, -3.67, 42.85, 29.24, 16.36, INDIGO)
    for h in [5.08, 8.69, 12.3]:
        box(-12, 22, h - 0.32, 43.04, 31.24, 0.7, BONE)
        for k in range(16):
            box(-31.94 + k * 2.66, 9.58, h + 1.51, 2.56, 0.19, 3.07, GLASS[(k + 2) % 4])
        box(-12, 9.84, h + 1.53, 42.6, 0.29, 3.12, TAR)
        box(-12, 7.1, h + 0.98, 42.61, 0.078, 0.071, STEEL)
        for k in range(24):
            box(-33 + k * 1.78, 7.1, h + 0.5, 0.049, 0.049, 1.02, STEEL)
    box(-12, 21.1, 15.62, 43.13, 31.51, 0.54, STEEL)
    box(-12, 6.18, 13.04, 20.24, 0.31, 4.81, TAR)
    v.graphics.panel(pt(-12, 5.99, 13.04), U, 19.95, 4.65, "city")
    for i in range(4):
        p = pt(-31 + i * 7.84, 15, 15.84)
        s.rod(p, p + Z * (3.2 + i * 0.72), 0.064, STEEL)
    s.flush("Control · cross passages, workshops and media")
    v.exclude(pt(-12, 22), U, 45, 34)
    v.exclude(pt(141, 44.9), U, 297, 20)


def barriers(v, lane):
    incoming = [lane(j, -max(4.96, 10.32 - 0.09 * j, 0.31 * (j - 325))) for j in range(348)]
    exit_lane = [lane(j, -max(4.71, 0.28 * (703 - j), 0.29 * (j - 1273))) for j in range(671, 1297)]
    pit_fences(v, [(incoming, "sea"), (exit_lane, "phone")])
    # Close the parapet over the retaining wall at Ferradura. The outer
    # edge of the service road is almost ten metres above the infield.
    for j in range(74, 344):
        s.poly(
            [
                lane(j, -3.14, -0.012),
                lane(j + 1, -3.14, -0.012),
                incoming[j + 1] - Z * 0.029,
                incoming[j] - Z * 0.029,
            ],
            v.road.pavement,
        )
    s.flush("Pit entry · parapet shoulder")
    for j in [353, 679]:
        p = lane(j, -4.24)
        base = p.copy()
        base.z = v.floor(p) - 0.138
        s.rod(base, p + Z * 3.61, 0.087, STEEL, 7)
        s.box(p + Z * 2.41, 0.48, 0.92, 1.76, TAR, U)
        for k in range(2):
            c = p - U * 0.264 + Z * (2.14 + 0.57 * k)
            s.rod(c, c - U * 0.184, 0.243, LAMP if k == 0 else s.black, 10)
        v.graphics.panel(p - U * 0.289 + Z * 1.22, -V, 0.85, 0.73, "speed")
        footing(s.flush("Pit lane · speed post"), "speed limit posts", [base])


def build(v, lane):
    s.group("03   /   Autódromo · paddock")
    pit = Pit(v)
    workshops(v, pit)
    canopy(v)
    paddock(v)
    barriers(v, lane)
    return pit.staff
