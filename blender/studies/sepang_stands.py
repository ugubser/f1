"""The umbrella and twin galleries at the two straights, K1 and F."""

from math import cos, pi, sin

import studio as s
from events import curved_stand, enclosure, palette
from trackside import Z, attribute, footing

STEEL = s.mat("Canopy · powder coat", "e2e5df", 0.48, 0.23)
FABRIC = s.mat("Canopy · ivory membrane", "eee6d3", 0.83)
SOFFIT = s.mat("Shaded canopy lining", "444d49", 0.94)
SEAM = s.mat("Canopy · hems", "beb8a9", 0.75)
TURQUOISE = s.mat("Enamel · turquoise", "008b7b")
CEMENT = s.mat("Poured concrete", "aaa9a3", grain=4)
TINT = s.mat("Suite glass", "28434b", 0.22, 0.6)
MARINE = s.mat("Jalur Gemilang · blue", "102c6e")
LEMON = s.mat("Jalur Gemilang · gold", "ffd920")


def mast(c):
    """Wire globe, flagpole and the fourteen stripes of the Malaysian flag."""
    top = c + Z * 11.84
    s.rod(c, top, 0.164, STEEL, 9, 0.059)
    mid = c + Z * 5.42
    for i in range(16):
        axis = s.az(i * pi / 8)
        s.rod(c + axis * 1.41, mid - Z * 1.21, 0.03, STEEL, 4)
        for j in range(12):
            a, b = (k * pi / 12 - pi / 2 for k in (j, j + 1))
            start = mid + (axis * cos(a) + Z * sin(a)) * 1.56
            end = mid + (axis * cos(b) + Z * sin(b)) * 1.56
            s.rod(start, end, 0.022, STEEL, 4)
            if 1 < j < 11:
                p = mid + (s.az((i + 1) * pi / 8) * cos(a) + Z * sin(a)) * 1.56
                s.rod(start, p, 0.026, STEEL, 4)
    s.flush("Bunga Raya · globe and mast")
    u = s.unit(s.pt(0.29, 1))
    n = s.left(u)

    def flag(x, y):
        return (
            top
            - Z * (0.15 + y * 0.22 + 0.15 * x / 28)
            + u * (x * 0.22)
            + n * (0.27 * sin(x * 0.41 + y * 0.063) * x / 28)
        )

    jalur_gemilang(flag, n, wave=True)


def jalur_gemilang(flag, n, wave=False):
    uv = []

    def panel(corners, color, shift=0):
        s.poly([flag(a, b) + n * shift for a, b in corners], color)
        uv.extend((a / 28, b / 14) for a, b in corners)

    for y in range(14):
        for x in range(28):
            color = MARINE if x < 14 and y < 8 else (s.red if y % 2 == 0 else s.white)
            panel([(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)], color)

    def star(i):
        angle = pi * i / 14 - pi / 2
        r = 2.49 if i % 2 == 0 else 1.04
        return 9.18 + r * cos(angle), 4 + r * sin(angle)

    def arc(i, x, r, limit):
        a = pi + limit * (i / 14 - 1)
        return x + r * cos(a), 4 + r * sin(a)

    for d in (-0.014, 0.014):
        for i in range(28):
            panel([(9.18, 4), star(i), star(i + 1)], LEMON, d)
            panel(
                [
                    arc(i, 5.6, 3.12, 2.01),
                    arc(i + 1, 5.6, 3.12, 2.01),
                    arc(i + 1, 6.73, 2.8, 1.66),
                    arc(i, 6.73, 2.8, 1.66),
                ],
                LEMON,
                d,
            )
    ob = s.flush("Jalur Gemilang")
    if wave:
        attribute(ob, uv, "Flags")


