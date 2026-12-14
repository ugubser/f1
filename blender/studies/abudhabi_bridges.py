"""Grade-separated road and pedestrian links across T8 and the west hotel approach."""

from math import ceil

import studio as s
from abudhabi_paddock import BONE, CABLE, DARK, IVORY, TINT
from trackside import Z, footing


def access(v, lights):
    paths = dict(s.data["spans"])
    # The road and its sidewalk are separate ways on one physical bridge.
    start, end = (s.pt(*paths[133904804][j]) for j in (-2, -1))
    u = s.unit(end - start)
    f = s.left(u)
    c = s.line[2841]
    pivot = start + u * (c - start).dot(u) + f * 1.5 + Z * (c.z + 7.63)
    width, depth = 47.0, 15.76
    mid = pivot + u * 3
    s.box(mid - Z * 0.6, width, depth, 1.2, s.concrete, u)
    s.box(mid + Z * 0.06, width, depth - 0.18, 0.12, DARK, u)
    for y in (-depth / 2 + 0.26, depth / 2 - 0.26):
        p = mid + f * y
        s.box(p + Z * 0.54, width, 0.42, 1.25, s.concrete, u)
        for j in range(29):
            root = p + u * ((j / 28 - 0.5) * width)
            s.rod(root + Z * 1.06, root + Z * 2.04, 0.064, CABLE, 5)
        for h in (1.54, 2.06):
            s.rod(p - u * width * 0.5 + Z * h, p + u * width * 0.5 + Z * h, 0.084, CABLE, 5)
        s.box(p + Z * 0.13, width + 0.4, 0.75, 3.27, BONE, u)
        side = 1 if y > 0 else -1
        v.graphics.panel(p + Z * 0.13 + f * side * 0.41, -u * side, 36.88, 3.06, "city", 1)
        s.rod(
            p + Z * 1.71 + f * side * 0.39 - u * 18, p + Z * 1.71 + f * side * 0.39 + u * 18, 0.088, IVORY, 5
        )
        for j in range(-6, 7):
            p = mid + f * y * 0.61 + u * j * 3
            s.box(p - Z * 1.265, 1.68, 0.38, 0.13, IVORY, u)
    for side in (-1, 1):
        p = mid + u * (side * width * 0.5)
        for j in range(9):
            a, b = j / 9, (j + 1) / 9
            s.poly(
                [
                    p - u * (side * 6.48 * (1 - t) ** 2) + f * y - Z * (1.08 + 4.13 * t * t)
                    for t, y in [(a, -depth * 0.5), (a, depth * 0.5), (b, depth * 0.5), (b, -depth * 0.5)]
                ],
                s.concrete,
            )
        low = p + u * side * 22.72
        low.z = v.floor(low)
        # A solid abutment extends under the sloping approach.
        roof = [q + f * y for q, y in [(p, -7.9), (low, -7.9), (low, 7.9), (p, 7.9)]]
        feet = [s.V((q.x, q.y, v.floor(q) - 0.24)) for q in roof]
        s.solid(feet, roof, s.concrete, DARK)
        for y in (-7.7, 7.7):
            a, b = [q + f * y for q in [p, low]]
            s.poly([a, b, b + Z * 1.23, a + Z * 1.23], BONE)
        v.exclude((p + low) * 0.5, u, 23.5, 16.4)
        footing(s.flush("T8 · West link"), "road bridge abutments", feet)
    lights.pool(c + Z * 5.7, 1.8, 14, (1, 0.93, 0.85), size=6)
    # Marina Walk crosses just ahead of the Media Centre. The bridge
    # has a blue enclosure and projecting white upper and lower chords.
    p, q = (s.pt(*xy) for xy in paths[188732722])
    u = s.unit(q - p)
    f = s.left(u)
    c = (p + q) * 0.5 + Z * (s.line[4696].z + 8.42)
    width = (q - p).length
    s.box(c, width, 5.68, 3.51, TINT, u)
    for h in (-1.8, 1.79):
        s.box(c + Z * h, width + 0.47, 6.31, 0.33, BONE, u)
    n = ceil(width / 2.2)
    for side in (-1, 1):
        a = c + f * side * 2.91
        for j in range(n + 1):
            m = a + u * ((j / n - 0.5) * width)
            s.box(m, 0.13, 0.14, 3.57, CABLE, u)
        s.box(a + f * side * 0.1, width, 0.12, 2.69, DARK, u)
        v.graphics.panel(a + f * side * 0.18, -u * side, width - 0.17, 2.63, "exchange", 3)
        s.rod(a - u * width * 0.5 - Z * 1.6, a + u * width * 0.5 - Z * 1.6, 0.087, IVORY, 5)
        foot = c + u * side * (width / 2 - 1.8)
        foot.z = v.floor(foot) - 0.26
        v.exclude(foot, u, 5.38, 7.71)
        cap = foot.copy()
        cap.z = c.z - 1.6
        s.box((foot + cap) * 0.5, 3.89, 6.17, cap.z - foot.z, s.concrete, u)
        footing(s.flush("Marina Walk · media bridge"), "media bridge piers", [foot])
    lights.pool(c - Z * 2.03, 2.15, 14, (0.73, 0.86, 1), size=10)
