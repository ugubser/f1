"""Absheron limestone, wrought iron galleries and the modern seafront."""

from math import cos, pi, sin
from random import Random

import studio as s
from trackside import footing, Z

# A few buildings are tagged only as 'yes' or by storey count.
# Allow more space for the stone bases and double-height reception rooms.
HEIGHTS = {
    133641453: 14.2,
    133641457: 18.8,
    133641456: 15.8,
    133847240: 15.3,
    327765450: 12.7,
    299424046: 18.5,
    299424043: 17.7,
    299424044: 20.5,
    299424045: 15.6,
    152110144: 22.6,
    153876715: 19.6,
    217364414: 16.4,
    196291860: 22.1,
    196291852: 16.8,
    196291853: 18.5,
    152192175: 21.8,
    152192176: 17.9,
    152192129: 21.4,
    133160749: 23.3,
    133160753: 21.9,
    249200550: 18.3,
}
MASONRY = [
    s.mat("Absheron stone %d" % i, tint, grain=5)
    for i, tint in enumerate(
        ("cabb99", "d5c8ad", "ede3cb", "cabda9", "d9c296", "c1ac91", "dacdbb")
    )
]
ROOFS = [
    s.mat("Roof %d" % i, tint)
    for i, tint in enumerate(("b4aca0", "716d65", "af7456", "749093", "65707e"))
]
LINTEL = s.mat("Limestone · reveal", "ad987b", grain=4)
DARK = s.mat("Forged iron", "24242a", 0.34, 0.43)
SILL = s.mat("Dressed ashlar", "eee4ca", grain=3)
CREAM = s.mat("Cream sandstone", "ecdaae", grain=4)
SUNSHADE = s.mat("Canvas ochre", "9c5027")
SEAM = s.mat("Mortar · sand", "937d6c")


def fanlight(p, u, width, height, glass, trim=SILL, elaborate=False):
    """Tall glazed opening with recessed masonry and a radial fanlight."""
    n = -s.left(u)
    radius = width * 0.5
    y = p + Z * (height - radius)
    s.panel(p - u * radius, p + u * radius, height - radius, glass)
    crown = [u * cos(pi * j / 10) + Z * sin(pi * j / 10) for j in range(11)]
    s.poly([y + v * radius for v in crown], glass)
    for i, (a, b) in enumerate(zip(crown, crown[1:])):
        lip = 0.22 if i in (4, 5) else 0.148
        s.poly(
            [
                y + v * r + n * z
                for v, r, z in [
                    (a, radius, 0.018),
                    (a, radius + lip, 0.093),
                    (b, radius + lip, 0.093),
                    (b, radius, 0.018),
                ]
            ],
            trim,
        )
        if elaborate and i in (2, 5, 8):
            s.rod(y + n * 0.03, y + a * radius + n * 0.03, 0.03, s.bronze, 4)
    for end in (-1, 1):
        b = p + u * end * (radius + 0.08) + n * 0.036
        s.box(
            b + Z * (height - radius) * 0.5,
            0.155,
            0.18,
            height - radius + 0.06,
            trim,
            u,
        )
        if elaborate:
            s.box(b + Z * (height - radius), 0.31, 0.245, 0.145, trim, u)
    s.box(y + n * 0.049, width, 0.08, 0.116, trim, u)
    s.box(
        p + n * 0.046 + Z * (height - radius) * 0.5,
        0.083,
        0.072,
        height - radius,
        trim,
        u,
    )


def gallery(p, u, width, depth, detail, colour):
    n = -s.left(u)
    s.box(p + n * depth * 0.48, width + 0.23, depth + 0.12, 0.185, colour, u)
    front = p + n * depth
    for h in [0.22, 0.86, 1.035]:
        s.box(front + Z * h, width, 0.064, 0.052, DARK, u)
    count = max(5, round(width / (0.153 if detail else 0.29)))
    for j in range(count + 1):
        b = front + u * (j / count - 0.5) * width
        s.panel(b - u * 0.022, b + u * 0.022, 1.11, DARK)
        if detail and j % 3 == 0:
            s.box(b + Z * 0.52, 0.075, 0.061, 0.135, s.bronze, u)
    for sign in [-1, 1]:
        b = p + sign * u * (width * 0.5)
        s.box(b + n * depth * 0.5 + Z * 1.03, 0.067, depth, 0.066, DARK, u)
        s.rod(b - Z * 0.76 + n * 0.084, b + n * depth * 0.85, 0.081, LINTEL, 5)
        for i in range(5):
            q = b + n * depth * (i / 5)
            s.panel(q - n * 0.018, q + n * 0.018, 1.03, DARK)