def umbrella(v):
    """A radial steel tree carrying the scalloped roof and central lantern."""
    c = s.pt(601.54, -11.61, 14.42)
    v.exclude(c, s.X, 44, 45)
    foot = c.copy()
    foot.z = v.floor(c) - 0.17
    s.rod(foot, c + Z * 17.53, 3.74, s.white, 44)
    s.rod(c + Z * 6.84, c + Z * 7.55, 12.75, CEMENT, 48)
    s.rod(c + Z * 11.64, c + Z * 12.1, 8.93, s.white, 48)
    s.rod(c + Z * 11.22, c + Z * 11.65, 8.93, TURQUOISE, 48)
    for i in range(24):
        angle = 2 * pi * i / 24
        u = s.az(angle)
        s.box(c + u * 3.7 + Z * 13.26, 0.74, 0.19, 1.24, TINT, s.left(u))
        if i % 4 == 0:
            s.box(c + u * 3.64 + Z * 1.58, 1.99, 0.46, 3.21, TINT, s.left(u))
        for h, r in [(7.54, 12.64), (12.1, 8.81)]:
            a = c + u * r + Z * h
            b = c + s.az(angle + pi / 12) * r + Z * h
            s.rod(a, a + Z * 1.16, 0.036, STEEL, 6)
            for z in (0.22, 0.53, 0.82, 1.16):
                s.rod(a + Z * z, b + Z * z, 0.028, STEEL, 6)
    footing(s.flush("Menara · central stair and terraces"), "tower base", [foot])
    petals = 32

    def point(sector, t, r):
        alpha = 2 * pi * (sector + t) / petals
        wave = sin(t * pi)
        return (
            c
            + s.az(alpha) * (3.23 + 29.36 * r - 0.49 * wave * r * r)
            + Z * (16.71 + 4.92 * r + 0.78 * sin(r * pi) + wave * (0.05 + 1.04 * r))
        )

    for i in range(petals):
        for j in range(9):
            a, b = j / 9, (j + 1) / 9
            p, q = point(i, 0, a), point(i, 0, b)
            s.rod(p, q, 0.143, STEEL, 7, 0.124)
            if i % 2 == 0:
                lower = p - Z * (1.29 * (1 - a) + 0.23)
                end = q - Z * (1.29 * (1 - b) + 0.23)
                s.rod(lower, end, 0.19, STEEL, 6, 0.17)
                s.rod(lower, q, 0.075, STEEL, 5)
            for k in range(6):
                x, y = k / 6, (k + 1) / 6
                ring = [point(i, x, a), point(i, x, b), point(i, y, b), point(i, y, a)]
                s.poly(ring, FABRIC)
                if j == 8:
                    s.rod(ring[1], ring[2], 0.077, STEEL, 6)
                if j in (2, 5, 7):
                    s.rod(ring[2] - Z * 0.066, ring[1] - Z * 0.066, 0.056, SEAM, 5)
        s.rod(
            c + s.az(i * 2 * pi / petals) * 2.52 + Z * 13.82,
            point(i, 0, 0.37) - Z * 0.13,
            0.22,
            STEEL,
            7,
            0.124,
        )
        for t in (0.31, 0.67, 1.0):
            joint = point(i, 0, t)
            for side in [-1, 1]:
                other = point(i if side > 0 else i - 1, 0.5, t)
                s.rod(joint - Z * 0.32, other, 0.075, STEEL, 6)
        a, b = i * 2 * pi / petals, (i + 1) * 2 * pi / petals
        apex = c + Z * 23.22
        p = c + s.az(a) * 21.9 + Z * 20.86
        q = c + s.az(b) * 21.9 + Z * 20.86
        s.poly([p, q, apex], s.white)
        s.rod(p, apex, 0.054, STEEL, 5)
    s.flush("Bunga Raya · tensioned panels and radial trusses")
    mast(c + Z * 23.18)


def ring_seats(v):
    """A stepped horseshoe around the eastern half of the tower."""
    c = s.pt(601.54, -11.61, 14.42)
    feet = []
    for bay in range(10):
        a, b = (i * 0.3912 - 1.956 for i in [bay, bay + 1])
        radial = s.az((a + b) / 2)
        u = s.left(radial)
        for r in (11.5, 16.1, 19.9):
            beam = c + radial * r + Z * (1.72 + (20 - r) * 0.42)
            p = beam.copy()
            p.z = v.floor(p) - 0.16
            feet.append(p)
            s.rod(p, beam, 0.22, CEMENT, 7)
        for tier, rows in enumerate((12, 6)):
            outer, top = (20.3, 1.98) if tier == 0 else (12.39, 7.55)
            for row in range(rows):
                y, z = outer - row * 0.77, top + row * 0.393
                ring = [c + s.az(t) * d + Z * z for d, t in [(y, a), (y, b), (y - 0.78, b), (y - 0.78, a)]]
                s.solid([p - Z * 0.42 for p in ring], ring, CEMENT)
                k = (ring[0] + ring[1] + ring[2] + ring[3]) / 4
                if row < 5 or tier == 0:
                    v.crowd.row(k, u, 3.43, 0.89)
            a1, b1 = (c + s.az(t) * outer + Z * (top - 0.22) for t in (a, b))
            s.span(a1, b1, 0.21, 0.78, s.white)
            s.rod(a1, a1 + Z * 1.35, 0.042, STEEL, 6)
            for h in [0.5, 0.82, 1.33]:
                s.rod(a1 + Z * h, b1 + Z * h, 0.037, STEEL, 6)
            v.graphics.panel((a1 + b1) / 2 + radial * 0.122, u, (a1 - b1).length, 0.7, "petronas")
        s.rod(c + s.az(a) * 8.46 + Z * 6.19, c + s.az(a) * 8.46 + Z * 11.6, 0.17, CEMENT, 7)
    footing(s.flush("Menara · curved grandstand"), "horseshoe piers", feet)["support_layer"] = "seats"


