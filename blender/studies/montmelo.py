"""The 2024 paddock and outdoor stands in the Vallès valley."""

from math import pi, sin, cos
import studio as s
import autodrome as track
from events import palette
from trackside import Z, footing

# Longitudinal base along the straight, perpendicular towards the workshops.
U = s.unit(s.line[300] - s.line[-90])
V = -s.left(U)
stone = s.mat("White precast · Vallès", "ddd9cf", grain=2.4)
charcoal = s.mat("Graphite metal", "303339", 0.34, 0.43)
green = s.mat("Green grey glazing", "394f55", 0.16, 0.37)
tint = s.mat("Smoke glass", "223a49", 0.23, 0.31)
signal = s.mat("Signal red", "cf0f26", 0.35, 0.19)
solar = s.mat("Photovoltaic cells", "172841", 0.2, 0.28)
linen = s.mat("Linen", "f6efdb")


def point(x, y, z=0):
    return s.line[0] + U * x + V * y + Z * z


def box(x, y, z, w, d, h, m):
    s.box(point(x, y, z), w, d, h, m, U)


def anchor(v, roof, radius, material, feet):
    p = roof.copy()
    p.z = v.floor(p) - 0.096
    feet.append(p)
    s.rod(p, roof, radius, material, 8)
    return p


def principal(v):
    """Two rakes, glazed commentary ribbon and a return at the back of the roof."""
    s.group("03   /   Graderia Principal · photovoltaic roof")
    v.crowd.seat = palette("Barcelona seats", "b01924 e0dad2 cd1f38 ce1c23 f0eee5")
    v.crowd.shirts += [s.red, s.red, s.blue, s.yellow, s.white, s.white]
    v.exclude(point(55, -31), U, 294, 38)
    for j in range(12):
        x = -89.4 + (j + 0.5) * 24.1
        for y, n, rise, deck in [(16.65, 13, 0.392, 1.2), (27.76, 16, 0.48, 9.36)]:
            v.stand(
                "Principal · %02d" % (j + 1),
                round(x),
                -1,
                y,
                23.98,
                n,
                deck=deck,
                rise=rise,
                footprint=(point(x, -y), U),
            )
        box(x, -34.5, 7.1, 24.05, 12.82, 3.32, stone)
        box(x, -27.97, 7.17, 23.98, 0.32, 2.07, green)
        box(x, -37.3, 19.79, 24.07, 9.66, 3.18, tint)
        box(x, -37.15, 18.07, 24.09, 10.28, 0.39, stone)
        for y, h in [(-32.28, 19.91), (-27.68, 7.18), (-42.21, 19.82)]:
            for k in range(10):
                box(x + (k - 4.5) * 2.41, y, h, 0.073, 0.17, 2.15 if y > -29 else 3.17, stone)
        if j in (1, 4, 7, 10):
            box(x, -27.48, 7.53, 19.45, 0.23, 2.48, charcoal)
            s.label("Barcelona", point(x, -27.32, 7.55), U, 2.12)
        # Barred portals and the passage behind the bottom tier.
        for jx in (x - 8.5, x + 8.5):
            box(jx, -33, 3.07, 1.86, 16.1, 6.72, stone)
            for k in range(10):
                box(jx, -42.6 + k * 0.53, 0.27 + k * 0.27, 2.02, 0.55, 0.21, s.concrete)
        s.flush("Principal · suites, stairs and press")
    feet = []

    def section(x):
        pts = [point(x, -11.8, 24.36), point(x, -22.2, 24.9), point(x, -34, 25.02)]
        # The aluminium return curves below the leading edge of the press room.
        for k in range(13):
            a = k * pi / 12
            pts.append(point(x, -41.7 - 5.12 * sin(a), 19.14 + 5.7 * cos(a)))
        return pts

    for j in range(25):
        x = -89.4 + j * 12.05
        band = section(x)
        for p, q in zip(band, band[1:]):
            s.rod(p, q, 0.154, stone, 7)
        if j < 24:
            other = section(x + 12.05)
            for k in range(len(band) - 1):
                a, b = band[k], band[k + 1]
                s.poly([a, other[k], other[k + 1], b], stone if k < 3 else s.steel)
                if k < 3:
                    s.rod(a, other[k], 0.184, stone, 7)
            for k in range(14):
                y = 13.7 + k * 1.92
                height = min(25.2, 24.6 + 0.045 * (y - 12)) - 0.024 * max(0, y - 32)
                for h in range(5):
                    box(x + 1.23 + h * 2.39, -y, height, 2.31, 1.85, 0.1, solar)
        a = anchor(v, point(x, -41.68, 24.87), 0.33, stone, feet)
        s.box(a + Z * 0.62, 1.84, 1.84, 1.44, s.concrete, U)
        s.rod(point(x, -41.68, 12.42), point(x, -33.28, 24.74), 0.154, stone, 7)
        s.rod(point(x, -41.7, 16.9), point(x, -45.78, 22.05), 0.18, stone, 7)
        s.rod(point(x, -41.68, 22.23), band[0] - Z * 0.46, 0.21, s.steel, 6)
        for k in range(14):

            def truss(t, upper):
                p = point(x, -12.1 - t * 29.37, 24.23 + 0.62 * sin(t * pi * 0.81))
                return p if upper else band[0].lerp(point(x, -41.68, 22.23), t) - Z * 0.44

            s.rod(truss(k / 14, k % 2), truss((k + 1) / 14, (k + 1) % 2), 0.064, stone, 5)
        box(x, -12.08, 23.95, 0.31, 0.96, 0.25, s.lamp)
    footing(s.flush("Principal · soffit, column shoes and curved fascia"), "roof columns", feet)
    for j in range(8):
        v.tent(point(209 + j * 11.06, -22, 1.4), 10.93, 15.8, U, 3.73)
    for j in range(8):
        box(209 + j * 11.06, -21.86, 0.03, 11.06, 16.43, 2.79, s.concrete)
    s.flush("Pavilion terraces")


