"""Ciudad Deportiva · grandstands at the chicanes, the grid and the Peraltada."""

from math import pi, sin

import studio as s
from events import enclosure, fabric
from mexico_pits import BONE, DARK, GLASS, GREY, STEEL
from trackside import Z, footing

SNOW = s.mat("Gradas · roof", "eceae4", 0.46)
TAR = s.mat("Gradas · shade", "20232b")
LIME = s.mat("Gradas · gallery", "e2d948")
TEAL = s.mat("Gradas · green pillar", "007f4b")
MAROON = s.mat("Gradas · red fascia", "ac2a3e")


def front(a, b, level=0.68):
    start, stop = s.pt(*a, level), s.pt(*b, level)
    return (start + stop) * 0.5, s.unit(stop - start), (stop - start).length


def grandstand(v, start, end):
    """Stacked concrete deck with an exposed zigzag spine above the tilted roof."""
    c, u, length = front(start, end)
    n = s.left(u)
    bays = round(length / 8.93)
    pitch = length / bays

    def p(x, d, h):
        return c + u * x + n * d + Z * h

    def beam(x, d, h, w, depth, t, mat=STEEL):
        s.box(p(x, d, h), w, depth, t, mat, u)

    v.exclude(p(0, 8, 0), u, length + 0.6, 21)
    feet = []
    for j in range(bays + 1):
        x = (j - bays * 0.5) * pitch
        for d, h in ((1.5, 7.91), (8.7, 10.91), (16.36, 18.1)):
            base = p(x, d, 0)
            base.z = v.floor(base) - 0.18
            feet.append(base)
            top = p(x, d, h)
            s.box((base + top) * 0.5, 0.5, 0.59, top.z - base.z, BONE, u)
        s.rod(p(x, 0.48, 7.8), p(x, 16.5, 15.47), 0.28, BONE)
        s.rod(p(x, 0.62, 6.62), p(x, 16.5, 6.62), 0.23, BONE, 6)
        beam(x, 16.61, 18.3, 0.26, 0.26, 6.32, GREY)
        # V-shaped crowns run along the dorsal edge over each pair of cables.
        high = p(x, 15.65, 22.47)
        tip = p(x, -1.16, 18.23)
        back = p(x, 17.71, 20.31)
        s.rod(tip, back, 0.124, STEEL, 7)
        s.rod(tip - Z * 0.98, back - Z * 0.37, 0.114, STEEL, 6)
        s.rod(high, tip, 0.073, SNOW)
        s.rod(high, p(x, 16.62, 16.12), 0.135, STEEL, 7)
        for k in range(9):
            a = tip.lerp(back, k / 9)
            b = tip.lerp(back, (k + 1) / 9)
            s.rod(
                a - Z * (0.83 if k % 2 else 0),
                b - Z * (0 if k % 2 else 0.83),
                0.058,
                STEEL,
                5,
            )
        if j == bays:
            continue
        for sign in (-1, 1):
            apex = p(x + pitch * 0.5, 15.46, 20.25)
            s.rod(apex, high + u * (0 if sign < 0 else pitch), 0.118, SNOW, 6)
        fabric(tip + Z * 0.11, back + Z * 0.11, u, pitch, 0.15)
        s.rod(tip, tip + u * pitch, 0.123, STEEL)
        for k in range(2):
            beam(x + pitch * (0.25 + 0.5 * k), 3, 17.87, 1.84, 0.98, 0.21, GREY)
            beam(x + pitch * (0.25 + 0.5 * k), 3, 17.75, 1.74, 0.91, 0.07, s.lamp)
        beam(x + pitch * 0.5, 16.59, 4.1, pitch, 0.62, 10.56, BONE)
        beam(x + pitch * 0.5, 16.59, 17.68, pitch, 0.29, 4.33, GLASS[j % 4])
        for z in (2.31, 5.49):
            beam(x + pitch * 0.5, 17.07, z, pitch - 0.72, 0.36, 1.56, GLASS[j % 4])
    footing(s.flush("Recta principal · trussed roof"), "grandstand columns", feet)
    for d, h, total, rise in [(0, 1.49, 10, 0.373), (0.46, 8.63, 19, 0.413)]:
        for i in range(total):
            tread = d + 0.84 * i
            z = h + i * rise
            beam(0, tread + 0.42, z - 0.105, length, 0.84, 0.21, GREY)
            beam(0, tread, z - rise / 2, length, 0.073, rise, STEEL)
            for j in range(bays):
                x = (j + 0.5 - bays / 2) * pitch
                v.crowd.row(
                    p(x, tread + 0.42, z), u, pitch - 0.97, 0.965, layer="recta"
                )
                if j:
                    beam(
                        x - pitch / 2,
                        tread + 0.6,
                        z + rise / 4,
                        1.03,
                        0.48,
                        rise / 2,
                        SNOW,
                    )
                    beam(
                        x - pitch / 2, tread + 0.34, z + 0.21, 0.87, 0.05, 0.061, s.gold
                    )
        beam(0, d - 0.24, h - 0.6, length, 0.46, 1.28, SNOW)
        beam(0, d - 0.21, h + 0.74, length, 0.067, 0.09, GREY)
        for j in range(bays * 3 + 1):
            beam(
                (j / 3 - bays / 2) * pitch, d - 0.21, h + 0.37, 0.075, 0.075, 0.79, GREY
            )
    s.flush("Recta principal · stacked seating")["support_layer"] = "recta"
    beam(0, 11.2, 6.69, length, 11.41, 0.46, STEEL)
    beam(0, 10.55, 4.47, length, 0.33, 3.94, GLASS[2])
    beam(0, 8.14, 1.47, length, 2.1, 6.05, DARK)
    beam(0, 0.51, 7.38, length, 2.13, 0.44, GREY)
    for side in (-1, 1):
        x = side * (length / 2 - 0.34)
        for d, z in [(0, 1.46), (0.5, 8.61)]:
            end = 8 if d == 0 else 15.56
            rise = 3.76 if d == 0 else 7.57
            s.rod(p(x, d, z + 1), p(x, d + end, z + 1 + rise), 0.044, STEEL)
            s.rod(p(x, d, z), p(x, d + end, z + rise), 0.176, STEEL)
    enclosure(s.flush("Recta principal · suites"), p(0, 8.12, 1), u, length, 16.6)


