"""Spielberg's hillside venues and the start complex. Positions in local metres."""

from math import pi
import studio as s
import autodrome as track
from trackside import Z, footing

# Coordinates along the straight and towards the garages respectively.
U = s.unit(s.line[212] - s.line[-89])
V = -s.left(U)
aluminium = s.mat("Aluminium cladding", "d7dbdf", 0.36, 0.42)
ribbon = s.mat("Anthracite louvres", "343942", 0.41, 0.34)
glass = s.mat("Blue-black ribbon windows", "193442", 0.16, 0.39)
reflection = s.mat("Glazed sky tint", "3e626e", 0.23, 0.23)
solar = s.mat("Solar array", "263245", 0.21, 0.33)
navy = s.mat("Seats · dark blue", "26366c")
stone = s.mat("Pale cement", "bebdb9", grain=4.2)
verm = s.mat("Scarlet", "d41a35", 0.45)
pearl = s.mat("Grandstand ends", "eeeeea", 0.41, 0.18)


def point(x, y, h=0):
    return s.line[0] + U * x + V * y + Z * h


def block(x, y, z, w, d, h, material):
    s.box(point(x, y, z), w, d, h, material, U)


def pier(v, top, feet, radius=0.32, material=aluminium):
    a = top.copy()
    a.z = v.floor(a) - 0.1
    feet.append(a)
    s.rod(a, top, radius, material, 7)


def principal(v):
    """The long low cantilever and the faceted glass lounge interrupting it."""
    s.group("03   /   Start–Ziel · grandstand, roof and lounge")
    v.plinth = stone
    feet = []
    # Ends of the stand are set back slightly. The photovoltaic bays
    # terminate either side of the projecting lounge over the grid.
    for j in range(10):
        x = -140 + j * 41.2
        height = 0.76 if j == 0 else 0.12 + max(0, j - 7) ** 2 * 0.46
        y = -19.4 if 0 < j < 9 else -20.6
        v.stand(
            f"Start–Ziel {j + 1}",
            0,
            -1,
            19,
            41.02,
            18,
            footprint=(point(x, y, height), U),
            rise=0.375,
            deck=3.45,
            banner=None,
        )
        block(x, y - 0.24, height + 2.1, 41.09, 0.45, 1.72, glass)
        for t in range(11):
            block(x + (t - 5) * 3.68, y + 0.06, height + 2.08, 0.12, 0.17, 1.8, aluminium)
        s.flush("Start–Ziel · lower gallery")
    v.plinth = None
    for j in range(41):
        a = -160.6 + 10.05 * j
        b = a + 10.05
        h = 14.15 + 0.0005 * max(0, a - 189) ** 2
        lip = point(a, -15.27, h)
        tail = point(a, -35.87, h - 0.68)
        pier(v, tail, feet, 0.28, ribbon)
        s.rod(tail - Z * 1.23, lip.lerp(tail, 0.43) - Z * 0.24, 0.19, ribbon, 6)
        s.rod(tail - Z * 0.74, lip - Z * 0.21, 0.136, aluminium, 6)
        s.rod(lip, tail, 0.21, aluminium, 6)
        s.rod(lip, lip + U * 10.06, 0.23, pearl, 5)
        s.poly([lip, lip + U * 10.08, tail + U * 10.08, tail], aluminium)
        s.poly([lip - Z * 0.48, lip + U * 10.08 - Z * 0.48, lip + U * 10.08, lip], pearl)
        s.poly([p - Z * 0.16 for p in (tail, tail + U * 10.08, lip + U * 10.08, lip)], ribbon)
        if 32 < a < 148:
            # The lower wing of the visitors' centre rests above the
            # thin canopy on pairs of raking, transverse members.
            for y in [-34.1, -21.75]:
                s.rod(point(a, y, 13.6), point(a, y - 3.11, 16.17), 0.48, aluminium, 7)
                s.rod(point(a, y, 13.6), point(a, y + 2.81, 16.18), 0.37, s.steel, 7)

        if b < 35 or a > 144:
            for row in range(3):
                p = lip.lerp(tail, 0.085 + row * 0.322) + U * 0.49 + Z * 0.109
                q = p - V * 4.93 - Z * 0.162
                for side in [0, 1]:
                    dx = U * (4.54 * side)
                    s.poly([p + dx, p + dx + U * 4.4, q + dx + U * 4.4, q + dx], solar)
                s.rod(p + U * 4.48, q + U * 4.48, 0.035, aluminium, 4)
        if j % 2 == 0:
            s.rod(tail - Z * 0.31, lip - Z * 0.14, 0.085, pearl, 6)
    footing(s.flush("Folded canopy · solar fields"), "main canopy", feet)
    lounge(v)


