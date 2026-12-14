"""Monza's arcaded pit building, Podio, paddock and covered grandstands."""

from math import sin, cos, pi
import studio as s
import workshop
from events import palette
from trackside import attribute

Z = s.Z
U = s.unit(s.pt(0.101, -0.99489))
V = -s.left(U)
zinc = s.mat("Pit roof · zinc white", "dcdfdc", 0.51, 0.25)
ivory = s.mat("Stand canopies", "e7e8dc", 0.53, 0.17)
rosso = s.mat("Scuderia red", "d81025")
verde = s.mat("Verde", "008349")
ocean = s.mat("Painted structure", "193c5c", 0.41, 0.3)
soot = s.mat("Soffit", "30383c")
glass = [
    s.mat("Glazing · pit boxes", c, 0.19, 0.44) for c in ("213c48", "385666", "334858", "2d424e", "425969")
]
sheet = s.mat("Glazed balustrade", "597d8e", 0.25, 0.37)
garage = s.mat("Service doors", "7c8892", 0.58, 0.22)
edges = [s.mat("Steel rib", c, 0.52, 0.19) for c in ("a3acaf", "8e9a9f", "9eaaae")]
MAPPING = ((8, 12), (13, 17), (18, 23), (24, 27), (29, 33), (34, 38), (39, 42), (43, 47), (48, 52), (53, 57))
PITCH = 230.6 / 58


def level(x):
    return 3.0 + (x + 267) * 0.0053


def at(x, y, z=0):
    return U * x + V * y + Z * (level(x) + z)


def box(x, y, z, dx, dy, dz, mat):
    s.box(at(x, y, z), dx, dy, dz, mat, U)


