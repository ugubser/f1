"""The terraces of Interlagos, from the three permanent roofs to the hillside at A."""

import studio as s
from events import curved_stand, fabric
from interlagos_pits import BONE, INDIGO, STEEL, TAR, U, V, pt
from trackside import Z, footing

RAW = s.mat("Arquibancada · rolled aluminium", "898b88", 0.46, 0.32)
GRASS = s.mat("Arquibancada · green screen", "1c724d")
LIME = s.mat("Arquibancada · stairs", "e8b415")
TRUSS = s.mat("Arquibancada · lattice", "4a4b4c", 0.53, 0.34)
CANVAS = s.mat("Arquibancada · PVC", "eff1eb")
ROYAL = s.mat("Arquibancada · base", "214ba2")


def front(v, a, b, depth, rise, minimum=None):
    left, right = s.pt(*a), s.pt(*b)
    c = (left + right) / 2
    axis = s.unit(right - left)
    across = s.left(axis)
    c.z = max(
        v.floor(left.lerp(right, j / 22) + across * (depth * i / 6)) - rise * i / 6
        for j in range(23)
        for i in range(7)
    )
    if minimum is not None:
        c.z = max(c.z, minimum)
    return c, axis, (right - left).length


def braced(
    v,
    name,
    a,
    b,
    rows,
    *,
    lift=2.3,
    pitch=0.406,
    roof="open",
    tile=None,
    skirt=None,
    minimum=None,
    permanent=False,
):
    """Ground each bent, stepping the front edge above the access road."""
    depth = rows * 0.84
    c, u, w = front(v, a, b, depth, rows * pitch, minimum)
    n = s.left(u)
    v.plinth = BONE if permanent else None
    v.stand(name, 0, 1, 0, w, rows, roof, rise=pitch, deck=lift, banner=tile, footprint=(c, u))
    v.plinth = None
    feet = []
    spans = max(2, round(w / 4.3))
    step = w / spans
    for f in (0.07, 0.87):
        last = None
        for k in range(spans + 1):
            base = c + u * ((k - spans * 0.5) * step) + n * (depth * f)
            top = base + Z * (lift + f * rows * pitch - 0.35)
            base.z = v.floor(base) - 0.14
            feet.append(base)
            s.rod(base, top, 0.111, RAW, 5)
            if last:
                p, q = last
                s.rod(p, top, 0.07, TRUSS, 5)
                s.rod(q, base, 0.07, TRUSS, 5)
                s.rod(top, q, 0.09, RAW, 5)
                if f < 0.3 and skirt:
                    s.poly([p, base, top, q], skirt)
            last = (base, top)
    footing(s.flush(name + " · steel bents"), "grandstand frames", feet)
    # Rear access walkway, gangways and the retaining screen on G.
    rear = c + n * (depth + 0.71) + Z * (lift + (rows - 1) * pitch)
    s.box(rear - Z * 0.16, w, 1.56, 0.28, RAW, u)
    for k in range(spans + 1):
        root = rear + u * ((k - spans * 0.5) * step) + n * 0.69
        s.rod(root, root + Z * 1.2, 0.057, STEEL, 5)
        if k < spans:
            for h in [0.54, 1.12]:
                s.rod(root + Z * h, root + Z * h + u * step, 0.042, STEEL, 5)
    if skirt and not permanent:
        p = c + Z * (lift + 1.17)
        s.box(p - n * 0.24, w, 0.126, 0.29, skirt, u)
    s.flush(name + " · access")
    return c, u, w, depth, lift + rows * pitch


