"""Zandvoort aan Zee, from the circuit campsite to the buildings on the promenade."""

from math import sin

import studio as s
from pitgebouw import U, V, at, coal, enamel, glass, navy, orange, steel
from trackside import Z, footing, instance

# Mapped footprints of the shore hotel and the residential blocks to its south.
HOTEL = 52473140
BLOCKS = (HOTEL, 271611762, 271613350, 271613447, 271613347, 271616521)


def boulevard(v):
    sand = s.mat("Boulevard · buff brick", "deb686")
    smoke = s.mat("Glazing · boulevard", "374552", 0.26, 0.4)
    concrete = s.mat("Promenade · precast", "c9c6b8")
    for osm, _, height, _, pts in s.data["houses"]:
        if osm not in BLOCKS:
            continue
        hotel = osm == HOTEL
        ring = [s.pt(*q) for q in pts]
        foot = [p + Z * (v.floor(p) - 0.18) for p in ring]

        base = max(p.z for p in foot)
        top = base + height
        s.solid(foot, [p + Z * top for p in ring], sand if hotel else concrete, coal)
        for a, b in s.ring(ring):
            dx = (b - a).length
            if dx < 0.31:
                continue
            u = s.unit(b - a)
            n = -s.left(u)
            s.span(a + Z * top, b + Z * top, 0.34, 0.51, concrete)
            if dx < 3.12:
                continue
            c = (a + b) / 2
            if hotel:
                # Deep vertical ribbons with a glazed stair core. Short
                # returns and stepped flanks stay in the pale brickwork.
                bays = max(1, round(dx / 14.1))
                for i in range(bays):
                    p = c + u * ((i + 0.5) / bays - 0.5) * dx + n * 0.14
                    w = min(dx * 0.62, 3.19 if dx > 7 else 1.81)
                    s.box(p + Z * (base + 0.5 * height), w, 0.48, height - 0.21, smoke, u)
                    for j in range(1, 8):
                        s.box(p + Z * (base + j * height / 8) + n * 0.27, w, 0.12, 0.15, steel, u)
                    for j in (-1, 0, 1):
                        s.box(
                            p + u * (j * w * 0.46) + n * 0.27 + Z * (base + 0.5 * height),
                            0.081,
                            0.09,
                            height,
                            steel,
                            u,
                        )
                    if dx > 10:
                        # Shallow four-sided glass lantern at the parapet.
                        bottom = [
                            p + u * (e * 1.51) - n * (2.22 + f * 1.49) + Z * top
                            for e, f in [(-1, 1), (1, 1), (1, -1), (-1, -1)]
                        ]
                        for q, r in s.ring(bottom):
                            s.poly([q, r, p - n * 2.22 + Z * (top + 1.82)], smoke)
            else:
                levels = round(height / 3.15)
                for j in range(levels):
                    p = c + Z * (base + (j + 0.49) * height / levels) + n * 0.04
                    s.box(p, dx - 0.4, 0.14, 1.79, glass[j % 5], u)
                    s.box(p - Z * 1.04, dx, 1.41, 0.23, enamel, u)
                for j in range(1, round(dx / 3.4)):
                    p = a + u * (dx * j / round(dx / 3.4)) + n * 0.16
                    s.box(p + Z * (base + height * 0.5), 0.32, 0.46, height, concrete, u)
        if hotel:
            c = s.pt(-467, 464, top)
            s.box(c + Z * 1.16, 10.4, 8.9, 2.51, smoke, U)
            s.box(c + Z * 2.53, 10.8, 9.12, 0.26, enamel, U)
            for j in range(4):
                p = c + U * (j * 4.34 - 7.24) - V * 6
                s.box(p + Z * 0.61, 3.4, 1.87, 1.57, steel, U)
        footing(s.flush("Boulevard · hotel" if hotel else "Boulevard · apartments"), "promenade", foot)


def campsite(v):
    """Dune pitches in winding rows between Hospitality Lane and the beach road."""
    trims = (navy, steel, s.mat("Awning · olive", "667b50"), orange, s.mat("Awning · Riviera", "60a7a4"))

    def caravan(k):
        def shell():
            color = trims[k]
            s.box(Z * 1.15, 7.7, 3.05, 2.94, enamel)
            s.box(Z * 2.68, 7.94, 3.21, 0.19, steel)
            s.box(Z * 2.83 + s.X * 2.02, 0.84, 0.92, 0.38, enamel)
            for side in (-1, 1):
                p = s.Y * 1.55 * side + Z * 1.52
                for x in (-2.42, 0.16, 2.48):
                    s.box(p + s.X * x, 1.47, 0.13, 0.97, glass[k])
                s.box(p + Z * 0.73, 7.67, 0.15, 0.18, color)
                s.box(s.X * side * 3.87 + Z * 1.43, 0.14, 2.52, 1.12, smoke)
            # A sloping awning above a smaller, enclosed side porch.
            s.box(s.Y * 2.5 + Z * 0.85, 5.5, 1.99, 2.48, color)
            s.box(s.Y * 3.52 + Z * 1.27, 4.78, 0.05, 0.79, smoke)
            s.poly(
                [
                    s.pt(x, -y, h)
                    for x, y, h in [
                        (-2.92, 1.52, 2.48),
                        (2.92, 1.52, 2.48),
                        (2.92, 3.82, 2.17),
                        (-2.92, 3.82, 2.17),
                    ]
                ],
                enamel,
            )

        model = s.prototype(shell)
        model.name = f"Static_Duinrand_{k}"
        return model

    smoke = glass[1]
    models = [caravan(i) for i in range(len(trims))]
    areas = [(-348, -5, -144), (-325, 48, -169), (-288, 36, -194), (-254, 20, -219), (-208, -24, -246)]
    for j, (a, b, offset) in enumerate(areas):
        for i in range(a, b, 12):
            yaw = 0.28 * sin(i * 0.046 + j * 1.69) + s.uniform(-0.082, 0.082)
            u = s.unit(U + V * yaw)
            p = at(i, offset + sin(i * 0.028 + j) * 5.79 + s.uniform(-0.54, 0.54))
            if s.rng.random() < 0.124:
                continue
            p.z = v.floor(p) - 0.062
            if p.z < 5.6 or v.occupied(p, 3):
                continue
            q = s.left(u)
            levels = [v.floor(p + u * x + q * y) for x in (-3.81, 3.81) for y in (-1.47, 1.47)]
            if max(levels) - min(levels) > 1.58:
                continue
            footing(instance(s.choice(models), p, u), "caravans")
            v.exclude(p, u, 8.36, 6.66)
            if min(levels) < p.z - 0.24:
                s.box(p - Z * 0.49, 7.64, 3, 1.22, coal, u)
    s.flush("Duinrand · plinths")