def street(a, b, base, height, station, dist, rng, style, wall):
    u = s.unit(b - a)
    n = -s.left(u)
    width = (b - a).length
    c = (a + b) * 0.5 + Z * base
    trim = [SILL, s.plaster, CREAM][style % 3]
    rows = max(2, round(height / 4.05))
    cols = max(1, round((width - 0.63) / (3.34 if style % 2 else 3.77)))
    sx = (width - 0.56) / cols
    sy = height / rows
    fine = dist < 21 and (2440 <= station <= 2850 or 3470 < station < 3810)
    balcony = dist < 29.8 and (style % 5 or fine) and height > 9.8
    # Continuous horizontal courses around a rusticated lower storey.
    for h, d, size, m in [
        (0.3, 0.52, 0.51, LINTEL),
        (sy - 0.14, 0.43, 0.31, LINTEL),
        (sy, 0.67, 0.21, trim),
        (height - 0.45, 0.48, 0.22, trim),
        (height, 0.86, 0.26, LINTEL),
        (height + 0.19, 1.1, 0.16, trim),
    ]:
        s.box(c + Z * h, width, d, size, m, u)
    if dist < 22:
        for j in range(1, 9):
            p = c + Z * (j * (sy - 0.13) / 9) + n * 0.032
            s.panel(p - u * width * 0.5, p + u * width * 0.5, 0.036, SEAM)
    for x in range(cols + 1):
        if x in (0, cols) or (style in (0, 3, 6) and x % 3 == 0):
            p = c + u * (x - cols * 0.5) * sx
            s.box(
                p + n * 0.113 + Z * (height + sy) * 0.5, 0.4, 0.32, height - sy, trim, u
            )
            for t in (sy + 0.27, height - 0.62):
                s.box(p + Z * t + n * 0.073, 0.59, 0.56, 0.28, SILL, u)
            if fine:
                s.rod(p + n * 0.33, p + n * 0.33 + Z * height, 0.056, s.steel, 5)
    for x in range(cols):
        for f in range(rows):
            w = min(sx * (0.63 if f == 0 else 0.46), 2.58)
            h = sy * (0.75 if f == 0 else 0.65)
            p = (
                c
                + u * (x - cols * 0.5 + 0.5) * sx
                + n * 0.104
                + Z * (f * sy + sy * 0.18)
            )
            glass = rng.choice(s.glasses[:5])
            if (f == 0 or (f == 1 and fine)) and h > w * 0.6 and dist < 23:
                fanlight(p, u, w, h, glass, trim, fine)
            else:
                s.panel(p - u * w * 0.5, p + u * w * 0.5, h, glass)
                frame = trim if style % 2 else s.slate
                s.panel(p - u * 0.038 + n * 0.025, p + u * 0.038 + n * 0.025, h, frame)
                s.panel(
                    p - u * w * 0.5 + n * 0.031 + Z * h * 0.7,
                    p + u * w * 0.5 + n * 0.031 + Z * h * 0.7,
                    0.083,
                    frame,
                )
                s.box(p + Z * (h + 0.094), w + 0.39, 0.34, 0.198, trim, u)
                if fine or (f == 1 and dist < 23):
                    for sign in [-1, 1]:
                        s.box(
                            p + u * sign * (w * 0.5 + 0.085) + Z * (h * 0.5),
                            0.14,
                            0.18,
                            h,
                            trim,
                            u,
                        )
            s.box(p - Z * 0.082, w + 0.35, 0.36, 0.145, trim, u)
            if (
                f
                and balcony
                and ((f + x + style) % 3 == 1 or (fine and f == 1 and x % 2 == 0))
            ):
                gallery(p - Z * 0.16, u, min(sx - 0.62, w + 0.78), 0.94, fine, trim)
            elif f and fine and rng.random() < 0.31:
                b = p + u * 0.89 + n * 0.21 + Z * 0.41
                s.box(b, 0.89, 0.48, 0.55, s.white, u)
                s.rod(b + n * 0.22, b + n * 0.28, 0.224, s.iron, 10)
            elif not f and style in (1, 7):
                y = p + Z * h
                s.poly(
                    [
                        y + u * side * (w * 0.5 + 0.16) + (n - Z * 0.4) * length
                        for side, length in [(-1, 0), (-1, 1.2), (1, 1.2), (1, 0)]
                    ],
                    SUNSHADE,
                )


