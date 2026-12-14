"""Parco delle Acque Minerali. Athletics, the Santerno and the memorial walks."""

from math import ceil, cos, pi, sin, tau

import studio as s
from imola_paddock import CREAM, ROSSO, VERDE, ZINC
from palazzina import rail
from trackside import Z, footing

STONE = s.mat("Santerno · travertino", "b6ab90", grain=2)
ROAD = s.mat("Viale Dante · strada", "545355", grain=4)
FOAM = s.mat("Santerno · spuma", "bdcdbd")
BRONZE = s.mat("Parco · bronzo", "654f37", 0.56, 0.52)


def stroke(v, a, b, width=0.13, material=None):
    """Drape the painted lines on the same ground triangles as the turf."""
    n = max(1, ceil((b - a).xy.length / 2))
    edge = s.left(s.unit(b - a)) * (width * 0.5)
    prior = None
    for i in range(n + 1):
        c = a.lerp(b, i / n)
        pair = [q + Z * (v.floor(q) + 0.058 - q.z) for q in (c - edge, c + edge)]
        if prior:
            s.poly([prior[0], pair[0], pair[1], prior[1]], material or s.white)
        prior = pair


def pitches(v):
    for sport, coords in s.data["pitches"]:
        if sport not in ("soccer", "tennis"):
            continue
        if coords[0] == coords[-1]:
            coords = coords[:-1]
        if len(coords) != 4:
            continue
        points = [s.pt(*p) for p in coords]
        c = sum(points, s.V()) * 0.25
        if (c - s.pt(-485, 104)).length > 278:
            continue
        u = s.unit(
            max((b - a for a, b in s.ring(points)), key=lambda axis: axis.length)
        )
        n = s.left(u)
        x, y = (min(abs((p - c).dot(d)) for p in points) for d in (u, n))
        v.exclude(c, u, 2 * x + 2, 2 * y + 2)
        if sport == "tennis":
            x, y = min(x - 0.28, 11.88), min(y - 0.26, 5.49)
        for d in (-1, 1):
            end = c + u * d * x
            stroke(v, end - n * y, end + n * y)
            stroke(v, c - u * x + n * y * d, c + u * x + n * y * d)
            if sport == "soccer":
                for depth, half in ((5.5, 9.16), (16.5, 20.16)):
                    a = end - u * d * depth
                    stroke(v, a - n * half, a + n * half)
                    for side in (-1, 1):
                        stroke(v, a + n * side * half, end + n * side * half)
                bar = end + Z * (v.floor(end) + 2.44)
                for sign in (-1, 1):
                    p = end + n * sign * 3.66
                    s.rod(
                        p + Z * (v.floor(p) - 0.12),
                        bar + n * sign * 3.66,
                        0.074,
                        s.white,
                        6,
                    )
                s.rod(bar - n * 3.66, bar + n * 3.66, 0.079, s.white, 6)
            else:
                margin = n * (0.75 * y)
                net = c + u * x * 0.54 * d
                stroke(v, c + margin * d - u * x, c + margin * d + u * x)
                stroke(v, net - margin, net + margin)
                stroke(v, c, net)
        if sport == "soccer":
            stroke(v, c - n * y, c + n * y)
            for a, b in s.ring([c + s.az(j * tau / 36) * 9.15 for j in range(36)]):
                stroke(v, a, b)
        else:
            p, q = c - n * y, c + n * y
            p.z, q.z = v.floor(p), v.floor(q)
            s.panel(p, q, 0.9, s.slate)
            s.rod(p + Z * 0.91, q + Z * 0.91, 0.056, s.white, 5)
    s.flush("Calcio e tennis · tracciati")


