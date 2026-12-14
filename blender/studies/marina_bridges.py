"""Marina Bay. River crossings, the Helix, Sheares and the approach roads."""

from math import pi, sin, cos, ceil
from bisect import bisect_right

import studio as s
from trackside import footing, fence_uv, Z

IRON = s.mat("Anderson · warm ironwork", "dcdad2", 0.43, 0.27)
SHADE = s.mat("Anderson · riveted flanges", "8b877e", 0.42, 0.38)
SAND = s.mat("Sandstone · fluted piers", "ebe7de", grain=3)
SILL = s.mat("Paving · grey granite", "797d80", grain=4)
SURFACE = s.mat("Expressway · tar seal", "41434b", grain=5)
SPANS = dict(s.data["spans"])


def fencing(v, lo, hi):
    """The posts stop at the bridge deck. They don't extend into the river."""
    r = v.road
    for d in (-1, 1):
        for k in range(lo, hi):
            for a, b, x, y in [(1.04, 3.6, 0.12, 0.12), (3.6, 4.28, 0.12, -0.45)]:
                s.poly(
                    [
                        r.roadside(k, d, x, a),
                        r.roadside(k + 1, d, x, a),
                        r.roadside(k + 1, d, y, b),
                        r.roadside(k, d, y, b),
                    ],
                    r.cloth,
                )
    mesh = s.flush("Mesh fence")
    fence_uv(mesh)
    posts = []
    for d in (-1, 1):
        for k in range(lo, hi, 4):
            p = r.roadside(k, d, 0.18, -0.38)
            a = r.roadside(k, d, 0.18, 3.57)
            b = r.roadside(k, d, -0.38, 4.33)
            posts.append(p)
            s.rod(p, a, 0.076, s.steel, 5)
            s.rod(a, b, 0.064, s.steel, 5)
            s.rod(b, r.roadside(min(hi, k + 4), d, -0.38, 4.33), 0.027, s.steel, 4)
    footing(
        s.flush("River crossings · posts"),
        "bridge fence posts",
        posts,
        layer="river deck",
    )


def road_deck(v, start, end, left, right, thickness, material):
    r = v.road
    for k in range(start, end):
        face = [
            r.at(i, d, -0.22)
            for i, d in [(k, left), (k, right), (k + 1, right), (k + 1, left)]
        ]
        s.solid([p - Z * thickness for p in face], face, material, SILL)
    deck = s.flush("River deck · " + str(start))
    deck["support_layer"] = "river deck"