def tower(v):
    """Five storeys behind the pit entrance with an offset glazed lift shaft."""
    v.exclude(point(-70.8, 39), U, 23, 34)
    box(-71.4, 37.4, 1.72, 17.9, 21.17, 6.16, stone)
    for n in range(5):
        z = 4.72 + n * 3.64
        x = -71 - n * 0.31
        box(x, 36.1, z + 1.49, 16.94, 20.74, 3.64, green if n < 3 else tint)
        box(x, 36.2, z, 20.15, 24.26, 0.55, stone)
        for j in range(9):
            box(x + (j - 4) * 2.06, 25.6, z + 1.8, 0.081, 0.23, 3.62, s.steel)
            box(x - 8.49, 36.1 + (j - 4) * 2.49, z + 1.8, 0.26, 0.068, 3.62, s.steel)
        if n in [1, 3]:
            box(x, 23.91, z + 1.53, 19.71, 0.27, 2.6, s.iron)
            v.graphics.panel(point(x, 23.74, z + 1.53), -U, 19.55, 2.5, "energy" if n == 1 else "city", 2)
            v.graphics.panel(point(x - 10.09, 36.17, z + 1.51), V, 23.96, 2.4, "city", 2)
        else:
            for h in [0.46, 1.25]:
                box(x, 24.11, z + h, 20, 0.055, 0.067, s.chrome)
                box(x - 10.01, 36, z + h, 0.072, 24.14, 0.075, s.chrome)
            for i in range(14):
                box(x - 10.01, 36 + (i - 6.5) * 1.81, z + 0.58, 0.064, 0.071, 1.21, s.chrome)
    box(-72.1, 36.1, 23.17, 21.64, 24.5, 0.8, s.white)
    box(-64.4, 46.15, 14.55, 8.9, 7.8, 30.15, stone)
    box(-64.38, 50.15, 14.77, 7.29, 0.27, 28.91, tint)
    for n in range(15):
        box(-64.3, 50.34, n * 1.9, 7.42, 0.16, 0.12, s.chrome)
    box(-64.4, 46, 29.75, 9.83, 8.77, 0.57, signal)
    s.rod(point(-64, 45.4, 29.9), point(-64, 45.4, 39.7), 0.15, s.steel, 8, 0.05)
    for j in range(3):
        s.rod(point(-64, 45.4, 35.08 + j * 1.32), point(-64, 44.1, 35.08 + j * 1.32), 0.43, stone, 10, 0.22)
    s.flush("Torre de control · bands and communications mast")