def lounge(v):
    # In section the eaves lean towards the track while the short ends
    # cut back at the lower rear. The corner windows wrap both end caps.
    v.exclude(point(89, -35), U, 125, 46)
    for x in (40, 65, 91, 116, 138):
        block(x, -38.3, 6.15, 6.4, 8.7, 16.3, ribbon)
        for h in (4.85, 8.22, 11.6):
            block(x, -42.87, h, 6.74, 0.41, 2.47, glass)
    block(89, -31.7, 14.73, 114.7, 29.1, 1.86, ribbon)
    block(89, -30.98, 15.84, 117, 30.3, 0.63, aluminium)
    xs = [30.5, 78.5, 100.9, 149.1]
    back = [-47.2, -55.1, -55.1, -46.9]
    for i in range(3):
        x0, x1 = xs[i : i + 2]
        y0, y1 = back[i : i + 2]
        a, b = point(x0, y0, 15.74), point(x1, y1, 15.74)
        c, d = point(x0, y0 + 4.78, 25.57), point(x1, y1 + 4.78, 25.57)
        s.poly([a, b, d, c], pearl)
        s.poly([c, d, point(x1, -11.67, 25.57), point(x0, -11.67, 25.57)], s.iron)
        s.poly([a, b, point(x1, -15.8, 15.74), point(x0, -15.8, 15.74)], aluminium)
        for j in range(1, 7):
            p = a.lerp(c, j / 9)
            q = b.lerp(d, j / 9)
            s.rod(p - V * 0.31, q - V * 0.31, 0.15, ribbon, 5)
    for i in range(36):
        x = 30.5 + i * 118.6 / 36
        w = 118.6 / 36
        a = point(x, -15.8, 15.74)
        b = point(x, -11.67, 25.57)
        for bottom, top, material in (
            (0, 0.09, pearl),
            (0.09, 0.789, glass if i % 5 else reflection),
            (0.789, 1, pearl),
        ):
            p, q = a.lerp(b, bottom), a.lerp(b, top)
            s.poly([p, p + U * w, q + U * w, q], material)
        s.rod(a + V * 0.06, b + V * 0.06, 0.074, aluminium, 6)
        for t in (0.31, 0.54, 0.79, 0.99):
            p = a.lerp(b, t) + V * 0.067
            s.rod(p, p + U * w, 0.062, aluminium, 5)
        if i % 2:
            block(x, -31.5, 25.85, 2.3, 19.22, 0.47, solar)
            block(x, -31.5, 26.18, 2.46, 0.21, 0.06, aluminium)
            block(x, -17.45, 25.98, 1.35, 1.86, 0.87, s.steel)
    for x, sign, y in [(30.5, -1, back[0]), (149.1, 1, back[-1])]:

        def end(d, h):
            return point(x, d, h)

        a = end(-15.8, 15.74)
        b = end(-11.67, 25.57)
        s.poly([a, b, end(y + 4.78, 25.57), end(y, 15.74)], pearl)
        p, q = a.lerp(b, 0.093), a.lerp(b, 0.79)
        z, w = end(-21.2, 16.63), end(-35.21, 23.25)
        shift = U * sign * 0.071
        s.poly([p + shift, q + shift, w + shift, z + shift], glass)
        for j in range(6):
            s.rod(p.lerp(z, j / 5) + shift, q.lerp(w, j / 5) + shift, 0.09, aluminium, 5)
        for t in (0.34, 0.68):
            s.rod(p.lerp(q, t) + shift, z.lerp(w, t) + shift, 0.071, aluminium, 5)
        v.graphics.panel(end(-35.56, 24.03) + U * sign * 0.105, -V * sign, 10.4, 2.52, "city")
        s.rod(b, end(y + 4.78, 25.57), 0.147, pearl, 5)
    s.flush("Red Bull Wing · canted glass, bevelled ends and projecting shade")