def flag(p, u, size=1.0, team=False):
    """Vertical tricolour with the green at the hoist, or a red fan flag."""
    side = s.left(u)
    s.rod(p - Z * 0.19, p + Z * (3.52 * size), 0.036 * size, zinc, 5)
    with s.local_mesh():
        samples = []
        for j in range(15):
            for i in range(4):
                corners = [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]
                points = [
                    p
                    + size
                    * (
                        Z * (3.43 - 0.35 * y - 0.011 * x)
                        + u * (0.146 * x)
                        + side * (0.12 * sin(0.57 * x + 0.29 * y))
                    )
                    for x, y in corners
                ]
                colour = (verde, s.white, rosso)[j // 5]
                if team:
                    colour = s.yellow if i in (1, 2) and 5 <= j < 9 else rosso
                s.poly(points, colour)
                samples.extend((x / 15, y / 4) for x, y in corners)
        attribute(s.flush("Bandiere · tifosi"), samples, "Flags")


def rail(a, b, height=1.13):
    n = max(1, round((b - a).length / 1.78))
    for i in range(n + 1):
        p = a.lerp(b, i / n)
        s.rod(p, p + Z * height, 0.035, s.chrome, 5)
    for z in (0.19, 0.66, height):
        s.rod(a + Z * z, b + Z * z, 0.029, s.steel, 5)


def box_lane(v, staff):
    """Numbers follow the FIA diagram looking from the fast lane."""

    def middle(i):
        return -302.5 + (i - 2.5) * PITCH

    for team, (first, last) in enumerate(MAPPING):
        x = middle((first + last) * 0.5)
        staff.garage(
            team,
            at(x, 25.84),
            -U,
            width=PITCH * (last - first + 1) - 0.035,
            reach=3.38,
            doors=last - first + 1,
        )
        k = round(x + 267) % s.N
        staff.desk(team, v.road.roadside(k, 1, 0.18), -s.heading(k), pitch=2.34)
    for i in range(3, 61):
        x = middle(i)
        if i != 28:
            box(x, 41.59, 1.31, PITCH, 14.49, 6.9, soot)
            for j in range(8):
                box(x, 48.88, 0.21 + j * 0.479, PITCH - 0.49, 0.16, 0.438, garage)
            if i < 8 or i > 57:
                box(x, 29.98, 1.7, PITCH, 9.42, 5.7, ocean)
                for j in range(7):
                    box(x, 25.18, 0.21 + j * 0.49, PITCH - 0.47, 0.17, 0.469, zinc)
                v.graphics.panel(at(x, 25.12, 3.72), -U, PITCH - 0.25, 0.66, "tyre" if i == 7 else "event")
        else:
            box(x, 37.5, 4.41, PITCH, 23.45, 0.6, soot)
            for j in range(5):
                box(x, 26.4 + j * 4.62, 4.05, 2.54, 0.27, 0.14, s.lamp)
        box(x - PITCH * 0.5, 25.71, 2.19, 0.26, 0.77, 4.86, s.steel)
        box(x, 24.35, 4.39, PITCH, 0.5, 0.58, soot)
        s.label(f"{i:02d}", at(x, 24.08, 4.39), -U, 0.43)
        if i % 2 == 0:
            box(x - 0.23, 49.31, 1.75, 1.1, 1.2, 3.62, s.steel)
    s.flush("Palazzina · 58 box bays, equipment lane and through aisle")

    # A light edge, continuous tinted glazing and the projecting pipe
    # rails below the white roof trusses are visible from the straight.
    for i in range(58):
        x = middle(i + 3)
        for y, z, dy, dz, m in [
            (36.14, 4.72, 25.7, 0.38, zinc),
            (36.27, 6.42, 22.99, 3.11, soot),
            (35.9, 8.27, 26.86, 0.59, zinc),
            (22.55, 8.03, 0.55, 0.3, ocean),
            (23.03, 5.07, 0.15, 0.94, sheet),
            (22.92, 5.59, 0.17, 0.098, s.chrome),
            (23.12, 7.82, 0.31, 0.16, s.steel),
            (24.89, 5.11, 0.47, 0.2, s.black),
        ]:
            box(x, y, z, PITCH + 0.02, dy, dz, m)
        for j in range(3):
            xx = x + (j - 1) * PITCH / 3
            for y in (24.62, 47.85):
                box(xx, y, 6.42, 1.31, 0.19, 2.94, s.choice(glass))
                box(xx - PITCH / 6, y, 6.44, 0.066, 0.25, 3.14, s.steel)
        box(x, 23.14, 6.26, 0.18, 0.18, 3.4, s.chrome)
        if i % 2:
            x -= PITCH * 0.5
            a, b = x - PITCH, x + PITCH
            for y in (23.09, 29.84, 42.39, 48.34):
                s.rod(at(x, y, 8.49), at(x, y, 11.78), 0.097, zinc, 6)
            for j in range(6):
                for lo, hi in ((23.01, 35.95), (35.95, 48.83)):
                    y = lo + (hi - lo) * j / 6
                    end = lo + (hi - lo) * (j + 1) / 6
                    z = 11.58 + 1.52 * (1 - abs(y - 35.95) / 12.94)
                    zz = 11.58 + 1.52 * (1 - abs(end - 35.95) / 12.94)
                    s.rod(at(x, y, z), at(x, end, zz), 0.106, zinc, 6)
                    s.rod(at(x, y, 11.45), at(x, end, zz), 0.055, zinc, 5)
                    if 28 < y < 43 or i % 6 != 1:
                        s.poly([at(a, y, z), at(a, end, zz), at(b, end, zz), at(b, y, z)], ivory)
            s.rod(at(x, 22.28, 11.45), at(x, 49.2, 11.45), 0.088, zinc, 5)
            for y in (22.91, 47.8):
                s.rod(at(a, y, 11.62), at(b, y, 11.62), 0.088, zinc, 5)
                s.rod(at(a, y, 11.62), at(x, y, 8.58), 0.063, s.steel, 5)
                s.rod(at(b, y, 11.62), at(x, y, 8.58), 0.063, s.steel, 5)
            box(x, 36, 8.72, 7.98, 27.3, 0.14, zinc)
            v.crowd.row(at(x, 23.93, 8.79), -U, 7.7, 0.82, True, "terrace")
            rail(at(a, 22.55, 8.63), at(b, 22.55, 8.63))
            box(x, 44.02, 9.52, 6.1, 5.81, 1.36, s.white)
    terrace = s.flush("Palazzina · glazed loggia and triangular canopy trusses")
    terrace["support_layer"] = "terrace"
    v.exclude(at(-187.2, 36.6), U, 233.6, 29)


def podio(v):
    """Circular podium cantilevered over the pit wall, without a pier
    on the track or the fast lane. The link lands at the upper loggia.
    """
    x = -276.65
    c = s.pt(*s.data["podium"], level(x) + 8.58)
    for h, d, r, m in [(-1.66, 0.42, 4.97, soot), (-1.26, 1.2, 5.43, s.black), (-0.13, 0.16, 5.46, zinc)]:
        s.rod(c + Z * h, c + Z * (h + d), r, m, 64)
    fabric = []
    for j in range(20):

        def rim(k, z, r=5.45):
            a = (k - 10) * pi / 12
            return c + (U * sin(a) - V * cos(a)) * r + Z * z

        a, b = rim(j, 0), rim(j + 1, 0)
        s.rod(a, rim(j, 1.24, 5.29), 0.059, s.steel, 5)
        for h in (0.24, 0.59, 1.21):
            r = 5.46 - 0.144 * h
            s.rod(rim(j, h, r), rim(j + 1, h, r), 0.028, s.chrome, 5)
        fabric.append([a, rim(j, 1.21, 5.29), rim(j + 1, 1.21, 5.29), b])
        if j % 3 == 0:
            v.graphics.panel(rim(j + 1.5, -0.66, 5.5), s.unit(a - b), 2.2, 0.63, "event")
    box(x, 19.11, 7.85, 3.84, 12, 1.37, soot)
    for dx in [-1, 1]:
        rail(at(x + dx * 1.87, 14.72, 8.43), at(x + dx * 1.87, 24.06, 8.43))
        s.rod(at(x + dx * 1.84, 13.45, 7.34), at(x + dx * 1.84, 24.08, 5.33), 0.31, s.iron, 6)
    s.box(c + V * 1.39 + Z * 2.23, 8.11, 0.61, 4.56, s.black, U)
    for j in range(6):
        for i in range(4):
            tile = ("time", "tyre", "event", "sea")[(i + j) % 4]
            v.graphics.panel(
                c + V * 1.06 + U * ((i - 1.5) * 1.92) + Z * (0.93 + 0.57 * j), -U, 1.72, 0.44, tile
            )
    for i, h in enumerate((0.26, 0.66, 0.38)):
        a = c + U * ((i - 1) * 1.84) - V * 0.2
        s.box(a + Z * (h / 2), 1.79, 1.8, h, s.iron, U)
        s.box(a + Z * h, 1.74, 1.75, 0.055, zinc, U)
    s.flush("Podio · cantilever, steps and balcony")
    # Use separate panels so the fine wire fabric has its own UV scale.
    for quad in fabric:
        s.poly(quad, v.road.cloth)
    mesh = s.flush("Mesh fence · podium")
    uv = mesh.data.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", [v for _ in fabric for v in (0, 0, 0, 1.21, 1.4, 1.21, 1.4, 0)])
    for sign in (-1, 1):
        flag(c + U * sign * 3.95 + V * 1.16, U * sign, 1.28)
    for j in range(2):
        p = at(-263.9 + j * 12.41, 20.26, 7.28)
        s.box(p, 0.22, 5.44, 2.29, s.black, U)
        v.graphics.panel(p - U * 0.13, V, 5.3, 2.14, "time")
        s.rod(p + V * 2.5, p + V * 6, 0.17, zinc)
        center = p - U * 0.28
        s.rod(center, center - U * 0.19, 0.94, s.bronze, 36)
        s.rod(center - U * 0.19, center - U * 0.23, 0.88, s.white, 36)
        for angle, length in ((0.32, 0.68), (2.14, 0.46)):
            q = center - U * 0.26
            s.rod(q, q + (V * sin(angle) + Z * cos(angle)) * length, 0.052, s.black, 5)
    s.flush("Pit clocks")


def direction(v):
    """Stepped control tower and square roof over the hospitality terrace."""
    for x, length, tall in [(-47, 21, 4), (-2.46, 68.55, 3)]:
        box(x, 36.06, 2.11, length, 26.8, 6.22, soot)
        for j in range(tall):
            h = 4.87 + j * 3.44
            y0 = 19.88 - 0.42 * j
            box(x, 34.4, h + 0.29, length, 31.89, 0.58, zinc)
            box(x, 35.51, h + 1.96, length - 0.07, 26.71, 2.89, soot)
            n = round(length / 2.35)
            for i in range(n):
                xx = x + length * ((i + 0.5) / n - 0.5)
                box(xx, y0, h + 1.93, length / n - 0.06, 0.23, 2.86, s.choice(glass))
                box(xx + length / n * 0.5, y0 - 0.08, h + 1.98, 0.094, 0.38, 3.07, s.chrome)
            for d in (-1, 1):
                box(x + d * (length * 0.5 - 0.05), 33.58, h + 1.92, 0.12, 30, 2.88, s.choice(glass))
                for y in range(19, 49, 3):
                    box(x + d * (length * 0.5 + 0.07), y, h + 1.83, 0.29, 0.11, 3.74, zinc)
            box(x, 18.34, h + 0.88, length, 0.14, 0.68, sheet)
            box(x, 18.25, h + 1.26, length, 0.13, 0.11, s.chrome)
        top = 4.87 + tall * 3.44
        box(x, 34.26, top, length + 1.13, 34.18, 0.73, ivory)
        box(x, 34.38, top + 0.37, length + 0.31, 33, 0.18, s.steel)
        for side in (-1, 1):
            for y in (21.9, 30.4, 38.8, 47.8):
                box(x + side * (length * 0.5 - 1.26), y, 2.1, 0.62, 0.56, 6.54, s.white)
        rail(at(x - length * 0.5, 17.34, top + 0.38), at(x + length * 0.5, 17.34, top + 0.38))
        v.exclude(at(x, 35.44), U, length + 1.8, 34.9)
    for i in range(6):
        x = -49 + i * 1.34
        p = at(x, 37.35, 18.82)
        s.rod(p, p + Z * (6.24 + i % 3 * 2), 0.066, s.iron, 6)
        s.box(p + Z * (5.28 + i % 3 * 2), 0.39, 0.69, 1.51, zinc, U)
    for j in range(12):
        flag(at(-32.4 + 5.37 * j, 18.91, 15.61), -U, 1.06, team=j % 4 == 0)
    s.label("AUTODROMO   NAZIONALE   MONZA", at(-2.4, 17.12, 15.16), -U, 0.81, soot)
    s.flush("Direzione gara · roof, radio masts and hospitality loggias")


def build(v):
    s.group("04   /   Palazzina box e tribuna d'onore")
    staff = workshop.Pit(v)
    v.crowd.shirts = palette("Tifosi", "cf1c22 ed292e b91114 9b101f ef4439 f8ead5 1c2a42 6b2326 f77110")
    box_lane(v, staff)
    podio(v)
    direction(v)
    tribuna(v)
    podium_entry(v)
    workshop.signal_bridge(v, 282, height=7.94)
    return staff


def tribuna(v):
    """The three white canopies are different spans over two levels.
    The lower aluminium bleachers stand between them and the catch fence.
    """
    for name, a, b, y, rows, rise, lift in [
        ("Laterale Destra", -271.5, -51, -23.1, 28, 0.401, 3.14),
        ("Centrale", -34.9, 32.9, -28.59, 27, 0.44, 4.8),
        ("Laterale Sinistra", 46.7, 120.6, -25, 25, 0.408, 3.5),
    ]:
        x = (a + b) * 0.5
        w = b - a
        base = at(x, y)
        v.plinth = s.concrete
        v.stand(
            "Tribuna " + name, 0, -1, 0, w, rows, rise=rise, deck=lift, occupancy=0.973, footprint=(base, U)
        )
        v.plinth = None
        depth = rows * 0.84
        top = base + Z * (lift + rows * rise + 3.08)
        spans = round(w / 12.25)

        # An unbroken sloped zinc roof with a narrow trussed edge.
        def point(q, h):
            return top + U * q - V * h - Z * (0.054 * h)

        p = [
            point(z, h)
            for z, h in (
                (-w * 0.5 - 0.53, -1.84),
                (w * 0.5 + 0.53, -1.84),
                (w * 0.5 + 0.53, depth + 1.27),
                (-w * 0.5 - 0.53, depth + 1.27),
            )
        ]
        s.solid(p, [c + Z * 0.33 for c in p], ivory)
        for j in range(spans + 1):
            off = w * (j / spans - 0.5)
            lip = point(off, -1.81)
            back = point(off, depth + 1.22)
            for h in (0, 0.66):
                s.rod(lip - Z * h, back - Z * h, 0.089, zinc, 5)
            for i in range(11):
                s.rod(
                    lip.lerp(back, i / 11) - Z * (i % 2 * 0.66),
                    lip.lerp(back, (i + 1) / 11) - Z * ((i + 1) % 2 * 0.66),
                    0.052,
                    zinc,
                    5,
                )
            for h in (2.23, depth - 1.01):
                high = point(off, h)
                low = base + U * off - V * h + Z * (lift + h / 0.84 * rise - 0.26)
                s.box((high + low) * 0.5, 0.36, 0.39, (high - low).length, ocean, U)
                for d in (-1, 1):
                    s.rod(high - Z * 1.44, high + V * d * 1.83, 0.106, s.steel, 5)
            if j != spans:
                z = point(off + 0.5 * w / spans, depth + 0.64)
                s.box(z - Z * 1.62, w / spans, 0.19, 3.22, ocean, U)
                for h in range(5):
                    s.rod(
                        point(off + h * 0.2 * w / spans, -1.78) + Z * 0.33,
                        point(off + h * 0.2 * w / spans, depth + 1.18) + Z * 0.33,
                        0.039,
                        zinc,
                        4,
                    )
            if j % 2 == 0:
                flag(base + U * off + V * 0.17 + Z * (lift + 0.59), U, 1.07, j % 4 == 0)
        s.flush(name + " · concrete frame and canopy")
        # Steps to the white front boxes under the cantilever.
        for j in range(round(w / 40)):
            c = base + V * 0.4 + U * ((j + 0.5) / round(w / 40) - 0.5) * w
            for h in range(round(lift / 0.19)):
                s.box(c + U * (0.29 * h) + Z * (0.19 * h), 0.299, 1.27, 0.21, zinc, U)
        s.flush(name + " · access stairs")
    for i, (a, b) in enumerate([(-260, -196), (-184, -126), (-113, -57), (-33, 31), (47, 117)]):
        c = at((a + b) * 0.5, -17.45 if i < 3 else -18.43)
        v.stand(
            "Gradinata bassa %d" % i,
            0,
            -1,
            0,
            b - a,
            5,
            rise=0.313,
            deck=0.81,
            occupancy=0.9,
            footprint=(c, U),
        )
    v.stand("Tribuna box", 358, 1, 30, 69.21, 12, deck=2.36, footprint=(at(91.9, 21.4), -U))
    for i in range(5):
        x = 67 + 12.4 * i
        flag(at(x, 22.37, 2.73), -U, 1.03, i % 3 == 0)
    s.flush("Tribuna box · flags")


def podium_entry(v):
    """Glazed base of race control, car park entrance and the yellow
    full-width bridge over the control line by the hanging podium.
    """
    for j in range(34):
        x = -56.2 + 2.55 * j
        if -36.5 < x < -34.8:
            continue
        box(x, 22.57, 1.84, 2.52, 0.21, 3.64, s.choice(glass))
        box(x - 1.25, 22.29, 1.98, 0.138, 0.54, 4.21, zinc)
        box(x, 22.29, 3.81, 2.56, 0.34, 0.27, ivory)
        box(x, 22.36, 0.63, 2.52, 0.29, 0.16, s.chrome)
        if j % 5 == 1:
            box(x, 22.22, 1.36, 0.092, 0.12, 2.51, zinc)
            box(x, 22.13, 1.28, 0.47, 0.11, 0.049, s.chrome)
            box(x, 22.31, 2.72, 2.49, 0.44, 0.15, s.white)
        if j % 2:
            box(x, 21.36, 4.82, 1.07, 3.62, 0.24, s.steel)
            box(x, 20.11, 4.67, 0.92, 0.26, 0.09, s.lamp)
    for j in range(3):
        x = -339 + j * 7
        box(x, 25.9, 0.94, 6.89, 9.34, 3.74, soot)
        box(x, 25.9, 3.31, 6.89, 9.75, 1.14, ivory)
        for dz in range(10):
            box(x, 21.17, 0.17 + 0.27 * dz, 6.14, 0.16, 0.23, garage)
    s.flush("Pit lane · access doors, roller shutters and lighting")
    # Join the covered stand to the high platform, outside the pit traffic.
    # The timing bridge meets the leading edge of the round balcony.
    y0 = -23.69
    y1 = 5.24
    x = -276.65
    box(x, (y0 + y1) * 0.5, 6.41, 3.3, y1 - y0, 0.68, s.iron)
    for side in (-1, 1):
        edge = x + 1.6 * side
        box(edge, (y0 + y1) * 0.5, 7.86, 0.32, y1 - y0, 2.8, s.black)
        v.graphics.panel(at(edge + 0.177 * side, (y0 + y1) * 0.5, 7.86), -V * side, y1 - y0, 2.78, "tyre", 3)
        rail(at(edge, y0, 9.22), at(edge, y1, 9.22), 0.83)
    box(x, y0, 3.12, 3.65, 2.16, 7.81, s.concrete)
    for j in range(31):
        box(x + 1.83 + 0.33 * j, y0, 6.64 - 0.226 * j, 0.35, 2.13, 0.32, ivory)
    for side in (-1, 1):
        y = y0 + side * 1.01
        s.rod(at(x + 1.82, y, 7.85), at(x + 11.88, y, 1.06), 0.082, s.chrome, 6)
        s.rod(at(x + 1.69, y, 6.57), at(x + 11.88, y, -0.31), 0.235, s.steel, 5)
    v.exclude(at(x + 4.6, y0), U, 15.4, 2.69)
    s.flush("Rettifilo · covered walkway and access steps")


def hospitality(v, staff):
    """Team transport lane and two offset rows of motorhomes. The stalls
    and hardstanding are modular, unlike the permanent buildings."""
    s.group("04   /   Paddock 1 e 2")
    bays = []
    for n, (first, last) in enumerate(MAPPING):
        x = -302.5 + (0.5 * (first + last) - 2.5) * PITCH
        for i in range(3):
            bays.append((n, at(x + (i - 1) * 4.32, 59.24), V))
    workshop.transporters(v, staff, bays)
    for j in range(10):
        x = -280.81 + 21.51 * (j % 5) * 2.04
        y = 79.6 + 28.14 * (j // 5)
        w = 31.8 if j in (0, 1, 3, 4) else 26.82
        levels = 3 if j in (0, 2, 3, 4) else 2
        color = staff.trim[j]
        for floor in range(levels):
            h = floor * 3.16
            span = w - floor * 2.57
            box(x, y, h + 1.19, span, 13.8, 4.16 if not floor else 3.14, soot)
            for d in (-1, 1):
                box(x, y + d * 6.99, h + 1.73, span - 0.74, 0.34, 2.15, s.choice(glass))
                for k in range(10):
                    box(x + span * (k / 10 - 0.5), y + d * 7.16, h + 1.64, 0.127, 0.141, 2.91, s.chrome)
                box(x, y + d * 7.03, h + 0.59, span, 0.59, 0.42, color)
                box(x + d * span * 0.5, y, h + 1.49, 0.17, 13.83, 2.99, color if j != 1 else zinc)
            box(x, y, h + 3.1, span + 0.9, 15.76, 0.39, zinc if j % 3 else s.slate)
        h = 3.16 * levels
        for d in (-1, 1):
            rail(at(x - span * 0.5, y + d * 7.52, h), at(x + span * 0.5, y + d * 7.52, h))
            for i in (-1, 1):
                flag(at(x + i * (span * 0.5 - 0.39), y + d * 7.32, h), U * i, 0.83, team=j == 2)
            box(x + d * span * 0.26, y, h + 0.86, 4.1, 3.68, 1.45, s.white)
            box(x + d * span * 0.26, y, h + 1.62, 3.61, 3.05, 0.11, s.slate)
        box(x, y - 7.48, h - 1.31, 9.77, 0.32, 2.11, s.black)
        v.graphics.panel(at(x, y - 7.7, h - 1.31), -U, 9.74, 2.09, "team%d" % j)
        v.exclude(at(x, y), U, w + 2.6, 17.26)
    # Old stables and the long, narrow workshop directly behind the tower.
    for x, length, width in ((54.61, 64.6, 12.13), (14.51, 72.2, 7.24)):
        box(x, 93.8, 1.5, width, length, 6.78, s.plaster)
        for i in range(14):
            box(x - width * 0.5 - 0.14, 93.8 + length * (i / 14 - 0.456), 1.83, 0.42, 3.86, 3.64, s.green)
        for d in (-1, 1):
            s.poly(
                [
                    at(x + a, 93.8 + y, z)
                    for a, y, z in (
                        (0, -length * 0.51, 6.24),
                        (d * width * 0.55, -length * 0.51, 4.91),
                        (d * width * 0.55, length * 0.51, 4.91),
                        (0, length * 0.51, 6.24),
                    )
                ],
                s.terracotta,
            )
        v.exclude(at(x, 93.8), U, width + 0.9, length + 1.63)
    s.flush("Motorhomes · hospitality terraces, workshop and stables")


def helipad(v):
    """The yellow letter by the medical centre and the outdoor pool."""
    c = sum([s.pt(*p) for p in s.data["helipad"]], s.V()) / len(s.data["helipad"])
    c.z = v.floor(c) + 0.09
    s.rod(c - Z * 0.46, c, 8.11, garage, 48)
    for i in range(52):

        def rim(j, r):
            return c + Z * 0.014 + r * s.az(2 * pi * j / 52)

        s.poly([rim(i, 7), rim(i, 7.46), rim(i + 1, 7.46), rim(i + 1, 7)], s.white)
    for d in (-1, 1):
        s.box(c + U * d * 1.61 + Z * 0.024, 0.71, 5.88, 0.026, s.yellow, U)
    s.box(c + Z * 0.024, 3.11, 0.67, 0.026, s.yellow, U)
    v.exclude(c, U, 17.61, 17.61)
    p = s.pt(-50, -209)
    u = s.unit(s.pt(0.84, 0.54))
    n = s.left(u)
    p.z = v.floor(p) + 0.13
    s.box(p - Z * 0.206, 22.36, 51.73, 0.43, zinc, u)
    s.box(p + Z * 0.04, 19.34, 49.12, 0.083, s.aqua, u)
    for i in range(7):
        s.box(p + u * (i - 3) * 2.5 + Z * 0.1, 0.086, 48, 0.051, ocean, u)
    for d in (-1, 1):
        for j in range(8):
            s.box(p + n * d * 25.03 + u * (j - 3.5) * 2.5 + Z * 0.13, 0.5, 0.52, 0.24, s.white, u)
    v.exclude(p, u, 26.42, 58.1)
    s.flush("Centro medico · helipad and swimming pool")
