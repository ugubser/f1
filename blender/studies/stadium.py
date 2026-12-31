"""Hard Rock Stadium and the adjacent three-storey paddock building."""

from itertools import pairwise
from math import pi

import miami_campus as campus
import studio as s
from miami_survey import GARAGES
from trackside import Z, footing

U = s.unit(s.pt(249, 153))
V = -s.left(U)
ORIGIN = s.line[0].copy()
ORIGIN.z = 0
canopy = s.mat("Canopy · PTFE", "f8f9f5", 0.52)
snow = s.mat("White steel", "eaedee", 0.38, 0.24)
ink = s.mat("Solar glazing", "152335", 0.18, 0.44)
tint = s.mat("Louvres", "476774", 0.23, 0.35)
pool = s.mat("Stadium buckets", "008392")
brass = s.mat("Concert gold", "ffbb35", 0.39, 0.33)
sand = s.mat("Promenade", "c5b8a1", grain=4)


def at(x, y, z=0):
    return ORIGIN + x * U + y * V + z * Z


def block(x, y, z, w, d, h, m):
    s.box(at(x, y, z), w, d, h, m, U)


def base(v, p):
    q = p.copy()
    q.z = v.floor(p) - 0.11
    return q


def truss(a, b, depth, w, segments):
    u = s.unit(b - a)
    offset = s.left(u) * w * 0.5
    for d in [-1, 1]:
        s.rod(a + offset * d, b + offset * d, 0.228, snow, 8)
    lo = -Z * depth
    s.rod(a + lo, b + lo, 0.267, snow, 8)
    for j in range(segments):
        x = a.lerp(b, j / segments)
        y = a.lerp(b, (j + 1) / segments)
        mid = (x + y) * 0.5 + lo
        s.rod(x - offset, x + offset, 0.102, snow, 5)
        for d in [-1, 1]:
            s.rod(x + d * offset, mid, 0.149, snow, 5)
            s.rod(y + d * offset, mid, 0.149, snow, 5)


