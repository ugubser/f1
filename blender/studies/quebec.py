"""Parc Jean-Drapeau, the former Expo islands and Montréal's paddock."""

import expo
import architecture
import autodrome as track
import studio as s
from events import enclosure
from native import pennants
from trackside import Z
from workshop import Pit, signal_bridge

# Local axes along the surveyed paddock sill and from there to the basin.
ORIGIN = s.pt(0.58, -108.76, 0.236)
U = s.unit(s.pt(68.45, 211.4) - ORIGIN)
W = s.left(U)


def quay(x, y, z=0):
    return ORIGIN + U * x + W * y + Z * z


def block(x, y, z, w, d, h, material):
    s.box(quay(x, y, z), w, d, h, material, U)


def paddock(v):
    """Long spans, two setback viewing levels, a glass end and timber diamond roof."""
    s.group("03   /   Espace Paddock")
    ash = s.mat("Laminated ash", "e0bc8a", grain=3)
    wood = s.mat("Glulam", "ad7547", grain=2)
    silver = s.mat("Sunlit fascia", "eff1ec", 0.37, 0.22)
    tint = s.mat("River reflections", "7592a3", 0.21, 0.58)
    staff = Pit(v)
    v.exclude(quay(163, 12), U, 332, 32)
    # Ten open workshops, each with three bays. The two-storey control
    # room at the far end continues beyond the last garage group.
    step = 9.1
    for n in range(10):
        x = 9.1 + (9 - n + 0.5) * 3 * step
        staff.garage(n, quay(x, 0), U, step * 3 - 0.08, reach=4.02, doors=3)
    for n in range(10):
        k = 3940 + 15 * n
        staff.desk(9 - n, v.road.roadside(k, -1, 0.08), s.heading(k, 7), 2.37)
    block(164, 17.1, 1.52, 327.8, 16.9, 6.18, s.concrete)
    for x, w in ((4.45, 8.9), (304.8, 45.4)):
        block(x, 3.81, 1.74, w, 10.02, 5.95, s.steel)
        for j in range(round(w / 2.4)):
            block(x - w * 0.5 + 1.23 + 2.4 * j, -1.28, 2.32, 2.26, 0.19, 3.9, s.glass)
    for h, d, b in [(4.82, 25.5, -1.55), (9.46, 24.2, -1.02)]:
        block(163.6, b + d * 0.5, h - 0.31, 327.2, d, 0.62, silver)
    decks = enclosure(s.flush("Paddock · concrete terraces"), quay(163.6, 11.2), U, 327.2, 25.5)
    decks["support_layer"] = "seats"
    # Blue-grey glazed cores at the entry and the photographers' end.
    for x, width, h in [(5.6, 11.5, 14.5), (306.2, 42.1, 10.35)]:
        block(x, 10, 4.8 + h * 0.5, width, 23.35, h, tint)
        for j in range(int(width / 1.72) + 1):
            block(x - width * 0.5 + j * 1.72, -1.71, 4.8 + h * 0.5, 0.136, 0.24, h, silver)
        for z in [5.1, 9.3, 13.15]:
            block(x, 10, z, width + 0.62, 24.19, 0.34, silver)
        block(x, 10, 4.8 + h, width + 0.65, 24.55, 0.42, silver)
    for j in range(30):
        x = 11.38 + (j + 0.5) * 9.1
        for h, y in [(4.82, -1.3), (9.46, -0.76)]:
            block(x, 12.2, h + 2.07, 9.1, 13.4, 4.15, s.glasses[1 + (j % 3)])
            block(x, y, h + 0.39, 9.12, 0.24, 0.74, silver)
            for z in [0.82, 1.22]:
                block(x, y, h + z, 9.1, 0.054, 0.064, s.steel)
            for i in range(4):
                block(x + (i - 1.5) * 2.275, 5.42, h + 2.08, 0.1, 0.14, 4.1, s.steel)
            for i in range(2):
                v.crowd.row(quay(x, y + 1.11 + i * 1.2, h), U, 8.86, 0.83, True)
        if j % 3 == 1:
            v.graphics.panel(quay(x, -1.455, 5.23), U, 8.76, 0.7, "circuit")
        # A visible zig-zag staircase between the lobbies on the water side.
        if j % 6 == 1:
            for storey in range(2):
                for flight in range(2):
                    for step_no in range(13):
                        z = 4.72 * storey + 2.36 * flight + (step_no + 1) * 2.36 / 13
                        dx = (step_no - 6) * 0.32 * (1 if flight == 0 else -1)
                        block(x + dx, 20.63 + flight * 2.03, z, 0.352, 2.04, 0.18, s.steel)
        for y in (3.28, 20.48):
            p = quay(x, y, 9.47)
            for sign in [-1, 1]:
                s.rod(p, quay(x + 4.55 * sign, y, 14.76), 0.128, silver, 8)
        block(x - 4.48, 3.44, 7.1, 0.32, 0.32, 4.65, silver)
    s.flush("Paddock · glazing, stairs and V columns")
    # The triangular timber coffers are visible from the pits as well
    # as from the two exposed ends of the canopy.
    x0 = -1.35
    for j in range(32):
        x = x0 + j * step
        for i in range(6):
            y = -4.3 + i * 5.32
            for side in [-1, 1]:
                a = quay(x + (4.55 if side < 0 else 0), y, 14.74)
                b = quay(x + (0 if side < 0 else 4.55), y + 5.32, 14.74)
                s.span(a, b, 0.19, 1.3, wood)
                s.span(a + U * 4.55, b + U * 4.55, 0.19, 1.3, ash)
            block(x + 4.55, y, 14.74, 9.14, 0.23, 1.47, ash)
            block(x + 4.55, y + 2.64, 15.51, 9.12, 5.34, 0.14, s.choice([ash, s.cedar, wood]))
    block(145, 11.66, 15.88, 293.4, 32.1, 0.68, silver)
    for y in (-4.32, 27.6):
        block(145, y, 15.52, 293.4, 0.34, 1.44, silver)
    for x in [-1.42, 291.64]:
        block(x, 11.66, 15.41, 0.42, 32.1, 1.6, silver)
    for x in range(18, 284, 15):
        for j in range(7):
            block(x + 1.5 * j, 21.7, 16.26, 1.42, 5.38, 0.12, s.slate)
    s.flush("Glued laminated roof lattice and sun screens")
    pennants(s, [quay(18 + 12 * j, -3.85, 21.31) for j in range(23)], [s.red, s.white, s.red])
    # The start truss clears the fast lane, resting against the control annex.
    signal_bridge(v, 4265, spans=(14.85, 11.72))
    v.graphics.panel(
        v.road.at(4265, -1.56, 8.12) - s.heading(4265) * 0.88, v.road.right[4265], 26.33, 1.2, "compute", 3
    )
    for x in (27.0, 307.0):
        p = quay(x, -2, 0)
        s.box(p + Z * 11.1, 1.63, 1.58, 22.2, s.iron, U)
        s.box(p + Z * 22.53, 1.88, 1.74, 1.5, s.red, U)
        for j in range(13):
            s.box(p - W * 0.8 + Z * (20.8 - 0.91 * j), 1.61, 0.052, 0.62, s.black, U)
            for k in [0, 1, 2]:
                s.box(
                    p - W * 0.85 + Z * (20.8 - 0.91 * j) + U * (k * 0.31 - 0.4),
                    0.18,
                    0.067,
                    0.27,
                    s.yellow if k == 0 else silver,
                    U,
                )
    s.flush("Timing totems")
    return staff.staff