def membrane(p, u, w):
    """White triangular frames over individual barrel-vaulted fabric panels."""
    n = s.left(u)

    def point(t, y):
        r = (y + 3) / 23.2
        sag = 1 - (2 * t) ** 2
        z = 19.46 - 2.32 * r + 0.95 * r * r + (1.48 - 0.57 * r) * sag
        return p + u * (w * t) + n * y + Z * z

    for a, b in zip((-3.0, 2.0, 7.0, 11.8, 16.1), (2.0, 7.0, 11.8, 16.1, 20.2)):
        for i in range(10):
            x, y = i * 0.1 - 0.5, i * 0.1 - 0.4
            surface = [point(x, a), point(y, a), point(y, b), point(x, b)]
            s.poly(surface, FABRIC)
            s.poly([p - Z * 0.079 for p in reversed(surface)], SOFFIT)
            if a == -3.0:
                s.rod(point(x, a), point(y, a), 0.081, STEEL, 6)
            s.rod(point(x, b), point(y, b), 0.065, SEAM, 5)
        for t in (-0.5, 0):
            s.rod(point(t, a) - Z * 0.083, point(t, b) - Z * 0.083, 0.118, STEEL, 7)
    root = point(-0.5, 0)
    peak = point(-0.5, 12.2) + Z * 4.08
    back = point(-0.5, 20.2)
    for a, b in [(root, peak), (peak, back), (back, point(-0.5, -3))]:
        s.rod(a, b, 0.168, STEEL, 7)
    s.rod(peak, peak + u * w, 0.072, STEEL, 5)
    for y in [4, 8, 12.2, 16]:
        s.rod(peak, point(-0.5, y), 0.063, STEEL, 6)
    for y in (1.3, 7.1, 13.2, 19.5):
        a = point(-0.5, y) - Z * 0.29
        s.rod(a, point(0, y), 0.089, STEEL, 6)
        s.rod(a + u * w, point(0, y), 0.089, STEEL, 6)
    arch = p - u * (w / 2)
    s.rod(arch + n * 17.04 + Z * 12.02, point(-0.5, 7.54), 0.29, STEEL, 8, 0.188)
    s.rod(arch + n * 17.04 + Z * 12.02, back, 0.29, STEEL, 8, 0.188)
    s.rod(arch + n * 17.04 + Z * 13.67, peak, 0.21, STEEL, 7, 0.134)


