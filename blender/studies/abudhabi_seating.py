"""Five tensile-roof grandstands and the support pits on the second straight."""

from math import pi, sin

import studio as s
from abudhabi_paddock import BONE, CABLE, DARK, IVORY, LIME, SAIL, TINT, flag
from events import curved_stand, palette
from floodlights import bank
from trackside import Z, footing

# Looking along a guide, the upper rows are always to the left. Aisles
# follow radial projections of the bends in the five mapped front edges.
MAIN = [(-147, 2), (197, -47.5)]
NORTH = [
    (-93, -866),
    (-39, -1013),
    (-31, -1029),
    (-16, -1041),
    (3, -1045),
    (19, -1039),
    (31, -1027),
    (37, -1010),
    (65, -850),
]
WEST = [(-343, 245), (-426, 198), (-435, 190), (-438, 178), (-371, 0)]
MARINA = [(-10, 607), (-210, 445)]
SOUTH = [(383, 813), (178, 722)]


def bays(points, pitch):
    result = [points[0]]
    for a, b in zip(points, points[1:]):
        u = s.pt(*b) - s.pt(*a)
        n = max(1, round(u.length / pitch))
        for j in range(1, n + 1):
            result.append((a[0] + u.x * j / n, a[1] - u.y * j / n))
    return result


def canopy(a, b, c, d, height):
    """Dished fabric spanning four corners. Adjacent panels share edge cables."""
    peak = (a + b + c + d) * 0.25 + Z * height
    s.rod(peak - Z * 1.74, peak + Z * 0.72, 0.081, CABLE, 5)
    for p, q in s.ring([a, b, c, d]):
        previous = None
        for k in range(9):
            hem = p.lerp(q, k / 8) - Z * (1.04 * sin(pi * k / 8))
            rib = [peak.lerp(hem, i / 6) - Z * (sin(i * pi / 6) * height * 0.26) for i in range(7)]
            if previous:
                s.poly([peak, previous[1], rib[1]], SAIL)
                for j in range(1, 6):
                    s.poly([previous[j], previous[j + 1], rib[j + 1], rib[j]], SAIL)
                s.rod(previous[-1], hem, 0.082, CABLE, 4)
            else:
                for i, j in zip(rib, rib[1:]):
                    s.rod(i, j, 0.123, BONE, 5)
                s.rod(peak - Z * 1.67, p - Z * 0.31, 0.073, CABLE, 4)
            previous = rib
    s.rod(a - Z * 0.24, b - Z * 0.24, 0.13, BONE, 6)
    s.rod(d - Z * 0.27, c - Z * 0.27, 0.12, CABLE, 5)
    s.flush("Sail roof · frame and membrane")
    return peak


