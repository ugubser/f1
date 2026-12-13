"""British Grand Prix · spectator banks, national pits and the former RAF station."""

from math import ceil
import studio as s
import autodrome as track
import airfield
from airfield import pearl, graphite, slate, leaf, dark
from events import curved_stand
from trackside import Z, footing

alloy = s.mat("Bridge steel", "5d635d", 0.39, 0.31)
azure = s.mat("Turquoise end panels", "007b93", 0.47, 0.2)
blue = s.mat("Copse · blue seats", "1183b3", 0.36, 0.16)
cyan = s.mat("Copse · light seats", "13b5cd", 0.35, 0.19)

# Survey footprint centre, direction along the front, length in metres,
# rows, canopy and sponsor. Stand lengths exclude evacuation aisles.
# fmt: off
STANDS=[
 ("Hamilton Straight A",-580,1133,.639,-.77,92,22,"full","air"),
 ("Abbey",-367,860,.644,-.765,139,22,"full","air"),
 ("The View",-211,738,.777,.63,65,18,"full","strip"),
 ("International Paddock",-150,902,-.99,-.139,100,19,"open","air"),
 ("Farm Curve",-46,732,.96,-.281,158,17,"open","exchange"),
 ("Village A",71,681,.779,-.627,75,17,"open","exchange"),
 ("Village B",139,626,.775,-.632,71,19,"full","exchange"),
 ("Wellington",-43,309,.53,.848,38,14,"open","tyre"),
 ("Jim Clark",-218,147,.739,.674,29,17,"open","energy"),
 ("Luffield Corner",-452,366,-.588,-.809,118,23,"full","computer"),
 ("Luffield",-455,223,.437,-.899,166,28,"full","computer"),
 ("Woodcote A",-384,84,.538,-.843,123,28,"full","computer"),
 ("Woodcote B",-313,4,.785,-.619,85,25,"full","zero"),
 ("National Pit Straight",-151,-53,.997,-.082,92,23,"full","zero"),
 ("Stirling A",130,-65,1,-.016,27,12,"open","drive"),
 ("Stirling B",179,-66,1,.004,59,13,"open","drive"),
 ("Copse A",264,-61,.998,.061,71,20,"full","strip"),
 ("Copse B",340,-40,.733,.681,55,17,"full","time"),
 ("Copse C",380,30,.239,.971,67,19,"full","time"),
 ("Copse D",387,115,-.093,.996,36,18,"open","time"),
 ("Silverstone Six",290,494,-.996,-.093,36,21,"full","city"),
 ("Becketts",476,787,.125,.992,205,23,"full","event"),
 ("Chapel",395,1007,-.964,.266,83,17,"open","sea"),
 ("Stowe A",-90,1746,-.683,.73,99,21,"open","energy"),
 ("Stowe B",-172,1783,-.998,-.062,69,20,"open","energy"),
 ("Stowe C",-244,1757,-.8,-.6,69,21,"open","energy"),
 ("Vale",-457,1537,-.726,-.688,146,27,"open","event"),
 ("Club A",-585,1424,-.704,-.710,39,17,"open","air")]
# fmt: on


