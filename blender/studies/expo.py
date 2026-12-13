"""Landmarks built for Expo 67 on the two islands of Parc Jean-Drapeau."""

from itertools import pairwise
from math import cos, pi, sin
import bmesh
import studio as s
from trackside import Z, footing


def foot(v, p):
    return s.V((p.x, p.y, v.floor(p) - 0.14))


def biosphere(v):
    """Two open triangulated frames cut by the plaza, with the museum inside."""
    s.group("06   /   Île Sainte-Hélène")
    steel = s.mat("Dome · oxidised silver", "d1d6d4", 0.36, 0.47)
    grey = s.mat("Dome · inner lattice", "869594", 0.44, 0.51)
    base = s.pt(-638, -1367)
    plaza = v.floor(base) + 0.56
    center = base + Z * (plaza + 24)
    v.exclude(base, s.X, 76, 76)
    # Derive adjacent struts from the icosahedron rather than placing
    # a stack of disconnected hoops. Trim each leg to the local terrain.
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=5, radius=1)
    anchors = []
    for edge in b.edges:
        a, c = [x.co for x in edge.verts]
        for radius, mat, r in [(38, steel, 0.103), (36.4, grey, 0.062)]:
            p, q = sorted((center + a * radius, center + c * radius), key=lambda x: x.z)
            if q.z <= plaza:
                continue
            if p.z < plaza:
                p = p.lerp(q, (plaza - p.z) / (q.z - p.z))
                if radius == 38:
                    bottom = foot(v, p)
                    anchors.append(bottom)
                    s.rod(bottom, p + Z * 0.09, 0.132, s.concrete, 5)
            if (q - p).length > 0.03:
                s.rod(p, q, r, mat, 4)
    for vert in b.verts:
        p = center + vert.co * 38
        if p.z > plaza + 1.2:
            s.rod(p, center + vert.co * 36.4, 0.076, grey, 4)
    b.free()
    footing(s.flush("Biosphère · double geodesic lattice"), "Biosphère bases", anchors)
    s.rod(base + Z * (-3.5), base + Z * plaza, 30.25, s.concrete, 64)
    u = s.unit(s.pt(0.91, 0.42))
    w = s.left(u)
    for y, h, width, depth in [(-11, 7, 37, 11), (0, 15, 41, 12), (11, 27, 29, 9.3)]:
        p = base + w * y + Z * plaza
        s.box(p + Z * h * 0.5, width, depth, h, s.glasses[1], u)
        for j in range(1, 1 + int(h / 3)):
            s.box(p + Z * (j * 3), width + 0.62, depth + 0.39, 0.32, s.white, u)
        for j in range(-10, 11):
            s.box(p + u * (j * 0.05 * width) + Z * (h * 0.5), 0.15, depth + 0.21, h, s.chrome, u)
    s.flush("Environment museum")
    # Stone observation and water tower above the wooded slope.
    p = s.pt(-805, -1697)
    p.z = v.floor(p) - 0.5
    s.rod(p, p + Z * 26, 6.46, s.stone, 22, 4.31)
    s.rod(p + Z * 26, p + Z * 29, 4.64, s.rock, 22, 5.56)
    for j in range(14):
        u = s.az(2 * pi * j / 14)
        s.box(p + u * 4.91 + Z * 29.69, 1.24, 1.13, 2.14, s.stone, u)
    s.flush("Tour de Lévis")