def main(v):
    """M has the high trussed roof at the braking end of the straight."""

    def at(x, y):
        p = pt(x, y)
        return (p.x, -p.y)

    c, u, w, depth, top = braced(
        v,
        "Arquibancada M",
        at(284.8, -39.5),
        at(124, -35.88),
        24,
        lift=4.67,
        pitch=0.422,
        tile="computer",
        permanent=True,
    )
    n = s.left(u)
    # Cantilever trusses with suspended speaker stacks. The front lip
    # follows the slightly oblique façade rather than the racing line.
    bays = 16
    step = w / bays
    for i in range(bays + 1):
        x = (i - bays * 0.5) * step
        a = c + u * x - n * 2.52 + Z * (top + 4.39)
        b = c + u * x + n * (depth + 2.12) + Z * (top + 2.81)
        tip = b + Z * 4.18
        s.rod(b - Z * 4.58 - n * 2.35, tip, 0.23, BONE, 6)
        s.rod(a, tip, 0.055, STEEL, 5)
        s.rod(a.lerp(b, 0.48), tip, 0.068, TRUSS, 6)
        for z in [0.14, 1.27]:
            s.rod(a - Z * z, b - Z * z, 0.108, TRUSS, 6)
        for j in range(16):
            p, q = a.lerp(b, j / 16), a.lerp(b, (j + 1) / 16)
            s.rod(p - Z * (0.14 if j % 2 else 1.27), q - Z * (1.27 if j % 2 else 0.14), 0.058, RAW, 5)
        if i == bays:
            continue
        fabric(a, b, u, step, 0.14)
        s.rod(a - Z * 1.18, a - Z * 1.18 + u * step, 0.113, STEEL)
        for j in range(10):
            p, q = a + u * (step * j / 10), a + u * (step * (j + 1) / 10)
            s.rod(p - Z * (0.18 if j % 2 else 1.19), q - Z * (1.19 if j % 2 else 0.18), 0.069, TRUSS, 5)
        if i % 2:
            p = a.lerp(b, 0.14)
            s.rod(p - Z * 2.16, p, 0.051, STEEL)
            for k in range(3):
                s.box(p - Z * (1.63 + k * 0.33), 0.72, 0.55, 0.315, TAR, u)
        s.box(a + u * (step * 0.5) - Z * 0.57, step, 0.1, 1, INDIGO, u)
        if not i % 3:
            v.graphics.panel(a + u * (step * 0.5) - Z * 0.57 - n * 0.07, u, step - 0.08, 0.99, "city")
    s.flush("Arquibancada M · cantilevered roof")
    # Smaller covered blocks either side of the central access stairs.
    braced(
        v,
        "Pit Stop Club",
        at(109.5, -35.3),
        at(52, -34),
        20,
        lift=3.89,
        roof="covered",
        tile="event",
        permanent=True,
    )
    braced(
        v,
        "Setor B",
        at(30.8, -35.78),
        at(-69, -36),
        18,
        lift=5.3,
        roof="scallop",
        tile="computer",
        permanent=True,
        minimum=38,
    )
    for a in range(5):
        point = pt(31.9 + 4.07 * (4 - a), -39, 2.61)
        base = point.copy()
        base.z = v.floor(base) - 0.14
        s.rod(base, point + Z * 7.91, 0.2, RAW)
        s.rod(point + Z * 7.91, point - V * 16.7 + Z * 9.42, 0.145, TRUSS)
        if a < 4:
            fabric(point + Z * 8.09, point - V * 16.7 + Z * 9.57, -U, 4.07, 0.09)
    s.flush("B · central stair cover")


def senna(v):
    """Wrap Setor D around the outside of Turn 1. H follows Curva do Sol."""
    guide = [(155, 340), (125, 344), (101, 339), (79, 327), (56, 307), (43, 289), (33, 267)]
    curved_stand(v, "Setor D", guide, 46.27, 19, rise=0.384, banner="phone")
    for a, b in zip(guide, guide[1:]):
        p, q = s.pt(*a, 46.27), s.pt(*b, 46.27)
        u = s.unit(q - p)
        n = s.left(u)
        # The white tensile roof runs end to end around the first bend.
        w = (q - p).length
        for off in (0, w):
            base = p + u * off
            s.rod(base + n * 16.47 + Z * 7.69, base + n * 19.87 + Z * 13.64, 0.157, RAW)
            s.rod(base + n * 19.87 + Z * 13.64, base + Z * 11.04, 0.141, RAW)
            s.rod(base + n * 19.87 + Z * 12.67, base + Z * 10.37, 0.085, TRUSS)
            s.rod(base, base + Z * 11.1, 0.084, STEEL, 6)
        for k in range(2):
            c = p + u * (k * w * 0.5)
            fabric(c + Z * 11.09, c + n * 19.87 + Z * 13.68, u, w * 0.5, 0.78)
        s.box((p + q) / 2 + Z * 10.75, w, 0.27, 0.86, CANVAS, u)
    s.flush("D · canopy")
    braced(
        v,
        "Arquibancada H · Senna",
        (269, 316),
        (201, 304),
        19,
        lift=3.18,
        pitch=0.414,
        roof="scallop",
        skirt=ROYAL,
    )
    braced(
        v,
        "Arquibancada H · Sol",
        (351, 313),
        (273, 317),
        21,
        lift=4.05,
        pitch=0.413,
        roof="covered",
        skirt=ROYAL,
    )
    braced(v, "Arquibancada H · Sul", (417, 279), (356, 311), 20, lift=3.42, roof="covered", skirt=ROYAL)
    braced(v, "Setor N · Sol", (472, 211), (421, 275), 23, lift=2.9, roof="scallop", skirt=GRASS)
    braced(v, "Setor R · Sul", (501, 106), (474, 205), 21, lift=2.53, roof="covered", skirt=GRASS)
    braced(v, "Setor R · Norte", (527, -2), (502, 103), 22, lift=2.53, roof="covered", skirt=GRASS)
    # Low white marquee peaks behind the outside advertising belt.
    for i in range(6):
        p = s.pt(302 + i * 8.9, 312 - i * 1.39)
        p.z = v.floor(p) - 0.1
        v.tent(p, 8.32, 6.8, s.unit(s.pt(-1, 0.119)), 2.91)
    s.flush("Sol · marquises")