def pavilion(v, staff):
    """The L-shaped club between the Hunserug and the Eastside stands."""
    from park import reuse

    vertices = next(f[4] for f in s.data["houses"] if f[0] == 906789793)
    a = s.pt(*vertices[0])
    u = s.unit(s.pt(1, -0.12956))
    n = -s.left(u)
    terrace = s.mat("Eastside deck", "c3aa8c")
    anthracite = s.mat("Eastside panels", "343c45", 0.44, 0.15)

    def point(x, y, z=0):
        return a + u * x + n * y + Z * (10.85 + z)

    def slab(x, y, z, w, d, thick, colour):
        s.box(point(x, y, z), w, d, thick, colour, u)

    # The flat buffet roof steps back several times on its east flank.
    ring = [s.pt(*q, 10.85) for q in vertices]
    foot = [q + Z * (v.floor(q) - q.z - 0.14) for q in ring]
    s.solid(foot, ring, anthracite, terrace)
    s.solid([q + Z * 3.84 for q in ring], [q + Z * 4.13 for q in ring], enamel, enamel)
    for p, q in s.ring(ring):
        length = (q - p).length
        vec = s.unit(q - p)
        normal = -s.left(vec)
        bays = max(1, round(length / 3.16))
        for j in range(bays):
            c = p.lerp(q, j / bays)
            b = c + vec * (length / bays * 0.5)
            s.box(b + Z * 1.94, length / bays, 0.14, 3.8, s.choice(glass), vec)
            s.box(c + Z * 1.94, 0.18, 0.31, 3.92, anthracite, vec)
            for h in (0.74, 2.94):
                s.box(b + Z * h + normal * 0.095, length / bays, 0.13, 0.072, steel, vec)
    # White event furniture on the patio and the open upper gallery.
    slab(70.43, 31, -0.31, 11, 30, 0.61, terrace)
    slab(65.09, 45.21, -0.49, 9.79, 4, 0.98, terrace)
    slab(17, 6, 4.16, 33, 10.83, 0.093, terrace)
    for x in [1, 33]:
        for y in [1, 11]:
            s.rod(point(x, y, 4.13), point(x, y, 5.26), 0.046, steel, 6)
    for j in range(4):
        s.rod(point(1, 1, 4.21 + j * 0.33), point(33, 1, 4.21 + j * 0.33), 0.045, steel, 6)
    slab(37, 11, 5.81, 7.65, 8.19, 3.43, anthracite)
    slab(37, 11, 7.66, 7.96, 8.72, 0.24, enamel)
    for j in range(4):
        slab(34.12 + j * 1.91, 6.87, 5.74, 1.81, 0.13, 2.68, glass[0])
    v.exclude(point(22, 6), u, 46, 14)
    v.exclude(point(54, 28), u, 39, 48)
    obj = footing(s.flush("Eastside · stepped club"), "club perimeter", foot)
    obj["support_layer"] = "east terraces"
    tables = [(x, y, 4.208) for x in range(4, 31, 5) for y in (4, 8)]
    tables.extend((x, y, 0.0) for x in (69, 73) for y in range(19, 44, 4))
    guests = ["tourist-with-camera", "woman-in-casual-clothes", "middle-aged-man"]
    for i, (x, y, h) in enumerate(tables):
        p = point(x, y, h)
        s.rod(p, p + Z * 0.91, 0.055, steel, 6)
        s.rod(p + Z * 0.91, p + Z * 0.98, 0.54, enamel, 12)
        for j in (-1, 1):
            q = p + n * (j * 0.92)
            s.box(q + Z * 0.48, 0.41, 0.42, 0.12, enamel, u)
            s.box(q + Z * 0.22, 0.21, 0.21, 0.48, steel, u)
            s.box(q + Z * 0.76 + n * (j * 0.2), 0.41, 0.07, 0.52, enamel, u)
        if i % 3:
            reuse(staff.staff[s.choice(guests)], p + u * 0.94 - Z * 0.023, -n, 0.98, "east terraces")
    s.flush("Eastside · tables and bucket seats")