def pits(v):
    from native import pennants
    from workshop import Pit, signal_bridge

    s.group("04   /   Boxes · Torre de Control · Pit Lane Lounge")
    staff = Pit(v)
    v.exclude(point(99, 39), U, 305, 26)
    # Boxes 00 to 48. The seven FIA and media bays precede Red Bull.
    for j in range(49):
        x = -50.24 + j * 6.12
        if j < 7 or j >= 47:
            box(x, 34.1, 1.1, 6.1, 13.1, 6.66, s.slate)
            box(x, 27.52, 2.02, 5.69, 0.18, 4.08, s.steel)
            for n in range(9):
                box(x, 27.35, 0.22 + n * 0.43, 5.68, 0.11, 0.042, s.iron)
        box(x, 41.45, 1.62, 6.13, 9.77, 6, stone)
        box(x, 45.86, 1.91, 5.8, 1.27, 4.1, s.iron)
        for h in [4.6, 8.87, 12.9]:
            box(x, 35.48, h, 6.14, 21.33, 0.36, stone)
        for h in [6.94, 10.96]:
            box(x, 37.68, h, 6.11, 16.65, 3.89, green)
            for k in [-1, 0, 1]:
                box(x + k * 2.02, 29.23, h, 0.076, 0.23, 3.93, stone)
            box(x + 2.91, 26.3, h, 0.17, 0.26, 4.22, s.steel)
        for h in [5, 9.19, 13.31]:
            box(x, 24.83, h + 0.35, 6.11, 0.14, 1.08, green)
            box(x, 24.83, h + 0.96, 6.16, 0.093, 0.072, s.chrome)
        v.graphics.panel(point(x, 24.74, 9.41), -U, 6.14, 1.68, "depot")
        # Thin upper parasol shelters the open dining terrace.
        box(x, 33.7, 16.91, 6.15, 17.1, 0.21, s.iron)
        box(x, 24.98, 16.9, 6.15, 0.18, 0.37, stone)
        box(x, 37.48, 14.91, 6.03, 6.65, 3.91, tint)
        box(x + 2.73, 26.64, 14.92, 0.088, 0.13, 3.98, s.steel)
        box(x, 28.15, 13.83, 1.86, 1.2, 0.17, linen)
        box(x, 28.15, 13.45, 0.18, 0.15, 0.82, s.iron)
        for d in [-1, 1]:
            box(x + 1.24 * d, 28.15, 13.38, 0.48, 0.54, 0.68, s.cedar)
    s.flush("Boxes · hospitality gallery and event balconies")
    # Each of the ten teams has four shutters, a working frontage and its
    # own five-position timing desk across the service lane.
    for j in range(10):
        x = -50.24 + (8.5 + j * 4) * 6.12
        staff.garage(j, point(x, 27.23, 0.04), -U, width=24.45, reach=4.51, doors=4)
        staff.desk(j, point(x, 10.05, 0.04), -U)
    tower(v)
    signal_bridge(v, 94, spans=(13.05, 10.2))
    # The second bridge over the starting straight carries the event colour.
    v.bridge(87, "energy", width=1.58, clearance=8.53, spans=(13.11, 10.54))
    track.gantry(v, 4496, "energy", side=-1, tip=9.29, height=7.94, depth=3.42)
    # Lap counter on the pit side. Use permanent year and circuit lettering
    # rather than freezing a driver's live position in the display.
    feet = []
    anchor(v, point(279, 21.07, 31.6), 1.1, s.steel, feet)
    box(279, 21, 19.17, 3.07, 4.78, 25.34, s.black)
    for n in range(10):
        box(277.42, 21, 8.32 + n * 2.11, 0.17, 4.71, 0.12, signal)
        s.label("%02d" % (n + 1), point(277.28, 22.26, 27.92 - n * 2.04), V, 1.02)
        for h in (0, 1, 2):
            box(277.31, 20.56, 27.69 - n * 2.04 + h * 0.18, 0.16, 1.83, 0.073, s.steel)
    box(279, 21, 31.36, 4.84, 6.87, 3.93, signal)
    v.graphics.panel(point(276.49, 21, 31.42), V, 6.76, 3.52, "city")
    footing(s.flush("Timing pylon"), "pylon", feet)
    penthouse(v)
    pennants(s, [point(x, 43.45, 19.51) for x in range(-47, 247, 13)], [signal, s.yellow, s.red, s.white])
    return staff