def casino(v):
    """Raked screen of the former French pavilion and the glass Québec pavilion."""
    s.group("07   /   Casino de Montréal")
    p = s.pt(-195, -411)
    v.exclude(p, s.X, 127, 112)
    v.exclude(s.pt(-218, -312), s.X, 64, 89)
    frost = s.mat("Enamel fins", "eeeae8", 0.33, 0.27)
    side = s.mat("Fins · shadow", "a3a7b1", 0.35, 0.31)
    zinc = s.mat("Rooftop coping", "acb5bd", 0.41, 0.38)
    ocean = s.mat("Blue curtain wall", "354456", 0.26, 0.41)

    def outline(angle, r, h):
        return p + Z * h + s.pt(r * cos(angle), r * 0.889 * sin(angle))

    for h0, h1, r0, r1, mat in [
        (-4.7, 3.4, 36, 36, s.concrete),
        (3.4, 11, 32, 36, ocean),
        (11, 24, 35, 40.2, s.glass),
        (24, 40.3, 33, 33, s.glasses[1]),
    ]:
        a, b = [[outline(i * pi / 48, r, z) for i in range(96)] for z, r in ((h0, r0), (h1, r1))]
        s.solid(a[::-1], b[::-1], mat, zinc)
    for h, r in [(10.4, 37.1), (15.1, 38.7), (20.4, 40.15), (25, 41.7), (31, 33.9), (36.5, 33.9), (40.1, 34.55)]:
        for i in range(96):
            a, b = outline(i * pi / 48, r, h), outline((i + 1) * pi / 48, r, h)
            s.span(a, b, 0.82, 0.47, frost)
    s.flush("Former French pavilion · curved floors")
    for i in range(120):
        a = i * pi / 60
        radius = 42.85 + 1.9 * sin(a * 2)
        # The offset between the three rails gives the two rows of fins
        # their different inclinations along the face of the building.
        low = outline(a - 0.026, 34.5, 4.7)
        high = outline(a + 0.039, 33.86, 40.45)
        for q, e, m in [(low, outline(a, radius, 25), frost), (outline(a, radius, 25), high, side)]:
            shape = [q + s.pt(dx, dy) for dx, dy in [(0.41, 0), (0, 0.49), (-0.4, 0), (0, -0.49)]]
            s.solid(shape, [v - q + e for v in shape], m)
        s.rod(high - Z * 15.25, high, 0.226, frost, 4)
        if i % 3 == 0:
            s.rod(high, high + Z * 4.74, 0.056, s.chrome, 4)
            s.panel(high + Z * 3.57, high + s.X * 2.41 + Z * 3.31, 1.08, s.white if i % 2 else s.red)
    for x, y in [(35, -1), (-30, 13), (10, 31)]:
        a = p + s.pt(x, y)
        for i in range(7):
            z = 2 + i * 5.13
            s.box(a + Z * z, 11.1, 15, 4.81, s.glass)
            s.box(a + Z * (z + 2.39), 12, 16.02, 0.86, s.white)
    s.rod(p + Z * 40, p + Z * 59, 0.26, s.steel, 6)
    s.rod(p + Z * 40, p + Z * 42.45, 17.72, s.slate, 36)
    s.flush("Casino · slanting brise-soleil and flag poles")
    for x, y, h, w, d in [
        (-218, -308, 23, 45, 46),
        (-219, -361, 8.85, 14, 66),
        (-159, -401, 10.26, 44, 33),
        (-201, -450, 14.4, 55, 18),
    ]:
        p = s.pt(x, y)
        s.box(p + Z * (h * 0.5 - 2), w, d, h + 4, ocean)
        for sign in [-1, 1]:
            for i in range(1, int(w / 2.8)):
                s.box(p + s.pt(i * 2.8 - w * 0.5, d * sign * 0.5, h * 0.5), 0.128, 0.25, h, s.steel)
            for i in range(1, int(d / 2.8)):
                s.box(p + s.pt(sign * w * 0.5, i * 2.8 - d * 0.5, h * 0.5), 0.245, 0.131, h, s.steel)
        for i in range(round(h / 3.6)):
            s.box(p + Z * (h - i * 3.6), w + 0.5, d + 0.5, 0.22, zinc)
        s.box(p + Z * (h + 0.3), w + 0.9, d + 0.9, 0.44, s.white)
    for i in range(10):
        s.box(s.pt(-220, -467 + i * 4, 3.6), 4, 6, 7.2, s.concrete)
        s.box(s.pt(-220, -467 + i * 4, 7.6), 7, 6, 1.06, frost)
    s.flush("Pavillon du Québec and pedestrian galleries")


def build(v):
    bridges(v)
    biosphere(v)
    casino(v)