def pontoons(v):
    """Floating service platforms behind the pits and the Olympic rowing lanes."""
    s.group("04   /   Bassin olympique")
    v.exclude(quay(163, 40), U, 349, 44)
    # Height of open water in the common island scene is -0.92 m.
    block(162, 28.7, -0.93, 334, 6.0, 1.76, s.concrete)
    block(162, 30.4, -0.144, 334, 3.1, 0.35, s.white)
    for k in range(11):
        x = 15.6 + 29.9 * k
        block(x, 43.6, -0.96, 29.8, 24.3, 1.66, s.slate)
        block(x, 43.6, -0.15, 29.7, 24.22, 0.19, s.paving)
        if k == 5:
            for j in range(11):
                block(x + (j - 5) * 2.56, 46.8, 0.94, 2.48, 5.42, 1.92, s.white)
            continue
        for h in (0.04, 3.16):
            block(x, 46.8, h + 1.55, 21.3, 13.32, 3.12, s.glass)
            block(x, 46, h + 3.01, 22.6, 16.8, 0.39, s.white)
            for j in range(9):
                block(x + 2.55 * (j - 4), 40.04, h + 1.67, 0.11, 0.15, 3.05, s.chrome)
            for d in (-1, 1):
                block(x + d * 10.18, 46.35, h + 1.54, 1.64, 14.73, 3.16, s.white)
        block(x, 37.42, 4, 22.04, 0.18, 1.45, s.slate)
        v.graphics.panel(quay(x, 37.31, 4), U, 16.5, 1.41, f"team{k if k < 5 else k - 1}")
        for i in (-1, 1):
            block(x + i * 12.46, 52, -0.71, 0.42, 0.39, 3.1, s.iron)
    s.flush("Race-week pontoons")
    # The rowing course north of the paddock retains its coloured markers.
    for x in range(-1590, -35, 10):
        for i in range(9):
            p = quay(x, 37.9 + 12 * i, -1.125)
            s.rod(p, p + Z * 0.19, 0.217, s.red if x % 250 < 30 else s.yellow, 6)
    s.flush("Rowing lanes")