def tribune(v, name, x, y, ux, uy, width, rows, cover, banner):
    u = s.unit(s.pt(ux, uy))
    n = s.left(u)
    depth = rows * 0.84
    c = s.pt(x, y) - n * (depth * 0.5)
    offsets = [u * ((j / 36 - 0.5) * width) for j in range(37)]
    # The survey mixes building roofs with deck footprints. Keep the
    # entire front row behind the measured wire, especially at Village.
    for _ in range(46):
        if all(v.road.outside(c + p, 2.07) for p in offsets):
            break
        c += n * 0.55
    else:
        raise ValueError(f"Front of {name} inside fence")
    rise = 0.412
    base = 2.25 if cover == "full" else 1.71
    c.z = max(v.floor(c + p + n * (j * 0.84)) - j * rise for p in offsets[::4] for j in range(0, rows + 1, 3))
    v.stand(
        name, 0, -1, 0, width, rows, cover, rise=rise, banner=banner, deck=base, footprint=(c, u), occupancy=0.94
    )
    rear = c + n * (depth + 0.05)
    top = base + rows * rise
    # Tubular access towers behind the aluminium bleachers. Dark
    # windbreaks and turquoise riser ends on the permanent stands.
    foot = []
    prev_high = prev = None
    for j in range(ceil(width / 7) + 1):
        a = rear + u * (width * (j / ceil(width / 7) - 0.5))
        l = a.copy()
        l.z = v.floor(l) - 0.136
        foot.append(l)
        b = a + Z * (top - 0.07)
        s.rod(l, b, 0.082, s.steel, 5)
        if j:
            s.rod(l, prev_high, 0.05, s.steel, 5)
            s.rod(prev, b, 0.05, s.steel, 5)
            s.rod(b, prev_high, 0.09, s.steel, 5)
            if cover == "full":
                s.poly([b, prev_high, prev_high + Z * 2.49, b + Z * 2.49], graphite)
        prev_high, prev = b, l
    for sign in [-1, 1]:
        start = c + u * (width * 0.5 + 0.07) * sign + Z * (base - 0.11)
        end = start + n * depth + Z * (rise * rows)
        s.poly([start, end, end - Z * 1.17, start - Z * 1.17], azure)
        if cover == "full":
            s.rod(end, end + Z * 2.61, 0.118, s.steel, 5)
    if name in ("Abbey", "Luffield", "Woodcote A", "Becketts", "Village B"):
        bar = c - n * 1.34 + Z * (top + 2.91)
        s.box(bar, width, 0.19, 1.01, graphite, u)
        v.graphics.panel(
            bar - n * 0.121, u, width, 0.98, "strip" if name == "Abbey" else banner, round(width / 6.15)
        )
    footing(s.flush(name + " · scaffold returns"), "rear trestles", foot)


def club(v):
    """Connected terrace faces wrap around the final right-hander."""
    front = [(-604, 1395), (-637, 1360), (-660, 1318), (-663, 1274), (-658, 1252)]
    mid = []
    for a, b in zip(front, front[1:]):
        n = ceil((s.pt(*b) - s.pt(*a)).length / 14)
        mid.extend([(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)])
    mid.append(front[-1])
    z = max(v.floor(s.pt(*xy)) for xy in mid) + 2.21
    curved_stand(v, "Club B and C", mid, z, 23, break_at=10, banner="air")
    path = [s.pt(*xy, z) for xy in mid]
    prev_a = prev_b = None
    for i, p in enumerate(path):
        u = s.unit(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)])
        n = s.left(u)
        a = p - n * 0.9 + Z * 14.19
        b = p + n * 22.16 + Z * 13.29
        s.rod(a, b, 0.195, pearl, 7)
        s.rod(p + n * 21.1 + Z * 10.5, b, 0.182, s.steel, 6)
        s.rod(a - Z * 0.9, b - Z * 1.03, 0.09, graphite, 6)
        for j in range(15):
            s.rod(a.lerp(b, j / 15) - Z * (j % 2), a.lerp(b, (j + 1) / 15) - Z * (1 - j % 2), 0.052, s.steel, 5)
        if i:
            s.poly([a, prev_a, prev_b, b], pearl)
            s.rod(a, prev_a, 0.181, pearl, 7)
            s.rod(b, prev_b, 0.14, graphite, 5)
        if not i % 2:
            s.rod(a, p, 0.091, pearl, 5)
        prev_a, prev_b = a, b
    s.flush("Club · continuous faceted canopy")


def stands(v):
    s.group("04   /   Grandstands from Abbey to Club")
    v.crowd.seat = [azure, blue, cyan, blue, cyan]
    for layout in STANDS:
        tribune(v, *layout)
    club(v)
    # Low temporary sections either side of the bridge support below
    # the hotel balconies. The access aisle stays clear of both feet.
    for k, length in [(44, 58), (139, 76), (212, 48)]:
        u = s.heading(k, 15)
        p = v.road.at(k, -v.road.barrier(k, -1) - 3.21)
        p.z = max(v.floor(p + u * x) for x in (-length * 0.5, 0, length * 0.5))
        v.stand("Hamilton Straight B", k, -1, 0, length, 10, deck=1.28, banner="air", footprint=(p, u))