def reta(v):
    """Rising steel stands along the Reta Oposta and the two faces of P."""
    # Grade changes by almost ten metres between the sectors. Step the
    # load-bearing frames with the hill, leaving each public tier level.
    a = s.pt(616.4, -397)
    b = s.pt(521.9, -10)
    for k in range(5):
        p, q = a.lerp(b, (k + 0.018) / 5), a.lerp(b, (k + 0.981) / 5)
        c, u, width, depth, top = braced(
            v,
            f"Setor G · {5 - k}",
            (p.x, -p.y),
            (q.x, -q.y),
            30,
            lift=3.32,
            pitch=0.386,
            skirt=GRASS,
        )
        n = s.left(u)
        for j in range(5):
            x = (j - 2) * width / 5
            root = c + u * x + n * (depth + 1.3) + Z * top
            s.rod(root - Z * 1.76, root + Z * 3.6, 0.067, RAW)
            s.box(root + Z * 2.92, 1.04, 0.49, 0.61, TAR, u)
        # Green weather sheets close the stepped openings below the first rows.
        for j in range(8):
            t = c + u * ((j - 3.5) * width / 8) + Z * 1.63
            s.box(t, width / 8, 0.081, 3.27, GRASS, u)
            s.box(t + u * width / 16 - n * 0.07, 0.075, 0.082, 3.21, RAW, u)
        s.flush("G · retaining screen")
    braced(
        v, "P · straight", (633, -484), (618, -405), 23, lift=2.32, roof="covered", tile="event", skirt=ROYAL
    )
    braced(
        v,
        "P · Descida do Lago",
        (544, -552),
        (625, -532),
        28,
        lift=2.9,
        roof="covered",
        skirt=ROYAL,
        minimum=6.38,
    )
    # Blue end curtain and camera platform above the last braking board.
    c, u, _ = front(v, (544, -552), (625, -532), 23, 10.9)
    n = s.left(u)
    for side in (-1, 1):
        p = c + u * (side * 42.5)
        a = p + Z * 8.86
        s.rod(p - Z * 0.24, a, 0.167, RAW)
        s.rod(p + n * 21, a + n * 21 + Z * 6.9, 0.167, RAW)
        s.poly([p, a, a + n * 21 + Z * 6.9, p + n * 21], ROYAL)
    s.flush("P · side walls")


def subida(v):
    """Roof at Junção, hospitality on the rise and the open sweep of A."""
    braced(
        v,
        "Junção · Sporting Club",
        (319, -790),
        (381, -773),
        17,
        lift=2.91,
        roof="covered",
        tile="zero",
        minimum=14.52,
    )
    braced(v, "Setor T", (6, -670), (54, -715), 16, lift=2.72, roof="covered", tile="zero")
    for i, (a, b) in enumerate(
        [
            ((-30, -598), (2, -663)),
            ((-57, -513), (-32, -592)),
            ((-76, -420), (-58, -508)),
        ]
    ):
        braced(v, f"Subida dos Boxes {i + 1}", a, b, 18, lift=2.48, roof="covered", pitch=0.401, tile="sea")
    for i, (a, b) in enumerate(
        [
            ((-86, -356), (-77, -413)),
            ((-92, -283), (-87, -351)),
            ((-87, -224), (-92, -278)),
            ((-72, -163), (-86, -220)),
            ((-57, -109), (-71, -158)),
        ]
    ):
        braced(
            v,
            f"Setor A · {i + 1}",
            a,
            b,
            18,
            lift=2.2,
            pitch=0.409,
            skirt=GRASS,
            permanent=True,
            minimum=38.67,
        )
    # Safety-car screens and the free-standing projector above the low wall.
    for k, side, radius, width, yaw in [
        (446, 1, 53, 17.5, 0.58),
        (640, -1, 43, 12, -0.36),
        (982, -1, 37, 15, 0.25),
        (1148, -1, 29, 15, 0.38),
        (1278, -1, 32, 13, 0.45),
        (3517, 1, 22, 10, -0.48),
        (3769, -1, 22, 10, 0.65),
    ]:
        v.screen(k, side, radius, width=width, yaw=yaw)
        # The infield displays face the seats across the track. Keep the
        # sightline open through the wooded eastern slope.
        if 940 < k < 1300:
            v.exclude(v.road.at(k, side * (radius - 6)), s.heading(k), width + 13, 32)


def build(v):
    s.group("04   /   Arquibancadas")
    main(v)
    senna(v)
    reta(v)
    subida(v)