def anderson(v):
    s.group("03   /   Anderson Bridge · Empress Place")
    r = v.road
    road_deck(v, 2780, 2865, -11.1, 21.6, 1.16, IRON)
    fencing(v, 2783, 2861)
    # Three parallel longitudinal trusses, with a pedestrian arcade
    # on either side and a central arch shared by the two carriageways.
    axis = s.unit(s.line[2856] - s.line[2787])
    right = -s.left(axis)
    origin = s.line[2787]

    def point(t, d, h=0):
        return origin + axis * t + right * d + Z * (h - 0.0049 * t)

    ribs = (-6.56, 6.25, 17.44)

    for x in ribs:
        roots = []

        def upper(k):
            t = k / 20
            return point(1.1 + t * 66.8, x, 1.55 + 4.74 * 4 * t * (1 - t))

        for k in range(20):
            a, b = upper(k), upper(k + 1)
            aa, bb = point(k * 3.34 + 1.1, x), point(k * 3.34 + 4.44, x)
            s.rod(a, b, 0.34, IRON, 6)
            for side in (-1, 1):
                off = right * (side * 0.26)
                s.rod(aa + off, bb + off, 0.19, IRON, 5)
                s.rod(a + off, b + off, 0.122, IRON, 5)
                # Paired diagonals lean towards the middle.
                for j in range(2):
                    w = (
                        a.lerp(b, j * 0.5) if k < 10 else a.lerp(b, (j + 1) * 0.5)
                    ) + off
                    p = (bb if k < 10 else aa) + off + axis * ((j - 0.5) * 0.86)
                    s.rod(p, w, 0.145, IRON, 4)
                    if k in range(7, 13):
                        s.rod(aa + off, b + off, 0.082, SHADE, 4)
                    for u in (0.07, 0.83, 0.94):
                        c = w.lerp(p, u)
                        s.rod(c, c + right * side * 0.18, 0.058, SHADE, 5)
            if k in (0, 19):
                s.poly([aa, bb, b, a], SAND)
            elif not k % 3:
                s.rod(aa, a, 0.135, IRON, 6)
            if x != ribs[1]:
                s.rod(a + Z * 0.245, b + Z * 0.245, 0.037, s.pearl, 5)
        for j in (0, 69):
            p = point(j, x)
            base = p - Z * 0.37
            roots.append(base)
            height = 4.92 if x == ribs[1] else 6.91
            s.box(p + Z * (height / 2 - 0.18), 1.57, 1.68, height + 0.38, SAND, axis)
            for z, sz in [
                (0.36, 2.04),
                (1.18, 1.86),
                (height - 0.3, 1.82),
                (height, 2.28),
                (height + 0.24, 2.02),
            ]:
                s.box(p + Z * z, sz, sz, 0.215, IRON, axis)
            for sign in (-1, 1):
                for i in range(-3, 4):
                    a = p + right * sign * 0.84 + axis * i * 0.18
                    s.rod(a + Z * 1.33, a + Z * (height - 0.54), 0.062, IRON, 6)
            s.rod(p + Z * (height + 0.32), p + Z * (height + 0.83), 0.98, SAND, 4, 0.7)
            s.rod(p + Z * (height + 0.81), p + Z * (height + 1.3), 0.12, s.iron, 7)
            s.rod(
                p + Z * (height + 1.26),
                p + Z * (height + 1.72),
                0.19,
                s.pearl,
                9,
                0.286,
            )
        footing(
            s.flush("Anderson · riveted lattice and stone towers"),
            "Anderson plinths",
            roots,
            layer="river deck",
        )
    for side, x in [(-1, ribs[0]), (1, ribs[2])]:
        for j in range(69):
            p = point(j, x + side * 1.92)
            s.box(p - Z * 0.13, 1.01, 3.18, 0.39, IRON if j % 5 else SILL, axis)
            end = p + right * side * 1.32
            s.rod(end - Z * 0.26, end + Z * 1.17, 0.049, SHADE, 5)
            for h in (0.68, 1.12):
                s.rod(end + Z * h, end + Z * h + axis, 0.046, IRON, 5)
        for j in (0, 69):
            p = point(j, x + side * 3.02)
            s.box(p + Z * 2.28, 1.48, 1.19, 5.08, SAND, axis)
            s.box(p + Z * 5.33, 1.66, 4.86, 1.21, IRON, axis)
            s.box(p + Z * 6.05, 1.85, 5.22, 0.26, IRON, axis)
            for k in range(12):

                def q(n):
                    return point(
                        j,
                        x + side * (1.51 + 1.18 * cos(n * pi / 12)),
                        3.32 + 1.41 * sin(n * pi / 12),
                    )

                s.rod(q(k), q(k + 1), 0.19, SAND, 6)
    s.flush("Anderson · side arcades")
    # Five transverse open-web bows per carriageway. A small lantern
    # hangs from the centre of each, with scroll brackets on both sides.
    for k in (6, 8, 10, 12, 14):
        t = k * 3.34 + 1.1
        h = 1.48 + 4.74 * 4 * (k / 20) * (1 - k / 20)
        for lo, hi in zip(ribs, ribs[1:]):

            def curve(n, radius):
                a = pi * n / 24
                return point(
                    t,
                    (hi + lo) * 0.5 + ((hi - lo) * 0.5 + radius) * cos(a),
                    h + (2.04 + radius) * sin(a),
                )

            for n in range(24):
                for offset in (0, 0.53):
                    s.rod(curve(n, offset), curve(n + 1, offset), 0.088, IRON, 6)
                s.rod(
                    curve(n, (n % 2) * 0.53),
                    curve(n + 1, ((n + 1) % 2) * 0.53),
                    0.042,
                    IRON,
                    4,
                )
            p = curve(12, 0)
            s.rod(p, p - Z * 0.54, 0.047, s.iron, 5)
            s.rod(p - Z * 0.45, p - Z * 0.62, 0.12, s.iron, 8, 0.25)
            s.rod(p - Z * 0.61, p - Z * 0.98, 0.203, s.pearl, 8, 0.131)
            s.rod(p - Z * 0.97, p - Z * 1.1, 0.168, s.iron, 8, 0.057)
            for side in (-1, 1):

                def curl(i):
                    a = pi * 0.12 * i
                    return (
                        p
                        + right * side * (0.28 + 0.21 * cos(a))
                        - Z * (0.24 + 0.21 * sin(a))
                    )

                for j in range(16):
                    s.rod(curl(j), curl(j + 1), 0.024, s.iron, 4)
            s.flush("Anderson · arched lantern bay")
    for k in (2803, 2839):
        a = r.roadside(k, 1, 1.74, 7.1)
        s.rod(a, a - r.right[k] * 2.39, 0.13, IRON)
        v.graphics.panel(
            a - r.right[k] * 1.18 - Z * 0.87, r.right[k], 2.27, 1.73, "computer"
        )
    s.flush("Anderson · suspended signs")