def stadium(v):
    """The four pairs of columns land outside the seating bowl."""
    s.group("03   /   Hard Rock Stadium")
    c = at(44.5, 188.9)
    v.exclude(c, U, 295, 266)

    def p(x, y, h=0):
        return c + U * x + V * y + Z * h

    def box(x, y, h, w, d, t, m):
        s.box(p(x, y, h), w, d, t, m, U)

    def ring(w, d, h, r):
        return [
            p(a * (w - x), b * (d - y), h)
            for a, b in [(1, -1), (-1, -1), (-1, 1), (1, 1)]
            for x, y in ([(0, r), (r, 0)] if a * b < 0 else [(r, 0), (0, r)])
        ]

    # Stepped teal seating tiers, open corners and two suite bands.
    box(0, 0, 0.51, 273, 245, 1.31, s.ground)
    for j, (x, y, z, dx, dy, t, m) in enumerate(
        [
            (83, 62, 1.42, 31, 30, 13.2, pool),
            (111, 89, 15.3, 6, 6, 4.8, ink),
            (108, 86, 20.1, 11, 11, 6.6, s.mint),
            (115, 93, 26.7, 5, 5, 3.6, s.glass),
            (107, 86, 30.3, 22, 21, 14.2, pool),
        ]
    ):
        count = 14 if m == pool else 4
        for step in range(count):
            a, b = step / count, (step + 1) / count
            low = ring(x + dx * a, y + dy * a, z + t * a, 17 + 7 * a)
            high = ring(x + dx * b, y + dy * b, z + t * b, 17 + 7 * b)
            for (a0, b0), (a1, b1) in zip(s.ring(low), s.ring(high)):
                s.poly([a0, b0, b1, a1], m if step % 4 else s.teal)
                if step % 2 == 0:
                    s.rod(a0, b0, 0.149, s.steel, 4)
    for j in range(8):
        z = 1.15 + j * 5.1
        x, y = 125 + j * 0.6, 105 + j * 0.53
        ring0 = ring(x, y, z, 23)
        ring1 = ring(x, y, z + 4.68, 23)
        for (a, b), (top, r) in zip(s.ring(ring0), s.ring(ring1)):
            u = s.unit(b - a)
            w = (a - b).length
            s.span(a, b, 7, 0.42, snow)
            s.span(top, r, 3, 0.82, s.concrete)
            s.panel(a + Z * 0.14, b + Z * 0.14, 4.8, ink if j not in (1, 4, 5) else tint)
            n = round(w / 6)
            for k in range(n):
                q = a.lerp(b, k / n)
                s.box(q + Z * 2.39, 0.31, 0.77, 5.18, snow, u)
                s.box(q + u * w / n * 0.5 + Z * 0.66, w / n, 0.38, 0.93, s.teal, u)
    s.flush("Upper bowl · aqua seating and suite ribbons")

    # The 2024 paddock on the playing field. Two rows of compounds
    # leave an avenue on the long axis of the football pitch.
    box(0, 0, 1.27, 166, 121, 0.34, s.sage)
    box(0, 0, 1.47, 142, 12, 0.11, s.paving)
    for d in [-1, 1]:
        for i in range(5):
            x = (i - 2) * 26.32
            y = d * 21
            box(x, y, 4.48, 23.73, 21.74, 6.18, s.glass)
            for h in [1.62, 4.54, 7.62]:
                box(x, y, h, 24.91, 23.47, 0.34, snow)
            for j in range(7):
                box(x + (j - 3) * 3.77, y, 4.35, 0.31, 22.54, 5.71, snow)
            for j in [-1, 1]:
                v.tent(p(x + j * 6, y, 7.78), 11.8, 18, U, 1.29)
            v.graphics.panel(p(x, y - d * 11.98, 6.76), -U * d, 15.3, 1.53, f"team{i + (5 if d > 0 else 0)}")
    s.flush("Paddock team houses")

    feet = []
    for a in [-1, 1]:
        for b in [-1, 1]:
            # A stack of open helical access ramps at each corner.
            o = p(a * 108, b * 90, 1.13)
            s.rod(o, o + Z * 34.2, 8.69, s.concrete, 32)
            for j in range(6 * 32):

                def edge(i, r, o=o):
                    return o + s.az(i * pi / 16) * r + Z * (i * 5.4 / 32)

                inside, outside = edge(j, 11), edge(j, 19.2)
                s.poly([inside, outside, edge(j + 1, 19.2), edge(j + 1, 11)], s.ground)
                s.panel(outside - Z * 0.53, edge(j + 1, 19.2) - Z * 0.53, 1.63, snow)
                if j % 4 == 0:
                    s.rod(inside, inside + Z * 5.4, 0.33, s.concrete, 6)
            # One diagonal video board inside each corner of the bowl.
            screen = p(90 * a, 67 * b, 32.8)
            u = s.unit(-U * b + V * a)
            normal = s.left(u)
            if normal.dot(screen - c) < 0:
                u, normal = -u, -normal
            s.box(screen, 29.6, 1.1, 16.5, s.black, u)
            v.graphics.panel(screen - normal * 0.57, u, 29.1, 16.1, "video")
            for k in [-1, 1]:
                s.rod(screen + u * (10.5 * k) + Z * 7.8, screen + u * (10.5 * k) + Z * 22, 0.23, s.iron)
            # Two major trusses share each mast. The two diagonal
            # supercolumns and four knee braces leave the corner open.
            mast = p(102 * a, 86 * b)
            for x, y in [(88, 110), (126, 71)]:
                q = p(a * x, b * y)
                bottom = base(v, q)
                feet.append(bottom)
                top = q + Z * 52.1
                s.rod(bottom, top, 2.59, snow, 12, 1.81)
                s.rod(q + Z * 22.6, mast + Z * 56.1, 1.12, snow, 8)
                s.rod(q + Z * 37, top + (q - mast) * 0.54, 0.91, snow, 8)
            s.rod(mast + Z * 51.1, mast + Z * 107.8, 2.49, snow, 16, 0.518)
            s.rod(mast + Z * 105, mast + Z * 110.33, 0.221, snow)
            s.rod(mast + Z * 110.33, mast + Z * 110.92, 0.33, s.red)
            s.rod(mast + Z * 55.8, mast + Z * 58.42, 10.4, snow, 32, 2.51)
            # Eight stays on each orthogonal arm, 64 in all.
            for i in range(8):
                q = mast + Z * (105.9 - i * 0.27)
                for dx, dy in [(a * (19 + 11.4 * i), 0), (0, b * (15.3 + 9.59 * i))]:
                    s.rod(q, mast - U * dx - V * dy + Z * 56.2, 0.088, snow, 5)
    footing(s.flush("Corner ramps · eight columns and four masts"), "stadium foundations", feet)

    # Open playing-field aperture, roof ribs and the four underside trusses.
    for d in [-1, 1]:
        truss(p(d * 102, -98, 55.55), p(d * 102, 98, 55.55), 6.04, 5.25, 30)
        truss(p(-116, d * 86, 55.55), p(116, d * 86, 55.55), 6.04, 5.25, 34)
        box(0, d * 91.25, 55.94, 274, 65.5, 0.61, canopy)
        box(108.5 * d, 0, 55.94, 57, 117, 0.61, canopy)
        for side in [-1, 1]:
            x0 = 80 * side
            a, b = p(x0, 58.5 * d, 55.72), p(137 * side, 124 * d, 55.72)
            s.rod(a, b, 0.67, snow, 9)
        for i in range(-22, 23):
            s.rod(p(i * 6, d * 59, 55.6), p(i * 6, d * 124, 55.6), 0.21, snow, 6)
        for i in range(-10, 11):
            s.rod(p(d * 80, i * 5.8, 55.6), p(d * 137, i * 5.8, 55.6), 0.21, snow, 6)
        for x in [-1, 1]:
            u = U * d if x < 0 else -V * d
            center = p(0, d * 111, 33) if x < 0 else p(d * 131, 0, 33)
            outside = -s.left(u)
            s.box(center, 41, 0.85, 11, s.black, u)
            v.graphics.panel(center + 0.48 * outside, u, 40.9, 10.84, "rock")
        # Shallow rooftop arch and vertical hangers.
        arch = [p(j * 5.34, d * 58.5, 56.29 + 8.9 * (1 - (j / 15) ** 2)) for j in range(-15, 16)]
        for j, (q, t) in enumerate(pairwise(arch)):
            s.rod(q, t, 0.263, snow, 7)
            if j > 0:
                s.rod(q, p((j - 15) * 5.34, d * 58.5, 56.1), 0.095, snow, 5)
    s.flush("White canopy · cable trusses and open roof")
    campus.stadium(v, p, U, V)
    # Gold disc and hand-set roof lettering, visible in high shots.
    for d in [-1, 1]:
        mid = p(0, 91 * d, 56.29)
        s.rod(mid, mid + Z * 0.06, 21.3, s.bronze, 56)
        s.rod(mid + Z * 0.06, mid + Z * 0.106, 19.62, brass, 56)
        s.rod(mid + Z * 0.106, mid + Z * 0.156, 18.55, s.mat("Roof bronze", "694122"), 56)
        for title, z, size in [("Hard Rock", 1.2, 16.1), ("S T A D I U M", -8.9, 2.81)]:
            f = s.bpy.data.curves.new("Rooftop", "FONT")
            f.body = title
            f.align_x = f.align_y = "CENTER"
            f.shear = 0.12
            f.size = size
            f.extrude = 0.044
            f.resolution_u = 6
            f.materials.append(brass)
            ob = s.bpy.data.objects.new(title, f)
            s.coll.objects.link(ob)
            ob.location = mid - V * d * z + Z * 0.24
            ob.rotation_euler = s.Matrix([U * d, -V * d, Z]).transposed().to_euler()
    s.flush("Rooftop badges")