def galli(v):
    c, u = [s.pt(*vec) for vec in s.data["stadium"]]
    n = s.left(u)
    v.exclude(c, u, 174, 89.4)
    for j in range(7):
        radius = 36.62 + j * 1.29
        for sign in (-1, 1):
            a = c + u * sign * 42.19
            start = a + n * sign * radius
            stroke(v, start, start - u * sign * 84.38, 0.104, CREAM)
            for i in range(54):
                angle = pi * (i + 1) / 54
                end = a + sign * (u * sin(angle) + n * cos(angle)) * radius
                stroke(v, start, end, 0.104, CREAM)
                start = end
    s.flush("Stadio Romeo Galli · anello dei 400 metri")
    feet = []
    for i, (x, y, width, depth, h) in enumerate(
        (
            (-550.46, 112.31, 54.7, 14.3, 6.68),
            (-532.27, 10.49, 27.5, 4.0, 2.01),
            (-486.2, 32.9, 27.5, 4.0, 2.01),
        )
    ):
        base = s.pt(x, y)
        base.z = v.floor(base) - 0.18
        feet.append(base)
        v.exclude(base, u, width + 1, depth + 1)
        back = n if i else -n
        count = round(depth / 0.82)
        for j in range(count):
            p = base + back * depth * ((j + 0.5) / count - 0.5)
            high = base.z + 0.96 + h * (j / count)
            lo = min(base.z - 0.31, v.floor(p) - 0.45)
            p.z = (lo + high) * 0.5
            s.box(p, width, depth / count, high - lo, s.concrete, u)
            p.z = high + 0.09
            for k in range(5):
                s.box(
                    p + u * width * ((k - 2) / 5),
                    width / 5 - 1.3,
                    0.44,
                    0.25,
                    ROSSO if (k + j) % 7 else CREAM,
                    u,
                )
        if not i:
            s.box(base + Z * 10.2, 56.6, 15.44, 0.43, CREAM, u)
            for j in range(6):
                p = base + u * (j - 2.5) * 10.86 - n * 5.36
                s.rod(p + Z * 5, p + Z * 10.18, 0.18, ZINC, 6)
                s.rod(p + Z * 7.3, p + Z * 9.98 + n * 9.63, 0.13, ZINC, 6)
    for d in (-1, 1):
        for sign in (-1, 1):
            p = c + u * d * 68.7 + n * sign * 37.5
            p.z = v.floor(p) - 0.11
            feet.append(p)
            top = p + Z * 24.6
            axis = s.unit(c - p)
            s.rod(p, top, 0.34, ZINC, 9, 0.126)
            s.box(top, 4.1, 0.46, 2.93, s.slate, s.left(axis))
            for k in range(5):
                for j in range(3):
                    light = top + s.left(axis) * (k - 2) * 0.78 + Z * (j - 1) * 0.91
                    s.box(light + axis * 0.25, 0.71, 0.4, 0.734, CREAM, s.left(axis))
            v.exclude(p, u, 3.4, 3.4)
    footing(s.flush("Galli · copertura e torri faro"), "stadium piers", feet)


def bridge(v, a, b, width):
    u = s.unit(b - a)
    n = s.left(u)
    deck = max(v.floor(a), v.floor(b)) + 0.36
    center = (a + b) * 0.5
    length = (b - a).length
    center.z = deck
    v.exclude(center, u, length + 2, width + 2)
    s.box(center - Z * 0.43, length, width, 0.91, STONE, u)
    s.box(center + Z * 0.04, length, width - 1.54, 0.11, ROAD, u)
    for d in (-1, 1):
        k = center + n * (width - 0.85) * 0.5 * d
        s.box(k + Z * 0.11, length, 0.85, 0.28, CREAM, u)
        rail(k - u * length * 0.5, k + u * length * 0.5)
        s.box(k - n * d * 0.71 + Z * 0.113, length, 0.11, 0.022, CREAM, u)
    for i in range(ceil(length / 6.6) - 1):
        s.box(
            center + u * (i * 6.6 - length * 0.5 + 3.4) + Z * 0.11,
            3.25,
            0.13,
            0.032,
            CREAM,
            u,
        )
    feet = []
    for j in range(6):
        q = a.lerp(b, j / 5)
        for d in (-1, 1):
            p = q + n * d * width * 0.298
            p.z = v.floor(p) - 0.21
            feet.append(p)
            s.rod(p, q + Z * deck + n * d * width * 0.298, 0.84, STONE, 10)
        s.box(q + Z * (deck - 0.98), 2.25, width - 0.22, 0.79, s.concrete, u)
    for sign, p in ((-1, a), (1, b)):
        t = p + u * sign * 14
        t.z = v.floor(t) + 0.074
        p = p + Z * (deck + 0.077)
        for shift in (-1, 1):
            start, end = (k + n * shift * width * 0.5 for k in (p, t))
            rail(start, end)
        top = [
            p - n * width / 2,
            t - n * width / 2,
            t + n * width / 2,
            p + n * width / 2,
        ]
        s.solid([s.V((p.x, p.y, v.floor(p) - 0.27)) for p in top], top, STONE, ROAD)
    footing(s.flush("Santerno · attraversamento"), "bridge piles", feet)


def weir(a, b, high, low, direction):
    """Close the vertical join between the actual surveyed water returns."""
    u = s.unit(b - a)
    w = s.left(u) * direction
    length = (b - a).length
    c = (a + b) * 0.5
    s.box(c + Z * ((high + low) / 2 - 0.32), length, 2.62, high - low + 0.74, STONE, u)
    for sign in (-1, 1):
        s.box(
            c + u * (length * 0.5 - 0.98) * sign + Z * (high - 1.55),
            2.13,
            7.76,
            5.76,
            s.concrete,
            u,
        )
    for i in range(ceil(length / 2)):
        p = a.lerp(b, i / ceil(length / 2))
        q = a.lerp(b, (i + 1) / ceil(length / 2))
        lip = w * 1.26 + Z * (high + 0.11)
        toe = w * 2.48 + Z * (low + 0.11)
        s.poly([p + lip, q + lip, q + toe, p + toe], FOAM)
        s.box((p + q) * 0.5 + toe, 2.12, s.uniform(0.86, 3.12), 0.086, FOAM, u)
    s.flush("Briglia · salto d'acqua")