def block(v, idx, height, d, coords, feet):
    rng = Random(idx)
    pts = [s.pt(*p) for p in coords]
    c = sum(pts, s.V()) / len(pts)
    if d < 133 and (v.occupied(c, 0.42) or any(v.occupied(p, 0.28) for p in pts)):
        return
    v.frontages.add(pts)
    levels = [v.floor(p) for p in pts]
    low = min(levels) - 0.21
    base = sum(levels) / len(levels)
    if d < 54 and height == 7.2:
        height = rng.choice([12.1, 13.7, 16.3, 18.8])
    height = HEIGHTS.get(idx, height)
    tower = height > 26
    style = idx % 8
    wall = rng.choice(s.glasses if tower else MASONRY)
    roof = rng.choice(ROOFS)
    top = base + height
    feet.append(pts[levels.index(min(levels))] + Z * low)
    s.solid([p + Z * low for p in pts], [p + Z * top for p in pts], wall, roof)
    if tower or (d < 100 and height > 11):
        s.box(c + Z * (top + 0.92), 4.2, 5.3, 2.02, roof)
        if height > 54:
            s.rod(c + Z * top, c + Z * (top + 11), 0.14, s.steel, 5)
    if d > 138 and not tower:
        return
    for a, b in s.ring(pts):
        length = (b - a).length
        if length < 2.2:
            continue
        u = s.unit(b - a)
        n = -s.left(u)
        mid = (a + b) * 0.5
        k, dist = s.nearest(mid)
        toward = (s.line[k] - mid).dot(n) / max(0.1, dist)
        # Only expose balconies on the street-facing edges. Avoid a
        # generation of identical highly detailed internal party walls.
        if dist < 38 and length > 3.2 and toward > 0.26 and not tower:
            street(a, b, base, height, k, dist, rng, style, wall)
        elif toward > -0.23 or tower:
            offset = n * 0.082 + Z * base
            stories = min(50, max(2, round(height / (3.66 if d < 225 else 8.95))))
            step = height / stories
            for i in range(stories):
                q = offset + Z * step * (i + 0.23)
                s.panel(
                    a + q + u * 0.21,
                    b + q - u * 0.21,
                    min(step * 0.57, 2.14),
                    roof if tower else rng.choice(s.glasses[:5]),
                )
                if tower and d < 200:
                    s.span(a + q - Z * 0.44, b + q - Z * 0.44, 0.69, 0.36, s.ivory)
            if d < 87:
                s.span(a + Z * top, b + Z * top, 0.67, 0.38, SILL)
                count = max(1, round(length / 3.5))
                for i in range(1, count):
                    p = a.lerp(b, i / count) + n * 0.125
                    s.panel(
                        p - u * 0.218 + Z * base,
                        p + u * 0.218 + Z * base,
                        height,
                        wall if not tower else s.steel,
                    )


def build(v, omit):
    s.group("07   /   Bakı · street fronts")
    feet = []
    for idx, _, height, distance, coords in s.data["houses"]:
        if idx in omit or idx == 694786373:  # Subterranean bathhouse
            continue
        block(v, idx, height, distance, coords, feet)
        if len(s.faces) > 51000:
            footing(s.flush("Limestone streets"), "building bases", feet)
            feet = []
    if feet:
        footing(s.flush("Districts and skyline"), "building bases", feet)