def twin(v, title, first, last, bays, colour):
    """Separate lower and upper decks with a covered promenade behind."""
    a, b = s.pt(*first, 13.54), s.pt(*last, 13.54)
    u = s.unit(b - a)
    n = s.left(u)
    length = (b - a).xy.length
    width = length / bays
    c = (a + b) * 0.5
    v.exclude(c + n * 10, u, length + 1, 22)
    for section in range(bays):
        p = a + u * (width * (section + 0.5))
        feet = []
        for sign in [-1, 1]:
            if sign == 1 and section != bays - 1:
                continue
            frame = p + sign * u * width * 0.5
            for y, level in [(0.27, 1.55), (8.74, 8.85), (15.23, 12.45), (17.04, 14.51)]:
                base = frame + n * y
                base.z = v.floor(base) - 0.17
                feet.append(base)
                cap = frame + n * y + Z * level
                s.rod(base, cap, 0.263, CEMENT, 8)
                if level > 10:
                    s.rod(cap - Z * 2.21, cap + n * 1.84, 0.201, STEEL, 6)
                    s.rod(cap - Z * 2.21, cap - n * 1.64, 0.201, STEEL, 6)
            s.rod(frame + n * 0.23 + Z * 1.3, frame + n * 12.36 + Z * 6.67, 0.275, CEMENT, 6)
            s.rod(frame + n * 7.18 + Z * 8.16, frame + n * 16.96 + Z * 12.86, 0.283, CEMENT, 6)
        for y, z, h, d in [(14.79, 2.81, 6.71, 3.64), (16.8, 7.58, 0.43, 5.28), (15.61, 10.34, 0.36, 3.5)]:
            s.box(p + n * y + Z * z, width - 0.09, d, h, CEMENT, u)
        s.box(p + n * 16.67 + Z * 2.86, width - 2.1, 0.15, 4.61, TINT, u)
        for offset in (-5, -2.5, 0, 2.5, 5):
            s.box(p + n * 16.79 + Z * 2.86 + u * offset, 0.138, 0.2, 4.71, STEEL, u)
        s.box(p + n * 17.11 + Z * 5.9, width, 0.96, 0.93, colour, u)
        s.box(p + n * 16.68 + Z * 6.5, width, 1.7, 0.38, s.white, u)
        footing(s.flush(title + " · frames and promenade"), "gallery supports", feet)
        for tier, (rows, front, lift, rise) in enumerate([(15, 0.0, 1.78, 0.39), (11, 7.53, 8.73, 0.432)]):
            step = 0.807
            for row in range(rows):
                y = front + (row + 0.5) * step
                q = p + n * y + Z * (lift + row * rise)
                s.box(q - Z * 0.195, width - 0.065, step, 0.39, CEMENT, u)
                aisle = q + u * (width * 0.5 - 0.688)
                s.box(aisle - n * 0.216 - Z * (rise * 0.71), 1.23, 0.4, 0.22, s.white, u)
                s.box(aisle + n * 0.19 - Z * 0.096, 1.23, 0.4, 0.2, s.white, u)
                v.crowd.row(q - u * 0.61, u, width - 1.42, 0.93)
            if tier == 1:
                q = p + n * (front - 0.21) + Z * (lift - 0.19)
                s.box(q, width - 0.035, 0.48, 1.21, colour, u)
                v.graphics.panel(
                    q - n * 0.251, u, width - 0.17, 1.14, "gulf" if title == "Utara" else "energy", 2
                )
                for f in [-0.47, -0.24, 0, 0.24, 0.47]:
                    x = q + u * (width * f)
                    s.rod(x + Z * 0.49, x + Z * 1.42, 0.04, STEEL, 5)
                for h in (0.71, 1.06, 1.4):
                    s.span(q - u * width * 0.5 + Z * h, q + u * width * 0.5 + Z * h, 0.057, 0.058, STEEL)
        base = p + n * 8.54
        tiers = enclosure(s.flush(title + " · stepped terraces"), base, u, width, 17.08)
        tiers["support_layer"] = "seats"
        membrane(p, u, width)
        s.flush(title + " · roof span")
    for p in (a, b):
        for y, z, rows, rise in [(0, 1.78, 15, 0.39), (7.53, 8.73, 11, 0.432)]:
            q = p + n * y + Z * z
            r = q + n * (rows * 0.807) + Z * (rise * rows)
            for h in (0.08, 0.49, 0.96, 1.18):
                s.rod(q + Z * h, r + Z * h, 0.041, STEEL, 6)
            for i in range(0, rows, 2):
                x = q.lerp(r, i / rows)
                s.rod(x - Z * 0.41, x + Z * 1.24, 0.042, STEEL, 6)
    s.flush(title + " · end rails")


def build(v):
    s.group("03   /   Tribun Utama")
    v.crowd.seat = palette("SIC seat", "0f694b 2e895a 49934d 4c8a3d 075845 11795c e0dfce ddddc8")
    umbrella(v)
    ring_seats(v)
    twin(v, "Utara", (557, -33.1), (-14, 23.9), 36, TURQUOISE)
    twin(v, "Selatan", (-2.7, 112.9), (556, 12.9), 36, TURQUOISE)


# Front edges of the two mapped spectator structures. The outer bays
# flare at K1 and stay parallel at KLIA.
K1 = [
    (-409.2, 45.5),
    (-411, 21.2),
    (-411.9, -1.4),
    (-408, -22.9),
    (-397.7, -44.1),
    (-382.1, -59.7),
    (-365, -78.7),
    (-353, -97.9),
    (-344.2, -127.5),
]
F = [(755.46 + 91.05 * i / 7, -145.74 + 129.41 * i / 7) for i in range(8)]