def penthouse(v):
    """Pit Lane Lounge, upper seats and the separate pit-lane access overpass."""
    from events import fabric

    v.exclude(point(291, 42), U, 74, 26)
    box(288.8, 42.36, 3.11, 65.4, 21.31, 11, stone)
    for x in range(259, 317, 6):
        box(x, 31.62, 4.85, 5.89, 0.61, 4.06, tint)
        for h in (4.86, 9.13):
            box(x, 31.05, h + 1.46, 5.94, 1.25, 3.07, green)
            box(x, 30.66, h - 0.23, 6.16, 3.68, 0.43, stone)
        for i in (-2, 0, 2):
            box(x + i, 30.32, 6.22, 0.073, 0.14, 3.91, s.chrome)
        box(x + 2.92, 30.03, 6.64, 0.26, 1.2, 12.53, stone)
        box(x, 31.18, 12.07, 6.07, 5.29, 0.36, stone)
        if x < 311:
            fabric(point(x - 3, 29.5, 14.04), point(x - 3, 48.9, 14.81), U, 6, 0.93)
    box(316.7, 42, 5.92, 10.08, 21.29, 14.39, stone)
    box(316.7, 31.25, 9.25, 9.92, 0.36, 8.57, signal)
    v.graphics.panel(point(316.7, 31.02, 9.2), -U, 9.81, 3.71, "city")
    for h in (6.31, 10.26):
        box(283.2, 28.84, h, 56.14, 0.2, 1.09, green)
        box(283.2, 28.64, h + 0.51, 56.21, 0.08, 0.078, s.chrome)
    for x in (251, 254):
        box(x, 75, 6.14, 0.16, 63, 2.35, s.iron)
        for k in range(25):
            y = 44 + k * 2.5
            s.rod(point(x, y, 5.2), point(x, y + 1.25, 7.21), 0.116, s.steel, 4)
            s.rod(point(x, y + 1.25, 7.21), point(x, y + 2.5, 5.2), 0.116, s.steel, 4)
    box(252.5, 75, 4.91, 3.55, 63, 0.63, stone)
    for y in (48, 73, 104):
        box(252.5, y, 1.66, 2.94, 2.81, 6.63, s.concrete)
    s.flush("Lounge · scalloped terrace")