def pit_building(v):
    """Team fronts and staff, grouped by the event pit drawing."""
    from workshop import Pit, signal_bridge
    from native import pennants
    from events import fabric

    s.group("04   /   Boxengebäude · paddock club and garages")
    staff = Pit(v)
    v.exclude(point(69, 36), U, 311, 28)
    # Counting from pit entry. The two blank openings are technical
    # service gaps. The race drawing splits 22, 25 and 30 front to back.
    pitch = 6.37

    def x_of(i):
        return -42.8 + pitch * (i + 0.5)

    def deck(x):
        return s.line[int(round(x))].z + 0.037

    for slot in (-5, -4, -3, -2, -1, 14):
        x = x_of(slot)
        h = deck(x)
        block(x, 35.7, h + 2.24, pitch, 20.9, 4.93, aluminium)
        block(x, 25.19, h + 2.14, 5.6, 0.17, 4.31, ribbon)
        for j in range(8):
            block(x, 25.07, h + 0.32 + 0.421 * j, 5.3, 0.17, 0.391, stone)
        if slot < -1:
            s.label("FIA" if slot < -2 else "FOM", point(x, 24.99, h + 3.78), -U, 0.54)
    s.flush("Technical bays and race administration")
    # The team colours run in the opposite direction to the bay labels
    # on the spectator side. Each opening has its own sill at pit level.
    for team, first, count in [
        (0, 0, 3),
        (1, 3, 3),
        (2, 6, 3),
        (3, 9, 3),
        (4, 12, 2),
        (4, 15, 1),
        (5, 16, 3),
        (6, 19, 3),
        (7, 22, 2),
        (8, 24, 2),
        (9, 26, 3),
    ]:
        x = x_of(first + (count - 1) / 2)
        h = deck(x)
        staff.garage(team, point(x, 26.3, h), -U, width=pitch * count - 0.025, reach=3.21, doors=count)
        if first != 15:
            tx = x_of(0.9 + team * 2.9)
            staff.desk(team, point(tx, 9.84, deck(tx)), -U, pitch=2.35)
    for i, num in enumerate([*range(5, 13), "12A", *range(14, 19), None, *range(19, 33)]):
        x = x_of(i)
        h = deck(x)
        block(x, 40.32, h + 2.1, pitch, 11.51, 5.34, ribbon)
        block(x, 46.12, h + 2.11, 5.9, 0.3, 3.83, aluminium)
        if num is not None:
            block(x, 24.96, h + 4.29, pitch, 0.35, 0.73, navy)
            s.label(str(num), point(x, 24.76, h + 4.34), -U, 0.58)
        shared = {22: 6, 25: 7, 30: 8}
        if num in shared:
            v.graphics.panel(point(x, 46.34, h + 3.39), U, 5.5, 0.72, f"team{shared[num]}")
    s.flush("Garage numbering, delivery side and shared service bays")
    # Angled glazing seen over the lane. Counter-sloping plates make
    # the podium and the club on either side read as separate volumes.
    for start, stop, level in [
        (-83, -51, 0),
        (-51, -6, 1),
        (-6, 96, 1),
        (96, 141, 1),
        (141, 173, 0),
        (173, 221, 0),
    ]:
        mid = (start + stop) / 2
        run = stop - start
        base = deck(mid)
        face = 23.78 - level * 1.73
        lip = face - 1.6
        top = 9.68 + 0.61 * level
        block(mid, 35.11, base + 4.95, run - 0.05, 22.2, 0.93, pearl)
        block(mid, 36.57, base + 7.11, run - 0.22, 18.77, 4.1, glass)
        block(mid, 34.75, base + top - 0.28, run + 0.05, 22.9, 0.81, ribbon)
        if start > 140 or start < -81:
            block(mid, 35.77, base + 0.84, run - 0.1, 21.41, 7.73, ribbon)
            for i in range(5):
                block(start + (i + 0.5) * run / 5, 25, base + 2.5, run / 5 - 0.17, 0.32, 3.6, aluminium)
        for i in range(round(run / 3.48)):
            a = start + i * run / round(run / 3.48)
            b = a + run / round(run / 3.48)

            def edge(x, z):
                return point(x, face + 0.42 - (z - 5.1) * 0.38, base + z)

            for lo, hi, mat in [
                (4.58, 5.61, aluminium),
                (5.61, 8.2, glass if i % 5 else reflection),
                (8.2, top, aluminium),
            ]:
                s.poly([edge(a, lo), edge(b, lo), edge(b, hi), edge(a, hi)], mat)
            s.rod(edge(a, 5.5) - V * 0.057, edge(a, 8.3) - V * 0.057, 0.069, s.steel, 6)
            s.rod(edge(a, top), edge(b, top), 0.12, pearl, 6)
        block(mid, (46.7 + lip) * 0.5, base + top, run, 46.7 - lip, 0.43, aluminium)
        for side in [start, stop]:
            block(side, 33.58, base + 7.23, 0.25, 21.84, 4.85, aluminium)
        if level:
            v.graphics.panel(point(mid, lip - 0.26, base + 9.39), -U, run - 0.38, 1.46, "depot", round(run / 10))
        # White race-weekend hospitality canopy with separate sail ribs.
        count = round(run / 8.5)
        for k in range(count):
            x = start + run * (k + 0.5) / count
            a = point(x, lip + 0.43, base + top + 3.27)
            b = point(x, 45.7, base + top + 3.14)
            start_rib = U * (run / count / 2)
            fabric(a - start_rib, b - start_rib, U, run / count, 0.62)
            for d in [-1, 1]:
                rib = U * d * run / count / 2
                for p in (a + rib, b + rib):
                    s.rod(p, p - Z * 3.23, 0.084, pearl, 5)
                s.rod(a + rib, b + rib, 0.079, aluminium, 6)
                block(x + rib.dot(U), lip + 0.4, base + top + 0.88, 0.075, 0.061, 1.5, ribbon)
            if k % 2:
                block(x, lip + 2.31, base + top + 0.79, 1.27, 1.27, 1.34, pearl)
        block(mid, lip + 0.4, base + top + 1.41, run, 0.081, 0.077, aluminium)
        s.flush("Bull’s Lane, pit suites and hospitality canopy")
    # Timing display and the plain dark end of the hospitality hall.
    # The display identifies the circuit without baking in live results.
    block(-83.4, 34.7, 6.05, 0.42, 21.0, 10.48, ribbon)
    v.graphics.panel(point(-83.65, 34.7, 7.4), V, 18.54, 4.12, "city")
    for k in range(6):
        block(-83.7, 28.6 + k * 2.41, 3.4, 0.22, 1.57, 0.48, stone)
    feet = []
    top = point(-109, 22.1, 13.8)
    pier(v, top, feet, 0.43, ribbon)
    block(-109, 22.1, 11.23, 1.28, 5.31, 6.12, ribbon)
    v.graphics.panel(point(-109.67, 22.1, 12.47), V, 5.45, 2.84, "time")
    for j in range(4):
        block(-109.68, 22.1, 8.8 + j * 0.58, 0.04, 3.84, 0.061, s.white)
    footing(s.flush("Pit entry · control block and timing panel"), "timing pylon", feet)
    # Local bridge with starting lights and timing desks. Keep the
    # lamp state independent of the selected race instant.
    signal_bridge(v, 94, spans=(12.39, 10.22))
    v.bridge(91, "event", width=1.58, clearance=8.55, spans=(12.63, 10.26))
    pennants(s, [point(34 + i * 9, -37, 30.5) for i in range(13)], [verm, pearl, verm])
    return staff


