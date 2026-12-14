"""Original grid shell study, in the circuit survey frame.

Two continuous collars running from the lower edges up to the pool terraces.
The first four bays of one edge are also the last four of the other, reversed.
"""

from math import cos, sin, pi

# The shared saddle over T13–14. Each wing falls away into two low
# aprons over the quay, lifting again to leave the balconies exposed.
SADDLE = [(104, 244, 21), (105, 250, 37), (106, 279, 43), (107, 310, 38), (108, 319, 20)]
WEST = [
    *SADDLE,
    (87, 317, 14),
    (53, 324, 19),
    (25, 330, 27),
    (-4, 332, 28),
    (-33, 330, 21),
    (-47, 317, 12),
    (-51, 301, 11),
    (-40, 284, 13),
    (-23, 273, 17),
    (1, 259, 19),
    (29, 255, 22),
    (61, 252, 28),
    (85, 249, 23),
]
EAST = [
    *reversed(SADDLE),
    (105, 220, 17),
    (119, 200, 16),
    (134, 196, 12),
    (149, 207, 13),
    (154, 228, 17),
    (162, 258, 24),
    (168, 283, 26),
    (171, 313, 18),
    (167, 334, 11),
    (156, 347, 12),
    (141, 345, 13),
    (127, 337, 17),
    (119, 323, 19),
]
BAY = 8
AROUND = len(WEST) * BAY
UP = 38


def spline(a, b, c, d, t):
    """Uniform Catmull–Rom, pinned on both sides of the common seam."""
    return tuple(
        v + 0.5 * t * (w - u + t * (2 * u - 5 * v + 4 * w - x + t * (-u + 3 * v - 3 * w + x)))
        for u, v, w, x in zip(a, b, c, d)
    )


def point(east, i, j):
    rim = EAST if east else WEST
    i %= AROUND
    k, delta = divmod(i, BAY)
    a, b, c, d = (rim[n % len(rim)] for n in range(k - 1, k + 3))
    if k in (0, 4):
        a = b
    if k in (3, len(rim) - 1):
        d = c
    x, y, z = spline(a, b, c, d, delta / BAY)
    # The easterly tower's long axis is almost at right angles to that
    # of the main wing. Both apertures remain genuinely open.
    angle = 2 * pi * (i - 2 * BAY) / AROUND
    if east:
        dx, dy = -10.2 * cos(angle), -46.1 * sin(angle - 0.11)
        ex, ey, ez = 140 + dx + 0.123 * dy, 271.7 + dy, 52.4
    else:
        dx, dy = 44.9 * cos(angle), 12.4 * sin(angle)
        ex, ey, ez = 23.2 + dx, 291.4 + dy - 0.14 * dx, 49.3
    # Cubic section with an outward bulge at the lower edge and a
    # shallow crown. Tighten the curvature above the glazed bridge.
    t = j / UP
    u = 1 - t
    reach = max(0, min(i - 4 * BAY, AROUND - i))
    fade = min(1.0, reach / (2 * BAY))
    opening = 1 - fade * fade * (3 - 2 * fade)
    blend = t * (t * t + 3 * t * u * (0.1 + 0.68 * opening) - 3 * u * u * (0.23 - 0.49 * opening))
    high = (
        u**3 * z + 3 * t * u * u * min(ez + 1, z + 17 - 6 * opening) + 3 * u * t * t * (ez + 7.4) + t**3 * ez
    )
    return x + (ex - x) * blend, y + (ey - y) * blend, high


def panels():
    """Rhomboids are defined by node indices, with triangular half cells at the rims."""
    for j in range(UP + 1):
        for i in range((j + 1) % 2, AROUND, 2):
            corners = [(i - 1, j), (i, j - 1), (i + 1, j), (i, j + 1)]
            yield [(p % AROUND, q) for p, q in corners if 0 <= q <= UP]
