"""Port Hercule, the principal piers and the two sides of the F1 paddock."""

from math import atan2, cos, hypot, pi, sin
from random import Random

# Points of attachment, spacing along the quays, heading, count and mean
# length. The vessels are representative of the May regatta, not a manifest.
BERTHS = [
    (-387, 307, 13.8, -2.05, -1.72, 13, 35),
    (-411, 355, -1.1, 10.5, -0.09, 7, 27),
    (-322, 449, 2.15, 13.5, 0.16, 14, 39),
    (-187, 576, 3.15, 13, -2.9, 8, 38),
    (-181, 279, 13.48, -1.63, -1.69, 8, 40),
    (-34, 276, 2.26, 14.1, -2.98, 8, 42),
    (-306, 725, 13, -3.04, 1.36, 7, 32),
    (-141, 683, 13, -3.43, 1.33, 11, 38),
    (10, 292, 2.09, 13, 0.16, 8, 39),
    (-369, 450, 1.83, 10, 0.17, 9, 28),
    (64, 234, 13.8, -3.38, -1.81, 7, 45),
]


LINKS = [
    ((-393, 308), (-399, 314), 3.4),
    ((-205, 280), (-187, 279), 3.2),
    ((-214, 281), (-205, 280), 3.5),
    ((-211, 281), (-193, 392), 3.67),
    ((-80, 267), (-19, 253), 5.38),
    ((-32, 256), (-35, 270), 4.1),
    ((-163, 694), (27, 643), 7),
    ((-221, 705), (-152, 691), 6.4),
    ((-306, 728), (-291, 735), 3.2),
    ((-399, 314), (-411, 350), 3.91),
    ((-417, 423), (-416, 437), 3.39),
    ((-382, 371), (-369, 446), 3.8),
    ((-336, 368), (-323, 444), 4.8),
    ((-354, 534), (-354, 544), 3.52),
    ((-354, 544), (-307, 543), 3.5),
    ((-356, 534), (-375, 533), 4.1),
    ((-20, 248), (157, 203), 6.2),
    ((26, 389), (7, 389), 4.3),
    ((-293, 631), (-308, 634), 4.2),
    ((-160, 695), (-164, 671), 4.1),
]


def fleet():
    """Give each boat a berth and a little yaw without altering the city seed."""
    rng = Random(205)
    for i, (x, y, dx, dy, angle, count, size) in enumerate(BERTHS):
        vessels = []
        for j in range(count):
            a = angle + rng.uniform(-0.022, 0.022)
            length = size + (rng.uniform(-5, 2) if size >= 34 else rng.uniform(-3, 0.6))
            beam = min(length * rng.uniform(0.177, 0.235), 0.79 * hypot(dx, dy))
            p, q = x + dx * j, y + dy * j
            vessels.append((p, q, a, length, beam, i * 100 + j))
        yield (x - dx * 0.5, y - dy * 0.5), (x + dx * (count - 0.5), y + dy * (count - 0.5)), vessels


def check_berths(line):
    # Leave room for the articulated fenders and bathing platform. In
    # particular the two sides of the yacht club turn through ninety degrees.
    import shapely as shp

    hulls = []
    piers = []
    for index, (a, b, boats) in enumerate(fleet()):
        piers.append(shp.LineString([a, b]).buffer(2.21))
        for x, y, angle, length, beam, key in boats:
            u, v = cos(angle), -sin(angle)
            points = [
                (x + u * (2.46 + t * length) - v * d * beam, y + v * (2.46 + t * length) + u * d * beam)
                for t, d in [
                    (-0.02, -0.4),
                    (0.09, -0.53),
                    (0.82, -0.53),
                    (0.94, -0.37),
                    (1, 0),
                    (0.94, 0.37),
                    (0.82, 0.53),
                    (0.09, 0.53),
                    (-0.02, 0.4),
                ]
            ]
            hulls.append((key, index, shp.Polygon(points)))
    piers.extend(shp.LineString([a, b]).buffer(width * 0.5, cap_style="flat") for a, b, width in LINKS)
    street = shp.LineString(line[:, :2])
    for i, pier in enumerate(piers):
        if pier.distance(street) < 5.42:
            raise ValueError(f"Pier {i} meets the circuit")
    for k, (key, pier, poly) in enumerate(hulls):
        for neighbor, _, other in hulls[:k]:
            if poly.intersects(other):
                raise ValueError(f"Berths {key} and {neighbor} overlap")
        for i, obstruction in enumerate(piers):
            if i != pier and poly.intersects(obstruction):
                raise ValueError(f"Berth {key} meets pier {i}")
    return len(hulls)


