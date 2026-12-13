"""Paint, barriers and service buildings for the May 2024 street layout."""

from mathutils import Vector

Z = Vector((0, 0, 1))

# Station ranges read from the qualifying onboard. A missing tile exposes
# the unpainted steel guard rail. Changes happen independently on the two sides.
FACES = [
    (171, "time", "time"),
    (219, "event", "time"),
    (477, "energy", "energy"),
    (534, "event", "energy"),
    (757, "watch", "watch"),
    (889, "city", "city"),
    (1061, "zero", "zero"),
    (1148, "event", "zero"),
    (1295, "event", "event"),
    (1382, "visit", "visit"),
    (1445, "compute", "compute"),
    (1826, None, None),
    (1861, "visit", "visit"),
    (2032, None, "cloud"),
    (2318, "air", "air"),
    (2498, "sea", "sea"),
    (2634, "event", "sea"),
    (2679, "event", "bank"),
    (2727, "watch", "watch"),
    (2819, "bank", "bank"),
    (2940, "tyre", "tyre"),
    (2963, None, "event"),
    (3277, "time", "time"),
]


def panel_name(i, d):
    for end, a, b in FACES:
        if i < end:
            return a if d < 0 else b


def panel(g, i, d, a, b, tile, length=5, height=1.03):
    if not tile:
        return
    if d > 0:
        a, b = b, a
    k = i % length if d < 0 else length - 1 - i % length
    g.quad([a, b, b + Z * height, a + Z * height], tile, k / length, (k + 1) / length)


def median(s, g):
    """Measured paths nearly touch as the fast lane runs beside the grid."""
    start, end = 3244, 203 + s.N

    def half(i):
        p = s.at(i)
        gap = s.pit_tree.find((p.x, p.y, 0))[2]
        return min(5.37, gap * 0.495)

    widths = [half(i) for i in range(start - 3, end + 4)]
    widths = [sum(widths[i : i + 7]) / 7 for i in range(end - start + 1)]
    # Keep the presentation hints inside the divider even through the lap wrap.
    # Approach both ends gradually instead of stepping a car sideways at the nose.
    run = [min(3.95, w - 1.19) for w in widths]
    exit_room = run[-1]
    run.extend(min(3.95, exit_room + k * 0.23) for k in range(1, 14))
    s.scene["divider"] = [float(start), 1.0, *run]
    s.scene["passing_width"] = 3.95
    s.scene["garage_side"] = -1
    s.scene["service_bounds"] = [111, 348]
    s.scene["service_offsets"] = [-2.65, -4.8]

    def base(i, inset=0, z=0):
        return s.at(i, widths[i - start] - inset, z)

    for i in range(start, end):
        p, q = (base(j, 0.024) for j in (i, i + 1))
        s.span(p + Z * 0.36, q + Z * 0.36, 0.155, 1.41, s.steel)
        s.span(p + Z * 1.05, q + Z * 1.05, 0.185, 0.08, s.white)
        a, b = [base(j, 0.118) for j in (i, i + 1)]
        panel(g, i, 1, a, b, "time" if i - s.N < 164 else "event")
        a, b = [base(j, -0.08) for j in (i, i + 1)]
        panel(g, i, -1, a, b, "watch")
        for shift, color in ((0.33, s.white), (-0.35, s.yellow)):
            s.poly([base(j, shift + h, 0.036) for j, h in [(i, 0), (i, 0.11), (i + 1, 0.11), (i + 1, 0)]], color)
        if i % 3 == 0:
            s.rod(p + Z * 0.8, p + Z * 3.36, 0.051, s.iron, 6)
        for z in (1.62, 2.47, 3.32):
            s.rod(p + Z * z, q + Z * z, 0.022, s.steel, 5)
    s.flush("Boulevard Albert Ier · pit divider")


def gantries(s, g):
    # Suspend panels on the racing side of each truss. Portal colours
    # follow the sight lines from Sainte Dévote to the start gantry.
    for i, tile, count in [
        (57, "time", 3),
        (223, "energy", 3),
        (536, "watch", 2),
        (946, "zero", 2),
        (1324, "visit", 2),
        (1923, "cloud", 2),
        (2472, "sea", 3),
        (2767, "bank", 3),
        (3104, "time", 2),
    ]:
        u = s.heading(i)
        across = -s.left(u)
        edge = 5.83
        c = s.at(i, 0, 6.37)
        for d in (-1, 1):
            foot = s.at(i, d * edge)
            if s.pit_tree.find((foot.x, foot.y, 0))[2] < 3.45:
                continue
            s.box(foot + Z * 2.43, 0.74, 0.72, 6.14, s.iron, u)
            for k in range(4):
                s.box(foot + Z * (1.23 + 1.12 * k), 0.8, 0.79, 0.083, s.chrome, u)
        s.box(c, 1.3, 12.34, 1.56, s.iron, u)
        for sign in [-1, 1]:
            g.panel(c - u * sign * 0.66, across * sign, 12.34, 1.55, tile, count)
            s.box(c + Z * sign * 0.803, 1.46, 12.4, 0.07, s.steel, u)
        for k in range(14):
            a = c + across * (k - 6.5) * 0.873
            s.rod(a + Z * 0.77, a + Z * 1.58, 0.038, s.steel, 5)
        s.rod(c + Z * 1.58 - across * 5.67, c + Z * 1.58 + across * 5.67, 0.041, s.steel, 5)
    s.flush("Timing bridges")


def wall(s, g, i, sign):
    tile = panel_name(i, sign)
    if tile:
        a, b = (s.at(j, sign * 5.221, 0.008) for j in (i, i + 1))
        panel(g, i, sign, a, b, tile)
    return tile is not None