def esplanade(v):
    """Seven shallow arches carry the river straight and its second carriageway."""
    s.group("04   /   Esplanade Drive and the Jubilee Walk")
    r = v.road
    road_deck(v, 2973, 3242, -13.8, 23.7, 1.34, s.concrete)
    fencing(v, 2977, 3236)
    # Public side and pedestrian balustrade, each following the slight bend.
    for k in range(2975, 3241):
        for x in (8.3, 11.66, 15.02, 18.38):
            if k % 8 < 3:
                s.poly(
                    [
                        r.at(k, x, -0.21),
                        r.at(k, x + 0.12, -0.21),
                        r.at(k + 1, x + 0.12, -0.21),
                        r.at(k + 1, x, -0.21),
                    ],
                    s.white,
                )
        for side, edge in ((1, 23.32), (-1, -13.23)):
            s.panel(r.at(k, edge, -0.44), r.at(k + 1, edge, -0.44), 0.73, SAND)
            s.rod(r.at(k, edge, 0.87), r.at(k + 1, edge, 0.87), 0.059, s.pearl)
            if k % 2 == 0:
                s.rod(r.at(k, edge, -0.33), r.at(k, edge, 0.87), 0.055, s.steel, 5)
    feet = []
    for j in range(8):
        k = 2976 + j * 37
        axis = r.right[k]
        for off in (-10.33, 4.6, 20.7):
            head = r.at(k, off, -1.93)
            base = head.copy()
            base.z = v.floor(base) - 0.16
            if base.z >= head.z - 0.44:
                continue
            feet.append(base)
            s.rod(base, head, 1.29, s.concrete, 9, 1.66)
        s.box(r.at(k, 4.91, -1.88), 37.2, 3.77, 1.35, s.concrete, axis)
        if j == 7:
            break
        for i in range(37):

            def underside(m):
                return -1.49 - 1.83 * ((m - 18.5) / 18.5) ** 2

            for offset in (-13.8, 23.63):
                s.poly(
                    [
                        r.at(k + i, offset, -1.46),
                        r.at(k + i, offset, underside(i)),
                        r.at(k + i + 1, offset, underside(i + 1)),
                        r.at(k + i + 1, offset, -1.46),
                    ],
                    IRON,
                )
                s.rod(
                    r.at(k + i, offset, underside(i)),
                    r.at(k + i + 1, offset, underside(i + 1)),
                    0.062,
                    s.gold,
                )
    # Separate the abutments where the earth is already at road height.
    footing(s.flush("Esplanade · steel rails and arches"), "Esplanade piers", feet)


def curve(ids, spacing=4):
    """Join adjacent OSM ways, preserving the direction of the first."""
    path = []
    for i in ids:
        segment = [s.pt(*p) for p in SPANS[abs(i)]]
        if i < 0:
            segment.reverse()
        if path and (path[-1] - segment[0]).length > 0.7:
            raise ValueError(f"Recheck bridge joint at {i}")
        path.extend(segment[1:] if path else segment)
    station = [0.0]
    for a, b in zip(path, path[1:]):
        station.append(station[-1] + (b - a).length)
    n = ceil(station[-1] / spacing)
    result = []
    for k in range(n):
        t = k / n * station[-1]
        j = bisect_right(station, t) - 1
        result.append(
            path[j].lerp(path[j + 1], (t - station[j]) / (station[j + 1] - station[j]))
        )
    return result + [path[-1]]