def flybridge(s, q, u, v, length, beam, top, index):
    """All fittings go into the yacht's own moving batch."""
    z = s.Z
    rng = Random(index + 515)
    cloth = rng.choice([s.white, s.blue, s.teal, s.ivory])
    # Aft rail, chaise cushions, swim ladder and a retractable boarding bridge.
    for side in [-1, 1]:
        for j in range(4):
            x = 0.091 + 0.025 * j
            s.box(q(x, side * 0.316, 3.77), length * 0.024, beam * 0.16, 0.205, cloth, u)
        for r in (0.032, 0.053):
            a = q(-0.017, side * r, 0.88)
            s.rod(a - z * 0.94, a + z * 0.69, 0.035, s.chrome, 5)
        for x in (0.123, 0.245, 0.337, 0.608, 0.708):
            s.box(q(x, side * 0.495, 2.3), 0.92, 0.068, 0.31, s.blue, u)
    for k in range(5):
        s.rod(q(-0.017, -0.053, k * 0.205), q(-0.017, 0.053, k * 0.205), 0.026, s.chrome, 5)
    a = q(-0.07, -0.22, 1.69)
    b = q(0.055, -0.22, 2.1)
    s.box((a + b) * 0.5, (b - a).length, 0.73, 0.14, s.cedar, u)
    for side in [-1, 1]:
        for d in (a, b):
            s.rod(d + v * side * 0.32, d + v * side * 0.32 + z * 0.73, 0.036, s.chrome, 5)
        s.rod(a + v * side * 0.32 + z * 0.73, b + v * side * 0.32 + z * 0.73, 0.031, s.chrome, 5)
    # Three variations of the bridge roof, rear saloon, radar and tender.
    h = top + 0.19
    if index % 3 != 1:
        for d in [-1, 1]:
            s.rod(q(0.36, d * 0.208, h), q(0.32, d * 0.24, h + 1.99), 0.123, s.white)
            s.rod(q(0.61, d * 0.228, h), q(0.59, d * 0.24, h + 1.99), 0.108, s.chrome)
        s.box(q(0.46, 0, h + 2), length * 0.33, beam * 0.62, 0.22, cloth, u)
    if index % 3 == 1:
        for i in range(3):
            s.box(q(0.29, 0.165 * (i - 1), h), 0.98, 0.67, 0.91, cloth, u)
        for d in [-1, 1]:
            s.rod(q(0.223, d * 0.29, h), q(0.223, d * 0.29, h + 0.94), 0.08, s.steel)
            s.rod(q(0.223, d * 0.29, h + 0.92), q(0.53, d * 0.29, h + 0.92), 0.062, s.white)
    if index % 2 == 0:
        for k in (-1, 1):
            s.rod(q(0.777, k * 0.1, 3.79), q(0.888, k * 0.1, 3.79), 0.27, s.white, 8, 0.19)
        s.box(q(0.813, 0, 3.78), length * 0.093, beam * 0.18, 0.36, s.slate, u)
    mast = rng.uniform(0.4, 2.4)
    for d in (-1, 1):
        a = q(0.47, d * 0.155, top + 2.61)
        b = q(0.47, d * 0.155, top + 3.7 + mast)
        s.rod(a, b, 0.065, s.chrome)
        s.rod(b - v * 0.58, b + v * 0.58, 0.117, s.white, 6)
    s.rod(q(0.49, 0, top + 3), q(0.49, 0, top + 5.4 + mast), 0.036, s.chrome, 5)
    s.rod(q(0.51, 0, top + 4.15), q(0.51, 0, top + 4.41), 0.47, s.white, 10, 0.22)


