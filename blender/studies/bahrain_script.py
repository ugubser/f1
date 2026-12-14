"""Hand-drawn strokes for البحرين (Bahrain) in a 100 by 32 design grid."""

from math import ceil, hypot


def sweep(*control):
    """Quadratic pen path with a variable nib width. Return pairs of edges."""
    total = 0
    for a, b, c in zip(control[::2], control[1::2], control[2::2]):
        steps = ceil(5 * (hypot(b[0] - a[0], b[1] - a[1]) + hypot(c[0] - b[0], c[1] - b[1])))
        for i in range(int(total > 0), steps + 1):
            t = i / steps
            x, y, width = [(1 - t) ** 2 * p + 2 * t * (1 - t) * q + t * t * r for p, q, r in zip(a, b, c)]
            dx, dy, _ = [(1 - t) * (q - p) + t * (r - q) for p, q, r in zip(a, b, c)]
            scale = width / (2 * hypot(dx, dy))
            yield [(x + dy * scale * d, y - dx * scale * d) for d in (-1, 1)]
        total += 1


def lettering():
    # The two tall ascenders, the baseline of the joined letters, and the
    # low bowls of ra and nun. The diamonds are separate from the pen.
    paths = [
        [(94, 5, 0.3), (97, 9, 3.7), (95, 20, 2.8), (95, 23, 2.1), (93, 24, 0.08)],
        [
            (85, 3, 0.16),
            (88, 6, 4.7),
            (87, 16, 3.3),
            (87, 24, 3.3),
            (80, 21, 3.2),
            (77, 20, 4.5),
            (76, 15, 2.2),
        ],
        [(77, 17, 0.6), (74, 23, 3.5), (68, 21, 2.9), (63, 20, 2.7), (65, 15, 1.1)],
        [(57, 10, 0.15), (60, 7, 3.8), (65, 11, 3.6), (69, 14, 3.1), (73, 14, 0.26)],
        [(71, 14, 0.3), (60, 16, 4), (54, 16, 3.1), (43, 17, 3.4), (43, 12, 1)],
        [
            (43, 11, 0.08),
            (42, 13, 4.2),
            (44, 18, 3.7),
            (48, 25, 3),
            (37, 25, 3.4),
            (30, 25, 3.6),
            (27, 20, 0.22),
        ],
        [(30, 10, 0.05), (34, 15, 4.5), (27, 17, 3.1), (23, 18, 2.2), (21, 16, 0.15)],
        [
            (31, 15, 0.35),
            (32, 20, 3.8),
            (21, 24, 3.3),
            (4, 30, 3.7),
            (4, 22, 2.1),
            (4, 19, 1.2),
            (7, 17, 0.16),
        ],
    ]
    for control in paths:
        yield list(sweep(*control))
    for x, y in [(13, 14), (35, 15), (36, 19.4), (70, 27)]:
        yield [[(x, y - 1.72)] * 2, [(x - 2.2, y), (x + 2.2, y)], [(x, y + 1.72)] * 2]


def accents():
    """Small ochre and oxblood flicks in the spaces between the letters."""
    for path in [
        [(2, 10, 0.1), (2, 16, 2.5), (8, 11, 0.06)],
        [(14, 8, 0.16), (21, 12, 2.9), (25, 7, 0.07)],
        [(32, 6, 0.12), (36, 7, 2.35), (38, 4, 0.13)],
        [(49, 12, 0.08), (43, 8, 2.8), (54, 5, 0.06)],
        [(57, 23, 0.21), (53, 26, 2.8), (50, 24, 0.14)],
        [(72, 4, 0.13), (81, 10, 2.9), (81, 6, 0.04)],
        [(92, 27, 0.04), (95, 30, 2.6), (99, 23, 0.07)],
    ]:
        yield list(sweep(*path))