def along(path, i):
    return s.unit(path[min(len(path) - 1, i + 1)] - path[max(0, i - 1)])


def cross(path, i, x=0, h=0):
    return path[i] + s.left(along(path, i)) * x + Z * h


def beam(path, half, depth, mat, cap):
    for i in range(len(path) - 1):
        top = [
            cross(path, k, a)
            for k, a in [(i, half), (i, -half), (i + 1, -half), (i + 1, half)]
        ]
        s.solid([c - Z * depth for c in top], top, mat, cap)


def pier(v, path, i, width, depth, feet, *, fork=False):
    u = along(path, i)
    p = path[i]
    base = p.copy()
    base.z = v.floor(p) - 0.14
    if (
        not v.road.outside(p, 3.45)
        or v.occupied(p, 2.1)
        or base.z >= p.z - depth - 0.52
    ):
        return False
    if -87 < p.x < 11 and -226 < -p.y < 184:
        return False
    bottom = p - Z * (depth + 0.31)
    feet.append(base)
    if fork:
        mid = base.lerp(bottom, 0.25)
        s.rod(base, mid, 1.68, s.concrete, 7, 1.45)
        for sign in (-1, 1):
            tip = bottom + s.left(u) * (sign * width * 0.31)
            s.rod(mid, tip, 1.37, s.concrete, 8, 0.96)
            s.rod(mid - u * 0.25, tip - u * 0.25, 0.11, SAND, 6)
    else:
        s.rod(base, bottom, 1.02, s.concrete, 8, 1.27)
    s.box(bottom, 3.48, width * 0.89, 1.12, s.concrete, u)
    v.exclude(p, u, 4.6, 4.6)
    return True