def covered(v, lights, title, path, base, rows, pitch, banner, roof_height, posts):
    guide = bays(path, pitch)
    depth = rows * 0.84 + 1.84
    curved_stand(v, title, guide, base, rows, rise=0.413, break_at=rows // 2, banner=banner)
    points = [s.pt(*p, base) for p in guide]
    axes = [s.unit(b - a) for a, b in zip(points, points[1:])]
    normals = [s.left(u) for u in axes]
    out = [normals[0], *((u + w) / (1 + u.dot(w)) for u, w in zip(normals, normals[1:])), normals[-1]]
    top = 0.413 * rows + 1.4
    for i, (p, w) in enumerate(zip(points, out)):
        root = p + w * (depth + 3.84)
        root.z = v.floor(root) - 0.12
        head = p + w * (depth + 3.84) + Z * roof_height
        tip = p - w * 3.41 + Z * (roof_height + 1.65)
        v.exclude(root, axes[min(i, len(axes) - 1)], 2.14, 2.14)
        s.rod(root, head + Z * 0.47, 0.47, s.concrete, 7, 0.27)
        s.rod(head - Z * 3.42, head.lerp(tip, 0.6) - Z * 0.57, 0.179, CABLE, 6)
        for d in (0, 0.72):
            s.rod(head - Z * d, tip - Z * 0.41 * d, 0.14, BONE, 6)
        for j in range(12):
            a, b = head.lerp(tip, j / 12), head.lerp(tip, (j + 1) / 12)
            s.rod(a - Z * (0.72 if j % 2 else 0), b - Z * (0 if j % 2 else 0.72), 0.043, CABLE, 5)
        footing(s.flush(title + " · raking truss"), "roof piers", [root])
        if i == 0:
            last = (tip, head)
            continue
        u, w = axes[i - 1], normals[i - 1]
        front, rear = last
        last = (tip, head)
        peak = canopy(front, tip, head, rear, 4.81 if title != "Main" else 6.88)
        if i in posts:
            s.rod(peak, peak + Z * 6.7, 0.084, CABLE, 6)
            s.flush(title + " · halyard")
            flag(peak + Z * 6.67, 2.12)
        guest = (rear + head) * 0.5
        width = (head - rear).length
        # Two-storey lounges sit behind the upper concourse. Their front
        # glazing follows the actual chord at the back of the rake.
        shelf = base + top - 0.6
        center = guest.copy()
        center.z = shelf
        v.exclude(center, u, width, 7.94)
        low = min(v.floor(center), base) - 1.41
        for z, h, m in [
            ((low + shelf) * 0.5, shelf - low, LIME),
            (shelf + 1.9, 3.8, TINT),
            (shelf + 3.79, 0.32, BONE),
            (shelf - 0.17, 0.45, BONE),
        ]:
            foot = center.copy()
            foot.z = z
            s.box(foot, width - 0.18, 6.02, h, m, u)
        for j in range(7):
            x = (j - 3) * width / 7
            color = TINT if (j + i) % 4 else s.rooms[1]
            s.box(center + u * x - w * 3.02 + Z * 1.87, width / 7 - 0.16, 0.14, 3.17, color, u)
            s.box(center + u * (x + width / 14) - w * 3.14 + Z * 1.82, 0.106, 0.22, 3.51, BONE, u)
        s.box(center - w * 3.19 + Z * 3.44, width - 0.21, 0.17, 0.097, IVORY, u)
        rail = (tip + front) * 0.5 - Z * 1.02
        bank(rail, -w, 8 if title == "Main" else 6, 1, 0.84)
        s.rod(front, rail, 0.066, CABLE, 5)
        s.rod(tip, rail, 0.066, CABLE, 5)
        s.flush(title + " · upper galleries")
        lights.pool(rail + w * 7.17 - Z * 2.9, 8.06, 38, (1, 0.845, 0.677), size=18)
        if i % 2 == 1:
            lights.pool(peak + Z * 9.38, 10.72, 43, (0.847, 0.91, 1), size=23)


def support(v, lights):
    # The thirty secondary garages are under Marina Grandstand, and
    # face the other starting grid on the straight between T8 and T9.
    p, q = [s.pt(*pt, 1.43) for pt in MARINA]
    u = s.unit(q - p)
    w = s.left(u)
    pitch = 6.87
    for j in range(30):
        k = 25.8 + pitch * (j + 0.5) + 3.42 * sum(j >= a for a in (3, 9, 15, 21, 27))
        c = p + u * k - w * 0.74
        s.box(c + Z * 2.22, pitch - 0.15, 1.15, 6.58, BONE, u)
        s.box(c - w * 0.63 + Z * 2.06, pitch - 0.78, 0.16, 4.34, DARK, u)
        for l in range(10):
            s.box(c - w * 0.77 + Z * (0.18 + l * 0.34), pitch - 0.96, 0.15, 0.301, CABLE, u)
        s.box(c - w * 1.33 + Z * 4.58, pitch - 0.06, 1.73, 0.16, LIME, u)
        if j % 3 == 1:
            s.label(f"{j + 1:02d}", c - w * 0.87 + Z * 3.81, u, 0.59, BONE)
            lights.pool(c - w * 6 + Z * 7, 3.21, 21, (1, 0.711, 0.46), size=10)
    s.flush("Support paddock · thirty bays")
    # Painted bars at each end of the parallel fast lane.
    for j in range(24):
        k = 3192 - 8 * j
        offset = 2.67 if j % 2 else -2.67
        v.road.across(k, offset - 1.29, offset + 1.29, 0.127)
        for d in (-1, 1):
            v.road.marking(k - 2, k, offset + d * 1.27, 0.108)
    for i in range(2995, 3230):
        r = v.road
        for d, t in [(15.6, 0.12), (20.64, 0.12)]:
            if min(r.barrier(i, 1), r.barrier(i + 1, 1)) > d + 0.4:
                s.poly(
                    [
                        r.at(i, d, 0.011),
                        r.at(i, d + t, 0.011),
                        r.at(i + 1, d + t, 0.011),
                        r.at(i + 1, d, 0.011),
                    ],
                    s.white,
                )
    s.flush("Support lane")


def build(v, lights):
    s.group("04   /   Five grandstands")
    v.crowd.seat = palette("Abu Dhabi seating", "e6dfd1 e8e2d5 bdb6aa 28303b")
    covered(v, lights, "Main", MAIN, 3.65, 23, 21.7, "etihad", 18.11, {2, 6, 11, 15})
    covered(v, lights, "North", NORTH, 6.19, 21, 17.3, "tyre", 16.1, {4, 9, 12, 15, 20})
    covered(v, lights, "West", WEST, 5.91, 20, 17.3, "visit", 16.41, {3, 7, 12, 15})
    covered(v, lights, "South", SOUTH, 6.36, 22, 18.2, "depot", 16.95, {1, 11})
    v.crowd.seat = palette("Marina seating", "ee5b25 e54629 a3311f ead9c6")
    v.crowd.rows.clear()
    covered(v, lights, "Marina", MARINA, 7.39, 23, 17.3, "computer", 17.48, {1, 7, 14})
    support(v, lights)
    # Entertain the opposite stand across open infield rather than
    # placing the display between the seats and the racing line.
    for k, d, width, yaw in [
        (432, 1, 13, 0.53),
        (885, 1, 12, 0.44),
        (1340, -1, 10, -0.17),
        (1413, -1, 12, 0.07),
        (1504, -1, 10, 0.1),
        (1584, -1, 11, 0.42),
        (2341, -1, 13, 0.86),
        (2503, -1, 13, 0.27),
        (3036, -1, 13, -0.5),
        (3236, -1, 12, 0.61),
        (3547, -1, 11, -0.14),
        (3623, -1, 12, 0.31),
    ]:
        distance = v.road.barrier(k, d) + 8.6
        p = v.road.at(k, d * distance)
        if v.road.outside(p, 5.54) and not v.occupied(p, 6.9):
            v.screen(k, d, distance, width, yaw)
