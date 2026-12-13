"""An original openwork study of the landmark above Tribüne Mitte.

The map fixes the sculpture's centre. The arch, pose and plate outlines
are fitted by eye to the fabricator's photographs and the drone pass.
Local coordinates run from tail to nose, across the horns and up.
"""

from math import pi, sin, cos
from random import Random
import studio as s
from trackside import Z, footing


def build(v):
    s.group("05   /   Der Bulle vom Spielberg")
    centre = s.pt(-303.63, -358.77)
    centre.z = v.floor(centre)
    forward = s.unit(s.pt(-0.34, 0.94))
    cross = s.left(forward)
    v.exclude(centre, forward, 25, 33)

    def at(x, y, z):
        return centre + forward * x + cross * y + Z * z

    cladding = [s.mat("Arch plates", c, 0.32, 0.55) for c in ("b7ae9f", "afa99f", "c1bdb4", "9f9385")]
    edge = s.mat("Wing rib", "776755", 0.35, 0.61)
    # Vary both section and colour along the arch. Real seams run across
    # the skin and the two feet broaden where they meet the grass.
    feet = []

    def arc(t):
        z = 17.02 * (1 - t * t)
        c = at(-1.28 + 0.34 * t * t, 12.98 * t, z)
        radius = 0.71 + 0.42 * t**4
        normal = (cross * (34.04 * t) + Z * 12.98).normalized()
        ring = [
            c + normal * radius * n + forward * (0.83 + 0.42 * t**4) * d
            for n, d in ((1, 1), (-1, 1), (-1, -1), (1, -1))
        ]
        if abs(t) > 0.999:
            for p in ring:
                p.z = v.floor(p) - 0.13
                feet.append(p)
        return ring

    a = arc(-1)
    for i in range(36):
        b = arc((i + 1) / 18 - 1)
        for j in range(4):
            s.poly([a[j - 1], a[j], b[j], b[j - 1]], cladding[(i // 2 + j) % 4])
            s.rod(a[j], b[j], 0.049, edge, 5)
            if i % 2 == 0:
                s.rod(a[j - 1], a[j], 0.026, edge, 4)
        a = b
    footing(s.flush("Silver arch · ribs and flared abutments"), "arch feet", feet)

    rng = Random(5443064309)
    steel = [
        s.mat("Weathering steel", tone, 0.47, 0.41) for tone in ("6e3925", "864c34", "995d40", "81422c", "633827")
    ]
    inside = s.mat("Cut edges", "3b211a", 0.64, 0.34)
    gilt = s.mat("Gilded horns", "e0ae4f", 0.21, 0.81)
    feet = []

    def plate(p, q, r, solid=False):
        a = [p, q, r]
        m = rng.choice(steel)
        centre = (p + q + r) / 3
        normal = (q - p).cross(r - p).normalized()
        if solid:
            s.poly(a, m)
            return
        # A punched aperture rather than a black triangle. From behind
        # the statue the sky and the opposite flank should be visible.
        ratio = rng.uniform(0.34, 0.71)
        hole = [centre.lerp(x, ratio) for x in a]
        for j in range(3):
            x, y = hole[j - 1], hole[j]
            s.poly([a[j - 1], a[j], y, x], m)
            s.poly([x, y, y - normal * 0.047, x - normal * 0.047], inside)

    def lattice(sections, count, vertical=False, ground=False):
        previous = None
        for k, (x, y, z, w, h) in enumerate(sections):
            c = at(x, y, z)
            ring = []
            for i in range(count):
                t = (i + 0.48 * (k % 2) + rng.uniform(-0.085, 0.085)) * 2 * pi / count
                p = c + (forward if vertical else Z) * h * cos(t) + cross * w * sin(t)
                if ground and k == 0:
                    p.z = v.floor(p) - 0.092
                    feet.append(p)
                ring.append(p)
            if previous:
                for i in range(count):
                    l, r = previous[i - 1], previous[i]
                    a, b = ring[i - 1], ring[i]
                    if k % 2:
                        plate(l, a, r)
                        plate(a, b, r)
                    else:
                        plate(l, a, b)
                        plate(l, b, r)
            if k == 0 or k == len(sections) - 1:
                for j in range(count):
                    plate(ring[j - 1], ring[j], c, solid=True)
            previous = ring

    # Uneven section spacing puts the greatest density of plates at
    # the neck and the lowered muzzle. The rump sits behind the arch.
    lattice(
        [
            (-5.93, 0, 7.49, 0.43, 0.79),
            (-5.57, 0, 7.79, 1.01, 1.65),
            (-4.71, 0, 7.95, 1.55, 1.99),
            (-3.73, 0, 8.2, 1.78, 2.09),
            (-2.35, 0, 8.63, 1.55, 1.83),
            (-0.97, 0, 9.01, 1.67, 1.87),
            (0.52, 0, 9.31, 1.82, 2.34),
            (1.74, 0, 9.65, 2.04, 2.86),
            (2.94, 0, 9.93, 2.32, 3.04),
            (4.01, 0, 9.94, 2.25, 2.95),
            (4.87, 0, 10.27, 1.89, 2.33),
            (5.69, 0.06, 10.41, 1.68, 1.92),
            (6.32, 0.11, 10.61, 1.56, 1.31),
            (6.92, 0.13, 10.82, 1.4, 1.06),
            (7.58, 0.18, 10.86, 1.02, 0.82),
            (8.14, 0.23, 10.78, 0.73, 0.62),
        ],
        16,
    )
    for d in (-1, 1):
        lattice(
            [
                (-3.18 + d * 0.25, 1.18 * d, 0, 0.43, 0.73),
                (-3.41 + d * 0.25, 1.14 * d, 0.55, 0.45, 0.58),
                (-4.06 + d * 0.23, 1.21 * d, 1.66, 0.32, 0.38),
                (-4.86, 1.18 * d, 2.85, 0.43, 0.5),
                (-4.83, 1.22 * d, 3.56, 0.52, 0.66),
                (-4.26, 1.19 * d, 4.41, 0.62, 0.82),
                (-3.81, 1.14 * d, 5.54, 0.93, 1.26),
                (-4.03, 1.03 * d, 6.85, 1.02, 1.65),
                (-4.11, 0.71 * d, 8.12, 0.94, 1.44),
                (-4.15, 0.8 * d, 9.04, 0.56, 0.8),
            ],
            9,
            vertical=True,
            ground=True,
        )
        # The forelegs fold back under the chest. The two hooves point
        # toward the belly with a small stagger visible from the valley.
        lattice(
            [
                (1.34 + d * 0.27, 0.83 * d, 6.68, 0.23, 0.34),
                (1.71 + d * 0.31, 0.98 * d, 6.45, 0.3, 0.39),
                (2.53 + d * 0.31, 1.28 * d, 6.24, 0.28, 0.56),
                (3.56 + d * 0.27, 1.46 * d, 6.38, 0.39, 0.73),
                (4.12 + d * 0.16, 1.43 * d, 6.92, 0.46, 0.56),
                (3.91, 1.46 * d, 7.41, 0.63, 0.65),
                (3.14, 1.5 * d, 8.09, 0.71, 0.92),
                (2.78, 1.28 * d, 9.65, 0.82, 1.24),
            ],
            8,
            vertical=True,
        )
        # Ears below the roots of the two swept horns.
        ear = at(5.97, 2.32 * d, 10.56)
        for p, q in [
            ((6.42, 1.25 * d, 10.88), (6.34, 1.21 * d, 10.22)),
            ((6.34, 1.21 * d, 10.22), (6.89, 1.17 * d, 10.56)),
        ]:
            plate(at(*p), at(*q), ear, True)
        for j in range(15):

            def horn(t):
                return at(
                    6.91 + 0.79 * t + 0.63 * t**5, 0.16 + d * (1.06 + 3.62 * t), 10.99 - 0.39 * t + 0.62 * t**6
                )

            s.rod(
                horn(j / 15),
                horn((j + 1) / 15),
                0.42 * (1 - j / 15) ** 0.8,
                gilt,
                11,
                0.42 * (1 - (j + 1) / 15) ** 0.8 + 0.006,
            )
    tail = [
        (-5.36, 0.2, 8.58),
        (-6.29, 0.07, 8.19),
        (-6.57, 0.02, 6.7),
        (-7.71, -0.28, 5.79),
        (-8.5, -0.61, 5.71),
        (-9.74, -1.22, 5.59),
        (-10.5, -1.43, 5.12),
    ]
    for k, (p, q) in enumerate(zip(tail, tail[1:])):
        s.rod(at(*p), at(*q), 0.17 if k != 5 else 0.31, steel[1], 7, 0.15 if k != 5 else 0.02)
    footing(s.flush("Corten lattice · tucked hooves and gilded horns"), "bull foundation", feet)