def rooftop(v):
    """Two hospitality levels on the crossing between Campsa and La Caixa."""
    s.group("05   /   Rooftop · Estadi crossing")
    k = 3278
    c = v.road.at(k)
    u = v.road.right[k]
    f = s.left(u)

    def p(x, y, z):
        return c + u * x + f * y + Z * z

    def block(x, y, z, w, d, h, m):
        s.box(p(x, y, z), w, d, h, m, u)

    feet = []
    for side in [-1, 1]:
        x = side * 26.22
        v.exclude(p(x, 0, 0), u, 19, 21)
        # Stairs and service core on the stadium side. Lift lobby and the
        # observation terrace project towards the paddock on the right.
        h = 20 if side < 0 else 29.64
        for dx in [-3.8, 3.8]:
            for dy in [-5.5, 5.5]:
                b = anchor(v, p(x + dx, dy, h - 0.36), 0.47, stone, feet)
                s.box(b + Z * 0.92, 1.59, 1.62, 2, stone, u)
        block(x, 1.65, h * 0.5 - 0.88, 7.29, 8.46, h + 3.5, charcoal)
        for z in range(1, round(h), 3):
            block(x, 1.65, z, 7.9, 9.12, 0.26, s.steel)
        for dx in [-2.55, 0, 2.55]:
            block(x + dx, -2.78, h * 0.51, 2.22, 0.76, h, tint)
            block(x + dx - 1.15, -3.2, h * 0.51, 0.21, 0.21, h, s.chrome)
        for edge in (-1, 1):
            block(x + edge * 3.78, 1.65, h * 0.51, 0.26, 8.21, h, signal)
        for j in range(3):
            for i in range(16):
                block(
                    x + side * 6.41,
                    -4.45 + (i if j % 2 else 15 - i) * 0.52,
                    j * 3.24 + i * 0.2,
                    3.12,
                    0.57,
                    0.14,
                    stone,
                )
            block(x + side * 6.41, -5.3 if j % 2 else 4.3, 3.18 * (j + 1), 3.12, 2.17, 0.25, s.steel)
    footing(s.flush("Rooftop · service cores and lift guide columns"), "Rooftop columns", feet)
    # A deep truss carries the continuous lower ribbon. Keep the underside
    # open over the road, including the red edge strips on approach.
    for i in range(-6, 7):
        x = i * 5.25
        for y in (-6.96, 6.96):
            a = p(x - 2.62, y, 6.65)
            b = p(x + 2.62, y, 9.73)
            t = Z * 3.08
            s.rod(a, b, 0.183, charcoal, 5)
            s.rod(a + t, b - t, 0.176, charcoal, 5)
            block(x, y, 6.76, 5.26, 0.41, 0.41, stone)
        block(x, 0, 6.81, 0.44, 14.13, 0.48, stone)
    block(0, 0, 7.98, 67.23, 13.43, 2.19, charcoal)
    block(0, 0, 9.46, 68.4, 15.06, 1.65, signal)
    block(0, 0, 12.46, 64.92, 14.31, 4.63, tint)
    block(0, 0, 15.22, 68.82, 16.46, 1.26, signal)
    for side in [-1, 1]:
        v.graphics.panel(p(0, side * 7.51, 7.93), -side * u, 54, 2.63, "depot", 3)
        for j in range(33):
            x = (j - 16) * 2
            block(x, side * 7.26, 12.41, 0.106, 0.27, 4.36, s.chrome)
            if j % 2:
                block(x, side * 7.18, 13.86, 1.23, 0.12, 0.044, s.lamp)
        # Rooftop glazing, edge balustrade and red cornice.
        block(0, side * 8.24, 16.28, 68.61, 0.12, 1.14, green)
        block(0, side * 8.24, 16.87, 68.64, 0.13, 0.08, s.chrome)
        for x in (-34.27, 34.27):
            block(x, 0, 16.28, 0.12, 16.4, 1.14, green)
        for x in range(-32, 34, 2):
            block(x, side * 8.26, 16.28, 0.063, 0.14, 1.12, s.chrome)
    block(1, 1.2, 17.62, 45.06, 10.04, 4.21, green)
    for j in range(-10, 12):
        block(j * 2, -3.89, 17.91, 0.146, 0.29, 3.78, s.steel)
    block(1, 1, 20.19, 49.04, 13.6, 0.96, signal)
    for x in range(-20, 24, 2):
        for j in range(7):
            block(x, -4.17 + j * 1.73, 20.75, 1.88, 1.61, 0.14, solar)
    for j in range(6):
        x = -20 + j * 7
        block(x, -4.98, 16.74, 2.02, 1.15, 0.16, s.white)
        block(x, -4.98, 16.18, 0.27, 0.27, 1.2, s.steel)
        for dx in (-1.41, 1.41):
            block(x + dx, -4.98, 16.36, 0.48, 0.63, 1.21, s.cedar)
    block(26.2, 1.44, 29.94, 11.59, 12.19, 0.59, signal)
    block(26.2, -3.49, 25.21, 10.54, 0.66, 5.72, signal)
    v.graphics.panel(p(26.2, -3.87, 25.2), u, 10.36, 4.32, "city")
    s.flush("Rooftop · red decks, observation suite and cross-braces")


def build(v):
    principal(v)
    staff = pits(v)
    rooftop(v)
    terraces(v)
    local_services(v, staff)
    landscaping(v)