def build(v):
    import spielberg_bull

    principal(v)
    staff = pit_building(v)
    spielberg_bull.build(v)
    terraces(v)
    kit = services(v, staff)
    academy(v)
    districts(v)
    paddock(v, staff, kit)
    forests(v)


def terraces(v):
    """Mapped front edges. Keep the bank below the rear circulation path."""
    from events import Crowd

    s.group("06   /   Steiermark and the open stands")

    def tribune(name, start, end, sections, rows, *, rise=0.394, min_height=1.68):
        a, b = s.pt(*start), s.pt(*end)
        u = s.unit(b - a)
        w = (b - a).length / sections
        n = s.left(u)
        for i in range(sections):
            c = a.lerp(b, (i + 0.5) / sections)
            # Individual sections step up over the slope. The pitch layer
            # anchors stay at the actual ground beneath each seat block.
            front = max(
                v.floor(c + u * x + n * y * 0.84) - y * rise
                for x in [-w / 2, 0, w / 2]
                for y in range(0, rows + 1, 3)
            )
            c.z = front
            v.stand(name, 0, -1, 0, w - 0.72, rows, footprint=(c, u), deck=min_height, rise=rise, occupancy=0.922)
            scaffolding(v, c, u, w, rows, rise, min_height)
            for x in (-0.42, 0.42):
                p = c + u * (x * w) + n * (rows * 0.84) + Z * (min_height + rows * rise)
                s.rod(p, p + Z * 3.4, 0.047, s.steel, 5)
                for k, color in enumerate((verm, s.white, verm)):
                    q = p + Z * (2.41 + k * 0.28)
                    s.poly([q, q + u * 1.38, q + u * 1.38 + Z * 0.28, q + Z * 0.28], color)
            s.flush("Österreich · rear rail flags")

    tribune("Steiermark", (-261, 95), (-360, 117), 3, 19)
    tribune("Red Bull A–G", (-391, 33), (-518, -168), 6, 36)
    tribune("Red Bull H–J", (-530, -172), (-632, -336), 5, 21)
    tribune("Tribüne Mitte", (-401, -387), (-326, -292), 4, 36, rise=0.34)
    tribune("Nord", (50, -699), (84, -559), 4, 36, min_height=2.4)
    tribune("T9", (446, -314), (445, -255), 2, 28)
    tribune("T10", (447, -243), (450, -103), 4, 28)
    # The 2024 race audience on the northern hillside and at the hairpin.
    crowd = v.crowd
    v.crowd = Crowd()
    orange = s.mat("Supporters · orange", "ff6b19")
    v.crowd.shirts.extend([orange] * 9)
    tribune("T3", (-869, -771), (-781, -781), 2, 47, min_height=2.47)
    tribune("Schönberg", (-374, -731), (-235, -714), 4, 28)
    for start, end, distance, rows in [(1410, 1635, 40, 15), (1620, 1845, 39, 11), (1850, 2002, 32, 10)]:
        # Short, separate bays preserve the openings for access lanes.
        for i in range(start, end, 18):
            bank(v, i, distance, rows)
    v.crowd = crowd


