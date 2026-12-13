"""Shanghai pit straight. Local +U points back towards T16, +V to the garages."""

from math import sin, cos, pi
import studio as s
from trackside import Z, footing
from events import Crowd, palette, enclosure

U = s.unit(s.V((0.9742, 0.2257, 0)))
V = s.left(U)
ORIGIN = s.pt(351.67, -89.64, 0)
pearl = s.mat("Titanium cladding", "c7cdd1", 0.34, 0.43)
aluminium = s.mat("Satin finish", "8a989f", 0.42, 0.54)
spandrel = s.mat("Glazing · spandrel", "285063", 0.16, 0.42)
aqua = s.mat("Glazing · float", "5b8795", 0.21, 0.38)
dark = s.mat("Glazing · solar", "192432", 0.18, 0.38)
concourse = s.mat("Ground concrete", "9b9993", grain=5)
red = s.mat("Lacquer · plum", "a41938", 0.38, 0.15)
fabric = s.mat("Architectural membrane", "f3eedc", 0.58, 0.09)


def local(x, y, h=0):
    return ORIGIN + U * x + V * y + Z * h


def slabs(x, y, h, w, d, t, m):
    s.box(local(x, y, h), w, d, t, m, U)


def bottom(v, p):
    base = p.copy()
    base.z = v.floor(base) - 0.115
    return base


def sleeve(c, low, high, r, material, n=52, taper=0):
    ring = [s.az(j * 2 * pi / n) for j in range(n)]
    s.solid([c + u * r + Z * low for u in ring], [c + u * (r + taper) + Z * high for u in ring], material)


def tower(v, x):
    """Elliptical press-bridge support. A double skin and horizontal fins wrap the glass."""
    c = local(x, 37.1)
    v.exclude(c, U, 32.1, 32.2)
    foot = bottom(v, c)
    sleeve(c, min(foot.z, -0.3), 2.16, 15.45, s.iron)
    sleeve(c, 1.95, 27.6, 15.17, spandrel, 72)
    sleeve(c, 27.58, 29.64, 14.6, dark, 72)
    footing(s.flush("Control tower · core"), "tower centre", [foot])
    for i in range(7):
        base = 2.25 + i * 3.55
        sleeve(c, base, base + 0.31, 15.24, s.slate, 72)
        for layer in [0, 0.92, 1.85, 2.78]:
            z = base + layer + 0.34
            sleeve(c, z, z + 0.085, 15.4, pearl if not layer else aluminium, 72)
    # Individual outer panes, reveals and stainless spandrel rails.
    for j in range(72):
        a, b = [c + s.az(i * 2 * pi / 72) * 15.23 for i in (j, j + 1)]
        for k in range(7):
            base = 2.61 + 3.55 * k
            material = [spandrel, spandrel, aqua, s.glasses[1], spandrel, dark][(7 * j + 5 * k) % 6]
            s.panel(a + Z * base, b + Z * base, 3.16, material)
        s.rod(a + Z * 2.15, a + Z * 27.38, 0.055, aluminium, 5)
    for i in range(11):
        a = i * 0.11 - 1.54
        p = c + s.az(a) * 15.33
        s.rod(p + Z * 1.4, p + Z * 26.3, 0.105, s.chrome, 6)
    # Service stair behind the cylinder and the steel bracing at the back.
    for j in range(9):
        slabs(x, 54, 1.6 + j * 3.04, 15.2, 6.8, 0.22, s.concrete)
    for j in (-1, 1):
        slabs(x + j * 6.96, 54, 13.0, 0.52, 6.5, 26.4, s.concrete)
        for i in range(8):
            s.rod(
                local(x + j * 7.48, 51.4, 1.6 + i * 3.04),
                local(x + j * 7.48, 56.6, 4.64 + i * 3.04),
                0.121,
                s.steel,
            )
    s.flush("Press lift · mullions and silver rings")


def wing(v, x):
    """Lens bridge. The ends have near-zero thickness and a small bronze lip."""
    tower(v, x)
    # Both faces are bent in section, with a shallow curve in the belly.
    half = 15.38
    span = 69.7

    def height(t):
        return 29.93 + 0.9 * t * t

    def edge(t, d, side):
        return local(x + side * half, -2.3 + t * span, height(t) + d * (5.22 * (1.0 - t * t) + 0.18))

    for j in range(80):
        a, b = j / 40 - 1, (j + 1) / 40 - 1
        for d in (-1, 1):
            s.poly(
                [edge(a, d, -1), edge(a, d, 1), edge(b, d, 1), edge(b, d, -1)][::d], pearl if d > 0 else aluminium
            )
        for side in (-1, 1):
            s.poly([edge(a, -1, side), edge(b, -1, side), edge(b, 1, side), edge(a, 1, side)][::side], pearl)
            for top in (1, -1):
                p, q = edge(a, top, side), edge(b, top, side)
                s.rod(p, q, 0.204, s.chrome, 7)
                s.rod(p - Z * (0.36 * top), q - Z * (0.36 * top), 0.068, s.iron, 5)
            if j % 2 == 0:
                s.rod(edge(a, 1, side), edge(a, -1, side), 0.026, aluminium, 4)
        if j % 5 == 0:
            s.rod(edge(a, 1, -1), edge(a, 1, 1), 0.08, aluminium, 4)
    for side in (-1, 1):
        sign = local(x + side * (half + 0.05), -2.3, 29.93)
        # Long recessed fascia with rounded ends, plus the short tapered windows.
        s.box(sign, 0.06, 54, 6.95, dark, U)
        for end in (-1, 1):
            p = sign + V * (end * 26.99)
            s.rod(p - U * 0.033, p + U * 0.033, 3.475, dark, 32)
            start = sign + V * (end * 36)
            tip = sign + V * (end * 49.8) + Z * 0.28
            s.rod(start - U * 0.026, start + U * 0.026, 1.65, spandrel, 24)
            s.rod(tip - U * 0.026, tip + U * 0.026, 0.74, spandrel, 18)
            pane = [start - Z * 1.65, tip - Z * 0.74, tip + Z * 0.74, start + Z * 1.65]
            s.poly(pane[:: side * end], spandrel)
            for d in (-1, 1):
                s.rod(start + Z * d * 1.65, tip + Z * d * 0.74, 0.09, s.chrome)
        v.graphics.panel(sign + U * (side * 0.094), V * side, 52.9, 6.9, "bridge")
    for y in (-46, -37, -28, -18, -7, 5, 15):
        pos = local(x, y, 24.58 + (y + 2.3) ** 2 / 810)
        s.rod(pos + Z * 0.86, pos - Z * 0.27, 0.32, s.iron)
        s.box(pos - Z * 0.37, 1.54, 1.55, 0.31, aluminium, U)
        s.box(pos - Z * 0.55, 1.28, 1.3, 0.09, s.lamp, U)
    s.flush("Flying bridge · twin elliptical spans")