def paddock(v):
    from events import enclosure
    from native import pennants
    from workshop import Pit, signal_bridge

    s.group("04   /   Paddock Club and starting straight")
    staff = Pit(v)
    # The numbered door drawing looks towards the garages from the
    # fast lane. The start of the fast lane is on the viewer's right.
    # Centre each group on its stationary 2024 fixes in the service lane.
    v.exclude(at(40, 37), U, 292, 33)
    for j, index in enumerate(GARAGES):
        point = s.pt(*s.data["pit"][index])
        x = (point - ORIGIN).dot(U)
        staff.garage(j, at(x, 24.73 + 0.0044 * x, point.z), -U, width=20.9, reach=3.41, doors=3)
        staff.desk(j, v.road.roadside(round(x) % s.N, 1, 0.12), -U, 2.05)
        # Service corridors occupy the space between neighbouring garages.
        if j:
            gap = x - previous - 20.9
            block(x - 10.45 - gap / 2, 29.87, 3.08, gap, 9.72, 4.83, s.iron)
        previous = x
    step = (s.pt(*s.data["pit"][GARAGES[0]]).dot(U) - ORIGIN.dot(U) - 10.45 + 104) / 7
    for j in range(7):
        x = -104 + step * (j + 0.5)
        block(x, 30.55, 3.15, step - 0.05, 10.52, 4.48, snow)
        block(x, 25.18, 2.95, step - 0.44, 0.42, 3.62, s.slate)
        for t in range(10):
            block(x, 24.93, 1.31 + 0.33 * t, step - 0.53, 0.085, 0.063, s.steel)
        v.graphics.panel(at(x, 24.91, 4.97), -U, step - 0.21, 0.65, "grandprix")
    step = 288 / 37
    block(40, 43.12, 3.03, 288, 18.1, 5.31, s.concrete)
    for z, h, w in [(5.76, 0.47, 31.7), (10.42, 0.58, 32.43), (15.65, 0.54, 32.84)]:
        block(40, 36.23, z, 288.24, w, h, snow)
    plate = enclosure(s.flush("Paddock Club · public decks"), at(40, 36.23, 10), U, 288.24, 32.84)
    plate["support_layer"] = "seats"
    for j in range(37):
        x = -104 + (j + 0.5) * step
        for z, y, m in [(6, 25.05, tint), (10.71, 26.95, ink)]:
            block(x, (y + 51.66) * 0.5, z + 2.145, step - 0.066, 51.66 - y, 4.29, m)
            for k in range(5):
                block(x + step * (k / 5 - 0.5), y - 0.09, z + 2.19, 0.091, 0.19, 4.41, s.steel)
            block(x, 21.06, z + 0.43, step, 0.13, 0.85, snow)
            block(x, 21.03, z + 1.02, step, 0.095, 0.052, s.chrome)
            for h in (0.67, 0.86):
                block(x, 20.94, z + h, step, 0.094, 0.052, s.steel)
            if j % 3 == 0:
                block(x - 3.43, 21.61, z + 2.31, 0.47, 0.47, 4.69, snow)
            for m in range(2):
                a = at(x - 1.7 + 3.5 * m, y - 1.3, z)
                s.rod(a, a + Z * 0.98, 0.064, s.steel)
                s.rod(a + Z * 0.97, a + Z * 1.046, 0.6, s.white, 10)
            if z == 6:
                v.graphics.panel(at(x, 20.93, z + 0.32), -U, step - 0.14, 0.57, "exchange")
        # An open pergola runs the length of the roof.
        block(x, 35.4, 19.76, step - 0.028, 23.2, 0.19, canopy)
        block(x, 35.4, 19.53, 0.23, 23.8, 0.32, snow)
        for y in [24.16, 46.71]:
            block(x - 3.37, y, 17.78, 0.24, 0.25, 3.81, snow)
            block(x, y, 19.74, step, 0.28, 0.61, snow)
        block(x, 20.32, 16.33, step, 0.13, 0.79, ink)
        for h in (16.32, 16.74, 17.2):
            block(x, 20.16, h, step, 0.093, 0.079, s.steel)
        for y in [44.6, 49.1]:
            block(x, y, 16.4, 4.56, 2.28, 0.93, s.slate)
            for i in range(7):
                block(x + (i - 3) * 0.58, y, 16.9, 0.26, 2.21, 0.075, s.steel)
        for z, y in [(6.0, 22.6), (10.71, 22.2), (10.71, 24.3), (15.92, 21.7)]:
            v.crowd.row(at(x, y, z), -U, step - 0.85, 0.76, True)
    s.flush("Club louvres · balustrades and roof shades")
    campus.hospitality(v, at, -U, step)
    for x in [-58, 43, 143]:
        for z in [6.1, 10.79]:
            block(x, 71, z, 6.73, 42, 0.34, snow)
            for d in [-1, 1]:
                block(x + 3.2 * d, 71, z + 0.59, 0.21, 42, 1.08, tint)
                block(x + 3.2 * d, 71, z + 1.16, 0.15, 42, 0.13, snow)
            for k in [54, 65, 77, 86]:
                block(x, k, z - 2.79, 1, 1, 5.65, s.concrete)
    s.flush("Bridges to the stadium")
    pennants(s, [at(-99 + 11.6 * j, 25, 24.2) for j in range(24)], [s.mint, s.black, s.coral])
    v.stand(
        "Start and finish west",
        4,
        -1,
        17.9,
        138,
        29,
        "partial",
        footprint=(at(-8.8, -17.75, 1.22), U),
        banner="exchange",
    )
    v.stand(
        "Start and finish east",
        154,
        -1,
        18,
        174,
        29,
        "partial",
        footprint=(at(66 + 87, -17.75, 1.22), U),
        banner="exchange",
    )
    signal_bridge(v, 108, spans=(13.2, 9.04))
    block(109.1, 1.51, 10.01, 21.68, 1.84, 1.53, s.iron)
    v.graphics.panel(at(108.13, 1.51, 10.01), V, 21.6, 1.52, "exchange", 2)
    s.flush("Starting bridge · front panel")
    for x in (-85, 244):
        block(x, -22, 12.51, 3.7, 5.23, 25.6, s.iron)
        block(x, -22, 25.38, 4.2, 5.7, 3.21, s.green)
        v.graphics.panel(at(x - 2.14, -22, 25.38), V, 5.62, 3.1, "time")
        v.graphics.panel(at(x, -19.12, 25.38), U, 4.12, 3.1, "time")
        for j in range(20):
            z = 22.68 - j * 0.9
            for side in (-1, 1):
                block(x + side * 1.9, -22, z, 0.19, 4.97, 0.79, s.black)
            block(x + 2.02, -20.04, z, 0.05, 0.36, 0.68, staff.trim[j // 2])
            block(x + 2.04, -21.69, z, 0.052, 1.48, 0.29, s.white)
            block(x + 2.04, -23.53, z, 0.052, 0.63, 0.29, s.yellow)
            block(x - 2.02, -23.95, z, 0.05, 0.36, 0.68, staff.trim[j // 2])
            for d in (0, 1):
                block(x - 2.04, -22.32 + 1.64 * d, z, 0.052, 1.18, 0.31, s.white if not d else s.yellow)
    s.flush("Timing pylons")
    return staff
