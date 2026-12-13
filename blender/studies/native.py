"""Shared race infrastructure for the native city studies, in local metres."""

from math import ceil, hypot
from circuit import corridor, floor_at, ground_index

# East/south and track elevation. Fitted to the continuous portion of each
# pit-stop trace. Avoid driving the lane through the individual box stops.
CONTROLS = {
    "Miami": [
        (-357.7, -100.8, 0.8),
        (-334.3, -91.6, 0.6),
        (-308.7, -92, 0.6),
        (-279.8, -92.5, 0.7),
        (-240.7, -92.4, 0.7),
        (-212.1, -99.1, 0.8),
        (-195.2, -100.1, 0.9),
        (-173.5, -90.6, 1),
        (-144.9, -73.4, 1.2),
        (-103, -47.5, 1.3),
        (-61.1, -21.6, 1.4),
        (-17.5, 5.4, 1.3),
        (23.6, 30.7, 1.2),
        (69.6, 59.1, 1),
        (95.1, 74.9, 0.8),
        (124.5, 93, 0.7),
        (153.4, 110.8, 1.1),
        (171, 128.6, 1.1),
        (174, 155.1, 0.8),
        (162, 178.7, 0.9),
        (150, 201, 0.8),
        (144.5, 217, 0.8),
    ],
    "Baku": [
        (-244.2, 108.7, 0.4),
        (-218, 87, 0.18),
        (-186.7, 72.5, 0.04),
        (-136, 50.4, 0.1),
        (-82.6, 27.1, 0.2),
        (-30, 4.5, 0.4),
        (18.2, -16.4, 0.4),
        (68.6, -38.2, 0.2),
        (99.7, -51.7, 0.1),
        (134.4, -66.5, 0.01),
        (147.2, -72.3, 0.1),
        (152, -88.3, 0.1),
        (147.7, -102.5, 0.3),
        (129.1, -149.7, 0.5),
        (113.4, -191.9, 0.6),
        (98.3, -234.5, 0.8),
        (92.8, -249.2, 0.9),
    ],
    "Singapore": [
        (20.7, 271.1, 1.1),
        (14.7, 261, 1.1),
        (16.2, 250.2, 1.1),
        (19.6, 210, 1.2),
        (15.7, 179, 1.2),
        (4.6, 108, 1.1),
        (-5.6, 42, 1.1),
        (-14.3, -15, 1.1),
        (-27.8, -97.6, 1.1),
        (-36, -156.5, 1.1),
        (-42.5, -215, 1.0),
        (-50, -263, 1.0),
        (-66, -279, 1.05),
        (-86, -289, 1.1),
        (-106, -302, 1.0),
        (-125.6, -314.7, 0.8),
    ],
}
# Garage side relative to direction of travel and start/end along the pit spline.
GARAGES = {
    "LasVegas": (-1, 135, 425),
    "Singapore": (-1, 112, 532),
    "Baku": (-1, 102, 472),
    "Miami": (1, 251, 621),
}


def service_lane(s, controls):
    points = [s.pt(*t) for t in controls]
    pit = []
    for i, (a, b) in enumerate(zip(points, points[1:])):
        m = (b - points[max(0, i - 1)]) * 0.5
        n = (points[min(len(points) - 1, i + 2)] - a) * 0.5
        steps = ceil((b - a).length * 1.2)
        for j in range(steps):
            t = j / steps
            pit.append(a.lerp(b, t * t * (3 - 2 * t)) + m * t * (1 - t) ** 2 - n * t * t * (1 - t))
    pit.append(points[-1])
    s.scene["pit_line"] = [x for p in pit for x in (p.x, p.z, -p.y)]
    idx = corridor(pit)
    for v in s.data["ground"]:
        _, k, d = idx.find((v[0], -v[1], 0))
        if d < 8:
            v[2] = min(v[2], pit[k].z - 0.21)
    return pit, idx