def terrace(v, name, c, u, length, rows, rise, step, palette_hex, fill=0.93, bays=None, backs=True):
    """Stepped concrete decks common to the permanent A, H and K stands."""
    side = s.left(u)
    width = step * rows
    bays = bays or round(length / 15.4)
    pitch = length / bays
    v.exclude(c + side * (width / 2), u, length + 1.4, width + 1.2)
    # The top face at each row is the actual contact plane for the crowd.
    for j in range(rows):
        p = c + side * (step * (j + 0.5)) + Z * (rise * j)
        s.box(p - Z * 0.118, length, step + 0.001, 0.236, concourse, u)
        s.box(p - side * (step / 2) - Z * (rise * 0.5 + 0.01), length, 0.068, rise + 0.022, s.concrete, u)
    deck = enclosure(s.flush(name + " · gallery"), c + side * (width * 0.5), u, length, width)
    deck["support_layer"] = "seats"
    piers = []
    a = c - Z * 0.25
    for k in range(bays + 1):
        x = -length * 0.5 + k * pitch
        front = a + u * x
        back = front + side * width + Z * (rise * (rows - 1))
        s.rod(front, back, 0.31, s.concrete, 6)
        for t in (0.035, 0.55, 0.95):
            top = front.lerp(back, t)
            ground = bottom(v, top)
            piers.append(ground)
            s.box((ground + top) * 0.5, 0.59, 0.77, (top - ground).z + 0.5, s.concrete, u)
        s.rod(front + Z * 1.39, back + Z * 1.42, 0.064, s.steel, 5)
        for j in range(0, rows + 1, 2):
            post = front.lerp(back, j / rows)
            s.rod(post - Z * 0.08, post + Z * 1.4, 0.041, s.chrome, 5)
        if k in (0, bays):
            s.rod(front, back, 0.54, pearl, 5)
    fascia = c - Z * 0.73
    s.box(fascia, length + 0.4, 0.4, 1.35, aluminium, u)
    for h in (0.13, 0.55, 0.98):
        s.box(c + Z * h - side * 0.036, length, 0.072, 0.066, s.chrome, u)
    if backs:
        s.box(c + side * (width + 0.08) + Z * (rows * rise - 0.4), length, 0.28, 2.19, s.concrete, u)
    footing(s.flush(name + " · buttresses"), "stand piers", piers)
    crowds = Crowd()
    crowds.seat = palette(name + " seats", palette_hex)
    if name.startswith("B"):
        crowds.shirts = crowds.seat * 3 + crowds.shirts[:3] + [s.white]
    for j in range(rows) if fill else ():
        for k in range(bays):
            center = c + side * (step * (j + 0.53)) + Z * (rise * j) + u * ((k + 0.5) * pitch - length * 0.5)
            crowds.row(center, u, pitch - 1.0, fill)
    return c + side * width + Z * (rows * rise)


def ceiling():
    """Punch lantern wells through the soffit in staggered bands of three colours."""
    lamp = [
        s.mat("Lantern · gold", "ffbc4b", 0.59, 0.08, 0.6),
        s.mat("Lantern · cherry", "f7303f", 0.49, 0.18, 0.26),
        s.mat("Lantern · orange", "ff723b", 0.59, 0.1, 0.48),
    ]
    darkwell = s.mat("Blind lantern", "263137", 0.64, 0.15)
    slabs(-127.6, -43.9, 34.73, 329.6, 56.2, 0.7, pearl)
    for i in range(36):
        x0 = -292.4 + i * 329.6 / 36
        for j in range(6):
            y0 = -72.0 + j * 56.2 / 6
            c = local(x0 + 329.6 / 72, y0 + 56.2 / 12, 31.94)
            if (j * 7 + i * 11) % 4 == 1 or j >= 5:
                s.box(c + Z * 0.075, 329.6 / 36, 56.2 / 6, 0.15, aluminium, U)
                continue
            radius = [0.53, 0.84, 1.46, 0.64, 1.23][(i * 3 + j) % 5]
            centre = c + U * s.uniform(-0.8, 0.8) + V * s.uniform(-0.7, 0.7)
            m = lamp[(i + j * 3) % 3] if (i + j) % 6 != 0 else darkwell
            ring = []
            border = []
            for l in range(24):
                a = pi / 4 + l * pi / 12
                h, v = cos(a), sin(a)
                ring.append(centre + (U * h + V * v) * radius)
                border.append(c + (U * (h * 329.6 / 72) + V * (v * 56.2 / 12)) / max(abs(h), abs(v)))
            for l in range(24):
                p, q = ring[l - 1], ring[l]
                s.poly([q, p, border[l - 1], border[l]][::-1], aluminium)
                s.poly([q, p, p + Z * 1.43, q + Z * 1.43], m)
            s.poly([p + Z * 1.43 for p in ring[::-1]], m)
    for j in range(37):
        x = -292.4 + j * 329.6 / 36
        slabs(x, -43.9, 31.92, 0.058, 56.1, 0.092, pearl)
        slabs(x, -43.9, 35.16, 0.118, 56.2, 0.33, aluminium)
    for y in (-71.94, -15.84):
        slabs(-127.6, y, 33.33, 330.1, 0.31, 2.93, s.steel)
        slabs(-127.6, y + 0.15, 32.13, 330.22, 0.44, 0.43, pearl)
        slabs(-127.6, y + 0.15, 34.78, 330.22, 0.39, 0.22, pearl)
    s.flush("Main roof · recessed lanterns")