def bank(v, station, setback, rows):
    from events import enclosure

    u = s.heading(station, 12)
    rear = s.left(u)
    c = v.road.at(station, -setback)
    step = 1.07
    width = 15.77
    if any(v.occupied(c + u * x + rear * t, 1.21) for x in (-7.9, 0, 7.9) for t in (0, rows * step)):
        return
    v.exclude(c + rear * (rows * step / 2), u, width + 1, rows * step + 1)
    prev = 0
    locs = []
    for i in range(rows):
        p = c + rear * step * i
        ground = [v.floor(p + u * x) for x in (-8, -4, 0, 4, 8)]
        p.z = max(max(ground) + 0.22, prev + 0.194)
        prev = p.z
        h = p.z - min(ground) + 0.42
        locs.append(p)
        s.box(p - Z * h * 0.5, width, step, h, v.road.grass, u)
    deck = enclosure(
        s.flush("Spectator bank · Schönberg"), c + rear * ((rows - 1) * step * 0.5), u, width, rows * step
    )
    deck["support_layer"] = "seats"
    for p in locs:
        v.crowd.row(p, u, width, 0.81, True)


def forests(v):
    from park import conifers

    s.group("10   /   Murtal · mixed spruce forest and woodland margins")
    # Permanent woods follow the survey, plus the short copses inside
    # the track. Keep the northern spectator meadow and T4 descent open.
    park = track.forests(
        v,
        [
            (283, 337, -1, 14, 8, 11.3),
            (977, 1056, -1, 21, 10, 14.25),
            (1027, 1115, -1, 10, 8, 17.4),
            (1117, 1272, -1, 20, 7, 18.3),
            (1270, 1323, -1, 9, 7, 16.5),
            (1331, 1401, -1, 62, 8, 17.7),
            (2060, 2113, -1, 23, 10, 14.26),
            (2240, 2321, -1, 46, 10, 16.35),
            (2342, 2446, -1, 21, 7, 15.5),
            (2476, 2604, -1, 18, 9, 14.54),
            (3211, 3335, 1, 6, 7, 13.4),
            (3308, 3442, -1, 13, 8, 15.1),
            (3440, 3574, -1, 8, 7, 17.4),
            (3491, 3687, 1, 7, 7, 15.6),
            (3640, 3701, -1, 23, 7, 16.28),
            (3694, 3754, -1, 12, 7, 15.5),
            (4013, 4138, -1, 21, 9, 14.32),
        ],
        patches=[
            (-835, -550, 105, 82, 339),
            (-927, -704, 52, 177, 337),
            (-582, -898, 300, 73, 543),
            (-187, -865, 192, 64, 403),
            (186, -610, 68, 144, 413),
            (63, -445, 90, 53, 181),
            (308, -466, 184, 49, 257),
            (477, -372, 72, 55, 157),
            (157, -240, 47, 42, 48),
            (-472, 162, 92, 39, 193),
            (-653, 125, 109, 159, 394),
            (-548, 15, 60, 41, 101),
        ],
        extra=[(s.pt(-332, -377), 11.5), (s.pt(-293, -429), 10.7)],
        tree=conifers(),
        low=10.4,
        high=19.6,
    )
    for x, y in s.data["woodland"]:
        park.plant(s.pt(x, y), s.uniform(11.6, 23.3), minimum=5.8)