def build(v):
    import silverstone_wing

    staff = silverstone_wing.build(v)
    stands(v)
    airfield.build(v)
    kit = services(v, staff)
    paddock(v, kit, staff)
    banks(v)
    woodland(v)


def overpass(v, i, tile, width, clearance):
    """An earth ramp and a steel beam bridge, including the underside seen at speed."""
    r = v.road
    f = s.heading(i, 15)
    u = -s.left(f)
    center = s.line[i] + Z * clearance
    span = max(r.barrier(i, -1), r.barrier(i, 1)) + 2.2
    s.box(center + Z * 0.86, 2 * span + 2.42, width, 1.72, graphite, u)
    s.box(center + Z * 1.77, 2 * span + 2.61, width + 0.1, 0.23, r.pavement, u)
    feet = []
    for k in range(7):
        q = center + f * ((k - 3) * width * 0.147)
        s.box(q, span * 2, 0.26, 0.32, dark, u)
        s.box(q - Z * 0.16, span * 2, 0.47, 0.073, alloy, u)
    for side in (-1, 1):
        edge = center + f * (side * (width * 0.5 + 0.114)) + Z * 1.37
        s.box(edge, span * 2 + 0.95, 0.22, 3.02, dark, u)
        v.graphics.panel(edge + f * (side * 0.14), -u * side, span * 2 + 0.7, 2.97, tile, 2)
        for j in range(-6, 7):
            p = center + u * (span * j / 6) + f * (side * (width * 0.5 - 0.16))
            s.rod(p + Z * 1.91, p + Z * 3.62, 0.076, leaf, 5)
        for h in (2.61, 3.09, 3.58):
            p = center + f * (side * (width * 0.5 - 0.16)) + Z * h
            s.rod(p - u * span, p + u * span, 0.052, leaf, 6)
        e = center + u * side * span

        def approach(k):
            p = e + u * (k * side)
            p.z += 1.87 - k * 0.12
            p.z = max(v.floor(p) + 0.035, p.z)
            return p

        for y in (-width * 0.52, width * 0.52):
            foot = e + f * y
            foot.z = v.floor(foot) - 0.119
            feet.append(foot)
            s.box(foot + Z * ((e.z - foot.z) * 0.5), 1.77, 1.37, e.z - foot.z + 0.38, s.concrete, u)
        for j in range(0, 54, 2):
            a, b = approach(j), approach(j + 2)
            if j % 6 == 0:
                v.exclude(a, u, 6.9, width + 4.17)
            dy = f * (width * 0.5)
            s.poly([a - dy, b - dy, b + dy, a + dy][::side], r.pavement)
            for d in (-1, 1):
                p, q = a + dy * d, b + dy * d
                for h in (0.39, 0.77):
                    s.rod(p + Z * h, q + Z * h, 0.098, leaf, 5)
                s.rod(p, p + Z * 0.96, 0.072, leaf, 5)
                base = []
                for loc in [p, q]:
                    t = loc + f * d * 8.7
                    t.z = v.floor(t) - 0.085
                    base.append(t)
                s.poly([p, base[0], base[1], q][:: -side * d], r.grass)
            if j == 0:
                lower = e.copy()
                lower.z = min(v.floor(e + dy), v.floor(e - dy)) - 0.5
                s.poly([a - dy, a + dy, lower + dy, lower - dy], s.concrete)
                for y in (-width * 0.5, width * 0.5):
                    p = e + f * y
                    t = e + f * y * 1.94 + u * side * 4.22
                    t.z = v.floor(t) - 0.01
                    s.poly([lower + f * y, a + f * y, t, t + u * side * 3.23], graphite)
    footing(s.flush(f"Road overpass {i} · girders and embankment"), "bridge abutments", feet)