def quay(s, a, b, width, walk=True):
    """Join each mooring to a shore or to the next pier, capping the ends."""
    z = s.Z
    u = s.unit(b - a)
    n = s.left(u)
    step = (b - a).length
    s.span(a, b, width, 1.64, s.stone)
    for side in [-1, 1]:
        d = side * n * width * 0.5
        s.span(a + d + z * 0.37, b + d + z * 0.37, 0.18, 0.59, s.slate)
        s.span(a + d + z * 0.81, b + d + z * 0.81, 0.37, 0.16, s.plaster)
    if walk:
        s.span(a + z * 0.818, b + z * 0.818, width - 0.3, 0.08, s.cedar)
    for i in range(int(step // 6)):
        c = a + u * (3 + i * 6)
        for side in [-1, 1]:
            p = c + side * n * (width / 2 - 0.53) + z * 0.84
            s.rod(p, p + z * 0.54, 0.124, s.iron, 8)
            s.rod(p + z * 0.51, p + z * 0.63, 0.232, s.white, 8)
        if i % 4 == 1:
            p = c + n * (width * 0.5 - 1.13)
            s.box(p + z * 1.47, 0.44, 0.77, 1.33, s.white, u)
            s.box(p + z * 1.89, 0.46, 0.79, 0.37, s.blue, u)


def club(s, host):
    """The yacht club has a rounded northern end and staggered open decks."""
    z = s.Z
    u = s.unit(s.pt(0.169, 0.986))
    f = -s.left(u)
    center = s.pt(-10, 315, 1.17)
    s.box(center - z * 1.15, 139, 30.9, 3.2, s.stone, u)
    s.box(center + z * 2.56, 115, 21, 5.31, s.glass, u)
    for level, (length, radius, shift) in enumerate(
        [(131, 13, 0), (120, 11.7, 4), (104, 10.16, 11), (85, 8.72, 18), (64, 7.25, 21)]
    ):
        c = center + u * shift + z * (4.32 + level * 3.8)

        def plan(inset, dz, c=c, length=length, radius=radius):
            return [
                c
                + u * (side * (length / 2 - radius))
                + (u * cos(pi * (j / 12 - 0.5)) + f * sin(pi * (j / 12 - 0.5))) * side * (radius - inset)
                + z * dz
                for side in (1, -1)
                for j in range(13)
            ]

        border = plan(0, 0.26)
        s.solid(plan(0, -0.31), border, s.white, s.cedar)
        if level != 4:
            s.solid(plan(3.13, 0.28), plan(3.13, 3.59), s.glass)
        for a, b in s.ring(border):
            count = max(1, int((b - a).length / 2.23))
            for j in range(count):
                q = a.lerp(b, j / count)
                s.rod(q, q + z * 1.07, 0.044, s.chrome, 5)
            s.rod(a + z * 1.06, b + z * 1.06, 0.064, s.white, 5)
        for d in [-1, 1]:
            for i in range(-int(length / 2 - radius), int(length / 2 - radius), 5):
                p = c + u * i + d * f * (radius - 2.85)
                if level != 4:
                    s.rod(p + z * 0.15, p + z * 3.55, 0.139, s.white, 6)
                if level > 0:
                    host.guest(p + z * 0.27 + d * f * 1.25, d * f)
    for j in range(8):
        c = center + u * (-46 + 13.6 * j)
        a, b = c + f * 11.1 + z * 19.51, c - f * 10.1 + z * 22.27
        s.rod(a - z * 11.77, a + z * 4, 0.14, s.chrome, 7)
        s.rod(a, b, 0.133, s.white, 6)
        s.poly([a, a + u * 13.17 + z * 1.76, b + u * 13.17, b], s.white if j % 2 else s.ivory)
        s.rod(a + z * 4, b, 0.047, s.chrome, 5)
    for j in (-1, 1):
        p = center + u * j * 26 + z * 19
        s.rod(p, p + z * 13.6, 0.168, s.white, 6, 0.074)
        s.rod(p + z * 12.4, p + u * 15, 0.04, s.chrome, 4)
        s.rod(p + z * 12.4, p - u * 15, 0.04, s.chrome, 4)
    s.flush("Yacht Club de Monaco · sail roof")


def promenade(s, host):
    """Link the walks to the quay walls. Use the narrow west basin for dayboats."""
    z = s.Z
    s.group("24   /   Société Nautique")
    for a, b, width in LINKS:
        quay(s, s.pt(*a, 0.04), s.pt(*b, 0.04), width, False)
    s.flush("Quai des États-Unis · landing stages")
    club(s, host)
    sloops(s)
    for c, m in [(s.pt(170, 344, 0.5), s.red), (s.pt(224, 495, 0.5), s.green)]:
        s.rod(c - z * 1.92, c + z, 4.47, s.stone, 24)
        s.rod(c + z, c + z * 8, 1.62, s.white, 16, 1.07)
        s.rod(c + z * 7.8, c + z * 9.64, 1.16, m, 16)
        s.rod(c + z * 9.64, c + z * 10, 1.88, s.white, 16)
        s.rod(c + z * 10, c + z * 11.89, 1, s.glasses[3], 16)
        s.rod(c + z * 11.89, c + z * 12.6, 1.26, m, 16, 0.097)
    s.flush("Port Hercule · beacons")
    # On the floating walkway alongside the pool: open pavilions, truss
    # stairs, drinks counters, canopies and a mesh balustrade.
    for j in range(7):
        c = s.pt(-386 + 2.2 * j, 451 + j * 10, 1.17)
        s.box(c - z * 0.55, 10.88, 10.02, 1.18, s.ground)
        s.box(c + z * 3.07, 11.06, 10.22, 0.27, s.white)
        for d in [-1, 1]:
            for k in [-1, 1]:
                q = c + s.X * d * 5.22 + s.Y * k * 4.87
                s.rod(q, q + z * 3.06, 0.096, s.white, 6)
                s.rod(q + z * 3, q + z * 5.7 - s.X * d * 5.22, 0.07, s.chrome, 5)
                s.rod(q + z * 3.18, q + z * 4.31, 0.069, s.white, 5)
            a = c + s.X * d * 5.23
            for h in (3.31, 4.31):
                s.rod(a - s.Y * 5 + z * h, a + s.Y * 5 + z * h, 0.055, s.iron, 5)
            for k in range(-4, 5):
                host.guest(a + s.Y * k - s.X * d * 0.51 + z * 3.21, s.X * d)
            ridge = c + z * 5.7
            s.poly(
                [ridge - s.Y * 5, ridge + s.Y * 5, a + s.Y * 5 + z * 3.08, a - s.Y * 5 + z * 3.08],
                s.red if j % 3 == 0 else s.ivory,
            )
    s.flush("Piscine · floating village")


def marina(line, coast):
    """Moor smaller sailboats along the free faces of the finger piers."""
    import shapely as shp

    craft = []
    keepout = []
    for a, b, boats in fleet():
        keepout.append(shp.LineString([a, b]).buffer(2.33))
        for x, y, angle, length, beam, _ in boats:
            u, v = cos(angle), -sin(angle)
            keepout.append(
                shp.LineString([(x, y), (x + u * (length + 3), y + v * (length + 3))]).buffer(beam * 0.61)
            )
    for a, b, width in LINKS:
        keepout.append(shp.LineString([a, b]).buffer(width / 2 + 0.13))
    keepout.extend(
        [
            shp.LineString(line[:, :2]).buffer(9.3),
            shp.box(-393, 441, -364, 528),
            shp.LineString([(-22, 242), (3, 385)]).buffer(17.2),
        ]
    )
    empty = coast.difference(shp.union_all(keepout))
    shp.prepare(empty)
    rng = Random(2007)
    slips = []
    for index, ((x, y), (a, b), width) in enumerate(LINKS):
        if index not in (3, 7, 11, 12, 14, 16):
            continue
        length = hypot(a - x, b - y)
        u, v = (a - x) / length, (b - y) / length
        for j in range(int(length / 5.2)):
            for d in (-1, 1):
                angle = d * pi / 2 + atan2(-v, u)
                f, g = cos(angle), -sin(angle)
                size = rng.uniform(9.34, 16.95)
                ox = x + u * (j * 5.2 + 2.6) + f * (width * 0.5 + 1.02)
                oy = y + v * (j * 5.2 + 2.6) + g * (width * 0.5 + 1.02)
                hull = shp.LineString([(ox, oy), (ox + f * size, oy + g * size)]).buffer(2.22, cap_style="flat")
                if not empty.contains(hull) or any(hull.intersects(slip) for slip in slips):
                    continue
                slips.append(hull)
                craft.append([ox, oy, angle, size])
    return craft


def sloops(s):
    rng, z = Random(612), s.Z
    pivots = []
    for x, y, angle, length in s.data["sloops"]:
        u = s.az(angle)
        v = s.left(u)
        p = s.pt(x, y, -0.84)
        beam = length * 0.235
        c = p + u * length * 0.46
        top = [
            p + u * length * a + v * beam * b + z * (0.72 + 0.36 * a)
            for a, b in [(0, -0.37), (0.34, -0.5), (0.77, -0.36), (1, 0), (0.77, 0.36), (0.34, 0.5), (0, 0.37)]
        ]
        s.solid([q.lerp(c, 0.23) - z * 1.47 for q in top], top, rng.choice([s.white, s.ivory, s.blue]), s.plaster)
        s.box(c + z * 1.27, length * 0.38, beam * 0.71, 0.82, s.white, u)
        s.box(c + z * 1.5, length * 0.32, beam * 0.74, 0.24, s.glass, u)
        mast = c + u * length * 0.127 + z
        head = mast + z * length * 1.16
        s.rod(mast, head, 0.08, s.chrome, 6, 0.046)
        s.rod(mast + z * 1.61, p + u * 1.1 + z * 2.52, 0.174, rng.choice([s.blue, s.slate, s.teal]), 7)
        for k in [0, 2, 3, 5, 6]:
            s.rod(top[k], head, 0.019, s.steel, 4)
        for a, b in s.ring(top):
            s.rod(a + z * 0.58, b + z * 0.58, 0.025, s.chrome, 4)
            s.rod(a, a + z * 0.58, 0.036, s.chrome, 4)
        pivots.extend([(c.x, -c.y)] * (len(s.verts) - len(pivots)))
    if pivots:
        s.animated_batch("Port Hercule · sloops", "Yachts", pivots)