def services(v, staff):
    """Race weekend furniture. Stations located between consecutive pole-lap frames."""
    s.group("07   /   Crossings, TV and intervention posts")
    r = v.road
    # FIA activation points, measured downstream of T1, T3 and T10.
    r.signs([(s.data["turns"][i] + dx, -1, "zone") for i, dx in [(0, 102), (2, 100), (9, 106)]])
    for i, tile in [
        (749, "compute"),
        (1092, "time"),
        (1464, "time"),
        (1817, "tyre"),
        (2065, "tyre"),
        (3418, "zero"),
    ]:
        v.bridge(i, tile, width=1.35, clearance=5.85)
        for side in (-1, 1):
            v.exclude(r.roadside(i, side, 2), s.heading(i), 3.2, 3.3)

    # The black and yellow wordmark is cut into the grass bank above
    # the Turn 4 approach. Split the panel into strips following the slope.
    def banner(k):
        pts = []
        for off in (13.8, 27.8):
            p = r.at(k, -off)
            p.z = v.floor(p) + 0.23 + 0.185 * (off - 13.8)
            pts.append(p)
        return pts

    a, b = 1986, 2055
    for k in range(a, b):
        l, m = banner(k)
        n, o = banner(k + 1)
        v.graphics.quad([l, n, o, m], "black", (k - a) / (b - a), (k - a + 1) / (b - a))
        for x, y in [(m, o), (l, n)]:
            s.poly([x, y, y - Z * 3.52, x - Z * 3.52], r.grass)
        if k in (a, b - 1):
            x, y = (l, m) if k == a else (n, o)
            s.poly([x, y, y - Z * 3.52, x - Z * 3.52], r.grass)
        v.exclude((m + l) * 0.5, s.heading(k), 1.3, 14.2)
    s.flush("Schlossgold · bank above the braking zone")
    for i, d, w, yaw, shift in [
        (494, 1, 14.3, 0.43, 8),
        (667, 1, 15.3, 0.35, 11),
        (892, 1, 14.7, 0.69, 14),
        (1311, 1, 13.8, 0.71, 13),
        (1495, 1, 13.8, 0.75, 15),
        (1889, 1, 16.42, 0.45, 7.5),
        (2169, 1, 15, 0.8, 13),
        (2464, 1, 11, 0.31, 12),
        (2840, -1, 12.8, 0.47, 16),
        (3000, -1, 14.2, 0.51, 9),
        (3644, 1, 12, 0.8, 12),
        (3813, 1, 13, 0.36, 29),
    ]:
        v.screen(i, d, r.barrier(i, d) + shift, w, yaw)
    track.guard_rail(
        v,
        [
            (430, 543, -1),
            (576, 704, -1),
            (773, 863, -1),
            (1045, 1137, 1),
            (1525, 1807, 1),
            (2288, 2625, 1),
            (2825, 2995, 1),
            (3466, 3696, 1),
        ],
    )
    kit = track.equipment(
        v,
        staff.staff,
        [
            (254, -1),
            (423, -1),
            (547, 1),
            (699, 1),
            (813, -1),
            (906, 1),
            (1037, -1),
            (1214, 1),
            (1308, 1),
            (1373, -1),
            (1533, -1),
            (1692, 1),
            (1963, 1),
            (2116, -1),
            (2183, 1),
            (2306, -1),
            (2484, 1),
            (2597, -1),
            (2696, 1),
            (2828, 1),
            (2952, -1),
            (3041, 1),
            (3233, -1),
            (3445, -1),
            (3571, 1),
            (3726, 1),
            (3801, -1),
            (3936, -1),
            (4020, -1),
        ],
        [
            (382, -1),
            (553, 1),
            (912, 1),
            (1289, -1),
            (1382, -1),
            (1595, 1),
            (1921, 1),
            (2167, 1),
            (2369, -1),
            (2699, -1),
            (2939, -1),
            (3214, -1),
            (3382, -1),
            (3658, 1),
            (3746, -1),
            (3918, -1),
            (4101, -1),
        ],
        [
            (523, 1, 12),
            (690, 1, 9),
            (886, 1, 18),
            (1322, 1, 17),
            (1645, 1, 9),
            (1884, 1, 13),
            (2148, 1, 14.8),
            (2697, 1, 15),
            (2956, 1, 23),
            (3316, -1, 11),
            (3711, 1, 18),
        ],
    )
    # Cranes at the inside of the corners and on the downhill straight.
    for i, d in [
        (502, 1),
        (874, 1),
        (1308, 1),
        (1846, 1),
        (2146, 1),
        (2546, 1),
        (3045, -1),
        (3702, 1),
        (3992, -1),
    ]:
        for j in range(0, 21, 5):
            if kit.place(kit.hoist, r.roadside(i + j, d, 7.1), s.heading(i + j), 8.2, 3.1):
                break
    return kit


def panorama(v):
    """The long timber and glass terrace of the 2024 Schönberghof, before
    the new extension. The guest house is separate, farther down the bank.
    """
    base = s.pt(-310.6, -766.67)
    u = s.unit(s.pt(1, 0.374))
    rear = s.left(u)
    v.exclude(base, u, 47, 22)
    feet = []
    for i in range(7):
        c = base + u * (6.08 * (i - 3))
        # The first floor is level over a stepped, hedge-lined plinth.
        samples = [c + u * x + rear * y for x in (-3, 3) for y in (-7, 7)]
        low = min(v.floor(p) for p in samples) - 0.4
        c.z = low
        s.box(c + Z * ((68.55 - low) * 0.5), 6.08, 13.9, 68.55 - low, s.cedar, u)
        for q in samples:
            q.z = v.floor(q) - 0.18
            feet.append(q)
        c.z = 68.48
        s.box(c, 6.08, 15.12, 0.37, stone, u)
        s.box(c + rear * 2.62 + Z * 2, 6.08, 9.8, 3.75, glass, u)
        s.box(c + rear * 1.86 + Z * 4.02, 6.1, 12.52, 0.4, ribbon, u)
        for x in (-2.99, -1.49, 0, 1.49):
            s.box(c + u * x - rear * 2.31 + Z * 1.96, 0.091, 0.14, 3.88, aluminium, u)
        for j in range(14):
            s.box(c + u * (j - 6.5) * 0.425 - rear * 7.063 - Z * 1.69, 0.31, 0.18, 2.88, s.leaf[i % 4], u)
        s.box(c - rear * 7.36 + Z * 0.62, 6.08, 0.062, 1.03, reflection, u)
        s.box(c - rear * 7.36 + Z * 1.16, 6.08, 0.082, 0.08, aluminium, u)
        if i in (1, 2, 3, 4, 5):
            pole = c - rear * 4.82
            s.rod(pole, pole + Z * 3.71, 0.058, aluminium, 6)
            for k in range(8):
                a, b = [pole + Z * 3.16 + s.az(j * pi * 0.25) * 2.37 for j in (k, k + 1)]
                s.poly([a, b, pole + Z * 3.76], pearl)
    footing(s.flush("Schönberghof · summer terrace"), "panorama terrace", feet)