def shells(v, title, guide, base, rise, tile):
    """Concrete rakes with a scalloped space frame spanning the radial aisles."""
    height = 15.4
    curved_stand(v, title, guide, base, 31, rise=rise, break_at=12, banner=tile)
    path = [s.pt(*p, base) for p in guide]
    axis = [s.unit(q - p) for p, q in zip(path, path[1:])]
    sides = [s.left(u) for u in axis]
    normals = [sides[0]] + [(a + b) / (1 + a.dot(b)) for a, b in zip(sides, sides[1:])] + [sides[-1]]
    feet = []
    for p, n in zip(path, normals):
        for y in [2.18, 26.92]:
            root = p + n * y
            foot = root.copy()
            foot.z = v.floor(root) - 0.15
            feet.append(foot)
            neck = root + Z * (height - 3.27)
            s.rod(foot, neck, 0.205, STEEL, 9, 0.162)
            for d in [-1, 1]:
                s.rod(neck - Z * 1.72, root + n * (d * 3.27) + Z * (height + 0.22), 0.13, STEEL, 6)
    footing(s.flush(title + " · forked piers"), "canopy columns", feet)
    for j, (a, b) in enumerate(zip(path, path[1:])):

        def joint(i, d, h=0):
            t = i / 10
            y = -1.47 + 4.043 * d
            n = normals[j].lerp(normals[j + 1], t)
            z = height + sin(pi * t) * 2.84 + sin(pi * d / 8) * 0.91 + 0.03 * y
            return a.lerp(b, t) + n * y + Z * (z + h)

        for i in range(11):
            for d in range(9):
                p = joint(i, d)
                q = p - Z * 1.14
                if i < 10:
                    b1 = joint(i + 1, d)
                    s.rod(p, b1, 0.074, STEEL, 5)
                    s.rod(q, b1 - Z * 1.14, 0.059, STEEL, 5)
                    s.rod(p if (i + d) % 2 else q, b1 - Z * 1.14 if (i + d) % 2 else b1, 0.055, STEEL, 4)
                    if d < 8:
                        surface = [p, b1, joint(i + 1, d + 1), joint(i, d + 1)]
                        s.poly(surface, FABRIC)
                        s.poly([k - Z * 0.064 for k in reversed(surface)], SOFFIT)
                    else:
                        s.poly([p, b1, b1 - Z * 0.49, p - Z * 0.49], SEAM)
                if d < 8 and (i < 10 or j == len(path) - 2):
                    r = joint(i, d + 1)
                    s.rod(p, r, 0.096, STEEL, 5)
                    s.rod(q, r - Z * 1.14, 0.071, STEEL, 5)
                    s.rod(q if (i + d) % 2 else p, r if (i + d) % 2 else r - Z * 1.14, 0.052, STEEL, 4)
                if i % 2 == 0:
                    s.rod(p, q, 0.043, STEEL, 4)
        # The lower concourse has a continuous, solid event fascia.
        center = (a + b) / 2
        w = (b - a).length
        for sign in [-1, 1]:
            p = center + axis[j] * (w * 0.307 * sign)
            s.box(p - sides[j] * 0.17 - Z * 1.81, 2.04, 0.42, 2.35, s.iron, axis[j])
            s.box(p - sides[j] * 0.45 - Z * 0.51, 2.35, 0.22, 0.18, TURQUOISE, axis[j])
        s.flush(title + " · lattice shell")


def outer(v):
    s.group("05   /   Pangkor Laut dan KLIA")
    shells(v, "Tribun K1", K1, 18.2, 0.382, "gulf")
    shells(v, "Tribun F", F, 19.36, 0.373, "computer")


def bank_roof(p, u, width, depth):
    """The low, dark roofs on the C and B spectator hills."""
    n = s.left(u)
    columns = max(2, round(width / 6.7))
    bay = width / columns
    start = p - u * width * 0.5
    for i in range(columns):
        a = start + u * (i * bay)
        for j in range(6):

            def eave(t):
                return a + u * (bay * t) + Z * (0.89 * sin(pi * t))

            l = eave(j / 6)
            r = eave((j + 1) / 6)
            back = n * depth + Z * 0.37
            s.poly([l, r, r + back, l + back], FABRIC)
            s.poly([q - Z * 0.086 for q in (l + back, r + back, r, l)], SOFFIT)
            s.rod(l, r, 0.074, CEMENT, 6)
            s.rod(l + back, r + back, 0.063, CEMENT, 5)
        s.rod(a, a + back, 0.14, CEMENT, 6)
        for y in (1, depth - 1):
            root = a + n * y + Z * 0.28
            s.rod(root, root - Z * (6.74 if y < 2 else 4.63), 0.11, STEEL, 6)
            for sign in [-1, 1]:
                s.rod(root - Z * 1.74, root + u * (sign * 1.64) + Z * 0.18, 0.072, STEEL, 5)
    s.flush("Hillstand · shade")