def stand_a(v):
    s.group("03   /   Grandstand A and sky galleries")
    wing(v, 52.5)
    wing(v, -307.85)
    colors = "df4024 f5ca48 cc272a fcde92 d45823 95102e dd4333"
    terrace(v, "A · lower tier", local(-127.6, -19.84, 3.97), -U, 388, 23, 0.355, 0.82, colors, 0.95, 24)
    terrace(v, "A · upper tier", local(-127.6, -40.8, 15.06), -U, 388, 22, 0.448, 0.84, colors, 0.90, 24)
    # Glass-fronted hospitality level and stair towers along the outer concourse.
    slabs(-127.6, -31.5, 1.43, 388, 23.1, 4.17, concourse)
    slabs(-127.6, -46.1, 12.96, 389, 11.5, 2.3, dark)
    slabs(-127.6, -40.0, 12.06, 389, 2.58, 0.43, s.steel)
    slabs(-127.6, -62.0, 22.29, 389, 6.5, 2.51, s.slate)
    slabs(-127.6, -61.0, 14.95, 389, 6.2, 0.74, s.concrete)
    for j in range(97):
        x = -319.6 + 4 * j
        slabs(x, -40.32, 13.1, 0.12, 0.24, 2.9, pearl)
        if j % 4 == 0:
            for y in (-69.7, -61.5):
                p = local(x, y, 32.0)
                g = bottom(v, p)
                s.box((g + p) * 0.5, 1.38, 1.6, (p - g).z, s.concrete, U)
                s.rod(local(x, y, 18.7), local(x, -51.0, 31.92), 0.36, s.concrete)
            for k in range(3):
                slabs(x, -65.0, k * 6.8 + 3.5, 15.9, 12.2, 0.47, aluminium)
        elif j % 4 == 2:
            slabs(x, -58.6, 26.0, 14.3, 0.14, 3.92, spandrel)
    for x in (-310.0, 54.0):
        p = local(x, -65.0)
        sleeve(p, -0.54, 29.9, 5.6, s.concrete)
        sleeve(p, 1.0, 28.55, 5.73, red)
        for k in range(9):
            sleeve(p, 1.1 + k * 3.15, 1.45 + k * 3.15, 6.37, pearl)
        for t in range(5):
            slabs(x, -70.35, 1.96 + t * 5.02, 17.2, 4.6, 0.43, s.concrete)
        for end in (-1, 1):
            for k in range(10):
                a = local(x + end * 8.6, -71.9, 1.6 + k * 2.49)
                s.rod(a, a + U * (-end * 7.55) + Z * 2.54, 0.76, s.steel, 5)
    s.flush("Grandstand A · stair cores and glazed lounges")
    ceiling()