def terraces(v):
    from events import curved_stand

    s.group("06   /   Front straight and the high banks at Renault")
    v.plinth = s.mat("Tribunes · risers", "847f76")
    for name, guide, rows, bays in [
        ("J", ((-130, 248), (-199, 358)), 19, 4),
        ("K", ((-216, 384), (-255, 446)), 22, 2),
        ("E", ((-263, 458), (-301, 519)), 23, 2),
        ("F", ((-306, 528), (-356, 608)), 25, 3),
        ("A", ((-505, 649), (-568, 647)), 23, 2),
        ("T1", ((-418, 666), (-482, 666)), 15, 2),
    ]:
        track.bleachers(v, "Tribuna " + name, guide, rows, lift=1.89, sections=bays)
    # The pelouse between Elf and Seat is shared by both turns. Set
    # short terraces into the slope so there is no exposed rear facade.
    for k in range(808, 966, 8):
        u = -s.heading(k)
        for d in (4, 6, 8, 10, 12, 14):
            center = v.road.roadside(k, 1, d)
            if v.occupied(center, 1.5) or not all(v.road.outside(center + u * x, 1.4) for x in (-4, 0, 4)):
                continue
            center.z = v.floor(center) + 0.13
            s.box(center - Z * 0.64, 7.04, 1.34, 1.28, v.road.grass, u)
            v.crowd.row(center, u, 6.98, 0.71, True)
            v.exclude(center, u, 7.04, 1.33)
    s.flush("La Pelouse · Elf")["support_layer"] = "seats"
    v.screen(893, 1, 43, 15, 0.12)
    v.hospitality("Mirador · Renault", 967, 1, 44, 36, levels=2, depth=9, sign="city")

    # L and M overlook two straights from the ridge. The end of L angles
    # towards the early turns, while M faces the cars descending from Repsol.
    v.stand(
        "Tribuna L",
        1034,
        1,
        59,
        52,
        28,
        roof="canopy",
        deck=3.4,
        footprint=(s.pt(-617, 582, 10.7), s.unit(s.pt(-0.17, -1))),
    )
    v.stand(
        "Tribuna M", 2026, 1, 42, 59, 24, deck=3.97, footprint=(s.pt(-653, 490, 14.8), s.unit(s.pt(0.545, -0.846)))
    )
    for a, b, side, n in [(1282, 1524, 1, 9), (1579, 1726, -1, 7), (1798, 1926, 1, 8), (2180, 2345, -1, 9)]:
        v.embankment(a, b, side, n, setback=4.1, aisle=6.45)
    v.embankment(2149, 2220, 1, 6, setback=3.2, aisle=6)
    v.hospitality("Panorama Village", 392, 1, 28.4, 46, levels=2, depth=12.7, sign="city")
    v.stand("Tribuna VIP", 2475, 1, 40.64, 51, 18, deck=3.75, roof="canopy")
    v.stand("Tribuna 8", 2563, -1, 38.2, 84, 24, deck=5.5)
    v.stand("Mirador de l’Est", 2670, -1, 21, 61, 19, roof="canopy", deck=2.91)
    s.group("07   /   Campsa and the stadium")
    for k, tail, run in [(2813, 38, 43), (2862, 43, 48)]:
        v.stand("Tribuna N", k, -1, tail, run, 24, deck=4.66, banner="event")
    v.embankment(2925, 3055, -1, 10, setback=4.91)
    v.stand("Tribuna 10", 3361, 1, 28, 40, 15, roof="canopy", deck=3.04)
    v.stand(
        "Tribuna B · canal",
        3671,
        -1,
        50,
        27,
        23,
        deck=4.14,
        footprint=(s.pt(-166, -271, 27), s.unit(s.pt(-1, -0.61))),
    )
    v.stand(
        "Tribuna B", 3694, -1, 41, 58, 24, deck=4.95, footprint=(s.pt(-204, -304, 27), s.unit(s.pt(-0.72, -1)))
    )
    # Graderia G is one continuous, curved amphitheatre, with a middle aisle.
    curved_stand(
        v,
        "Graderia G",
        [
            (-237, -347),
            (-239, -368),
            (-237, -387),
            (-232, -406),
            (-223, -424),
            (-211, -443),
            (-196, -459),
            (-178, -472),
            (-158, -482),
            (-137, -493),
            (-117, -504),
            (-99, -518),
            (-79, -535),
        ],
        32.51,
        27,
        break_at=11,
        rise=0.466,
        banner="computer",
    )
    v.stand(
        "Tribuna C", 3954, -1, 41.6, 40, 21, deck=3.89, footprint=(s.pt(-40, -560, 26.8), s.unit(s.pt(1, -0.36)))
    )
    v.stand(
        "Tribuna H",
        4158,
        -1,
        36.3,
        94,
        19,
        roof="canopy",
        deck=2.35,
        footprint=(s.pt(165, -479, 17.3), s.unit(s.pt(1, 0.88))),
    )
    for j in range(8):
        c = v.road.roadside(4078 + j * 13, -1, 54)
        c.z = v.floor(c)
        v.tent(c, 12.74, 14, s.heading(4080 + j * 13), 3.21)
    s.flush("Club · El Jardí")