def bridges(v):
    from viaduct import crossing, truss

    s.group("05   /   Saint-Laurent")
    aqua = s.mat("Pont Jacques-Cartier · painted steel", "497469", 0.48, 0.26)
    # Jacques-Cartier. The cantilever above the main channel is west
    # of the island. Its lower east approach frames the hairpin.
    path = [
        (-2441, -2662, 19),
        (-2331, -2603, 27),
        (-2172, -2545, 33),
        (-2011, -2439, 40),
        (-1840, -2328, 46),
        (-1716, -2294, 50),
        (-1420, -2216, 50),
        (-1282, -2180, 45),
        (-1164, -2151, 40),
        (-1048, -2120, 35),
        (-950, -2100, 31),
        (-830, -2108, 28),
        (-722, -2122, 26),
        (-608, -2136, 24),
        (-490, -2150, 22),
        (-363, -2165, 21),
        (-239, -2180, 22),
        (-124, -2193, 23),
        (30, -2212, 23),
        (172, -2229, 19),
        (277, -2241, 10),
        (480, -2266, 1.8),
    ]
    viaduct = crossing(
        v, "Pont Jacques-Cartier", path, 23.1, depth=2.4, piers=range(1, len(path) - 1), lanes=5, rail=aqua
    )
    for i, (a, b) in enumerate(pairwise(viaduct)):
        if i in (4, 5, 6):
            continue
        truss(a - Z * 2.34, b - Z * 2.34, 18, lambda t: -6.52, aqua, spacing=10.5, thickness=0.32)
    for i in (4, 5, 6):

        def rise(t, i=i):
            x = (1 - t if i == 6 else t) if i != 5 else abs(2 * t - 1)
            return 11 + 38 * x**2

        truss(viaduct[i], viaduct[i + 1], 22, rise, aqua, thickness=0.53)
    u = s.unit(viaduct[6] - viaduct[5])
    for i in (5, 6):
        for d in (-1, 1):
            p = viaduct[i] + s.left(u) * d * 11 + Z * 49
            s.rod(p, p + Z * 4.6, 1.42, aqua, 6, 0.09)
    s.flush("Steel cantilever and approach spans")
    # Pont de la Concorde reaches the island from Cité du Havre.
    a, b = s.pt(-1542, -313, 12.1), s.pt(-783, -714, 11.1)
    path = [(-1624, -97, 4.4), (-1604, -249, 8.85)]
    for i in range(11):
        p = a.lerp(b, i / 10.0)
        path.append((p.x, -p.y, p.z + 5.3 * sin(pi * i / 10.0)))
    path.extend(
        [
            (-729, -725, 11.55),
            (-676, -718, 11.72),
            (-579, -705, 11.68),
            (-522, -694, 11.66),
            (-494, -685, 11.65),
            (-465, -678, 11.63),
            (-406, -666, 11.4),
            (-324, -649, 10.4),
            (-249, -634, 7.94),
            (-211, -636, 5.16),
            (-173, -633, 1.0),
        ]
    )
    crossing(
        v,
        "Pont de la Concorde and Pont des Îles",
        path,
        23.1,
        depth=1.73,
        piers=range(1, len(path) - 1),
        lanes=4,
        lights=True,
    )
    # The road passes underneath at T8. Continue the concrete shoulders,
    # ribbed soffit and green approaches visible in the onboard.
    u = s.unit(s.pt(29, 7))
    w = s.left(u)
    c = s.pt(-484, -682, 9.93)
    for offset in range(-11, 12, 2):
        s.box(c + w * offset - Z * 0.235, 29, 0.46, 0.55, s.slate, u)
    for d in (-1, 1):
        p = c + u * (d * 10.85)
        foot_at = foot(v, p)
        s.box((p + foot_at) * 0.5, 1.8, 24.6, p.z - foot_at.z, s.concrete, u)
        s.box(p - Z * 0.64, 2.43, 24.6, 1.39, s.concrete, u)
    s.box(c - w * 11.74 + Z * 0.64, 26.4, 0.25, 2.84, s.iron, u)
    v.graphics.panel(c - w * 11.89 + Z * 0.64, u, 26.3, 2.83, "zero", 2)
    s.flush("Pont des Îles · underpass beams")
    v.bridge(2159, "cloud", width=3.52, spans=(12.8, 12.1))
    for name, a, b, width in [
        ("Passerelle du Cosmos", (-575, -1242, 2.54), (-370, -1241, 3.01), 7.84),
        ("Pont de la Courbe", (-389, -761, 2.55), (-354, -754, 2.86), 5.67),
        ("Pont du Marais", (-270, -737, 1.87), (-234, -729, 1.72), 5.14),
        ("Passerelle des Nénuphars", (-445, -420, 3.74), (-408, -419, 1.8), 2.88),
        ("Pont du Trèfle", (-282, -381, 1.23), (-281, -340, 1.28), 3.44),
        ("Chenal", (-334, -934, 2.96), (-297, -925, 1.52), 3.46),
        ("Passerelle du pavillon", (-388, -378, 1.89), (-387, -352, 2.23), 2.68),
    ]:
        p, q = s.pt(*a), s.pt(*b)
        path = []
        for i in range(6):
            t = i / 5
            pos = p.lerp(q, t)
            h = (
                (v.floor(p) + 0.04) * (1 - t)
                + (v.floor(q) + 0.04) * t
                + sin(t * pi) * min(3.05, (q - p).length * 0.03)
            )
            path.append((pos.x, -pos.y, h))
        crossing(v, name, path, width, depth=0.54, piers=[1, 4])