def paths(v):
    # Curving Jubilee promenade with a wide viewing bay.
    walk = curve([315739150, 688879268, 688879267], 2)
    back = curve([534684103], 2)
    for j, p in enumerate(walk):
        p.z = 1.49 + 3.62 * sin(pi * j / (len(walk) - 1))
    beam(walk, 3, 0.73, IRON, SAND)
    for path in [walk, back]:
        if path == back:
            for p in path:
                p.z = 1.87
            beam(path, 3.47, 0.93, s.steel, SILL)
        for side in (-1, 1):
            for i in range(len(path) - 1):
                off = side * 2.93
                s.rod(cross(path, i, off), cross(path, i, off, 1.07), 0.046, s.steel, 4)
                for z in (0.33, 1.07):
                    s.rod(
                        cross(path, i, off, z),
                        cross(path, i + 1, off, z),
                        0.042,
                        s.pearl if z > 1 else IRON,
                        4,
                    )
    feet = []
    for j in (len(walk) // 3, 2 * len(walk) // 3):
        pier(v, walk, j, 6, 0.73, feet)
    s.box(walk[len(walk) // 2], 8.6, 6.63, 0.45, IRON, along(walk, len(walk) // 2))
    # Cavenagh Bridge. Cable pairs and the two small iron portals.
    for end in (0, len(back) - 1):
        p = back[end]
        u = along(back, end)
        s.box(p + Z * 6.86, 1, 8.3, 0.6, IRON, u)
        for sign in (-1, 1):
            c = cross(back, end, sign * 3.44)
            b = c.copy()
            b.z = v.floor(b) - 0.13
            feet.append(b)
            s.rod(b, c + Z * 7.72, 0.42, IRON, 7, 0.31)
            s.rod(c + Z * 7.54, c + Z * 8.43, 0.25, s.gold, 5, 0.06)
    for i in range(len(back) - 1):
        for sign in (-1, 1):
            x = sign * 3.43

            def chord(k):
                return cross(
                    back, k, x, 1.86 + 5.66 * (k / (len(back) - 1) * 2 - 1) ** 2
                )

            s.rod(chord(i), chord(i + 1), 0.106, IRON, 6)
            s.rod(chord(i), cross(back, i, x), 0.046, IRON, 5)
    footing(s.flush("Jubilee and Cavenagh · footbridges"), "river walk feet", feet)


def viaduct(v, ids, width, pitch, profile, *, fork=False, lanes=2, thickness=1.75):
    """The slopes belong to the motorway. None may reach through to race level."""
    path = curve(ids)
    # At either inland abutment the approach settles on the local street.
    for i, p in enumerate(path):
        t = i / (len(path) - 1)
        j = min(len(profile) - 1, bisect_right([f for f, z in profile], t))
        a, lo = profile[j - 1]
        b, hi = profile[j]
        p.z = lo + (hi - lo) * (t - a) / (b - a)
        if (lo < 2 or hi < 2) and min(i, len(path) - 1 - i) < 4:
            mix = max(0.0, 1 - min(i, len(path) - 1 - i) / 4)
            p.z += (v.floor(p) + 0.09 - p.z) * mix
    beam(path, width / 2, thickness, s.concrete, SURFACE)
    # Protect the whole elevated deck from mature trees, including the approaches.
    for k in range(len(path) - 1):
        v.frontages.add(
            [
                cross(path, i, d)
                for i, d in (
                    (k, width / 2),
                    (k, -width / 2),
                    (k + 1, -width / 2),
                    (k + 1, width / 2),
                )
            ]
        )
    for k in range(len(path) - 1):
        for side in (-1, 1):
            d = side * (width / 2 - 0.12)
            a = cross(path, k, d)
            b = cross(path, k + 1, d)
            s.panel(a - Z * 0.43, b - Z * 0.43, 1.16, s.concrete)
            s.rod(a + Z * 0.8, b + Z * 0.8, 0.078, s.steel, 4)
            if k % 2 == 0:
                s.box(a + Z * 0.49, 0.13, 0.38, 0.19, s.rooms[0], along(path, k))
        for mark in range(1, lanes):
            if k % 2:
                continue
            x = width * (mark / lanes - 0.5)
            s.poly(
                [
                    cross(path, k, x, 0.02),
                    cross(path, k, x + 0.13, 0.02),
                    cross(path, k + 1, x + 0.13, 0.02),
                    cross(path, k + 1, x, 0.02),
                ],
                SAND,
            )
    feet = []
    for i in range(4, len(path) - 3, pitch):
        if path[i].z < 3.73:
            continue
        for delta in (0, 1, -1, 2, -2, 3, -3):
            if pier(v, path, i + delta, width, thickness, feet, fork=fork):
                break
    if not feet:
        raise ValueError(f"No foundations under {ids}")
    footing(s.flush("Benjamin Sheares · " + str(ids[0])), "viaduct piers", feet)
    # Amber street lamps pick out the successive levels above the white
    # race lights. They are individual luminous faces, not an emissive deck.
    for i in range(3, len(path) - 3, 9):
        u = along(path, i)
        a = cross(path, i, width / 2 - 0.43)
        top = a + Z * 8.33
        tip = top - s.left(u) * 2.25 + Z * 0.34
        s.rod(a, top, 0.105, s.steel, 5, 0.067)
        s.rod(top, tip, 0.064, s.steel, 4)
        s.box(tip, 0.48, 1.19, 0.21, s.lamp, u)
    s.flush("Sheares · streetlights")


def sheares(v):
    s.group("05   /   Benjamin Sheares Bridge and Bayfront")
    viaduct(
        v,
        [
            173767676,
            754786742,
            741164883,
            718881456,
            74722808,
            122067629,
            122067631,
            150396839,
            763519453,
        ],
        11.38,
        12,
        [(0, 0.91), (0.27, 24.35), (0.62, 23.9), (0.78, 20.8), (1, 0.9)],
        fork=True,
        lanes=3,
        thickness=2.42,
    )
    viaduct(
        v,
        [
            121906570,
            763521361,
            765912211,
            763521360,
            39961203,
            122067630,
            122067627,
            74722812,
            718881458,
        ],
        11.26,
        12,
        [(0, 1.05), (0.22, 20.73), (0.4, 23.84), (0.73, 24.34), (1, 0.93)],
        fork=True,
        lanes=3,
        thickness=2.42,
    )
    viaduct(
        v,
        [734706139, 21697558],
        9.62,
        10,
        [(0, 17.68), (0.39, 16.05), (0.74, 13.7), (0.844, 11.83), (1, 0.82)],
    )
    viaduct(v, [99007260], 7.65, 10, [(0, 24.35), (0.28, 18), (0.66, 13.89), (1, 0.77)])
    viaduct(
        v, [121906574], 8.06, 10, [(0, 0.72), (0.25, 14.26), (0.57, 16.19), (1, 24.3)]
    )
    viaduct(
        v,
        [21786033, 39961204, 635253783],
        7.98,
        10,
        [(0, 1.09), (0.14, 13.48), (0.55, 14.7), (0.82, 15.5), (1, 16.7)],
    )
    viaduct(
        v,
        [160588637, 763513331],
        12.1,
        12,
        [(0, 1.2), (0.4, 8.86), (0.57, 9.14), (1, 1.11)],
        lanes=3,
    )
    viaduct(
        v,
        [160588639, 651874715],
        12.1,
        12,
        [(0, 1.22), (0.43, 9.14), (0.6, 8.86), (1, 1.24)],
        lanes=3,
    )


def helix(v):
    path = curve([395120469, 164881537, 687965213, 687965212, 687965211], 0.96)
    last = len(path) - 1
    for i, p in enumerate(path):
        p.z = 1.25 + 5.27 * sin(pi * i / last)
    for end in (0, -1):
        path[end].z = max(0.81, v.floor(path[end]) + 0.26)
    beam(path, 3.2, 0.76, IRON, IRON)
    feet = []
    for i in (0, last):
        p = path[i]
        base = p.copy()
        base.z = v.floor(p) - 0.24
        feet.append(base)
        s.box((base + p) * 0.5, 2.5, 6.48, p.z - base.z, s.concrete, along(path, i))
    for i in range(22, last, 53):
        pier(v, path, i, 6, 0.73, feet)
    footing(s.flush("Helix · river deck"), "Helix piers", feet)

    def chord(i, side):
        angle = side * 2 * pi * i / 39 + pi * (0.52 if side > 0 else -0.24)
        radius = 5.31 if side > 0 else 4.48
        return cross(path, i, cos(angle) * radius, 2.4 + sin(angle) * radius * 0.79)

    for i in range(last):
        for side in (-1, 1):
            a, b = chord(i, side), chord(i + 1, side)
            s.rod(a, b, 0.251 if side > 0 else 0.19, IRON, 7)
            s.rod(a - Z * 0.19, b - Z * 0.19, 0.113, s.ice if side < 0 else s.indigo, 6)
            outer = 3.07 * side
            s.rod(cross(path, i, outer), cross(path, i, outer, 1.22), 0.053, s.steel, 5)
            s.rod(
                cross(path, i, outer, 1.22),
                cross(path, i + 1, outer, 1.22),
                0.064,
                s.pearl,
                5,
            )
        if not i % 4:
            # Short ties stay on the outside of the two metre walk envelope.
            for side in (-1, 1):
                p = chord(i, side)
                sideway = (p - path[i]).dot(s.left(along(path, i)))
                if abs(sideway) > 3.25 or p.z < path[i].z:
                    rail = 3.12 if sideway >= 0 else -3.12
                    s.rod(p, cross(path, i, rail), 0.089, s.chrome, 6)
    for i in (70, 143, 204, 257):
        c = cross(path, i, -5.46)
        for n in range(18):
            u = along(path, i)

            def outer(j):
                a = pi * j / 9
                return c + u * (4.32 * cos(a)) + s.left(u) * (3.05 * sin(a))

            a, b = outer(n), outer(n + 1)
            s.poly([c, a, b], SAND)
            s.rod(a, b, 0.23, IRON)
            s.rod(a, a + Z * 1.22, 0.053, s.steel, 5)
            s.rod(a + Z * 1.22, b + Z * 1.22, 0.081, s.ice)
    s.flush("Helix · counterwound trusses and four viewing bays")