def santerno(v):
    banks = [s.pt(*p) for p in s.data["bridges"][0]]
    bridge(v, (banks[0] + banks[4]) / 2, (banks[5] + banks[9]) / 2, 8.42)
    bridge(v, s.pt(-1123.01, 670.73), s.pt(-1224.06, 611.56), 9.67)
    weir(s.pt(-1198, 610), s.pt(-1118, 655), 1.73, -2.74, 1)
    weir(s.pt(-261, -107.9), s.pt(-259.7, -168), -2.74, -5.86, -1)


def memorials(v):
    markers = s.data["memorials"]
    feet = []
    for key, name, station, width, material in (
        ("2112865605", "AYRTON SENNA", 1194, 3.16, VERDE),
        ("5167248082", "GILLES VILLENEUVE", 1510, 2.16, ROSSO),
        ("11495410131", "ROLAND RATZENBERGER", 1864, 1.72, ROSSO),
    ):
        p = s.pt(*markers[key])
        p.z = v.floor(p) - 0.12
        feet.append(p)
        # The Austrian plaque is on the outer end wall of Tribuna Tosa,
        # alongside the entry path. The other dedications face the fencing.
        u = s.left(s.unit(s.pt(-18.9, -14))) if station == 1864 else s.heading(station)
        w = -s.left(u)
        v.exclude(p, u, width + 1.2, 3.21)
        if station == 1864:
            s.box(p + Z * 1.62 - w * 0.12, width, 0.41, 3.46, STONE, u)
            q = p + Z * 1.75 + w * 0.10
        else:
            for h, dz, scale in (
                (0.24, 0.6, 1.44),
                (0.64, 0.23, 1.24),
                (1.21, 1.13, 1.0),
            ):
                s.box(p + Z * h, width * scale, 1.24 * scale, dz, STONE, u)
            q = p + Z * 1.27 + w * 0.65
        s.box(q, width * 0.96, 0.088, 0.77, BRONZE, u)
        s.label(name, q + w * 0.064, u, width * 1.51 / len(name), CREAM)
        for h in (0.26, -0.26):
            s.box(q + Z * h + w * 0.044, width * 0.96, 0.036, 0.066, material, u)
        if station != 1194:
            continue
        # A green-and-gold tribute and the collection of cloths tied to the
        # inside catch fence, with the path kept open between them.
        s.box(p + Z * 2.17, 2.68, 0.62, 0.84, VERDE, u)
        s.box(p + Z * 2.61, 2.82, 0.71, 0.12, s.yellow, u)
        for j in range(15):
            k = station - 9 + 2 * j
            d = s.heading(k)
            pos = v.road.roadside(k, -1, -0.079, s.uniform(1.54, 1.91))
            m = (VERDE, CREAM, ROSSO, s.yellow, s.azure)[j % 5]
            s.box(pos, 1.83, 0.036, 0.91, m, d)
            if j % 5 == 0:
                center = pos - s.left(d) * 0.056
                s.poly(
                    [center + y for y in (d * 0.8, Z * 0.435, -d * 0.8, -Z * 0.435)],
                    s.yellow,
                )
                s.rod(center, center - s.left(d) * 0.034, 0.219, s.navy, 12)
    footing(s.flush("Viale dei ricordi · targhe e bandiere"), "memorial bases", feet)


def medical(v):
    ring = [s.pt(*p) for p in s.data["grounds"]["201330301"][:-1]]
    c = sum(ring, s.V()) / len(ring)
    v.exclude(c, s.X, 30, 30)
    for a, b in s.ring([c + s.az(k * tau / 50) * 10.92 for k in range(50)]):
        stroke(v, a, b, 0.59, CREAM)
    for d in (-1, 1):
        p = c + s.X * (2.59 * d)
        stroke(v, p - s.Y * 4.68, p + s.Y * 4.68, 1.17, CREAM)
    stroke(v, c - s.X * 2.61, c + s.X * 2.61, 1.17, CREAM)
    s.flush("Elisuperficie · centro medico")


def build(v):
    s.group("06   /   Parco, impianti sportivi e Santerno")
    pitches(v)
    galli(v)
    santerno(v)
    medical(v)
    memorials(v)