def apron(s, side, start, stop):
    z = s.Z

    def edge(k, r, h):
        t = s.unit(s.pit[min(k + 1, len(s.pit) - 1)] - s.pit[max(k - 1, 0)])
        return s.pit[k] + s.left(t) * r * side + z * h

    for i, a in enumerate(s.pit[:-1]):
        for left, r, h, m in [
            (-7.5, 3.2, -0.032, s.asphalt),
            (-2.85, -2.71, -0.018, s.yellow),
            (2.56, 2.74, -0.018, s.white),
        ]:
            if h > -0.03 and s.nearest(a)[1] < 5:
                continue
            s.poly([edge(i, left, h), edge(i, r, h), edge(i + 1, r, h), edge(i + 1, left, h)], m)
    s.flush("Pit lane")
    bands = {
        "LasVegas": [s.pink, s.ice, s.hot, s.indigo, s.gold],
        "Singapore": [s.ice, s.pearl, s.ice, s.indigo, s.pearl],
        "Baku": [s.azure, s.red, s.green, s.azure, s.white],
        "Miami": [s.mint, s.coral, s.skyblue, s.mint, s.white],
    }[s.key]
    for j, i in enumerate(range(start, stop, 10)):
        a = s.pit[i]
        u = s.unit(s.pit[i + 2] - s.pit[i - 2])
        f = s.left(u) * side
        q = a - f * 8
        w = 9.1
        s.box(q - f * 5 + z * 5.62, w, 10, 12.2, s.navy if s.night else s.plaster, u)
        s.box(q + z * 2.15, w - 0.56, 0.19, 4.3, s.nightglass, u)
        s.box(q + z * 3.94, w - 0.98, 0.31, 0.09, s.tube, u)
        s.box(q + z * 4.57, w, 0.36, 0.64, bands[j // 3 % 5], u)
        s.label("%02d" % (j + 1), q + z * 4.55 + f * 0.21, -side * u, 0.49, s.black)
        for k in range(-3, 4):
            s.box(q + u * k * 1.19 + z * 8, 0.99, 0.24, 4.5, s.rooms[(j + k) % 5], u)
        for h in (5.24, 10.67, 11.42):
            s.box(q + z * h, w, 1.21, 0.16, s.pearl, u)
        s.box(q + z * 11.85 - f * 4, w, 14, 0.32, s.steel, u)
        for d in (-1, 1):
            c = q + u * d * 3.6 + f * 0.8
            s.box(c + z * 0.86, 1.05, 1.22, 1.73, s.slate, u)
            for k in range(6):
                s.box(c + z * (0.45 + k * 0.18) + f * 0.62, 0.86, 0.04, 0.06, s.chrome, u)
    s.flush("Paddock club and pit wall")


def seat_plants(s):
    surface = ground_index([s.bpy.data.objects["Landform"]])
    for ob in list(s.scene.objects):
        if ob.data not in (s.Palm, s.Shrub, s.Pine):
            continue
        p = ob.location
        if s.sg and p.z > 190:  # SkyPark roof garden
            continue
        if s.nearest(p)[1] < 8.4 or s.pit_tree.find((p.x, p.y, 0))[2] < 4.1:
            s.bpy.data.objects.remove(ob, do_unlink=True)
        else:
            floor = floor_at(surface, p.x, p.y)
            if floor < -1:
                s.bpy.data.objects.remove(ob, do_unlink=True)
            else:
                p.z = floor - 0.08


def dress(s):
    context(s)
    # Reflective brake markers and fasteners on the track-facing side of the wall.
    z = s.Z
    for turn in s.turns:
        for distance in (50, 100, 150):
            i = turn - distance
            if s.pit_open(i, 1):
                continue
            u = s.heading(i)
            a = s.at(i, s.width(i) - 0.02, 2.34)
            s.box(a, 0.15, 1.46, 0.78, s.white, u)
            s.label(str(distance), a - u * 0.085, -s.left(u), 0.55, s.black)
    s.flush("Distance boards")
    for i in range(0, s.N, 4):
        for side in (-1, 1):
            if s.pit_open(i, side):
                continue
            a = s.at(i, s.width(i) * side)
            u = s.heading(i)
            s.box(a + z * 0.52, 0.024, 0.052, 1.16, s.iron, u)
            for level in (0.19, 0.96):
                s.box(a + z * level, 0.1, 0.07, 0.062, s.chrome, u)
            if i % 16 == 0:
                s.box(a + z * 1.26, 0.36, 0.13, 0.082, s.tube if s.night else s.white, u)
    s.flush("Rail fixings")
    if s.sg:
        bayfront(s)
    elif s.ba:
        old_city(s)
    elif s.mi:
        stadium(s)


def bayfront(s):
    z = s.Z
    # The double helix footbridge from the bay grandstand to the lotus museum.
    start, end = s.pt(-401, 334, 6), s.pt(-530, 587, 6)
    u = s.unit(end - start)
    v = s.left(u)
    from math import pi, cos, sin

    def span(t):
        return start.lerp(end, t) + v * 24 * sin(pi * t) + z * 1.7 * sin(pi * t)

    def helix(t, strand):
        a = pi * (t * 20 + strand)
        return span(t) + z * 3.4 + v * 5 * cos(a) + z * 4.7 * sin(a)

    for j in range(312):
        t = j / 312
        b = (j + 1) / 312
        s.span(span(t), span(b), 7.2, 0.68, s.steel)
        for k in range(4):
            s.rod(helix(t, k * 0.5), helix(b, k * 0.5), 0.16, s.ice if k % 2 else s.indigo, 6)
        for side in (-1, 1):
            q = v * 3.42 * side + z * 1.1
            s.rod(span(t) + q, span(b) + q, 0.073, s.pearl, 5)
        if j % 26 == 0:
            s.rod(span(t) - z * 10, span(t), 1.23, s.stone)
        if j % 52 == 26:
            p = span(t) - v * 6
            s.rod(p - z * 0.71, p, 5.23, s.steel, 24)
            s.rod(p, p + z * 0.21, 5.26, s.ice, 24)
    s.flush("Bay helix")
    # Illuminated colonnade and hospitality canopies over the pit boxes.
    for i in range(115, 530, 10):
        u = s.unit(s.pit[i + 1] - s.pit[i])
        f = s.left(u)
        c = s.pit[i] + f * 10
        s.rod(c + z * 11.6, c + z * 16.2, 0.16, s.chrome)
        for side in (-1, 1):
            p = c + u * 4.88 * side + z * 13.5
            s.rod(p, c + z * 16.2, 0.09, s.pearl)
            s.poly([p - f * 3, c + z * 16.2 - f * 3, c + z * 16.2 + f * 6, p + f * 6], s.white)
    s.flush("Paddock roof")
    for i in (1010, 1635, 2095, 2450, 3300, 3760, 3990):
        side = 1 if i % 2 else -1
        p = s.at(i, side * 14, 10)
        u = -side * s.heading(i)
        s.box(p, 23, 1.14, 9.42, s.iron, u)
        s.box(p - s.left(u) * 0.61, 22.1, 0.06, 8.58, s.indigo, u)
        for d in (-8, 8):
            q = p + u * d
            s.rod(q - z * 11, q, 0.26, s.steel)
    s.flush("Video walls")


def pennants(s, poles, colors):
    """Pin the hoist while allowing the free edge to move in the wind."""
    for p in poles:
        s.rod(p - s.Z * (14 if s.ba else 5.5), p + s.Z * 0.1, 0.06, s.chrome, 6)
    s.flush("Roof masts")
    uv = []
    for i, p in enumerate(poles):
        for j in range(16):
            for k in range(4):
                coords = [
                    (j / 16, k / 4),
                    ((j + 1) / 16, k / 4),
                    ((j + 1) / 16, (k + 1) / 4),
                    (j / 16, (k + 1) / 4),
                ]
                uv.extend(coords)
                points = [p + s.X * (x * 3.8) - s.Z * (y * 1.95 + 0.28 * x) for x, y in coords]
                s.poly(points, colors[i % len(colors)] if k < 3 else s.white)
    flag = s.flush("Circuit pennants")
    flag["motion"] = "Flags"
    mapping = flag.data.attributes.new("motion", "FLOAT2", "POINT")
    mapping.data.foreach_set("vector", [value for point in uv for value in point])


def highland(ground):
    # The broad waterfront clamp in the land study cuts into the hillside
    # under the towers. Blend the podium back into the surrounding terrain.
    for vertex in ground:
        x, y, h = vertex
        r = hypot(x + 2300, y - 1380)
        if r < 435:
            t = min(1, (435 - r) / 276)
            vertex[2] += (41 - h) * t * t * (3 - 2 * t)


def old_city(s):
    z = s.Z
    # Corbelled cornices, drainage slots and ironwork on the ramp beside the wall.
    for start, end in [(2610, 2657), (2708, 2742), (2743, 2779), (2865, 2900)]:
        for i in range(start + 2, end - 2, 4):
            u = s.heading(i)
            p = s.at(i, 7.96)
            for h in (3.75, 7.5, 11.25, 15):
                q = p + z * h
                s.box(q, 3.99, 0.55, 0.29, s.ivory, u)
                s.box(q + z * 0.2, 4, 0.61, 0.13, s.stone, u)
                for side in [-1, 1]:
                    r = q + u * side * 1.45
                    s.box(r - z * 0.31, 0.22, 0.52, 0.61, s.stone, u)
            for h in (4.35, 8.1, 11.85):
                q = p + z * h + s.left(u) * 0.67
                for k in range(-5, 6):
                    r = q + u * 0.206 * k
                    s.rod(r - z * 0.51, r + z * 0.49, 0.024, s.iron, 5)
                for dh in (-0.4, 0.18, 0.5):
                    r = q + z * dh
                    s.rod(r - u * 1.08, r + u * 1.08, 0.032, s.iron, 5)
            for h in (1.4, 2.9):
                s.box(s.at(i, -6.75, h), 0.24, 0.52, 0.48, s.iron, u)
    s.flush("Fortress street details")
    # Repeated twin lanterns and granite promenade planters along the Caspian.
    for i in range(4610, 5780, 16):
        u = s.heading(i)
        q = s.at(i, 10.2)
        if s.nearest(q)[1] < 9:
            continue
        s.rod(q - z * 0.7, q + z * 4.6, 0.09, s.iron, 8)
        s.rod(q - z * 0.44, q + z * 0.64, 0.21, s.iron, 8)
        for sign in [-1, 1]:
            p = q + u * sign * 0.73 + z * 4.55
            s.rod(q + z * 3.84, p, 0.059, s.iron)
            s.rod(p, p + z * 0.49, 0.22, s.ivory, 8, 0.29)
            s.rod(p + z * 0.49, p + z * 0.79, 0.34, s.iron, 8, 0.04)
            c = q + u * 3.5 * sign
            s.box(c, 4, 1.68, 1.11, s.stone, u)
            s.box(c + z * 0.65, 3.82, 1.46, 0.62, s.leaf[2], u)
    s.flush("Boulevard lanterns")
    pennants(s, [s.at(i, 21, 12) for i in (152, 202, 4980, 5040, 5520)], [s.azure, s.red, s.green])


def stadium(s):
    # Cable-supported fabric shade over the grandstands, with alternating fascia.
    z = s.Z
    poles = []
    for i in [1100, 1160, 1210, 1390, 1440, 1520, 1580, 1640, 3110, 3450, 4840]:
        side = -1 if i <= 1210 else 1
        p = s.at(i, side * 22)
        u = s.heading(i)
        v = s.left(u) * side
        for j in range(-3, 4):
            a = p + u * j * 6.5
            s.rod(a - z * 1, a + z * 13.7, 0.14, s.white)
            s.rod(a + z * 13.7, a + v * 10 + z * 10.8, 0.061, s.steel)
            s.rod(a + z * 9.54, a + v * 10 + z * 10.8, 0.11, s.white)
            if j == 3:
                continue
            for k in range(6):
                q = a + u * k * 6.5 / 6
                r = q + u * 6.5 / 6
                h = 9.54 - 0.56 * (1 - ((k - 3) / 3) ** 2)
                t = 9.54 - 0.56 * (1 - ((k - 2) / 3) ** 2)
                s.poly(
                    [
                        q + z * h,
                        r + z * t,
                        r + z * (t + 1.26) + v * 10,
                        q + z * (h + 1.26) + v * 10,
                    ],
                    s.white,
                )
            s.box(
                a + u * 3.25 + v * 10 + z * 10.4, 6.5, 0.17, 0.81, s.mint if j % 2 else s.coral, u
            )
        poles.append(p + z * 16)
    s.flush("Shade sails")
    # Timber pontoons and guard rails around the painted marina.
    from math import pi

    for i in range(64):
        a, b = (
            s.pt(-631 + 80 * s.az(j * pi / 32).x, 266 + 50 * s.az(j * pi / 32).y, 1.05)
            for j in (i, i + 1)
        )
        if min(s.nearest(q)[1] for q in (a, b)) < 11:
            continue
        s.span(a, b, 1.86, 0.36, s.cedar)
        s.rod(a - z * 0.78, a + z * 1.19, 0.075, s.chrome)
        for h in (0.61, 1.11):
            s.rod(a + z * h, b + z * h, 0.035, s.white)
    s.flush("Marina boardwalk")
    pennants(s, poles, [s.coral, s.mint, s.skyblue])


def context(s):
    """Fill the distant views beyond the mapped street frontage. All dimensions estimated."""
    surface = ground_index([s.bpy.data.objects["Landform"]])
    z = s.Z
    # Follow the surveyed service roads with trees, keeping the stroke of the road clear.
    for w, points in s.data["roads"]:
        if w < 5:
            continue
        for j in range(1, len(points), 4):
            x, y, h, d = points[j]
            if d < 36 or d > 480 or h < 0:
                continue
            edge = s.pt(x, y, h)
            u = s.unit(edge - s.pt(*points[j - 1][:3]))
            q = edge + s.left(u) * ((w * 0.5 + 3.8) * s.choice([-1, 1]))
            if s.mi and (q - s.pt(-147, 131)).length < 162:
                continue
            if s.sg and (q - s.pt(-105, 258)).length < 89:
                continue
            s.plant(s.Palm if s.mi and j % 3 else s.Pine, q, s.uniform(0.84, 1.65))
    if s.mi:
        # Parked traffic and shade islands on the perimeter lots. Avoid the road
        # itself and the pedestrian zones between stands and hospitality decks.
        for x, y, n, m in [
            (-327, -260, 38, 4),
            (88, -297, 51, 5),
            (-784, -37, 27, 4),
            (-454, 501, 35, 3),
            (308, 541, 37, 4),
        ]:
            u = s.az(0.03)
            v = s.left(u)
            for j in range(m):
                q = s.pt(x, y) + v * 18 * j
                for k in range(n):
                    p = q + u * 3.32 * k
                    p.z = floor_at(surface, p.x, p.y)
                    if p.z < -0.5 or s.nearest(p)[1] < 48:
                        continue
                    s.box(p - z * 0.31, 3.36, 18.05, 0.93, s.paving, u)
                    if k % 12 == 0:
                        s.plant(s.Palm, p, 0.96)
                        s.box(p + z * 0.18, 2.87, 8.3, 0.28, s.sage, u)
                        continue
                    for side in [-1, 1]:
                        a = p + v * side * 5.9
                        s.box(a + z * 0.18 + u * 1.65, 0.09, 5, 0.038, s.white, u)
                        if s.uniform(0, 1) < 0.19:
                            continue
                        paint = s.choice([s.white, s.iron, s.chrome, s.slate, s.red, s.azure])
                        s.box(a + z * 0.72, 1.94, 4.76, 0.83, paint, u)
                        s.box(a + z * 1.32, 1.79, 2.83, 0.61, s.glass, u)
                        s.box(a + z * 1.68, 1.77, 2.45, 0.13, paint, u)
        s.flush("Parking lots")
        # Hospitalities and sight screens at the long straights.
        for start, end, side in [
            (1900, 2175, -1),
            (2640, 2890, 1),
            (3850, 4100, 1),
            (4490, 4730, 1),
        ]:
            for i in range(start, end, 14):
                q = s.at(i, side * 36)
                if s.nearest(q)[1] < 30:
                    continue
                u = s.heading(i)
                q.z = floor_at(surface, q.x, q.y)
                s.box(q + z * 2.22, 13.85, 10, 5.8, s.white, u)
                s.box(q + z * 3.19, 13.87, 10.13, 2.48, s.glass, u)
                for sign in (-1, 1):
                    s.box(q + u * sign * 6.31 + z * 2.48, 0.27, 10.24, 5.37, s.white, u)
                s.box(q + z * 5.22, 14, 12, 0.48, s.mint if i % 3 else s.coral, u)
                s.rod(q + z * 5.48, q + z * 9.2, 9.48, s.white, 4, 0.19)
                s.plant(s.Palm, q - s.left(u) * side * 8, 1.21)
        s.flush("Hospitality terraces")
        return
    # The capital rises behind the walled city. Keep the Caspian and the
    # Flame Towers clear. In Singapore the skyline clusters south of Fullerton.
    if s.ba:
        rows = [
            (x, y)
            for x in range(-2800, 1020, 72)
            for y in range(-1250, 1620, 68)
            if y < min(200 - 0.49 * x, 1580)
            and (x < -1970 or x > 360 or y < -480 or s.nearest(s.pt(x, y))[1] > 350)
            and (x + 2300) ** 2 + (y - 1400) ** 2 > 145**2
        ]
    else:
        rows = [
            (x, y)
            for x in range(-1970, -1060, 84)
            for y in range(778, 1510, 81)
            if x < -1450 or y > 852
        ]
        rows += [(x, y) for x in range(-1790, 200, 103) for y in range(-1050, -630, 99)]
    for x, y in rows:
        p = s.pt(x + s.uniform(-15, 15), y + s.uniform(-14, 14))
        p.z = floor_at(surface, p.x, p.y)
        if p.z < -0.65:
            continue
        u = s.az(0.4 if s.ba else -0.31)
        h = s.uniform(10, 34) if s.ba else s.uniform(26, 178 if y > 0 else 69)
        w = s.uniform(22, 47)
        material = s.choice(s.stucco) if s.ba else s.choice(s.glasses)
        s.box(p + z * (h * 0.5 - 6), w, 28, h + 12, material, u)
        s.box(p + z * (h + 0.27), w + 0.64, 28.61, 0.56, s.concrete if s.ba else s.ice, u)
        s.box(p + z * (h + 1.3), w * 0.42, 12, 2.76, s.slate, u)
        if s.ba:
            for level in range(2, int(h), 4):
                s.box(p + z * level, w + 0.17, 28.18, 1.49, s.glasses[1], u)
        else:
            for side in [-1, 1]:
                a = p + u * side * (w * 0.5)
                s.box(a + z * (h * 0.5), 0.47, 28.1, h, s.choice([s.indigo, s.pearl, s.gold]), u)
    s.flush("Distant districts")
    if s.ba:
        c = s.pt(-2300, 1380)
        for i in range(5):
            a = c + z * (36 + i * 2)
            s.rod(a, a + z * 2, 121 - i * 3, s.stone if i % 2 == 0 else s.slate, 48)
        for i in range(275):
            q = c + s.az(i * 2.4) * s.uniform(126, 290)
            s.plant(s.Pine, q, s.uniform(0.75, 1.8))
        s.flush("Highland Park podium")