def terraces(v):
    """Open steel bleachers at the first corners, both chicanes and the hairpin."""
    s.group("08   /   Tribune 1, Senna and L’Épingle")
    for mat, color in zip(v.crowd.seat, ["83828a", "9f999e", "857875", "acaaac"]):
        mat.diffuse_color = s.rgb(color)
    # Grandstand 1 follows the front of the paddock across the straight.
    for name, a, b, rows, banner in [
        ("Tribune 16", (-48, -144), (-32, -78), 21, "compute"),
        ("Tribune 1 · north", (-29, -71), (-3, 33), 28, "compute"),
        ("Tribune 1 · south", (1, 46), (29, 174), 28, "compute"),
        ("Tribune 1 · control line", (30, 181), (40, 236), 26, "compute"),
        ("Tribune 11 · Senna", (140, 473), (115, 553), 35, "compute"),
        ("Tribune 12 · Senna", (107, 573), (28, 538), 31, "event"),
        ("Tribune 32 · family", (-375, -128), (-337, -99), 18, "travel"),
        ("Tribune 33 · family", (-470, -143), (-414, -143), 29, "tyre"),
        ("Tribune 31 · foot of the bridge", (-459, -806), (-396, -818), 31, "zero"),
        ("Tribune 41A", (-387, -739), (-406, -681), 15, "cloud"),
        ("Tribune 21", (-371, -1358), (-348, -1251), 28, "time"),
        ("Tribune 21A", (-353, -1225), (-338, -1170), 18, "time"),
        ("Tribune 15 · hairpin", (-380, -1433), (-310, -1447), 38, "time"),
        ("Tribune Lance Stroll", (-306, -1419), (-284, -1310), 28, "time"),
        ("Tribune 47", (-256, -1211), (-220, -1117), 23, "time"),
    ]:
        track.bleachers(v, name, (a, b), rows, banner=banner, lift=2.4, rise=0.415)
    # The two banks of Grandstand 34 stand back-to-back on the narrow
    # spit within the hairpin. Their axes diverge towards the south.
    axis = s.unit(s.pt(0.25, 1))
    for x, y, rows, length in [(-314.0, -1270, 6, 62), (-297.2, -1201, 8, 46)]:
        for direction in (-1, 1):
            u = axis * direction
            p = s.pt(x, y, 2.98) - s.left(u) * (0.84 * rows + 1.07)
            k, distance = s.nearest(p)
            v.stand(
                "Tribune 34 · apex",
                k,
                1,
                distance,
                length,
                rows,
                deck=2.64,
                rise=0.387,
                banner="time",
                footprint=(p, u),
            )
    # Television suites along the exit. Avoid enclosing the stand inside
    # the service complex of the rowing centre.
    v.hospitality("Terrasse Toundra", 2906, 1, 19.63, 92, levels=2, sign="time")
    v.hospitality("Salon Élite", 121, 1, 21.1, 112, levels=3, sign="compute", yaw=-0.028)
    v.hospitality("Platine", 202, 1, 32.2, 48, levels=2, sign="compute", yaw=-0.25)
    v.hospitality("Terrasse 1978", 525, 1, 19, 76, levels=2, sign="air")
    v.hospitality("Loges du Canada", 3610, 1, 25, 146, levels=2, sign="energy")
    for k, d, offset, w in [
        (136, -1, 57, 13),
        (319, 1, 19, 10),
        (688, -1, 21, 10),
        (1240, -1, 19, 10),
        (1920, 1, 21, 12),
        (2312, 1, 25, 14),
        (2615, -1, 31, 13),
        (2801, 1, 21, 12),
        (3791, 1, 21, 11),
        (3980, -1, 33, 13),
    ]:
        v.screen(k, d, offset, w)
    v.bridge(411, "air", spans=(11.2, 12.3))
    v.bridge(1464, "tyre")
    v.bridge(2454, "time", spans=(14.5, 11.3))
    v.bridge(2891, "time")
    v.bridge(3290, "energy")
    v.bridge(3763, "energy")
    v.bridge(52, "compute", spans=(23.62, 12.4))
    for k, d, name in [(1100, -1, "travel"), (3645, 1, "energy"), (580, 1, "consulting")]:
        track.gantry(v, k, name, side=d)
    # The final chicane has an outside wall with two rows of panels,
    # a camera box and a covered terrace overlooking the escape road.
    maroon = s.mat("Québec fascia", "282356")
    r = v.road
    for i in range(3816, 3916):
        a, b = [r.roadside(k, 1, 0.006, 1.036) for k in (i, i + 1)]
        s.panel(a, b, 1.28, maroon)
        a, b = [r.roadside(k, 1, -0.019, 1.041) for k in (i, i + 1)]
        v.graphics.quad([b, a, a + Z * 1.255, b + Z * 1.255], "city", (5 - i % 6) / 6, (6 - i % 6) / 6)
    s.flush("Wall of Champions · upper row")
    v.hospitality("Terrasse du virage 14", 3856, 1, 18.56, 33, levels=1, sign="city")
    # Service vehicles alongside the compound, facing the safety road.
    for j in range(6):
        u = s.heading(3892)
        p = v.road.at(3892, -(14.5 + j * 2.83))
        p.z = v.floor(p)
        if v.occupied(p, 2) or any((p - s.pt(*q)).xy.length < 8 for q in s.data["pit"]):
            continue
        s.box(p + Z * 0.6, 7.01, 2.31, 1.49, s.slate, u)
        s.box(p + Z * 2, 6.64, 2.34, 1.76, s.white, u)
    s.flush("Media compound")
    for j in range(3):
        p = s.pt(5.2 + j * 2.26, -189 + j * 11.63)
        p.z = v.floor(p)
        v.tent(p, 10.7, 6.43, U, 3.5)
    s.flush("Pit-entry marquees")
    # Keep the merge clear right up to the corner. The fitted perimeter
    # is broader than the fast lane, and the infield is open lawn.
    v.exclude(s.pt(81, 453), U, 97, 45)
    v.exclude(s.pt(-18, -217), U, 94, 46)
    v.exclude(s.pt(73, 491), U, 76, 57)
    v.exclude(s.pt(53, 375), U, 166, 65)
    v.exclude(s.pt(-324, -1332), U, 134, 96)