def paddock(v):
    from workshop import Pit, signal_bridge
    from park import reuse
    from native import pennants

    s.group("04   /   Jiading team building and start line")
    v.exclude(local(-127.6, 38.9), U, 324, 35)
    pit = Pit(v)
    poles = []
    # Two bright fasciae below the uninterrupted glazed club, with the passages
    # and rooftop boxes set back behind the full-length shade lip.
    slabs(-127.6, 44.0, 2.12, 322.2, 21.1, 5.55, concourse)
    slabs(-127.6, 39.0, 4.57, 322.2, 34.2, 0.56, pearl)
    slabs(-127.6, 41.0, 7.31, 322.2, 30.0, 5.04, spandrel)
    slabs(-127.6, 38.88, 10.1, 322.2, 35.36, 0.68, pearl)
    slabs(-127.6, 39.62, 11.18, 322.2, 31.7, 0.39, aluminium)
    for x in (-277.65, 22.45):
        slabs(x, 28.2, 2.91, 21.8, 11.4, 6.63, dark)
        for j in range(7):
            slabs(x - 9 + j * 3, 22.45, 2.41, 0.13, 0.28, 5.04, aluminium)
    for y, z in ((21.75, 5.04), (21.21, 9.91)):
        slabs(-127.6, y, z, 322.23, 0.36, 1.18, pearl)
        v.graphics.panel(local(-127.6, y - 0.193, z), U, 322.2, 1.16, "depot", 38)
    for x in (-281, -128, 25):
        slabs(x, 20.93, 7.3, 10.9, 0.47, 4.52, s.iron)
        v.graphics.panel(local(x, 20.67, 7.3), U, 10.82, 4.48, "event")
    for j in range(102):
        x = -288.65 + (j + 0.5) * 322.1 / 102.0
        m = [aqua, dark, spandrel, spandrel, dark, aqua, spandrel][(j * 5 + j // 4) % 7]
        slabs(x, 25.97, 7.22, 3.13, 0.085, 4.71, m)
        slabs(x - 1.57, 25.86, 7.28, 0.096, 0.24, 4.91, aluminium)
        if j % 2 == 0:
            slabs(x, 22.43, 7.11, 0.22, 0.23, 5.19, pearl)
            slabs(x, 24.18, 11.59, 0.09, 0.14, 2.23, s.steel)
        if j % 5 == 0:
            slabs(x, 55.0, 4.75, 14.14, 2.59, 9.57, aluminium)
            slabs(x, 56.51, 2.06, 9.61, 0.71, 4.69, s.slate)
            for a in range(6):
                slabs(x, 56.92, 1.0 + a * 0.48, 9.42, 0.1, 0.061, s.chrome)
    for h in (11.96, 12.57):
        slabs(-127.6, 24.14, h, 322.15, 0.087, 0.09, s.steel)
    for j in range(6):
        x = -11.53 - 51.62 * j
        slabs(x, 38.6, 12.89, 21.76, 17.47, 4.3, spandrel)
        slabs(x, 38.6, 15.13, 23.35, 18.37, 0.59, pearl)
        for d in (-1, 1):
            slabs(x + 10.71 * d, 38.58, 12.9, 0.61, 17.72, 4.26, red)
        for k in range(8):
            slabs(x + 2.91 * (k - 3.5), 29.78, 12.94, 0.132, 0.16, 4.05, aluminium)
        for k in range(5):
            slabs(x + 3.2 * (k - 2), 49.72, 12.45, 2.86, 2.04, 2.51, s.steel)
            slabs(x + 3.2 * (k - 2), 49.72, 13.81, 2.71, 2.08, 0.21, pearl)
        poles.extend(local(x + 6 * i, 30.5, 20.78) for i in (-1, 0, 1))
    s.flush("VIP club · glazed gallery and viewing boxes")
    balcony = local(-127.6, 24.86, 4.91)
    s.box(balcony - Z * 0.083, 322.12, 3.64, 0.166, concourse, U)
    s.flush("Club · spectator balcony")["support_layer"] = "balcony"
    for j in range(125):
        reuse(
            s.choice(list(pit.staff.values())[2:]),
            local(s.uniform(-285, 28), s.uniform(23.19, 24.88), 4.898),
            U,
            s.uniform(0.89, 1.04),
            "balcony",
        )
    for j in range(10):
        x = -253.6 + 28 * j
        pit.garage(j, local(x, 24.21, 0.127), U, width=28, reach=8.2)
        pit.desk(j, local(x, 5.894, 0.071), U)
    # The curved centreline crosses several metres of the grid. A short line
    # of wall mesh follows the fixed pit divider, independent of this drift.
    for j in range(109):
        x = -327 + j * 3.35
        a = local(x, 6.135, 0.91)
        s.rod(a, a + Z * 2.74, 0.057, s.chrome, 5)
        s.rod(a + Z * 2.74, a + Z * 3.18 - V * 0.41, 0.064, s.chrome, 5)
        for z in (1.84, 3.65):
            slabs(x + 1.675, 6.14, z, 3.35, 0.039, 0.053, s.steel)
    s.flush("Pit wall · vertical returns")
    pennants(s, poles, [s.red, s.red, s.white, s.navy, s.red, s.gold])
    signal_bridge(v, 169, center=-1.1, spans=(13.92, 11.08))
    return pit.staff


def canopy(v, c, u, h):
    """Inverted lotus parasol, central rainwater mast, unequal rim heights."""
    base = bottom(v, c)
    q = base + Z * (h + 0.115)
    side = s.left(u)
    low = q - Z * 4.25
    head = q + Z * 7.68
    s.rod(base, low, 0.92, pearl, 12, 0.67)
    s.rod(low - Z * 0.54, head, 0.38, pearl, 10, 0.192)
    s.rod(low - Z * 1.33, low + Z * 0.48, 0.74, aluminium, 12, 1.55)
    s.rod(head, head + Z * 0.48, 0.23, pearl, 8, 0.154)
    footing(s.flush("Lotus · rainwater column"), "parasol masts", [base])

    def point(i, a):
        theta = i * pi / 24
        radial = (u * (cos(theta) * 16.01) + side * (sin(theta) * 15.16)) * a
        return low + radial + Z * (5.89 * a - 1.64 * a * a)

    for i in range(48):
        for a, b in ((0.062, 0.21), (0.21, 0.41), (0.41, 0.65), (0.65, 0.85), (0.85, 1.0)):
            s.poly([point(i, a), point(i, b), point(i + 1, b), point(i + 1, a)], fabric)
            if i % 4 == 0:
                s.rod(point(i, a) - Z * 0.062, point(i, b) - Z * 0.062, 0.068, pearl, 5)
        lip = point(i, 1)
        s.rod(lip, point(i + 1, 1), 0.144, aluminium, 6)
        if i % 6 == 0:
            s.rod(head - Z * 0.7, lip, 0.041, s.chrome, 4)
            s.rod(lip - Z * 0.26, lip + Z * 0.69, 0.067, pearl, 5)
            v0 = s.unit(lip - c)
            s.box(lip + Z * 0.67, 0.66, 0.51, 0.33, s.steel, v0)
            s.box(lip + Z * 0.48, 0.59, 0.42, 0.05, s.lamp, v0)
    s.flush("Lotus · tension ring and radial gussets")


def terraces(v):
    s.group("05   /   T14 · lotus grandstands")
    centers = {}
    for i, kind, h, _, ring in s.data["structures"]:
        if kind == "roof" and 1371940383 <= i <= 1371940408:
            x, y = zip(*ring)
            centers[i] = (s.pt((min(x) + max(x)) * 0.5, (min(y) + max(y)) * 0.5), h)
    if len(centers) != 26:
        raise ValueError("Incomplete T14 canopy footprints")
    for name, a, b, first in [
        ("H", s.pt(763.7, -145.6), s.pt(926.1, 101.6), 1371940383),
        ("K", s.pt(850.6, 159.1), s.pt(677.1, -83.7), 1371940396),
    ]:
        u = s.unit(b - a)
        t = s.left(u)
        front = (a + b) * 0.5 + t * 0.24 + Z * 2.42
        width = (b - a).length
        back = terrace(
            v, name, front, u, width, 29, 0.38, 0.823, "efbd50 ecaa31 ee7e37 d63b2b 974143 8e535a", 0.92, 19
        )
        for j in range(13):
            c, h = centers[first + j]
            canopy(v, c, u, h)
            x = back + u * ((c - back).dot(u))
            lower = bottom(v, x)
            s.box((x + lower) * 0.5 + t * 2.59, 5.76, 5.18, (x - lower).z, s.slate, u)
            for k in range(4):
                p = x + t * 3.22 - Z * (k * 3.07)
                s.box(p, 6.36, 6.56, 0.32, pearl, u)
                s.rod(p - t * 2.86, p + t * 2.57 - Z * 3.07, 0.61, s.steel, 5)
            s.flush("Grandstand " + name + " · concourse stairs")


def fan_curve(v):
    """B wraps around the crest. Two stepped seating levels share a concourse."""
    s.group("06   /   Opening spiral · grandstand B and the grass banks")
    for name, begin, end, shift, rows in [
        ("B1", (-41.7, 27.7), (-197.2, 68.9), 9.6, 18),
        ("B2 east", (-201.0, 84.6), (-241.0, 95.1), 3.2, 11),
        ("B2 west", (-245.0, 96.0), (-284.0, 69.0), 3.8, 11),
        ("B3 south", (-279.2, 59.4), (-309.6, -6.4), 0.4, 15),
        ("B3 north", (-310.0, -9.0), (-315.0, -113.0), 0.4, 15),
    ]:
        a, b = s.pt(*begin), s.pt(*end)
        u = s.unit(b - a)
        t = s.left(u)
        c = (a + b) * 0.5 + t * shift
        c.z = max(v.floor(a), v.floor(b), v.floor(c), 3.1) + 2.14
        length = (b - a).length - 2.33
        seats = (
            "7f305f c34476 c9294b 662451 93276f f1a8cc" if name == "B1" else "c10c18 ed4148 ad1022 f0514b 7a1328"
        )
        if name.startswith("B3"):
            # The unused far bank carries a single race-weekend illustration
            # draped over the seats. Its front edge sits above a deep return.
            deck = terrace(v, name, c, u, length, 32, 0.506, 0.79, seats, 0, backs=False)
            front = c - t * 0.22 + Z * 0.48
            rear = deck + Z * 0.65
            w = u * (length * 0.5)
            v.graphics.quad([front - w, front + w, rear + w, rear - w], "circuit")
            for d in (-1, 1):
                s.rod(front + w * d, rear + w * d, 0.19, red, 7)
                s.poly([front + w * d, rear + w * d, rear + w * d - Z * 16.8], s.iron)
            s.box(front - Z * 2.01, length, 0.68, 3.96, s.iron, u)
            s.flush(name + " · seating cover")
            continue
        back = terrace(v, name + " · lower", c, u, length, rows, 0.395, 0.824, seats, 0.98, backs=False)
        upper = back + t * 1.94 + Z * 1.49
        x = terrace(v, name + " · upper", upper, u, length, rows, 0.472, 0.825, seats, 0.96)
        s.box(back + t * 0.85 + Z * 0.16, length, 2.34, 0.48, pearl, u)
        s.box(c - Z * 1.94, length, 0.38, 2.37, concourse, u)
        for j in (0, 1):
            s.box(c + t * 0.25 + Z * (j * 0.7), length, 0.11, 0.074, s.chrome, u)
        for j in range(0, int(length), 10):
            p = x + u * (j - length / 2)
            g = bottom(v, p)
            s.box((p + g) * 0.5 + t * 0.61, 0.41, 1.58, (p - g).z + 0.61, pearl, u)
            s.rod(p + t * 0.7, back - Z * 0.56, 0.26, s.steel, 5)
        if name.startswith("B2"):
            roof = x - t * 9.5 + Z * 4.48
            s.box(roof, length + 1.5, 22, 0.76, pearl, u)
            s.box(roof - t * 10.8, length + 1.37, 0.62, 1.12, aluminium, u)
            for k in range(6):
                q = x + u * ((k / 5 - 0.5) * length)
                s.rod(q - Z * 0.4, q + Z * 4.42, 0.258, s.steel, 7)
                s.rod(q + Z * 2.12, q - t * 14.21 + Z * 4.08, 0.19, s.iron, 6)
        s.flush("B · cantilevered apron")
    # Local spectator banks can be seen between the temporary fences at T4,
    # T6 and T14. Place them beyond the runoffs rather than the racing line.
    for a, b, d, n, offset in [
        (1076, 1259, -1, 9, 7.4),
        (1281, 1415, -1, 10, 5.7),
        (1441, 1628, -1, 13, 6.6),
        (2732, 2914, -1, 9, 8.4),
        (3448, 3628, -1, 7, 5.5),
        (4696, 4718, -1, 12, 5.5),
    ]:
        v.embankment(a, b, d, n, offset)
    # The grass berm is set well back beyond the gravel at the hairpin.
    v.lawn(4704, -1, 95, 108, 14, 0.32)


def anting(v):
    s.group("07   /   Anting · red covers on the unused north bleachers")
    for idx, _, _, _, outline in s.data["structures"]:
        if not 156974483 <= idx <= 156974506:
            continue
        points = [s.pt(*q) for q in outline]
        # Read the closest long edge toward the driver. The outer corners
        # deliberately do not project onto the same station on a tight turn.
        a, b = min(
            ((a, b) for a, b in s.ring(points) if (a - b).length > 25),
            key=lambda pair: s.nearest((pair[0] + pair[1]) * 0.5)[1],
        )
        c = (a + b) * 0.5
        u = s.unit(b - a)
        if s.left(u).dot(sum(points, s.V()) * 0.25 - c) < 0:
            u = -u
        inside = s.left(u)
        length = (a - b).length - 0.36
        # Keep the mapped orientation. Move the leading edge behind the
        # expanded 2026 runoff where this differs from the older bleachers.
        k, _ = s.nearest(c)
        delta = max((v.road.roadside(i, -1) - c).dot(inside) for i in range(k - 20, k + 21))
        c += inside * max(0, delta + 2.3)
        c.z = max(3.1, v.floor(c) + 2.1)
        top = c + inside * 15.5 + Z * 9.88
        v.exclude((c + top) * 0.5, u, length, 16.3)
        for j in range(20):
            point = c.lerp(top, (j + 0.5) / 20)
            s.box(point - Z * 0.37, length, 0.78, 0.55, concourse, u)
        enclosure(s.flush("Anting · concrete steps"), (c + top) * 0.5, u, length, 15.5)
        for j in range(6):
            x = (j / 5.0 - 0.5) * length
            q = top + u * x
            p = c + u * x
            for point in (p, q):
                base = bottom(v, point)
                s.rod(base, point - Z * 0.19, 0.24, s.concrete, 5)
            s.rod(p - Z * 0.6, q - Z * 0.6, 0.24, s.steel, 6)
            s.rod(p + Z * 0.13, q + Z * 0.13, 0.038, s.chrome, 5)
        for point in (c, top):
            s.rod(point - u * length * 0.5, point + u * length * 0.5, 0.146, red, 7)
        v.graphics.quad(
            [c - u * length * 0.5, c + u * length * 0.5, top + u * length * 0.5, top - u * length * 0.5], "city"
        )
        s.flush("Anting · canvas frame")


def water_garden(v):
    """Pavilions above the reflecting pool, with fixed walkways back to the pits."""
    s.group("08   /   Team houses on the water")
    omitted = set()
    positions = []
    for idx, _, _, _, ring in s.data["houses"]:
        if not 156346094 <= idx <= 156346205:
            continue
        pts = [s.pt(*q) for q in ring]
        center = sum(pts, s.V()) / len(pts)
        x = (center - ORIGIN).dot(U)
        y = (center - ORIGIN).dot(V)
        if not (-310 < x < 45 and 80 < y < 215):
            continue
        omitted.add(idx)
        positions.append((x, y))
        width = max((p - center).dot(U) for p in pts) * 2 - 0.52
        depth = max((p - center).dot(V) for p in pts) * 2 - 0.52
        v.exclude(center, U, width + 1, depth + 1)
        feet = []
        for dx in (-0.43, 0, 0.43):
            for dy in (-0.44, 0.44):
                cap = local(x + dx * width, y + dy * depth, 1.37)
                base = bottom(v, cap)
                feet.append(base)
                s.box((base + cap) * 0.5, 0.61, 0.65, max(0.62, (cap - base).z), s.concrete, U)
        footing(s.flush("Pavilion · stilts"), "pavilion piles", feet)
        slabs(x, y, 1.31, width, depth, 0.53, concourse)
        slabs(x, y, 3.96, width - 2.91, depth - 3.7, 4.99, aqua)
        slabs(x, y, 6.52, width + 0.37, depth + 0.64, 0.48, aluminium)
        slabs(x, y, 6.82, width - 0.43, depth - 0.16, 0.18, pearl)
        for side in (-1, 1):
            for u, d, w, t in ((U, V, width, depth), (V, -U, depth, width)):
                edge = center + d * (side * (t * 0.5 - 1.42))
                for k in range(7):
                    p = edge + u * ((k / 6 - 0.5) * (w - 2.94))
                    s.box(p + Z * 3.91, 0.12, 0.8, 4.73, pearl, u)
                    if k < 6:
                        s.box(
                            p + u * ((w - 2.94) / 12) + Z * 3.99,
                            (w - 3.48) / 6,
                            0.15,
                            4.32,
                            s.choice([aqua, spandrel, s.glasses[2], aqua]),
                            u,
                        )
                for level in (1.91, 2.37, 2.72):
                    s.box(edge + d * side * 1.24 + Z * level, w - 0.21, 0.076, 0.063, s.chrome, u)
        s.flush("Pavilion · deep eaves and sun screens")
    if len(positions) != 26:
        raise ValueError("Pavilion footprints missing")
    slabs(-135.0, 71.46, 0.13, 311.7, 21.94, 0.52, concourse)
    # Narrow aisles run along the edges of the clusters, with short spurs.
    for x, y, w, d in [
        (-135.0, 118.64, 305.0, 2.87),
        (-84, 154.4, 239, 2.63),
        (-193, 118, 3.3, 78),
        (-109, 138, 2.71, 119),
        (-49.5, 141.0, 2.71, 123),
        (-256, 110.0, 2.71, 58),
        (24.4, 127.0, 2.71, 96),
        (-6.3, 185, 29.0, 2.7),
    ]:
        slabs(x, y, 1.44, w, d, 0.29, concourse)
        for side in (-1, 1):
            dx, dy = (0, side * d / 2) if w > d else (side * w / 2, 0)
            slabs(x + dx, y + dy, 2.42, w if w > d else 0.09, d if w < d else 0.09, 0.094, s.steel)
            for i in range(int(max(w, d) // 4.5)):
                t = (i + 0.5) * 4.5 - max(w, d) / 2
                px = x + dx + (t if w > d else 0)
                py = y + dy + (t if w < d else 0)
                slabs(px, py, 1.97, 0.095, 0.095, 1.05, s.chrome)
                if i % 3 == 1:
                    slabs(px, py, -1.4, 0.34, 0.32, 5.87, s.concrete)
    s.flush("Zig-zag paths across the pool")
    return omitted


def skyline(v):
    """The low industrial belt and clusters of slab blocks seen from T7."""
    from architecture import city

    omitted = water_garden(v)
    s.group("09   /   Jiading · paddock, works and skyline")
    city(v, omit=omitted)
    for idx, _, _, dist, points in s.data["houses"]:
        if dist > 670 or idx in omitted:
            continue
        xy = [s.pt(*p) for p in points]
        lo = s.V((min(p.x for p in xy), min(p.y for p in xy), 0))
        hi = s.V((max(p.x for p in xy), max(p.y for p in xy), 0))
        v.exclude((hi + lo) * 0.5, s.X, hi.x - lo.x, hi.y - lo.y)
    bases = []
    # Slender, grouped flats beyond the elevated road. The footprints and
    # heights of this skyline layer are artistic estimates.
    for x, y, num, angle in [
        (1760, -1560, 9, 0.18),
        (1530, -1933, 6, 0.12),
        (2098, -818, 7, -0.14),
        (-925, -1310, 5, 0.15),
        (-920, -1860, 6, 0.68),
        (-22, 1270, 7, 0.08),
        (360, 1510, 5, -0.24),
    ]:
        u = s.az(angle)
        for j in range(num):
            p = s.pt(x, y) + u * (j * 65.2) + s.left(u) * s.uniform(-54, 74)
            p = bottom(v, p)
            if p.z < -0.7:
                continue
            bases.append(p)
            h = 3.35 * s.rng.randint(15, 28)
            w = s.uniform(23.2, 36.7)
            m = s.choice([pearl, concourse, s.concrete, aluminium])
            s.box(p + Z * (h * 0.5), w, 20.8, h, m, u)
            s.box(p + Z * (h + 2.11), w * 0.61, 13, 4.37, s.slate, u)
            for d in (-1, 1):
                for xoff in (-0.35, 0, 0.35):
                    s.box(
                        p + u * (w * xoff) + s.left(u) * (10.47 * d) + Z * (h * 0.5),
                        w * 0.24,
                        0.56,
                        h * 0.95,
                        spandrel,
                        u,
                    )
                for level in range(2, int(h / 3.35)):
                    s.box(p + Z * (3.35 * level) + s.left(u) * (10.74 * d), w, 0.57, 0.86, m, u)
    footing(s.flush("Distant districts · Anting"), "skyline bases", bases)
    for x in (-319.0, -239.0, -159.0, -79.0, 1.0, 64.0):
        for i in range(5):
            p = local(x + 10.55 * i, -99.57)
            if v.occupied(p, 0.84):
                continue
            p.z = v.floor(p)
            v.tent(p, 9.47, 12.1, U, 3.55)
            v.exclude(p, U, 10, 13)
        s.flush("Plaza · hospitality tents")


def signals(v, staff):
    from autodrome import gantry, street_lamps, guard_rail
    from equipment import Equipment

    s.group("10a  /   Timing, cameras and marshal stations")
    r = v.road
    for station, tile, d in [
        (1078, "time", -1),
        (1314, "time", -1),
        (1686, "air", 1),
        (2037, "energy", -1),
        (2771, "tyre", -1),
        (3882, "depot", -1),
        (4313, "depot", -1),
        (4978, "drive", 1),
    ]:
        gantry(v, station, tile, d)
    for i, d in [
        (393, -1),
        (728, 1),
        (1037, -1),
        (1388, 1),
        (1645, -1),
        (1732, -1),
        (2197, 1),
        (2570, -1),
        (3026, 1),
        (3284, -1),
        (3645, -1),
        (4067, 1),
        (4707, -1),
        (5016, -1),
    ]:
        v.screen(i, d, r.barrier(i, d) + 5.18, 9.67)
    # Timing pylons and square light panels judge distance better than
    # a line of identical adverts, particularly in the final sector.
    for i, d in [(1277, 1), (3047, -1), (3403, -1), (4273, 1), (4948, 1)]:
        p = bottom(v, r.roadside(i, d, 7.6))
        u = r.right[i]
        f = s.left(u)
        s.box(p + Z * 8.5, 3.8, 2.34, 17.57, s.iron, u)
        s.box(p + Z * 17.51, 4.62, 3.02, 0.69, pearl, u)
        for j in range(10):
            s.box(p + Z * (6.51 + j), 3.86, 2.39, 0.78, dark, u)
            for k in (-1, 1):
                s.box(p + Z * (6.51 + j) + u * (0.86 * k), 1.4, 2.41, 0.14, red if j % 3 == 2 else s.steel, u)
        for k in (-1, 1):
            q = p + Z * 17.16 + f * (k * 2.04)
            s.box(q, 6.26, 0.42, 2.87, s.slate, u)
            v.graphics.panel(q + f * (k * 0.23), -u * k, 6.22, 2.8, "time" if i < 2000 else "event")
        v.exclude(p, u, 4.3, 2.8)
        footing(s.flush("Live timing totem"), "timing pylon", [p])
    for i in range(430, 5070, 138):
        d = s.choice([1, -1])
        if 4662 <= i <= 4750:
            continue
        root = r.roadside(i, d, 0.58)
        g = bottom(v, root)
        u = r.right[i]
        point = root + Z * 3.74
        s.rod(g, point, 0.087, s.steel, 6)
        pos = point - u * (d * 1.38)
        s.rod(point, pos, 0.081, s.steel, 6)
        s.box(pos - Z * 0.31, 1.2, 0.23, 0.93, s.black, u)
        s.box(pos - Z * 0.31 - s.left(u) * 0.127, 1.04, 0.032, 0.79, s.slate, u)
    s.flush("Flag light panels")
    # Double-height green fascia on the crest and in the right-hand chute at T4.
    for first, last, d in [(561, 791, -1), (891, 974, 1)]:
        for i in range(first, last, 5):
            a, b = r.roadside(i, d, -0.05, 1.02), r.roadside(min(i + 5, last), d, -0.05, 1.02)
            if d > 0:
                a, b = b, a
            s.panel(a + Z * 0.01, b + Z * 0.01, 1.13, s.iron)
            dx = r.right[i] * (-0.021 * d)
            v.graphics.quad([a + dx, b + dx, b + dx + Z * 1.16, a + dx + Z * 1.16], "time")
            p = bottom(v, a)
            s.rod(p, a + Z * 1.11, 0.05, s.iron, 5)
    s.flush("T2 · elevated fascia")
    street_lamps(
        v,
        [
            (406, 735, -1, 43),
            (892, 1501, -1, 42),
            (1595, 2009, 1, 43),
            (2193, 2665, -1, 44),
            (2668, 3041, 1, 37),
            (3081, 3726, -1, 41),
            (3608, 4398, 1, 42),
            (3610, 4381, -1, 43),
            (4805, 4973, 1, 48),
            (5168, 5260, -1, 45),
        ],
        twins=True,
    )
    guard_rail(
        v,
        [
            (353, 1105, -1),
            (1200, 1490, 1),
            (1855, 2430, 1),
            (2598, 3420, -1),
            (3435, 4435, -1),
            (3699, 4492, 1),
            (4860, 4990, 1),
            (5110, 5318, -1),
        ],
    )
    equipment = Equipment(v, staff)
    # Reserve the measured pit approach and exit before placing vehicles.
    for j in range(0, len(s.data["pit"]) - 10, 9):
        a, b = (s.pt(*s.data["pit"][j + offset]) for offset in (0, 9))
        v.exclude((a + b) * 0.5, s.unit(b - a), 10.5, 9.56)
    for j, i in enumerate(
        [
            334,
            493,
            687,
            822,
            940,
            1095,
            1220,
            1425,
            1533,
            1679,
            1814,
            1988,
            2064,
            2220,
            2319,
            2456,
            2538,
            2673,
            2797,
            2953,
            3051,
            3150,
            3311,
            3466,
            3583,
            3700,
            3868,
            4020,
            4147,
            4287,
            4459,
            4621,
            4698,
            4791,
            4923,
            5040,
            5141,
            5238,
        ]
    ):
        d = -1 if j % 3 != 2 else 1
        if 4680 < i < 4778:
            d = -1
        equipment.post(i, d)
        equipment.post(i + 14, d, True)
        u = s.heading(i)
        for off, model, w, h in [(-9, s.choice(equipment.vans), 6.18, 2.42), (6, equipment.genset, 3.68, 2.14)]:
            equipment.place(model, r.roadside(i, d, 5.54) + u * off, u, w, h)
    for i, d in [
        (1080, -1),
        (1529, -1),
        (2224, -1),
        (3013, 1),
        (3450, 1),
        (4704, -1),
        (5080, -1),
    ]:
        equipment.place(equipment.hoist, r.roadside(i, d, 13.63), s.heading(i), 9.95, 3.56)
    for j in range(25):
        x = -282 + 12.2 * j
        equipment.place(s.choice(equipment.vans), local(x, 62.93), U, 6, 2.44)


def trees(v):
    from park import Park, broadleaf

    s.group("10b  /   Shelter belts, avenues and trackside planting")
    park = Park(v, broadleaf)
    for start, stop, d, offset, spacing, h in [
        (379, 427, 1, 19, 9, 6),
        (604, 713, -1, 17, 8, 8),
        (731, 948, -1, 14, 7, 10),
        (928, 1098, 1, 7, 6, 10),
        (1011, 1450, -1, 31, 7, 14),
        (1500, 1611, -1, 23, 6, 11),
        (1621, 1665, 1, 24, 8, 11),
        (1841, 1987, -1, 9, 8, 10),
        (1968, 2145, -1, 15, 7, 12),
        (2193, 2287, 1, 13, 9, 6),
        (2311, 2427, -1, 15, 6, 13),
        (2586, 2653, 1, 15, 8, 9),
        (2590, 3050, -1, 19, 7, 15),
        (2774, 3060, 1, 32, 8, 10),
        (3050, 3235, 1, 16, 7, 10),
        (3158, 3534, -1, 47, 7, 11),
        (3522, 3798, -1, 26, 8, 14),
        (3675, 4303, -1, 92, 10, 9),
        (3698, 4123, 1, 29, 8, 11),
        (4441, 4623, -1, 39, 8, 11),
        (4634, 4754, -1, 76, 9, 10),
        (4812, 4940, -1, 51, 9, 12),
        (5039, 5290, -1, 21, 6, 12),
    ]:
        park.avenue(start, stop, d, offset, spacing, h)
        if spacing < 8:
            park.avenue(start + 2, stop, d, offset + 8, spacing, h * 0.91)
        park.undergrowth(start, stop, d, offset - 1.1, 3)
    for p in s.data["trees"]:
        park.plant(s.pt(*p), s.uniform(9.1, 17.4), minimum=5.2)
    for xa, ya, xb, yb in [
        (-810, 114, -497, -1119),
        (-981, -104, -1090, -900),
        (-490, -762, -361, -1435),
        (-316, -1146, 1154, -1267),
        (-190, -1195, 960, -1349),
        (365, -971, 1076, -849),
        (298, -1110, 1296, -995),
        (1038, -642, 1206, 306),
        (-336, 298, 564, 591),
        (41, 253, 770, 381),
        (397, 380, 1268, 371),
        (656, -823, 931, -315),
        (509, -798, 1014, -191),
        (-67, -657, -301, -507),
    ]:
        a, b = s.pt(xa, ya), s.pt(xb, yb)
        n = int((a - b).length / 7.4)
        for i in range(n):
            p = a.lerp(b, i / n) + s.az(s.uniform(0, 6.28)) * s.uniform(0, 5.9)
            park.plant(p, s.uniform(9.3, 17.26))
    for x in range(-294, 45, 9):
        park.plant(local(x, -78.16), s.uniform(10, 13))
        park.plant(local(x, 76.34), s.uniform(6, 9))
    s.bpy.data.orphans_purge(do_recursive=True)