def seats(v, title, a, b, rows, banner, roof="open", *, height=1.65, rise=0.405):
    p, u, length = front(a, b)
    v.stand(
        title,
        0,
        1,
        0,
        length,
        rows,
        roof,
        rise=rise,
        deck=height,
        occupancy=0.97,
        banner=banner,
        footprint=(p, u),
    )

    # Small national flags on the handrail, with the upper corners
    # looped over the top rail. Keep the sponsor band below them.
    n = s.left(u)
    for j in range(int(length / 12.6)):
        if (j + rows) % 5 in (1, 3):
            continue
        centre = (
            p + u * ((j + 0.5) * 12.6 - length * 0.5) - n * 0.056 + Z * (height + 1.03)
        )
        for i in range(12):

            def hem(index, f, centre=centre):
                t = index / 12
                ripple = sin(3 * pi * t) ** 2
                return (
                    centre
                    + u * (1.71 * (t - 0.5))
                    - n * (0.089 * f * ripple)
                    - Z * (f * 0.856 + 0.064 * sin(pi * t))
                )

            s.poly(
                [hem(i, 1), hem(i + 1, 1), hem(i + 1, 0), hem(i, 0)],
                (TEAL, SNOW, MAROON)[i // 4],
            )
        s.box(centre - n * 0.051 - Z * 0.471, 0.237, 0.064, 0.238, s.gold, u)
    s.flush(title + " · banderas")


def lounge(v, name, a, b, tile, depth=14, levels=2):
    c, u, length = front(a, b)
    v.hospitality(
        name,
        0,
        1,
        0,
        length,
        levels=levels,
        depth=depth,
        roof=False,
        sign=tile,
        footprint=(c, u),
    )
    return c, u, s.left(u), length


def peraltada(v, stands):
    # Six separate, lightly roofed bleachers follow the changing tangent.
    for id in range(999255082, 999255088):
        ring = stands[id]
        centre = sum((s.pt(*p) for p in ring), s.V()) / 4
        k, _ = s.nearest(centre)
        u = s.heading(k, 10)
        length = max((a - b).length for a, b in s.ring([s.pt(*x) for x in ring]))
        p = centre - s.left(u) * 3.92 + Z * 0.55
        v.stand(
            "Grada 15",
            k,
            -1,
            0,
            length - 0.8,
            9,
            "full",
            rise=0.48,
            deck=1.9,
            footprint=(p, u),
        )
    seats(
        v,
        "Peraltada · última tribuna",
        (-93, -41),
        (-40, -32.7),
        13,
        "zero",
        "full",
        height=2.85,
    )
    # Temporary bleachers continue beyond the six permanent footprints.
    for station in (3962, 3983, 4004):
        u = s.heading(station, 10)
        p = v.road.at(station, -17.96)
        p.z = 0.55
        v.stand(
            "Grada 15 · poniente",
            station,
            -1,
            0,
            19.69,
            9,
            "full",
            rise=0.48,
            deck=1.9,
            footprint=(p, u),
        )
    # The hospitality tower at the end of the curve has a high white sail.
    c = s.pt(-248, -35, 0.88)
    u = s.unit(s.pt(0.983, -0.184))
    n = s.left(u)
    v.exclude(c, u, 29, 38)
    for i, (length, depth, h) in enumerate(
        [(26.4, 36, 6.2), (25.7, 32.6, 11.9), (22.57, 26.1, 18.3)]
    ):
        p = c + n * (i * 2)
        s.box(p + Z * (h - 3.41), length, depth, 6.82, SNOW, u)
        for d in (-1, 1):
            s.box(
                p + n * (d * depth * 0.5) + Z * (h - 1.63),
                length - 0.32,
                0.17,
                2.26,
                GLASS[i],
                u,
            )
            s.box(
                p + u * (d * length * 0.5) + Z * (h - 1.63),
                0.17,
                depth - 0.28,
                2.26,
                GLASS[i],
                u,
            )
        s.box(p + Z * h, length + 0.82, depth + 0.92, 0.33, STEEL, u)
    for k in range(3):
        a = c + u * (k * 7.78 - 11.67) + Z * 23.04
        for end in (-9.67, 18):
            s.rod(a + n * end, a + n * end - Z * 5, 0.129, STEEL)
        fabric(a - n * 9.76, a + n * 18.08, u, 7.78, 3.44)
    v.graphics.panel(c - n * 9.47 + Z * 18.02, u, 22.62, 1.57, "city")
    s.flush("Peraltada · white hospitality tower")


def turns(v):
    # Temporary stands form a second bowl around the first three turns.
    seats(v, "Recta · zona verde", (603, 61), (679, 71.6), 11, "zero")
    seats(v, "Recta · zona verde", (682, 71.4), (779, 86.3), 11, "zero")
    lounge(v, "Zona azul · skybox", (1044, 123), (1083, 129.4), "city", 19, 3)
    seats(v, "Grada 3", (1099, 129.4), (1166, 146.71), 26, "computer", height=2.14)
    seats(v, "Grada 3A", (1171, 147.42), (1237.5, 172.3), 25, "computer", height=2.12)
    seats(v, "Grada 4", (1237, 179.5), (1227.6, 251.5), 28, "tag", height=2.44)
    seats(v, "Grada 5", (1227, 265), (1195, 343.4), 25, "tag", height=2.01)
    seats(v, "Grada 6", (1195, 348), (1176, 392), 13, "time", "full")
    seats(v, "Infield 1", (1112, 266.4), (1107.8, 217.5), 16, "tag")
    seats(v, "Infield 2", (1140, 349), (1107, 271.2), 21, "time", height=2.15)
    # Zona Café sits behind the Rolex walls. The two long hospitality
    # decks face the apex of T5 and the approach to the slow right.
    lounge(v, "Zona Café", (964, 754), (934, 800), "time", 12, 2)
    seats(v, "Grada 7", (906, 836), (892, 860), 23, "time", height=2.9)
    seats(
        v, "Grada 8", (890.4, 883), (928.3, 939.7), 33, "sales", height=2.16, rise=0.461
    )
    c, u, n, length = lounge(
        v, "Zona del lago", (942, 958), (830.6, 1038.8), "sales", 16.7, 3
    )
    top = c + Z * 10.41
    s.box(top - n * 0.45, length, 1.11, 2.37, LIME, u)
    v.graphics.panel(top - n * 1.03, u, length, 2.13, "depot", 8)
    for j in range(15):
        p = c + u * ((j - 7) * length / 14)
        s.box(p + Z * 3.1, 0.44, 0.91, 6.94, LIME, u)
        s.box(p + n * 8 + Z * 11.81, 0.23, 18, 0.23, STEEL, u)
    s.flush("Zona del lago · lemon yellow gallery")
    seats(v, "Grada 9", (813, 1058), (766, 1045), 32, "air", height=1.82)
    seats(v, "Grada 10", (751, 1025), (757, 955), 28, "air", height=2.22)
    seats(v, "Grada 11", (760, 951), (778, 863), 31, "air", height=2.22)
    seats(v, "Zona amarilla", (835, 764), (827, 820), 16, "air")
    seats(v, "Grada 11A", (801, 627), (845, 673), 17, "summit", "full", height=2.13)
    seats(v, "Grada 11B", (736, 567), (777, 600), 16, "summit", "full", height=1.91)
    lounge(v, "Las eses · lounge", (615, 480), (667, 485), "summit", 13, 2)
    # South-facing frontage on the long run back from the Esses.
    seats(
        v, "Estadio · entrada", (-17, 307), (-72, 301), 21, "tyre", "full", height=4.15
    )
    lounge(v, "Recta del estadio", (21, 270), (126, 281), "tyre", 15, 2)


def infield(v):
    # East hospitality boxes behind the entrance. Green returns and two
    # black screens frame the last sightline before the slow left.
    for y, tile in [(112, "zero"), (158, "paddock")]:
        c, u, n, length = lounge(
            v, "Estadio · hospitality", (-51, y - 21), (-51, y + 21), tile, 17.8, 3
        )
        for i in [-1, 1]:
            s.box(c + u * i * 19.82 + Z * 6.06, 2.36, 1.33, 11.54, TEAL, u)
        s.box(c + Z * 11.52, length, 0.92, 1.74, TEAL if y == 112 else TAR, u)
        v.graphics.panel(c + Z * 11.52 - n * 0.48, u, length - 0.2, 1.56, tile, 3)
        for j in range(6):
            a = c + u * (j * 7 - 21) + Z * 11.98
            fabric(a - n * 0.77, a + n * 17.84, u, 7, 1.21)
        s.flush("Foro · sponsor loggias")
    # The broadcast LED board is attached to the exterior of the north
    # concourse. Its display carries original tour art, never race timing.
    c = s.pt(-231.8, 71.5, 13.67)
    u = s.unit(s.pt(-0.12, 0.993))
    n = s.left(u)
    s.box(c, 17.5, 0.72, 9.72, TAR, u)
    for gap in (-6.81, -1.7, 1.7, 6.81):
        s.rod(c + u * gap + n * 0.32, c + u * gap + n * 7.82 - Z * 2.1, 0.176, GREY)
        s.rod(
            c + u * gap + n * 0.32 + Z * 4,
            c + u * gap + n * 8.12 + Z * 2.69,
            0.155,
            GREY,
        )
    v.graphics.panel(c - n * 0.39, u, 17.15, 9.43, "video")
    v.exclude(c - n * 1.16, u, 17.86, 3.77)
    s.flush("Tribuna norte · LED display")
    for i in range(6):
        p = s.pt(-239.5 + i * 0.56, 94 - i * 6.04)
        p.z = v.floor(p)
        v.tent(p, 5.75, 3.75, u, 2.91)
    s.flush("Peraltada · trackside marquees")
    # Queues at the foot of the video board face the bend from the concourse.
    walk = s.pt(-233.61, 78.51)
    corners = [walk + u * i + n * j for i in (-11.3, 11.3) for j in (-1.95, 1.95)]
    levels = [v.floor(p) for p in corners + [walk]]
    bottom, top = min(levels) - 0.18, max(levels) + 0.075
    s.box(walk + Z * ((bottom + top) / 2), 22.6, 3.9, top - bottom, BONE, u)
    slab = s.flush("Tribuna norte · concrete walk")
    slab["support_layer"] = "foro queue"
    footing(
        slab, "walkway foundation", [walk + Z * bottom], tolerance=(0.05, top - bottom)
    )
    v.exclude(walk, u, 22.6, 3.9)
    for j in range(-1, 2):
        p = walk + n * (j * 0.88) + Z * top
        v.crowd.row(p, u, 19.6, 0.82, standing=True, layer="foro queue")

    # White parasols line the foot of the lower deck on the inside.
    feet = []
    for x, y, count, delta in [
        (-192, 67, 16, (6.4, -0.04)),
        (-189, 164.7, 13, (6.24, 1.63)),
    ]:
        for j in range(count):
            c = s.pt(x + j * delta[0], y + j * delta[1])
            if not v.road.outside(c, 2.06):
                continue
            c.z = v.floor(c) - 0.1
            feet.append(c)
            s.rod(c, c + Z * 3.69, 0.051, STEEL, 6)
            for i in range(8):
                p, q = (c + s.az(t * pi * 0.25) * 1.86 + Z * 3.12 for t in (i, i + 1))
                s.poly([p, q, c + Z * 3.69], SNOW)
                s.rod(p, c + Z * 3.65, 0.026, GREY, 4)
            s.box(c + Z * 0.94, 1.6, 0.84, 0.093, DARK)
            s.box(c + Z * 0.42, 0.12, 0.19, 0.9, STEEL)
    footing(s.flush("Estadio · white parasols"), "parasol stands", feet)


def build(v):
    s.group("06   /   Gradas y zonas de hospitalidad")
    stands = {i: p for i, _, _, _, p in s.data["structures"]}
    grandstand(v, (-24.9, -32.6), (150.3, -7.2))
    grandstand(v, (163.9, -5.4), (252.8, 7.75))
    peraltada(v, stands)
    infield(v)
    turns(v)