def landscape(v, staff):
    s.group("09   /   The island gardens")
    track.equipment(
        v,
        staff,
        [
            (23, 1),
            (163, -1),
            (332, -1),
            (562, -1),
            (636, 1),
            (785, -1),
            (981, 1),
            (1085, -1),
            (1279, 1),
            (1361, -1),
            (1629, 1),
            (1707, -1),
            (1903, 1),
            (1928, -1),
            (2104, 1),
            (2227, -1),
            (2430, -1),
            (2608, -1),
            (2825, 1),
            (3055, 1),
            (3216, -1),
            (3470, 1),
            (3657, -1),
            (3806, 1),
            (3881, 1),
        ],
        [(234, 1), (317, -1), (735, 1), (1216, 1), (1984, -1), (2578, -1), (2634, -1), (3861, 1)],
        [
            (368, -1, 9),
            (775, 1, 7),
            (1140, 1, 10),
            (1742, 1, 12),
            (2067, 1, 9),
            (2252, -1, 7),
            (2855, -1, 14),
            (3140, 1, 10),
            (3602, -1, 12),
        ],
    )
    for j in range(12):
        p = s.pt(-263 + j * 2.76, -1430 + j * 12.11)
        p.z = v.floor(p)
        v.tent(p, 11.96, 14.2, U, height=3.55)
    s.flush("Rowing club · hospitality marquees")
    # Exclude the original paddock, the Expo pavilions and the two
    # permanent bleacher shells replaced by the surveyed race layout.
    architecture.city(v, omit={42229671, 26698931, 439917766, 26288030, 433277863, 115814115, 697858334})
    track.forests(
        v,
        [
            (73, 166, -1, 10, 8, 14),
            (359, 628, -1, 5, 7, 14),
            (432, 640, 1, 6.2, 7, 14),
            (663, 920, -1, 6, 7, 16),
            (681, 1061, 1, 6, 6, 15),
            (931, 1185, -1, 5, 6, 15),
            (1070, 1141, 1, 6, 7, 14),
            (1226, 1344, -1, 6, 6, 12),
            (1351, 1822, -1, 5, 6, 15),
            (1356, 1816, 1, 5.4, 6, 15),
            (1915, 2068, -1, 6, 7, 13),
            (2033, 2385, -1, 6, 6, 14),
            (1988, 2335, 1, 5, 7, 15),
            (2755, 2830, 1, 12, 8, 12),
            (2950, 3289, 1, 5.5, 7, 14),
            (3273, 3472, 1, 5, 6, 16),
            (3580, 3758, 1, 6, 8, 13),
            (3911, 3950, 1, 5, 8, 14),
        ],
        patches=[
            (-409, -524, 77, 151, 600),
            (-313, -179, 100, 129, 300),
            (-339, -681, 96, 129, 360),
            (-306, -961, 112, 142, 420),
            (-189, -1705, 102, 200, 340),
            (-115, -1828, 86, 183, 160),
            (-904, -1011, 262, 358, 790),
            (-805, -1616, 187, 341, 700),
            (-863, -2113, 213, 199, 310),
            (-699, -808, 120, 143, 280),
            (-226, -556, 103, 92, 160),
            (-291, 124, 84, 193, 290),
            (-101, 396, 140, 61, 260),
            (161, 477, 106, 113, 260),
            (18, 588, 124, 36, 200),
            (319, 499, 43, 249, 90),
            (-36, -1241, 100, 472, 200),
            (-335, -1548, 89, 49, 112),
            (-99, -211, 59, 113, 134),
            (-160, -490, 96, 213, 241),
            (-390, -690, 86, 96, 240),
            (-153, -1980, 190, 240, 442),
            (454, -1110, 100, 845, 1116),
            (-130, 27, 87, 142, 140),
        ],
        low=9.2,
        high=17.7,
    )


def build(v):
    staff = paddock(v)
    pontoons(v)
    expo.build(v)
    terraces(v)
    landscape(v, staff)