def services(v, staff):
    s.group("08   /   Timing, video, service roads and observation posts")
    r = v.road
    overpass(v, 1566, "tyre", 11.5, 5.48)
    overpass(v, 4426, "depot", 9.72, 5.64)
    track.guard_rail(
        v,
        [
            (632, 783, 1),
            (941, 1192, -1),
            (1516, 1605, 1),
            (1894, 2076, -1),
            (2278, 2640, 1),
            (2811, 2986, -1),
            (3308, 3541, -1),
            (3706, 3978, 1),
            (4506, 4804, -1),
            (4938, 5166, 1),
        ],
    )
    track.barrier_paint(
        r,
        [(3347, 3462, -1), (3666, 3732, 1), (4734, 4801, 1), (1888, 1973, -1), (1274, 1333, -1)],
        (s.red, pearl),
        length=12,
    )
    for k, side, w, yaw, extra in [
        (541, 1, 13, 0.96, 7),
        (804, 1, 14, 0.47, 7),
        (1038, 1, 13, 0.74, 9),
        (1258, 1, 15, 1.1, 14),
        (1654, -1, 12, 0.72, 5),
        (1909, 1, 13, 0.85, 12),
        (2179, 1, 12, 1.1, 7),
        (2514, 1, 11, 0.82, 8),
        (2993, 1, 10.8, 0.72, 6),
        (3202, 1, 11.4, 0.61, 9),
        (3695, 1, 11, 0.67, 4),
        (3904, 1, 13, 0.25, 12),
        (4116, 1, 14, 1.05, 15),
        (4357, 1, 13, 0.43, 6),
        (4808, 1, 14, 0.58, 5),
        (4963, 1, 12, 0.88, 6),
        (5150, -1, 14, 0.86, 8),
        (5451, 1, 12, 0.74, 9),
        (5606, 1, 14, 0.8, 8),
    ]:
        p = r.roadside(k, side, extra)
        if not v.occupied(p, w * 0.46) and r.outside(p, 2.69):
            v.screen(k, side, r.barrier(k, side) + extra, w, yaw)
    posts = [
        (271, -1),
        (418, -1),
        (660, 1),
        (755, -1),
        (928, 1),
        (1146, -1),
        (1231, 1),
        (1490, 1),
        (1605, -1),
        (1818, 1),
        (1930, 1),
        (2036, -1),
        (2170, 1),
        (2360, -1),
        (2512, -1),
        (2886, 1),
        (3044, 1),
        (3222, -1),
        (3319, 1),
        (3511, -1),
        (3637, -1),
        (3745, 1),
        (3859, -1),
        (3990, 1),
        (4242, -1),
        (4503, 1),
        (4683, -1),
        (4878, 1),
        (5047, -1),
        (5137, 1),
        (5323, -1),
        (5510, -1),
        (5692, 1),
    ]
    cameras = [
        (338, -1),
        (475, -1),
        (654, -1),
        (863, -1),
        (1036, 1),
        (1184, 1),
        (1731, -1),
        (1943, 1),
        (2100, -1),
        (2328, 1),
        (2500, -1),
        (2800, 1),
        (2872, -1),
        (3038, -1),
        (3351, -1),
        (3526, 1),
        (3822, -1),
        (3954, -1),
        (4040, -1),
        (4354, 1),
        (4704, -1),
        (4996, -1),
        (5415, -1),
        (5588, 1),
        (5802, -1),
    ]
    return track.equipment(
        v,
        staff.staff,
        posts,
        cameras,
        [
            (559, -1, 7),
            (814, 1, 11),
            (1184, -1, 9),
            (1326, 1, 12),
            (1853, 1, 6),
            (2353, -1, 7),
            (2901, 1, 9),
            (3226, 1, 6),
            (3900, 1, 15),
            (4506, -1, 7),
            (4892, 1, 7),
            (5258, -1, 9),
        ],
    )


