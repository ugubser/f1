"""Spectator terraces, the fan zone and the Belgian forest circuit."""

from math import cos, pi, sin
import studio as s
import autodrome as track
from events import enclosure
from francorchamps import enamel, slate, vermilion, glass, smoke, blue, seam, lead
from trackside import Z, attribute, footing

concrete = s.mat("Stadium · cast-in-place", "87898b", 0.78)
belgium = s.mat("Drapeau · or", "ffcc20")
orange = s.mat("Oranje", "f96712")
metal = s.mat("Tribunes · standing seam aluminium", "d1d2d2", 0.37, 0.32)


def flag(p, u, dutch=False):
    """Small cloth flags above the last tier, clear of the access aisle."""
    s.rod(p - Z * 0.3, p + Z * 3.2, 0.04, seam, 5)
    # Keep the mast and the terrace static. UV.x pins the hoist and
    # increases the wind displacement towards the free edge.
    uv = []
    with s.local_mesh():
        for j in range(12):
            for i in range(3):

                def corner(x, y):
                    return (
                        p
                        + Z * (3.1 - y * 0.35 - 0.013 * x)
                        + u * (x * 0.149)
                        + s.left(u) * (0.11 * sin(0.83 * x + 0.3 * y))
                    )

                color = (vermilion, enamel, blue)[i] if dutch else (slate, belgium, vermilion)[j // 4]
                points = [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]
                s.poly([corner(x, y) for x, y in points], color)
                uv.extend((x / 12, y / 3) for x, y in points)
        attribute(s.flush("Supporters · cloth"), uv, "Flags")


def cover(v, name, c, u, w, depth, h, colour, ridge):
    """Cantilevered weather screen and the steel ribs visible from the climb."""
    n = s.left(u)
    bays = round(w / 10.9)
    length = w / bays
    back = c + n * (depth + 1.34) + Z * (h + 3.28)
    lip = c - n * (4.44 if ridge else 1.12) + Z * (h + (8.04 if ridge else 4.57))
    v.exclude((lip + back) * 0.5, u, w + 1.33, (lip - back).length + 1.36)
    for i in range(bays):
        a, b = [u * (length * (i + j) - w / 2) for j in (0, 1)]
        skin = [lip + a, lip + b, back + b, back + a]
        s.solid(skin, [p + Z * 0.29 for p in skin], colour)
        for j in range(7):
            off = a.lerp(b, j / 7) + Z * 0.308
            s.rod(lip + off, back + off, 0.04, metal if ridge else colour, 4)
    for i in range(bays + 1):
        dx = u * (i * length - w / 2)
        a, b = lip + dx, back + dx
        foot = c + dx + n * (depth + 0.27) + Z * (h - 0.83)
        s.rod(foot, b + Z * 0.15, 0.24, slate, 6)
        s.rod(foot, a.lerp(b, 0.49) - Z * 0.95, 0.132, lead, 6)
        for offset in (-0.23, 0.23):
            s.rod(a + u * offset - Z * 0.12, b + u * offset - Z * 0.12, 0.09, enamel, 6)
        s.rod(a - Z * 0.44, b - Z * 1.44, 0.114, slate if ridge else enamel, 6)
        for j in range(16):

            def joint(k):
                return a.lerp(b, k / 16) - Z * (0.14 if k % 2 == 0 else 0.44 + k / 16)

            for d in (-1, 1):
                s.rod(
                    joint(j) + u * d * (0.21 if j % 2 == 0 else 0),
                    joint(j + 1) + u * d * (0.21 if j % 2 else 0),
                    0.056,
                    seam,
                    5,
                )
        if i in (0, bays):
            if ridge:
                # The opening at the western end frames the approach.
                p = c + dx - n * 2.6 + Z * 1.2
                s.rod(p, a.lerp(b, 0.06), 0.305, enamel, 7)
                s.rod(a, b, 0.32, enamel, 6)
                s.rod(p, p + n * 6, 0.235, seam, 5)
            else:
                s.rod(a, b, 0.2, colour, 6)
    s.box(lip + Z * 0.06, w + 0.46, 0.48, 0.62, colour, u)
    s.box(lip - Z * 0.31, w + 0.47, 0.35, 0.113, enamel, u)
    s.box(back, w + 0.52, 0.45, 0.5, seam, u)
    if ridge:
        # Sliding doors, sky reflections, spandrels and a glazed suite
        # under the bank. Keep the front portals continuous at each joint.
        front = c - n * 0.53
        for i in range(bays):
            p = front + u * ((i + 0.5) * length - w / 2)
            s.box(p + Z * 2.06, length - 0.08, 1.86, 4.23, lead, u)
            s.box(p - n * 0.95 + Z * 2.36, length - 0.4, 0.12, 2.53, smoke if i % 3 else glass, u)
            # Service levels become visible as the terrain falls away.
            for j in range(1, 5):
                q = p - Z * (3.08 * j - 1.23)
                if q.z + 1.54 < v.floor(q):
                    break
                s.box(q, length - 0.02, 1.86, 3.08, lead, u)
                s.box(q - n * 0.953, length - 0.45, 0.12, 2.38, slate if i % 2 else glass, u)
                s.box(q - n * 1.04 + Z * 1.47, length, 0.08, 0.118, seam, u)
                for side in (-1, 1):
                    s.box(q + u * side * (length * 0.5 - 0.22) - n * 1.17, 0.34, 0.53, 3.09, concrete, u)
            for j in range(7):
                s.box(p + u * ((j / 6 - 0.5) * (length - 0.4)) - n * 1.03 + Z * 2.36, 0.094, 0.14, 2.56, seam, u)
        s.box(front + Z * 4.13 - n * 0.35, w, 2.56, 0.35, metal, u)
        s.box(front + Z * 4.64 - n * 1.29, w, 0.13, 0.86, slate, u)
        v.graphics.panel(front + Z * 4.64 - n * 1.39, u, w, 0.76, "time", round(w / 5))
    s.flush(name + " · cantilever")


def scaffolding(v, c, u, w, depth, h, deck):
    """Braced half bays descend to the terrain independently on all four faces."""
    n = s.left(u)
    feet = []
    count = round(w / 5.4)
    for j in range(5):
        f = 0.015 + j * 0.242
        posts = []
        for i in range(count + 1):
            top = c + u * (w * (i / count - 0.5)) + n * (depth * f) + Z * (deck + (h - deck) * f - 0.28)
            p = top.copy()
            p.z = v.floor(p) - 0.11
            feet.append(p)
            s.rod(p, top, 0.079, seam, 5)
            s.box(p + Z * 0.175, 0.44, 0.5, 0.51, concrete, u)
            posts.append((p, top))
        for i, ((a, b), (d, e)) in enumerate(zip(posts, posts[1:])):
            if j in (0, 4) or i in (0, count - 1):
                for t in range(0, max(1, round(b.z - a.z)), 3):
                    p = b - Z * t
                    q = e - Z * t
                    s.rod(p, q, 0.061, seam, 5)
                    if q.z - d.z > 1:
                        bottom = p - Z * min(3, p.z - a.z)
                        s.rod(bottom, q, 0.05, lead, 5)
                        s.rod(p, q - Z * min(3, q.z - d.z), 0.05, seam, 5)
    footing(s.flush("Steel staging"), "staging bases", feet)


def terrace(
    v,
    name,
    station,
    side,
    shift,
    w,
    rows,
    *,
    guide=None,
    roof=None,
    banner=None,
    deck=1.48,
    rise=0.398,
    permanent=False,
    ridge=False,
    dutch=False,
):
    r = v.road
    if guide:
        x, y, dx, dy = guide
        c, u = s.pt(x, y), s.unit(s.pt(dx, dy))
    else:
        c, u = r.roadside(station, side, shift), -s.heading(station, 14) * side
    n = s.left(u)
    depth = rows * 0.84
    # Front edge of the mapped stand can miss a flared run-off.
    offsets = [u * (w * (j / 22 - 0.5)) for j in range(23)]
    for _ in range(80):
        if all(r.outside(c + p, 2.65) for p in offsets):
            break
        c += n * 0.4
    else:
        raise ValueError("Stand crosses the road: " + name)
    c.z = max(v.floor(c + p + n * y * 0.84) - y * rise for p in offsets[::2] for y in range(0, rows + 1, 2))
    v.plinth = concrete if permanent else None
    v.stand(name, station, side, 0, w, rows, deck=deck, rise=rise, banner=banner, footprint=(c, u))
    v.plinth = None
    h = deck + rows * rise
    if not permanent:
        scaffolding(v, c, u, w, depth, h, deck)
    if roof:
        cover(v, name, c, u, w, depth, h, roof, ridge)
    else:
        rear = c + n * (depth - 0.08) + Z * h
        s.box(rear + Z * 0.64, w, 0.19, 1.57, orange if dutch else blue, u)
        for j in range(max(1, round(w / 13))):
            flag(rear + u * (j * 13 - w * 0.43) + Z * 1.32, u, dutch)
        s.flush(name + " · rear screen")
    return c, u


def grandstands(v):
    s.group("05   /   Grandstands · La Source to Kemmel")
    terrace(
        v,
        "Gold 1 · Pit",
        0,
        -1,
        0,
        89,
        26,
        guide=(23.55, 88.2, -0.492, -0.87),
        permanent=True,
        deck=4.82,
        roof=vermilion,
        banner="time",
    )
    terrace(v, "Gold 9 · Pole", 90, -1, 9, 74, 21, roof=enamel, banner="time", deck=2.74)
    terrace(v, "Gold 9 bis", 167, -1, 9, 71, 21, roof=enamel, deck=2.26)
    terrace(v, "La Source · braking", 236, -1, 6, 57, 16)
    terrace(v, "Gold 8 · La Source", 324, -1, 6, 55, 22, guide=(-144, -222, 0.28, -0.96))
    terrace(v, "Gold 7 bis", 344, -1, 5, 40, 21, guide=(-111, -264, 0.96, -0.28))
    terrace(v, "Gold 7 · sortie", 372, -1, 6, 61, 21, guide=(-52, -254, 0.91, 0.416))
    terrace(v, "Gold 7 ter", 446, -1, 5, 67, 18, guide=(12, -219, 0.871, 0.491))
    terrace(v, "Silver 1", 577, -1, 4, 110, 16, guide=(131, -138, 0.78, 0.625), deck=1.98)
    terrace(
        v,
        "Gold 2 · Endurance",
        710,
        -1,
        5,
        99,
        27,
        guide=(213, -57, 0.76, 0.66),
        deck=3.51,
        roof=metal,
        permanent=True,
        banner="air",
    )
    for i in (849, 898, 947):
        terrace(v, "Fanzone", i, -1, 4.5, 46, 11)
    terrace(v, "Gold 4", 1052, -1, 6, 64, 13, roof=metal)
    terrace(
        v,
        "Gold 3 · Raidillon",
        1200,
        -1,
        0,
        129,
        24,
        guide=(544.4, 349, 0.263, 0.965),
        deck=5.19,
        ridge=True,
        roof=metal,
        permanent=True,
        rise=0.438,
    )
    terrace(v, "Gold 5", 1140, 1, 20.7, 44, 14, roof=enamel)
    terrace(v, "Gold 6 · Chicane", 6622, -1, 9.5, 113, 22, guide=(60, 347, -0.132, -0.991), roof=vermilion)
    terrace(v, "Gold 11", 6830, -1, 7, 88, 20, roof=enamel, banner="time")
    s.group("06   /   Outlying grandstands")
    terrace(v, "Silver 4 · Bruxelles", 2964, -1, 5, 65, 20)
    terrace(v, "Bruxelles · sortie", 3023, -1, 6, 49, 14)
    regular = v.crowd
    from events import Crowd

    v.crowd = Crowd()
    v.crowd.shirts = [orange] * 7 + [blue, slate, enamel, vermilion]
    for i in (4110, 4173, 4236, 4299):
        terrace(v, "Verstappen", i, 1, 7, 58, 17, dutch=True)
    v.crowd = regular
    terrace(v, "Speed Corner", 3677, 1, 8, 65, 15)
    terrace(v, "Silver 3", 3949, 1, 7, 66, 17)
    terrace(v, "Silver 6", 4368, 1, 10, 61, 14)
    terrace(v, "17–27 · Campus", 4900, -1, 4.8, 82, 14)
    terrace(v, "Karting", 5390, 1, 20, 36, 6)


def wheel(v):
    """The white observation wheel just behind the low blue fan-zone tribune."""
    c = s.pt(401, 98, 49.4)
    u = s.unit(s.pt(-0.48, 0.88))
    n = s.left(u)
    v.exclude(c, u, 51, 22)
    legs = []
    for d in (-1, 1):
        axle = c + n * (d * 4.78)
        s.rod(c, axle, 1.12, blue, 18)
        s.rod(axle, axle + n * d * 0.2, 2.26, enamel, 28)
        s.rod(axle + n * d * 0.2, axle + n * d * 0.35, 1.84, blue, 28)
        for i in (-1, 1):
            p = c + u * i * 9.68 + n * d * 7.91
            p.z = v.floor(p) - 0.19
            legs.append(p)
            s.box(p + Z * 0.88, 3.33, 3.55, 2.43, concrete, u)
            s.rod(p, axle, 0.53, enamel, 8, 0.34)
            s.rod(p, axle - Z * 9 - u * i * 3.68 + n * d * 1.39, 0.176, seam, 6)
        for f in (0.24, 0.61):
            s.rod(legs[-2].lerp(axle, f), legs[-1].lerp(axle, f), 0.17, enamel, 6)
        station = c + n * (d * 4.7) - Z * 22.6
        s.box(station, 16, 4, 3.34, glass, u)
        s.box(station + Z * 1.75, 16.63, 4.39, 0.46, enamel, u)
        for j in range(-3, 4):
            s.box(station + u * j * 2.2 + n * d * 2.02, 0.09, 0.12, 3.46, seam, u)
    s.box(c - Z * 24.52, 24, 16.8, 2.1, lead, u)
    footing(s.flush("Fanzone · boarding deck and axle"), "wheel legs", legs)

    def spoke(k, radius=21.65, offset=0):
        a = k * pi / 32
        return c + (u * cos(a) + Z * sin(a)) * radius + n * offset

    for k in range(64):
        for d in (-1, 1):
            for radius in (20.35, 21.65):
                s.rod(spoke(k, radius, d * 1.5), spoke(k + 1, radius, d * 1.5), 0.093, enamel, 6)
            s.rod(spoke(k, 20.35, d * 1.5), spoke(k + 1, 21.65, d * 1.5), 0.049, seam, 5)
            s.rod(spoke(k, 20.35, d * 1.5), spoke(k, 21.65, d * 1.5), 0.073, enamel, 5)
            if k % 2 == 0:
                s.rod(c + n * d * 2.67, spoke(k, 21.65, d * 1.5), 0.074, enamel, 6)
                s.rod(spoke(k, 10, d * 2.13), spoke(k + 2, 10, d * 2.13), 0.068, enamel, 5)
                s.rod(spoke(k, 10, d * 2.13), spoke(k + 1, 20.35, d * 1.5), 0.038, metal, 5)
        s.rod(spoke(k, 21.65, -1.5), spoke(k, 21.65, 1.5), 0.09, slate, 6)
    s.flush("WheelRim")
    for i in range(32):
        p = spoke(i * 2)
        s.box(p, 1.94, 2.02, 1.45, glass, u)
        for d in (-1, 1):
            s.box(p + Z * d * 0.81, 2.14, 2.14, 0.3, enamel if d > 0 else blue, u)
            s.rod(p + n * d * 0.96, p + n * d * 1.52, 0.11, slate, 6)
            for x in (-0.97, 0, 0.97):
                s.box(p + u * x + n * d * 1.013, 0.066, 0.067, 1.45, enamel, u)
        s.flush("WheelPod")


def slopes(v, a, b, side, rows, shift=4, *, width=17.6):
    """Follow the local hillside at each row. The width leaves access lanes."""
    for k in range(a, b, round(width + 3.7)):
        u = s.heading(k, 9) * -side
        n = s.left(u)
        c = v.road.roadside(k, side, shift)
        step = 1.04
        tests = [c + u * dx + n * y for dx in (-width / 2, 0, width / 2) for y in (0, rows * 0.5, rows * step)]
        if any(not v.road.outside(x, 1.8) or v.occupied(x, 1.01) for x in tests):
            continue
        v.exclude(c + n * (rows * 0.52), u, width, rows * step)
        places = []
        for i in range(rows):
            p = c + n * i * step
            heights = [v.floor(p + u * j * width / 4) for j in range(-2, 3)]
            p.z = max(max(heights) + 0.18, places[-1].z + 0.225 if places else -100)
            places.append(p)
            h = p.z - min(heights) + 0.62
            s.box(p - Z * h * 0.5, width, step, h, v.road.grass, u)
        frame = enclosure(s.flush("Bronze enclosure"), c + n * ((rows - 1) * 0.52), u, width, rows * step)
        frame["support_layer"] = "seats"
        for p in places:
            v.crowd.row(p, u, width, 0.8, True)
        for d in (-1, 1):
            s.rod(
                places[0] + u * d * (width * 0.5) - Z * 0.19,
                places[-1] + u * d * (width * 0.5) - Z * 0.19,
                0.052,
                seam,
                5,
            )
        if k % 4 == 0:
            flag(places[-1] + u * 0.45 * width, u, k % 8 == 0)
        s.flush("Bronze · bank edges")


def forests(v):
    from park import conifers

    s.group("10   /   Hautes Fagnes · forest and scrub")
    # Map-backed woods and a continuous tall fringe where tree crowns
    # crowd the road. Lower shrubs line the service tracks.
    park = track.forests(
        v,
        [
            (291, 451, -1, 58, 9, 19.6),
            (540, 760, -1, 54, 10, 18),
            (1005, 1134, -1, 32, 7, 22),
            (1112, 1345, -1, 44, 7, 23.6),
            (1143, 1290, 1, 48, 7, 20.6),
            (1290, 1504, -1, 15, 7, 22.5),
            (1425, 1680, 1, 18, 7, 20.3),
            (1495, 2226, -1, 30, 9, 22.3),
            (1630, 2130, 1, 8, 8, 23.4),
            (2152, 2378, 1, 12, 7, 20.3),
            (2277, 2534, -1, 17, 8, 22.2),
            (2674, 2883, 1, 9, 6, 16.8),
            (2840, 2965, -1, 27, 8, 20.8),
            (3011, 3278, -1, 22, 9, 18.5),
            (3104, 3494, 1, 16, 8, 21.6),
            (3240, 3634, -1, 8, 7, 23.2),
            (3500, 3830, 1, 31, 8, 22.5),
            (3865, 4055, -1, 8, 8, 20.5),
            (3867, 4369, 1, 40, 8, 17.8),
            (4114, 4398, -1, 10, 7, 22.3),
            (4415, 4634, -1, 18, 7, 21.4),
            (4533, 4817, 1, 18, 8, 19.6),
            (4577, 4818, -1, 13, 7, 19.7),
            (4791, 5109, -1, 25, 7, 21.5),
            (5050, 5162, 1, 15, 8, 18.8),
            (5205, 5592, -1, 8, 7, 22.4),
            (5523, 5790, 1, 9, 7, 20.7),
            (5650, 6022, -1, 8, 7, 23.2),
            (5815, 5983, 1, 11, 7, 22.6),
            (5926, 6499, -1, 23, 8, 20.5),
            (6190, 6363, 1, 9, 7, 21.6),
            (6443, 6587, -1, 11, 7, 21.4),
            (6601, 6713, 1, 21, 7, 17.4),
        ],
        patches=[
            (31, -274, 90, 24, 108),
            (131, -205, 100, 29, 136),
            (442, 168, 35, 20, 66),
            (399, 270, 26, 25, 54),
            (68, 468, 33, 40, 94),
            (-85, 68, 94, 64, 122),
            (-190, -136, 46, 92, 111),
        ],
        tree=conifers(broadleaves=(1, 3, 6)),
        low=12.4,
        high=22.8,
    )
    for x, y in s.data["woodland"]:
        park.plant(s.pt(x, y), s.uniform(11.7, 25.4), minimum=5.65)


def grounds(v):
    from architecture import city

    s.group("09   /   Villages and roadside buildings")
    city(
        v,
        omit=[77352246, 77352249, 176136366, 1509741652, 175535503, 174882363, 1134053908, 1353159436, 1353159437],
        replacements=[(s.pt(401, 98), 29)],
    )
    s.flush("Ardennes villages")


def equipment(v, staff):
    s.group("08   /   Access bridges, signalling and race services")
    r = v.road
    v.bridge(780, "air", width=2.31, clearance=6.29, spans=(r.barrier(780, -1) + 1.73, r.barrier(780, 1) + 12.1))
    v.bridge(4269, "zero", width=3.5, clearance=6.35)
    v.bridge(5678, "ardenne", width=3.5, clearance=6.56)
    for k, d in [(1207, 1), (2742, -1), (2971, 1), (3766, 1), (4210, -1), (4920, 1), (6195, 1), (6652, 1)]:
        v.screen(k, d, r.barrier(k, d) + (16 if k == 1207 else 9.4), width=13 if k == 1207 else 9.48, yaw=0.47)
    kit = track.equipment(
        v,
        staff.staff,
        [
            (270, -1),
            (334, -1),
            (367, -1),
            (476, -1),
            (788, -1),
            (988, -1),
            (1066, -1),
            (1184, -1),
            (1340, -1),
            (1521, 1),
            (1805, 1),
            (2034, -1),
            (2296, 1),
            (2429, -1),
            (2575, 1),
            (2625, -1),
            (2715, 1),
            (2806, -1),
            (2931, 1),
            (3086, -1),
            (3232, 1),
            (3374, -1),
            (3525, 1),
            (3696, -1),
            (3820, 1),
            (3938, -1),
            (4038, 1),
            (4217, -1),
            (4407, 1),
            (4514, -1),
            (4580, 1),
            (4727, 1),
            (4874, -1),
            (4986, 1),
            (5166, -1),
            (5366, 1),
            (5501, -1),
            (5697, 1),
            (5912, -1),
            (6035, 1),
            (6181, -1),
            (6411, 1),
            (6574, -1),
            (6620, 1),
            (6697, -1),
            (6751, -1),
            (6806, -1),
        ],
        [
            (310, -1),
            (393, -1),
            (742, -1),
            (1041, -1),
            (1205, -1),
            (1735, 1),
            (2254, 1),
            (2351, -1),
            (2538, -1),
            (2792, 1),
            (3010, -1),
            (3274, 1),
            (3474, -1),
            (3783, 1),
            (3986, 1),
            (4351, -1),
            (4508, 1),
            (4701, -1),
            (4914, -1),
            (5125, 1),
            (5506, 1),
            (5941, -1),
            (6146, 1),
            (6646, -1),
        ],
        [
            (500, -1, 8),
            (813, -1, 12),
            (1322, 1, 19),
            (1910, 1, 8),
            (2406, -1, 9),
            (2643, -1, 12),
            (3182, 1, 11),
            (3430, -1, 7),
            (4330, -1, 8),
            (4961, 1, 11),
            (5222, 1, 10),
            (6331, 1, 9),
            (6495, -1, 12),
        ],
    )
    from francorchamps import recovery

    recovery(v, staff, kit)
    for k, d, gap in [(988, -1, 12), (1273, 1, 19), (2417, -1, 8), (4514, 1, 7), (6660, -1, 7)]:
        kit.place(kit.hoist, r.roadside(k, d, gap), s.heading(k), 4.8, 2.56)


def village(v):
    # Pointed fabric roofs on short level platforms above the banks.
    for k, d, offset, count, w in [
        (458, -1, 33, 7, 6.2),
        (585, -1, 35, 9, 6.8),
        (809, -1, 34, 5, 7.4),
        (870, -1, 50, 6, 6),
        (968, -1, 26, 4, 6),
        (1301, 1, 31, 5, 7.3),
        (2284, -1, 27, 8, 6.9),
        (2668, -1, 18, 5, 6.7),
        (2870, -1, 28, 6, 7),
        (3492, 1, 28, 6, 6.3),
        (3693, 1, 37, 7, 6.2),
        (3857, 1, 32, 6, 7.3),
        (4037, 1, 37, 5, 8),
        (4183, 1, 40, 8, 7.3),
        (4789, -1, 24, 7, 7.4),
        (5072, -1, 31, 9, 6.3),
        (6187, -1, 27, 8, 7.4),
        (6737, -1, 46, 6, 7.1),
    ]:
        for j in range(count):
            i = k + round((j - (count - 1) * 0.5) * (w + 0.35))
            q = v.road.roadside(i, d, offset)
            u = -s.heading(i, 12) * d
            n = s.left(u)
            points = [q + u * x * w * 0.5 + n * y * 3.7 for x in (-1, 0, 1) for y in (-1, 0, 1)]
            if any(not v.road.outside(p, 2.6) or v.occupied(p, 0.02) for p in points):
                continue
            ground = [v.floor(p) for p in points]
            q.z = max(ground) + 0.1
            h = q.z - min(ground) + 0.38
            s.box(q - Z * h * 0.5, w, 7.67, h, lead, u)
            v.tent(q, w, 7.6, u, 3.38)
            s.box(q + Z * 1.18 - n * 3.77, w - 0.46, 0.21, 2.47, glass, u)
            for x in (-1, 0, 1):
                s.box(q + u * x * (w * 0.5 - 0.23) + Z * 1.24 - n * 3.9, 0.132, 0.13, 2.57, enamel, u)
            s.box(q + Z * 2.62 - n * 3.94, w, 0.48, 0.27, vermilion if k < 980 else slate, u)
    s.flush("Temporary hospitality · peaked roofs")


def campus(v):
    """The automotive school in the hollow between Campus and Stavelot."""
    c = s.pt(-254, 1626)
    u = s.unit(s.pt(0.89, -0.46))
    n = s.left(u)
    v.exclude(c, u, 83, 48)
    ground = []
    for i in range(13):
        q = c + u * ((i - 6) * 5.84)
        corners = [q + u * x * 2.92 + n * y * 16.81 for x in (-1, 1) for y in (-1, 1)]
        levels = [v.floor(p) for p in corners]
        a = corners[levels.index(min(levels))]
        a.z = min(levels) - 0.24
        ground.append(a)
        q.z = max(levels)
        h = q.z - a.z + 6.91
        s.box(q + Z * (6.91 - h * 0.5), 5.83, 33.62, h, lead, u)
        s.box(q + Z * 6.94, 5.99, 34.31, 0.36, metal, u)
        s.box(q + Z * 7.27, 2.1, 23, 0.33, glass, u)
        for d in (-1, 1):
            b = q + n * d * 16.87
            s.box(b + Z * 5.06, 5.72, 0.24, 1.67, glass, u)
            s.box(b + Z * 6.41, 5.83, 0.38, 0.28, blue, u)
            if i % 4:
                s.box(b + Z * 1.61, 4.42, 0.24, 3.81, seam, u)
                s.box(b + n * d * 0.13 + Z * 2.37, 4.35, 0.052, 0.44, smoke, u)
            else:
                s.box(b + Z * 1.61, 5.63, 0.3, 4.33, enamel, u)
                s.box(b + n * d * 0.24 + Z * 1.23, 1.94, 0.21, 2.94, blue, u)
            s.box(b + n * d * 0.16 + Z * 3.2 - u * 2.83, 0.23, 0.33, 6.71, metal, u)
    footing(s.flush("Campus automobile · training workshops"), "school footings", ground)


def track_boards(v):
    # The large boards at Les Combes and Malmedy sit outside the turn.
    # They never cross the racing surface.
    for k, d, offset, tag, w, yaw in [
        (952, -1, 5.4, "air", 11, 0.47),
        (1242, 1, 17, "time", 13, 0.36),
        (2399, -1, 6.14, "tyre", 26, 0.45),
        (2433, -1, 7, "bridge", 23, 0.38),
        (2573, -1, 5, "computer", 13, 0.34),
        (2728, -1, 5, "computer", 14, 0.32),
        (2763, -1, 5, "computer", 14, 0.36),
        (2990, -1, 6, "computer", 13, 0.4),
        (3510, 1, 5.1, "sea", 13, 0.34),
        (3998, -1, 6.74, "zero", 14, 0.35),
        (4382, 1, 6, "zero", 13, 0.35),
        (4527, -1, 7, "exchange", 15, 0.41),
        (4789, 1, 7, "exchange", 14, 0.67),
        (5130, -1, 8, "ardenne", 15, 0.54),
        (5760, 1, 6, "ardenne", 14, 0.57),
        (6394, 1, 8, "energy", 13, 0.39),
        (6676, -1, 10.8, "energy", 12, 0.42),
    ]:
        a = v.road.roadside(k, d, offset)
        u = s.heading(k, 13) * (-d * cos(yaw)) + v.road.right[k] * sin(yaw)
        n = s.left(u)
        feet = []
        if any(v.occupied(a + u * x, 0.8) or not v.road.outside(a + u * x, 1.47) for x in (-w / 2, 0, w / 2)):
            continue
        a.z = max(v.floor(a + u * w * dx) for dx in (-0.5, 0, 0.5)) + 4.34
        for j in (-0.39, 0, 0.39):
            q = a + u * w * j
            base = q.copy()
            base.z = v.floor(q) - 0.16
            feet.append(base)
            s.rod(base, q + Z * 1.04, 0.155, lead, 6)
            s.box(base + Z * 0.57, 0.83, 0.83, 1.54, concrete, u)
        s.box(a, w, 0.36, 3.53, lead, u)
        v.graphics.panel(a - n * 0.21, u, w - 0.05, 3.49, tag, max(1, round(w / 15)))
        v.exclude(a, u, w + 1, 2.64)
        footing(s.flush("Runoff board · " + str(k)), "board posts", feet)


def build(v, staff):
    grandstands(v)
    s.group("07   /   Bronze terraces and fan zone")
    wheel(v)
    for args in [
        (1522, 2255, -1, 10),
        (2678, 2921, -1, 9),
        (3055, 3124, -1, 8),
        (3542, 3631, 1, 10),
        (3730, 3903, 1, 14),
        (3976, 4103, 1, 14),
        (4437, 4562, 1, 9),
        (4970, 5113, -1, 10),
        (6020, 6403, -1, 8),
    ]:
        slopes(v, *args)
    equipment(v, staff)
    track_boards(v)
    village(v)
    campus(v)
    grounds(v)
    forests(v)