def districts(v):
    """Gables on four-corner residential footprints, other shells on the
    original outlines. The long axis and roof pitch vary with the parcel.
    """
    from architecture import city

    s.group("08   /   Murtal · villages and the hillside hotel")
    panorama(v)
    omitted = {118364939, 155581859, 194684170, 289114040}
    walls = [
        s.mat("Render · " + str(i), c) for i, c in enumerate(("efdec0", "ead3a1", "efdcd1", "ddddda", "b3ab9e"))
    ]
    tiles = [
        s.mat("Roof · " + str(i), c) for i, c in enumerate(("95543a", "624c44", "625c59", "844c38", "4f4846"))
    ]
    anchors = []
    for idx, _, h, distance, shape in s.data["houses"]:
        if idx in omitted or len(shape) != 4 or h > 10.4:
            continue
        corners = [s.pt(*p) for p in shape]
        a, b, c, d = corners
        if (c - b).length > (b - a).length:
            a, b, c, d = b, c, d, a
        u = s.unit(b - a)
        depth = (a - d).length
        width = (b - a).length
        if width > 45 or depth > 21 or abs(u.dot(s.unit(d - a))) > 0.16 or (a - b + c - d).length > 2.5:
            continue
        centre = (a + b + c + d) / 4
        if distance < 155 and (
            v.occupied(centre, 4) or any(v.occupied(q, 1) or not v.road.outside(q, 0.87) for q in corners)
        ):
            continue
        omitted.add(idx)
        if distance < 180:
            v.exclude(centre, u, width + 1, depth + 1)
        floor = [v.floor(q) for q in corners]
        low = min(floor) - 0.22
        anchors.append(corners[floor.index(min(floor))] + Z * low)
        eave = max(max(floor) + 2.28, sum(floor) / 4 + h * 0.74)
        rise = min(4.71, depth * 0.248)
        roof = s.choice(tiles)
        wall = s.choice(walls)
        s.solid([p + Z * low for p in corners], [p + Z * eave for p in corners], wall)
        x, y, z, w = [p + Z * eave for p in (a, b, c, d)]
        p = (x + w) * 0.5 + Z * rise
        q = (y + z) * 0.5 + Z * rise
        s.poly([x, p, w], wall)
        s.poly([y, z, q], wall)
        for face in ([x, y, q, p], [z, w, p, q]):
            s.poly(face, roof)
        if distance >= 960:
            continue
        s.box(p.lerp(q, 0.71) + Z * 0.42, 0.67, 0.58, 1.55, s.iron, u)
        count = max(2, round(width / 3.2))
        for aa, bb in ((x, y), (z, w)):
            f = s.unit(bb - aa)
            for k in range(count):
                pt = aa.lerp(bb, (k + 0.5) / count) - Z * 1.57 - s.left(f) * 0.04
                s.box(pt, 1.38, 0.12, 1.67, glass, f)
                if distance < 370:
                    s.box(pt - Z * 0.88, 1.63, 0.22, 0.14, pearl, f)
                    for sign in (-1, 1):
                        s.box(pt + f * 0.86 * sign, 0.34, 0.16, 1.76, s.cedar, f)
    if anchors:
        footing(s.flush("Murtal · tiled gables"), "farmhouses", anchors)
    city(v, omit=omitted)


def academy(v):
    """Steel and tinted glass above the Driving Center, looking onto the small course."""
    c = s.pt(-240, -57)
    u = s.unit(s.pt(30, -23))
    front = s.left(u)
    v.exclude(c, u, 47, 31)
    c.z = v.floor(c)
    s.box(c - Z * 0.31, 38.81, 17.21, 5.21, stone, u)
    s.box(c + Z * 3.58, 39.56, 17.53, 4.38, ribbon, u)
    s.box(c + Z * 5.69, 40.05, 19.22, 0.63, pearl, u)
    s.box(c + Z * 7.88 + front * 0.8, 39.55, 16.92, 3.95, glass, u)
    s.box(c + Z * 10.14 + front * 0.84, 41.17, 19.71, 0.62, aluminium, u)
    s.box(c + Z * 10.56, 37.73, 16.46, 0.35, ribbon, u)
    for i in range(10):
        p = c + u * ((i - 4.5) * 3.83)
        s.box(p + Z * 3.44 + front * 8.78, 3.68, 0.27, 3.7, glass, u)
        for j in range(5):
            s.box(p + Z * (1.95 + j * 0.7) + front * 8.97, 3.68, 0.1, 0.11, aluminium, u)
        q = p + Z * 5.8 + front * 9.53
        s.rod(q, q + front * 0.89 + Z * 4.44, 0.121, aluminium, 5)
        s.box(p + Z * 7.9 + front * 9.37, 0.108, 0.14, 3.94, aluminium, u)
    v.graphics.panel(c + Z * 5.72 + front * 9.64, -u, 11.45, 1.68, "bridge")
    footing(s.flush("Driving Center · school and garages"), "school", [c])