def woodland(v):
    s.group("10   /   Hedgerows and copses")
    park = track.forests(
        v,
        [
            (291, 441, -1, 44, 10, 13.1),
            (525, 698, -1, 49, 10, 11.4),
            (746, 900, -1, 53, 8, 13.3),
            (895, 1162, -1, 31, 8, 14.02),
            (1156, 1505, -1, 46, 9, 12.15),
            (1610, 1840, -1, 64, 9, 9.1),
            (1860, 2117, 1, 68, 10, 13.67),
            (2170, 2380, -1, 76, 8, 15.3),
            (2435, 2590, -1, 64, 8, 13.2),
            (2737, 2884, -1, 38, 9, 15.4),
            (2944, 3147, -1, 76, 8, 14.2),
            (3173, 3370, -1, 87, 8, 14.6),
            (3471, 3794, -1, 109, 8, 18.31),
            (3806, 4084, -1, 59, 9, 12.87),
            (4183, 4384, -1, 46, 8, 12.4),
            (4465, 4611, -1, 82, 9, 13.1),
            (4611, 4845, -1, 47, 8, 13.39),
            (4884, 5152, -1, 73, 8, 14.26),
            (5154, 5470, -1, 101, 9, 12.4),
            (5505, 5814, -1, 91, 9, 13.15),
        ],
        patches=[
            (-382, 640, 47, 41, 123),
            (-284, 636, 42, 36, 81),
            (-446, 486, 48, 25, 47),
            (-364, 7, 57, 40, 108),
            (-221, -82, 93, 31, 112),
            (-33, -83, 103, 24, 98),
            (367, -89, 51, 33, 61),
            (508, 141, 98, 114, 357),
            (544, 745, 44, 121, 196),
            (356, 1301, 91, 301, 606),
            (0, 1683, 37, 107, 100),
            (-493, 1633, 115, 49, 89),
            (-677, 1007, 92, 42, 98),
            (-503, 756, 88, 43, 111),
        ],
        low=6.8,
        high=15.61,
    )
    for x, y in s.data["woodland"]:
        park.plant(s.pt(x, y), s.uniform(9.41, 17.2), minimum=6.12)


def paddock(v, kit, staff):
    from silverstone_wing import point, U, V
    from native import pennants

    s.group("09   /   Paddock, team compounds and race village")
    feet = []
    flags = []
    for j, team in enumerate([7, 9, 8, 5, 0, 1, 2, 3, 6, 4]):
        x = 39.7 + j * 28.78
        p = point(x, 74)
        p.z = v.floor(p)
        v.exclude(p, U, 26.06, 17.83)
        feet.append(p)
        h = 7.55 + 1.45 * (j % 2)
        s.box(p + Z * 1.37, 22.76, 15.72, 6.05, pearl, U)
        s.box(p + Z * (h * 0.5), 23.5, 16.36, h, slate, U)
        s.box(p + Z * 3.63, 24.6, 17.08, 0.85, staff.trim[team], U)
        s.box(p + Z * h, 25.43, 17.76, 0.76, pearl, U)
        s.box(p + Z * (h + 0.81) + V * 2.15, 5.43, 4, 1.31, graphite, U)
        for k in range(-4, 5):
            s.box(p - V * 8.23 + U * (k * 2.74) + Z * (h * 0.5), 0.14, 0.28, h, pearl, U)
        v.graphics.panel(p - V * 8.59 + Z * 3.64, -U, 14.53, 0.83, f"team{team}")
        flags.append(p + Z * (h + 5.43) + U * 9)
    footing(s.flush("Team motorhomes"), "paddock guest halls", feet)
    pennants(s, flags, [s.red, pearl, azure])
    for i in range(41):
        kit.place(kit.vans[i % 4], point(16 + 7.35 * i, 93.6), U, 6.6, 2.93)
    feet = []
    for a, b, side, offset in [
        (284, 416, -1, 132),
        (613, 761, -1, 103),
        (795, 928, -1, 118),
        (966, 1113, 1, 91),
        (1208, 1312, 1, 85),
        (1317, 1488, -1, 71),
        (1610, 1822, -1, 49),
        (1922, 2032, 1, 88),
        (2088, 2256, -1, 104),
        (2370, 2520, -1, 87),
        (2631, 2831, -1, 72),
        (2901, 3050, -1, 109),
        (3131, 3288, 1, 56),
        (3682, 3953, 1, 83),
        (3987, 4104, -1, 103),
        (4417, 4666, 1, 86),
        (4809, 4996, -1, 137),
        (5105, 5265, -1, 104),
        (5488, 5720, -1, 111),
    ]:
        for k in range(a, b, 12):
            p = v.road.at(k, side * offset)
            u = s.heading(k, 17)
            if v.occupied(p, 7.37) or not v.road.outside(p, 9.61):
                continue
            levels = [v.floor(p + u * x + s.left(u) * y) for x in (-5, 5) for y in (-4, 4)]
            if max(levels) - min(levels) > 1.16:
                continue
            p.z = v.floor(p)
            feet.append(p)
            v.tent(p, 10.86, 10.13, u, 3.11)
    if feet:
        footing(s.flush("Fan zone and guest pavilions"), "event tents", feet)
    # Service vans in the national paddock and on the disused runway.
    for x, y, count, u in [
        (-128, 66, 28, s.unit(s.pt(1, -0.091))),
        (51, 51, 15, s.unit(s.pt(1, -0.091))),
        (100, 1025, 25, s.unit(s.pt(1, -0.61))),
        (219, 164, 39, s.unit(s.pt(-0.26, 1))),
    ]:
        p = s.pt(x, y)
        for i in range(count):
            kit.place(kit.vans[(i + 1) % 4], p + u * (7.45 * i), u, 6.53, 2.76)