def hillside(v, a, b, d, offset, rows, cover=False, occupancy=0.65):
    """Lay short level grass benches on a rising or falling hillside."""
    r = v.road
    pieces = max(1, round((b - a) / 25))
    for j in range(pieces):
        lo = round(a + (b - a) * j / pieces)
        hi = round(a + (b - a) * (j + 1) / pieces)
        l = r.roadside(lo, d, offset)
        f = r.roadside(hi, d, offset)
        u = s.unit(f - l) * -d
        n = s.left(u)
        width = (f - l).xy.length - (7.6 if a in (1835, 3719) else 3.6)
        if width < 7.9:
            continue
        # Tangent at the fence, with a separate check for bowed sections.
        c = (l + f) * 0.5
        margin = min((c - r.roadside(i, d)).dot(n) for i in range(lo, hi + 1, 2))
        c += n * max(0, offset - margin)
        v.exclude(c + n * rows * 0.5, u, width + 1, rows + 2)
        high = -100.0
        feet = []
        for i in range(rows):
            q = c + n * (i + 0.5)
            low = []
            for x, y in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
                p = q + u * (width * 0.5 * x) + n * (y * 0.5)
                p.z = v.floor(p) - 0.23
                low.append(p)
            high = max(high + 0.289, max(p.z for p in low) + 0.51, v.floor(q) + 0.22)
            q.z = high
            top = [s.V((p.x, p.y, high)) for p in low]
            s.solid(low, top, r.grass)
            feet.extend(low)
            v.crowd.row(q, u, width - 1.42, occupancy, True)
        deck = enclosure(s.flush("Rumput · spectator bank"), c + n * (rows * 0.5), u, width, rows)
        deck["support_layer"] = "seats"
        footing(deck, "hillstand feet", feet)
        if cover:
            q = c + n * (rows * 0.34) + Z * (high + 3.97 - c.z)
            bank_roof(q, u, width + 2.19, rows * 0.75)


def hills(v):
    s.group("06   /   Bukit penonton")
    hillside(v, 899, 1099, -1, 6.4, 18, occupancy=0.86)
    hillside(v, 1218, 1414, -1, 13, 11)
    hillside(v, 1482, 1685, -1, 6.3, 17)
    hillside(v, 1691, 1810, -1, 7.5, 12)
    hillside(v, 1835, 1991, -1, 6.9, 11)
    hillside(v, 2575, 2704, -1, 9, 12)
    hillside(v, 2730, 2920, -1, 8.1, 10)
    hillside(v, 3212, 3459, -1, 6.8, 17, True, 0.86)
    hillside(v, 3719, 3876, -1, 9, 13, True)
    hillside(v, 3922, 4119, -1, 11, 12)
    hillside(v, 4652, 4766, 1, 2.81, 4)
    hillside(v, 4778, 4893, 1, 4.1, 7)
    # A large crowd flag sits on the north bank on the descent into T3.
    a = v.road.roadside(878, -1, 7.65)
    u = s.unit(v.road.roadside(891, -1, 7) - v.road.roadside(865, -1, 7))
    n = s.left(u)
    a.z = v.floor(a) + 0.36

    def flag(x, y):
        return (
            a
            + u * ((x - 14) * 1.16)
            + (n * 0.96 + Z * 0.68) * (14 - y)
            + Z * (0.25 * sin(x * 0.81 + y * 0.38))
        )

    v.exclude(a + n * 7.3, u, 33, 14.6)
    feet = []
    for i in range(0, 29, 4):
        for j in (0, 14):
            p = flag(i, j)
            root = p.copy()
            root.z = v.floor(p) - 0.1
            feet.append(root)
            s.rod(root, p, 0.094, CEMENT, 6)
    footing(s.flush("Jalur Gemilang · frame"), "banner supports", feet)
    jalur_gemilang(flag, (n * 0.68 - Z * 0.96).normalized())