def local_services(v, staff):
    s.group("08   /   DRS, crossings and service posts")
    v.road.signs([(s.data["turns"][8] + 40, -1, "zone"), (s.data["turns"][13] + 162, -1, "zone")])
    for k, sign, w in [(1514, "cloud", 1.84), (1871, "sea", 1.55), (2242, "tyre", 3.8), (2712, "sea", 2.61)]:
        v.bridge(k, sign, width=w, clearance=6.1)
    track.guard_rail(
        v,
        [
            (639, 734, 1),
            (984, 1174, 1),
            (1328, 1550, -1),
            (2162, 2361, -1),
            (2623, 2791, -1),
            (2991, 3239, 1),
            (3444, 3633, 1),
            (3952, 4177, 1),
        ],
    )
    for k, d, r, w, yaw in [
        (542, 1, 26, 14, 0.72),
        (776, 1, 35.4, 10, 0.75),
        (1113, -1, 36, 9, 0.58),
        (1632, 1, 25, 12, 0.5),
        (2061, -1, 23.7, 12, 0.7),
        (2511, 1, 39.4, 9.1, 0.54),
        (2807, 1, 21.8, 11, 0.4),
        (3441, -1, 37.4, 12, 0.21),
        (3758, 1, 25.7, 18, 0.42),
        (4127, 1, 33.1, 13, 0.63),
    ]:
        v.screen(k, d, r, w, yaw)
    kit = track.equipment(
        v,
        staff.staff,
        [
            (301, -1),
            (513, 1),
            (684, 1),
            (761, -1),
            (837, -1),
            (911, 1),
            (981, -1),
            (1058, 1),
            (1264, -1),
            (1406, 1),
            (1564, 1),
            (1648, -1),
            (1783, -1),
            (1907, 1),
            (2017, 1),
            (2105, -1),
            (2288, -1),
            (2422, -1),
            (2586, 1),
            (2764, 1),
            (2833, -1),
            (2956, 1),
            (3094, -1),
            (3344, 1),
            (3415, -1),
            (3567, -1),
            (3659, 1),
            (3802, -1),
            (3929, 1),
            (4065, -1),
            (4165, 1),
            (4333, -1),
            (4497, -1),
        ],
        [
            (631, 1),
            (881, -1),
            (1170, 1),
            (1595, -1),
            (1888, 1),
            (2071, -1),
            (2389, 1),
            (2574, -1),
            (2852, 1),
            (3033, -1),
            (3380, -1),
            (3563, 1),
            (3688, -1),
            (4021, 1),
            (4234, -1),
        ],
        [(710, 1, 12), (1395, -1, 7), (1664, 1, 9), (2336, 1, 6), (2617, 1, 10), (3013, 1, 11), (4154, 1, 8)],
    )
    service_area(v, staff, kit)


def service_area(v, staff, kit):
    from architecture import city
    from native import pennants

    s.group("09   /   Parc del Circuit and the paddock")
    # Paddock lorries nose out across the service yard. The detachable
    # guest halls parallel the pit boxes, with access to each rear door.
    for i, trim in enumerate(staff.trim):
        x = 1.78 + 24.48 * i
        for dx in [-7.4, -3.9, 4, 7.51]:
            p = point(x + dx, 55.75)
            p.z = v.floor(p)
            v.exclude(p, V, 14.3, 3.14)

            def lorry(ox, oy, h, w, d, t, m):
                s.box(p + V * ox + U * oy + Z * h, w, d, t, m, V)

            lorry(-0.72, 0, 2.14, 12.23, 2.62, 3.39, stone)
            lorry(5.98, 0, 1.96, 2.4, 2.48, 3.04, trim)
            lorry(6.44, 0, 2.47, 1.71, 2.51, 0.96, tint)
            lorry(7.2, 0, 0.99, 0.12, 2.13, 0.84, charcoal)
            lorry(-0.43, 0, 0.61, 12.81, 2.26, 0.63, charcoal)
            lorry(-0.68, 0, 1.69, 12.26, 2.66, 1.43, trim)
            for ax in [-5.25, -4, -2.75, 3.31, 5.94]:
                q = p + V * ax + Z * 0.51
                for d in [-1, 1]:
                    s.rod(q + U * (0.96 * d), q + U * (1.38 * d), 0.53, s.black, 10)
                    s.rod(q + U * (1.38 * d), q + U * (1.43 * d), 0.294, s.chrome, 10)
        c = point(x, 83)
        c.z = v.floor(c)
        v.exclude(c, U, 22.9, 18.2)
        for h, w, d, t, m in [
            (1.44, 20.8, 16.1, 5.98, stone),
            (5.64, 20.5, 14.17, 3.9, green),
            (3.9, 22.63, 17.76, 0.97, trim),
            (7.78, 22.15, 16.72, 0.52, linen),
        ]:
            s.box(c + Z * h, w, d, t, m, U)
        for j in range(-5, 6):
            s.box(c + U * (j * 2) - V * 7.22 + Z * 5.83, 0.21, 0.47, 3.6, stone, U)
        v.graphics.panel(c - V * 8.91 + Z * 3.91, -U, 10.06, 0.92, f"team{i}")
        s.box(c + Z * 8.42 + V * 4, 5.82, 3.3, 1.06, s.steel, U)
    s.flush("Transporters and team hospitality")
    pennants(
        s,
        [point(x, 90.2, v.floor(point(x, 90.2)) - s.line[0].z + 8) for x in range(0, 220, 12)],
        [s.gold, signal, linen],
    )
    for i in range(26):
        p = point(-39 + i * 12, 108)
        kit.place(kit.vans[i % 4], p, V, 6, 2.6)
    city(v, omit={33742578, 151609932, 1427366799, 151594584, 1372681544, 152034063, 1427281567})