def banks(v):
    """Short, staggered general-admission banks leave aisles to the access road."""
    from events import enclosure
    from native import pennants

    poles = []
    # Only use the grass beyond the surveyed barrier and the service gap.
    # The chief sight lines are the exit of Aintree and entry to Stowe.
    for start, stop, d, extra, rows in [
        (690, 804, -1, 8.6, 5),
        (1130, 1400, -1, 9.8, 5),
        (1405, 1506, -1, 7, 4),
        (1629, 1851, -1, 6.3, 9),
        (1796, 1887, 1, 8, 4),
        (2074, 2211, -1, 5.7, 4),
        (2735, 2906, -1, 9, 7),
        (2985, 3157, -1, 7.1, 6),
        (3552, 3795, 1, 10.4, 4),
        (4044, 4338, -1, 9.13, 6),
        (4511, 4800, -1, 8.43, 8),
        (4852, 4974, -1, 6.51, 6),
        (5053, 5410, -1, 12, 10),
        (5496, 5591, -1, 5.8, 5),
    ]:
        for k in range(start, stop, 19):
            u = -s.heading(k, 12) * d
            n = s.left(u)
            w = 15.63
            p = v.road.roadside(k, d, extra)
            if any(
                not v.road.outside(p + u * x + n * y, 3.3) or v.occupied(p + u * x + n * y, 1.78)
                for x in [-8, -4, 0, 4, 8]
                for y in [-0.5, rows * 0.5, rows]
            ):
                continue
            c = p + n * ((rows - 1) * 0.5)
            v.exclude(c, u, w + 1.42, rows + 1.42)
            locations = []
            for j in range(rows):
                a = p + n * j
                levels = [v.floor(a + u * x) for x in [-8, -4, 0, 4, 8]]
                a.z = max(max(levels) + 0.136, locations[-1].z + 0.164 if locations else -1)
                h = a.z - min(levels) + 0.26
                s.box(a - Z * (h * 0.5), w, 1.03, h, v.road.grass, u)
                locations.append(a)
            enclosure(s.flush("General admission"), c, u, w, rows)["support_layer"] = "seats"
            for a in locations:
                v.crowd.row(a, u, w, 0.78, True)
            if (k - start) % 57 == 0:
                poles.append(locations[-1] + u * 6.62 + Z * 5.41)
    if poles:
        pennants(s, poles, [s.red, azure, s.navy, pearl])