def scaffolding(v, c, u, w, rows, rise, level):
    """Temporary decks on the hillside have lattices between the long piers."""
    depth = rows * 0.84
    count = round(w / 4.89)
    rear = s.left(u)
    feet = []
    for fraction in (0.47, 0.94):
        prev = None
        for j in range(count + 1):
            end = (
                c
                + u * ((j / count - 0.5) * (w - 1.4))
                + rear * (depth * fraction)
                + Z * (level + rise * rows * fraction - 0.46)
            )
            base = end.copy()
            base.z = v.floor(base) - 0.19
            feet.append(base)
            s.rod(base, end, 0.078, s.steel, 5)
            s.box(base + Z * 0.21, 0.58, 0.68, 0.45, s.concrete, u)
            if prev:
                a, b = prev
                tiers = max(1, round(((end - base).z + (b - a).z) / 9))
                for k in range(tiers):
                    t = (k + 1) / tiers
                    x = base.lerp(end, t)
                    y = a.lerp(b, t)
                    s.rod(x, y, 0.065, aluminium, 5)
                    s.rod(x, a.lerp(b, k / tiers), 0.052, s.steel, 5)
                    s.rod(y, base.lerp(end, k / tiers), 0.052, s.steel, 5)
            prev = base, end
    footing(s.flush("Tribünen · transverse frames"), "cross braces", feet)


def paddock(v, pit, kit):
    from workshop import transporters
    from native import pennants

    s.group("09   /   Team transport, festival and guest halls")
    bays = []
    for i in range(10):
        x = -33.4 + 18.5 * i
        for dx in (-6.5, -3.33, 3.33, 6.5):
            bays.append((i, point(x + dx, 56.83), V))
    transporters(v, pit, bays)
    foot = []
    flags = []
    for j in range(10):
        x = -52 + j * 23.8
        p = point(x, 80)
        p.z = v.floor(p)
        v.exclude(p, U, 23.41, 18.88)
        foot.append(p)
        roof = 7.45 + 0.46 * (j % 3)
        s.box(p + Z * 1.6, 21.84, 15.77, 6.2, pearl, U)
        s.box(p + Z * (roof * 0.5), 21.17, 16.13, roof, glass, U)
        s.box(p + Z * 4, 22.74, 17.71, 0.86, pit.trim[j], U)
        s.box(p + Z * roof, 22.93, 17.64, 0.71, pearl, U)
        for dx in (-9, -6, -3, 0, 3, 6, 9):
            s.box(p + Z * (roof * 0.5) + U * dx - V * 8.13, 0.16, 0.29, roof, aluminium, U)
        v.graphics.panel(p - V * 8.89 + Z * 4, -U, 9.94, 0.85, f"team{j}")
        s.box(p + Z * (roof + 0.86) + V * 2.3, 4.16, 3.32, 1.17, s.steel, U)
        flags.append(p + Z * (roof + 0.34) + U * 8)
    footing(s.flush("Motorhomes · team colours"), "motorhomes", foot)
    pennants(s, flags, [pearl, verm, pearl])
    # Tents along the service road behind the spectator enclosures.
    feet = []
    for start, stop, side, offset in [
        (557, 769, -1, 92),
        (1141, 1261, 1, 52),
        (1431, 1612, -1, 72),
        (1660, 1770, -1, 68),
        (2154, 2266, -1, 128),
        (2408, 2621, 1, 24),
        (3333, 3428, -1, 62),
        (3758, 3902, -1, 89),
    ]:
        for i in range(start, stop, 12):
            p = v.road.at(i, offset * side)
            u = s.heading(i)
            if v.occupied(p, 7.5) or not v.road.outside(p, 8):
                continue
            levels = [v.floor(p + u * x + s.left(u) * y) for x in (-4, 4) for y in (-5, 5)]
            if max(levels) - min(levels) > 1.54:
                continue
            p.z = v.floor(p)
            feet.append(p)
            v.tent(p, 10.71, 11.32, u, 3.43)
    if feet:
        footing(s.flush("Trackside hospitality"), "event tents", feet)
    for i in range(29):
        kit.place(kit.vans[i % 4], point(-41 + 8 * i, 95), U, 6.63, 3.02)