def mediterranean(index, leaf, trunks):
    """Long bare trunks and wind-shaped umbrella pines mixed with poplars."""
    from artwork import canopy
    from park import broadleaf, prototype

    if index in (0, 1, 4):
        return broadleaf(index, leaf, trunks)
    bark = trunks[3 if index % 2 else 1]
    fork = Z * s.uniform(3.54, 5.42) + s.az(index) * 0.87
    s.rod(-Z * 0.28, fork, 0.349, bark, 8, 0.19)
    clusters = []
    for j in range(11):
        u = s.az(j * 2.4 + index)
        joint = fork + u * (0.36 + 0.181 * j) + Z * s.uniform(1.63, 2.67)
        end = fork + u * (0.45 + 0.326 * j) + Z * (6.72 - 0.164 * j + s.uniform(-0.22, 0.29))
        s.rod(fork, joint, 0.134, bark, 6, 0.09)
        s.rod(joint, end, 0.09, bark, 5, 0.042)
        bud = joint.lerp(end, 0.75) + s.left(u) * 1.28
        s.rod(joint, bud, 0.064, bark, 5, 0.031)
        clusters.extend([(bud, 0.54, u), (end, s.uniform(0.81, 1.04), u)])
    return prototype(canopy(s, str(index), leaf, clusters, thickness=0.61))


def landscaping(v):
    s.group("10   /   Pine groves of the Vallès")
    track.forests(
        v,
        [
            (98, 334, -1, 19, 9, 13),
            (415, 763, -1, 34, 11, 14),
            (777, 872, -1, 18, 7, 15.3),
            (855, 1018, 1, 12, 9, 13),
            (985, 1341, -1, 7, 6, 14.6),
            (1093, 1244, 1, 14, 7, 13),
            (1261, 1586, 1, 19, 7, 13.36),
            (1410, 1590, -1, 10, 9, 16.5),
            (1602, 1824, -1, 14, 7, 12.4),
            (1674, 1891, 1, 9, 6, 12.7),
            (1803, 1971, -1, 11, 7, 17.67),
            (1958, 2124, 1, 14, 9, 12.4),
            (2090, 2262, -1, 19, 10, 14.1),
            (2319, 2426, 1, 9, 8, 16.2),
            (2399, 2702, -1, 31, 8, 14.2),
            (2613, 2734, 1, 11, 7, 14.92),
            (2801, 3072, -1, 26, 7, 13.8),
            (2888, 3090, 1, 8, 7, 12.1),
            (3124, 3258, 1, 7, 7, 14.52),
            (3332, 3413, -1, 13, 9, 11.8),
            (3481, 3615, 1, 9, 7, 13.6),
            (3617, 3840, -1, 49, 8, 12.8),
            (3652, 3898, 1, 15, 8, 10.75),
            (3874, 4037, -1, 29, 8, 13),
            (3964, 4198, 1, 6, 7, 13),
            (4182, 4367, -1, 12, 6, 15.6),
            (4430, 4499, -1, 14, 10, 11.4),
        ],
        patches=[
            (-757, 472, 90, 176, 380),
            (-664, 124, 134, 52, 181),
            (-475, 118, 65, 53, 96),
            (-552, 27, 65, 95, 154),
            (-490, -132, 113, 85, 103),
            (-60, -459, 48, 32, 80),
            (284, -364, 52, 96, 157),
            (-325, 502, 60, 51, 127),
        ],
        tree=mediterranean,
        low=8.7,
        high=16.7,
    )
