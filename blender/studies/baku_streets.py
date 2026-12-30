"""Detail for the old town and bay, in the same Blender coordinates as the survey."""

from math import cos, pi, sin
from random import Random

import studio as s

X, Y, Z = s.X, s.Y, s.Z
TRACERY = s.mat("Aged bronze", "574535", 0.46, 0.38)
SHADOW = s.mat("Deep reveal", "44382f")
LEAD = s.mat("Flashing", "5b6571", 0.41, 0.48)
VENEER = s.mat("Cut travertine", "cdb48c", grain=5)
FLOWERS = [s.mat("Geranium", hue) for hue in ("bf343f", "ffeed5", "e7563f")]
LEAVES = [s.mat("Bay laurel", hue) for hue in ("526636", "414f25", "344426", "758348")]


def window(p, u, w, h, trim, arched, motif):
    """Work in the coordinates of the opening, including the sloping approach to T8."""
    n = -s.left(u)
    if arched:
        radius = w * 0.5
        spring = p + Z * (h - radius)
        for side in (-1, 1):
            b = spring + u * ((radius + 0.125) * side)
            for z, width, depth, height, ink in [
                (-0.17, 0.25, 0.21, 0.15, VENEER),
                (-0.08, 0.29, 0.27, 0.056, TRACERY),
                (0, 0.37, 0.32, 0.12, trim),
            ]:
                s.box(b + Z * z + n * 0.078, width, depth, height, ink, u)
        # Recessed joints between arch stones, with a dropped centre key.
        for k in range(11):
            a, b = pi * (k + 0.019) / 11, pi * (k + 0.981) / 11
            key = k == 5
            ring = [
                spring + (u * cos(angle) + Z * sin(angle)) * (radius + r)
                for angle, r in [
                    (a, 0.004),
                    (a, 0.296 if key else 0.207),
                    (b, 0.296 if key else 0.207),
                    (b, 0.004),
                ]
            ]
            s.solid(
                [q + n * 0.032 for q in ring],
                [q + n * (0.242 if key else 0.147) for q in ring],
                VENEER,
                trim if key or k % 3 else s.ivory,
            )
        # Wood and brass framing the shop windows.
        for side in (-1, 1):
            a = p + u * (side * radius * 0.58) + n * 0.019
            s.panel(a - u * 0.016, a + u * 0.016, h - radius, TRACERY)
            s.box(a + Z * 0.75 + n * 0.046, 0.024, 0.077, 0.33, s.bronze, u)
        s.box(p + n * 0.041 + Z * 0.167, w, 0.088, 0.29, TRACERY, u)
        return
    crown = p + Z * (h + 0.142)
    if motif:
        # Projecting triangular pediments. A shaded inset and a light coping
        # throw actual shadows across the upper portions of the windows.
        a = crown - u * (w * 0.5 + 0.25)
        b = crown + u * (w * 0.5 + 0.25)
        tip = crown + Z * 0.415
        s.poly([a + n * 0.13, b + n * 0.13, tip + n * 0.13], VENEER)
        for foot in (a, b):
            edge = [foot, tip, tip + Z * 0.104, foot + Z * 0.104]
            s.solid(edge, [q + n * 0.34 for q in edge], trim)
    else:
        s.box(crown + Z * 0.097, w + 0.57, 0.52, 0.111, trim, u)
    s.box(crown + n * 0.164 - Z * 0.103, w + 0.444, 0.148, 0.045, SHADOW, u)


def gallery(front, u, width, planter, seed):
    """Braced cast-iron frame and folded flashing at the balcony nose."""
    n = -s.left(u)
    s.box(front + Z * 0.103, width + 0.33, 0.187, 0.038, LEAD, u)
    s.box(front + n * 0.071 + Z * 1.052, width + 0.09, 0.051, 0.034, s.bronze, u)
    for i in range(4):
        p = front + u * ((i - 1.5) * width * 0.25) + n * 0.062 + Z * 0.54
        for a, b in s.ring(
            [p + Z * 0.282, p + u * (width * 0.108), p - Z * 0.282, p - u * (width * 0.108)]
        ):
            s.poly([a - Z * 0.03, b - Z * 0.03, b + Z * 0.03, a + Z * 0.03], TRACERY)
        s.box(p, 0.065, 0.063, 0.083, s.bronze, u)
    for sign in (-1, 1):
        foot = front + u * (sign * width * 0.419) - Z * 0.094
        for j in range(3):
            s.box(
                foot - n * (0.63 + 0.072 * j) - Z * (0.075 + j * 0.15),
                0.217,
                0.68 - j * 0.17,
                0.151,
                VENEER if j % 2 else s.ivory,
                u,
            )
    if not planter:
        return
    rng = Random(seed)
    p = front + Z * 0.74 + n * 0.121
    s.box(p, 1.048, 0.21, 0.215, s.terracotta, u)
    s.box(p + Z * 0.094, 1.075, 0.245, 0.051, VENEER, u)
    for i in range(17):
        top = p + u * rng.uniform(-0.47, 0.47) + n * rng.uniform(-0.08, 0.08) + Z * 0.11
        s.rod(
            top,
            top + n * rng.uniform(-0.09, 0.12) + Z * rng.uniform(0.07, 0.2),
            0.097,
            rng.choice(LEAVES),
            5,
            0.066,
        )
        if i % 2:
            s.rod(top + Z * 0.13, top + Z * 0.22, 0.046, rng.choice(FLOWERS), 5, 0.066)


def lamp(base, u):
    """A cantilever lantern fixed to a pilaster by two brackets."""
    out = -s.left(u)
    hook = base + out * 0.64
    s.box(base, 0.163, 0.16, 0.69, TRACERY, u)
    s.rod(base, hook, 0.045, s.iron, 6)
    s.rod(base - Z * 0.28, hook - out * 0.148, 0.029, s.iron, 5)
    s.rod(hook, hook + Z * 0.14, 0.098, TRACERY, 6, 0.185)
    s.rod(hook + Z * 0.14, hook + Z * 0.57, 0.151, s.white, 6, 0.229)
    for sign in (-1, 1):
        s.rod(
            hook + u * (sign * 0.149) + Z * 0.11,
            hook + u * (sign * 0.232) + Z * 0.59,
            0.019,
            TRACERY,
            5,
        )
    s.rod(hook + Z * 0.57, hook + Z * 0.78, 0.302, s.iron, 6, 0.052)
    s.rod(hook + Z * 0.78, hook + Z * 0.85, 0.052, s.bronze, 6, 0.008)


def gates(venue):
    """Qoşa Qala. Dress both vaults, the public side and the lane through them."""
    s.group("11   /   İçərişəhər · vaulted entrances")
    for x in (-1433.64, -1443.0):
        base = s.pt(x, 435.8, 10.36)
        # The central pair of pointed arches has a projecting parapet. Leave
        # the slots open and put the shadows inside the projecting corbels.
        for j in range(-4, 5):
            a = base + X * (j * 0.487) + Y * 1.39
            for i, reach in enumerate((0.202, 0.312, 0.434, 0.58)):
                p = a + Z * (6.242 + i * 0.204)
                s.box(p, 0.214, 2 * reach, 0.205, VENEER, X)
                s.box(p + Y * reach - Z * 0.088, 0.214, 0.03, 0.031, SHADOW, X)
            if j < 4:
                s.box(a + X * 0.244 - Y * 0.232 + Z * 6.67, 0.26, 0.093, 0.754, SHADOW)
        for i, tint in enumerate((VENEER, s.ivory, s.stone)):
            s.box(base + Y * 1.677 + Z * (7.047 + i * 0.095), 4.98, 0.78 - i * 0.145, 0.098, tint)
        for side in (-1, 1):
            jamb = base + X * side * 2.092
            for j in range(5):
                s.box(jamb + Y * 1.02 + Z * (0.16 + j * 0.36), 0.56, 0.257, 0.345, VENEER)
            # The reverse side of each passage is visible through the arch.
            # Add a short run of paving and a receding inner courtyard wall.
            a = base + X * side * 1.86 - Y * 2.86
            s.box(a + Z * 1.03, 0.18, 3.83, 2.69, s.stone)
            for i in range(3):
                s.box(a - Y * (1.33 * (i - 1)) + Z * 2.18, 0.27, 1.32, 0.26, s.ivory)
            lamp(jamb + Z * 2.14 + Y * 1.12, -X)
        for j in range(9):
            a = base - Y * (2.23 + j * 0.92)
            a.z = max(a.z - 0.245, venue.floor(a) + 0.025)
            s.box(a - Z * 0.141, 3.63, 0.93, 0.31, s.ground)
        # Raised decorative roundel over the key.
        a = base + Y * 1.15 + Z * 5.442
        for radius, depth, ink in [
            (0.363, 0.213, VENEER),
            (0.312, 0.229, s.ivory),
            (0.236, 0.235, TRACERY),
        ]:
            s.rod(a, a + Y * depth, radius, ink, 16)
        for j in range(8):
            direction = X * cos(j * pi / 4) + Z * sin(j * pi / 4)
            s.rod(a + Y * 0.242, a + Y * 0.242 + direction * 0.198, 0.059, s.ivory, 4, 0.012)
    # The traffic signs stand on the forecourt, behind the temporary race wall.
    post = s.pt(-1438.36, 433.38)
    post.z = venue.floor(post)
    s.rod(post - Z * 0.126, post + Z * 2.84, 0.047, s.steel)
    for z, fill in [(1.84, s.white), (2.49, s.azure)]:
        p = post + Z * z
        s.rod(p, p + Y * 0.105, 0.317, s.red, 20)
        s.rod(p + Y * 0.1, p + Y * 0.117, 0.268, fill, 20)
    for side in (-1, 1):
        p = post + Y * 0.121 + Z * 2.49
        d = (X + side * Z) * 0.193
        s.rod(p - d, p + d, 0.024, s.red, 5)
    s.label("20", post + Z * 1.84 + Y * 0.126, -X, 0.304, s.black)
    s.flush("Qoşa Qala · corbels, portals and traffic signs")
    # Small groups watch from the gate. Keep both arches open.
    for x in (-1446.77, -1430.24):
        p = s.pt(x, 433.12)
        p.z = venue.floor(p)
        s.box(p + Z * 0.017, 3.62, 0.94, 0.298, s.ground)
        s.flush("Qoşa Qala · pavement")["support_layer"] = "pavement"
        venue.crowd.row(p + Z * 0.166, -X, 3.46, 0.72, True, "pavement")


def bench(seat, u, out):
    for end in (-1, 1):
        a = seat + u * (end * 0.75)
        for side in (-1, 1):
            p = a + out * (side * 0.244)
            s.box(p + Z * 0.155, 0.115, 0.118, 0.65, s.iron, u)
        s.box(a + Z * 0.433, 0.122, 0.63, 0.094, s.iron, u)
        s.rod(a - out * 0.244 + Z * 0.44, a - out * 0.37 + Z * 0.986, 0.044, s.iron, 5)
    for i in range(4):
        s.box(seat + out * ((i - 1.5) * 0.161) + Z * 0.51, 2.128, 0.14, 0.066, s.cedar, u)
    for i in range(2):
        s.box(
            seat - out * (0.261 + i * 0.04) + Z * (0.707 + i * 0.19),
            2.128,
            0.076,
            0.162,
            s.cedar,
            u,
        )


def landing_spans():
    """The quay and three shore landings have shared survey vertices."""
    coast = {tuple(p): i for i, p in enumerate(s.data["promenade"])}
    for ring in s.data["piers"]:
        join = [coast[tuple(p)] for p in ring if tuple(p) in coast]
        if join:
            yield min(join), max(join)


def on_quay(a, b):
    return a in s.data["promenade"] and b in s.data["promenade"]


def steps(top, first, last):
    """Broad, shallow treads between the raised quay and the boarding deck."""
    a, b = top[first + 1], top[last - 1]
    u = s.unit(b - a)
    out = s.left(u)
    width = (b - a).xy.length
    high = (a + b) / 2
    rise = high.z - 0.57
    count = max(1, round(rise / 0.15))
    for i in range(count):
        p = high + out * (0.41 * i + 0.11) - Z * (i * rise / count)
        s.box(p - Z * 0.138, width, 0.44, 0.267, VENEER, u)
        s.box(p - Z * 0.004 + out * 0.167, width, 0.102, 0.014, s.ivory, u)
    for offset in (-width * 0.47, width * 0.47):
        p = high + u * offset
        q = p + out * (count * 0.41) - Z * rise
        for foot in (p, q):
            s.rod(foot - Z * 0.13, foot + Z * 0.91, 0.053, s.iron, 7)
        s.rod(p + Z * 0.91, q + Z * 0.91, 0.055, s.bronze, 7)


def esplanade(venue):
    """Waterfront furniture follows each tangent of the mapped seawall."""
    s.group("12   /   Dənizkənarı · seafront")
    coast = [s.pt(*pair) for pair in s.data["promenade"]]
    rng = Random(5642)
    access = list(landing_spans())
    for i in range(4, len(coast) - 2, 5):
        if any(a - 1 <= i <= b + 1 for a, b in access):
            continue
        u = s.unit(coast[i + 1] - coast[i - 1])
        inland = -s.left(u)
        a = coast[i] + inland * 4.3
        a.z = venue.floor(a)
        if venue.occupied(a, 1.63):
            continue
        if i % 3:
            bench(a, u, -inland)
            p = a + u * 1.65
            p.z = venue.floor(p)
            s.rod(p - Z * 0.12, p + Z * 0.854, 0.236, s.iron, 8, 0.277)
            s.rod(p + Z * 0.79, p + Z * 0.895, 0.305, s.bronze, 8)
        else:
            # Stepped travertine beds with low salt-tolerant planting.
            s.box(a + Z * 0.111, 6.12, 1.56, 0.662, s.stone, u)
            s.box(a + Z * 0.446, 6.22, 1.66, 0.137, s.ivory, u)
            for k in range(15):
                start = a + u * (0.38 * (k - 7)) + Z * 0.496
                end = start + Z * rng.uniform(0.49, 0.809)
                s.rod(start, end, 0.514, rng.choice(LEAVES), 7, 0.255)
                s.rod(end, end + Z * 0.145, 0.258, rng.choice(FLOWERS), 6, 0.104)
    s.flush("Promenade · seats, planters and litter bins")
    for ring in s.data["piers"]:
        for first, last in s.ring(ring):
            if on_quay(first, last):
                continue
            a, b = s.pt(*first, 0.57), s.pt(*last, 0.57)
            u = s.unit(b - a)
            n = int((a - b).length / 6.5)
            for j in range(n):
                p = a.lerp(b, (j + 0.5) / n)
                # Pairs of cast bollards and the vertical fender below.
                s.box(p + Z * 0.096, 0.84, 0.42, 0.192, s.iron, u)
                for side in (-1, 1):
                    k = p + u * (side * 0.21)
                    s.rod(k, k + Z * 0.564, 0.114, s.iron, 6)
                    s.rod(k + Z * 0.48, k + Z * 0.57, 0.151, s.bronze, 7)
                s.rod(p - Z * 1.8, p - Z * 0.163, 0.26, s.rubber, 9)
    s.flush("Landing stages · bollards and fenders")


def shore_gardens(venue, park):
    """Plant the lawns between the three mapped paths, leaving the paving clear."""
    from mathutils.bvhtree import BVHTree
    from park import conifers, reuse
    from trackside import footing, instance

    coast = [s.pt(*q) for q in s.data["promenade"]]
    ground = s.bpy.data.objects["Landform"]
    index = BVHTree.FromObject(ground, s.bpy.context.evaluated_depsgraph_get())
    # In the exported terrain, park polygons, mapped grass and the
    # uncovered pieces between them all share the short-grass material.
    grass_mat = ground.data.materials[s.data["surfaces"].index("park") + 3]
    lawn = {i for i, mat in enumerate(ground.data.materials) if mat == grass_mat}
    rng = Random(5683)

    def grass(p):
        if s.nearest(p)[1] < 42 or venue.occupied(p, 2.5):
            return False
        q, _, i, _ = index.ray_cast(p + Z * 200, -Z)
        if q is None or ground.data.polygons[i].material_index not in lawn or q.z < -0.4:
            return False
        p.z = q.z - 0.039
        return True

    # Leave openings at the pier heads. Two rows flank a brick walk in
    # front of the mall. Narrow the existing needle clusters into upright
    # crowns and keep every trunk rooted on a checked terrain triangle.
    needles = conifers()
    trees = [needles(i, None, [s.cedar] * 4) for i in (0, 3)]
    shrubs = [park.bush[name] for name in ("shrub_02", "shrub_03")]
    for i in range(2, len(coast) - 4):
        inward = -s.left(s.unit(coast[i + 2] - coast[i - 2]))
        if any(a < i < b for a, b in [(106, 185), (213, 266), (274, 319), (402, 449)]):
            p = coast[i] + inward * 39.5
            if grass(p):
                key = (int(p.x // 10), int(p.y // 10))
                if any(
                    (p - q).xy.length < 2.9
                    for x in (-1, 0, 1)
                    for y in (-1, 0, 1)
                    for q in park.used.get((key[0] + x, key[1] + y), [])
                ):
                    continue
                park.used[key].append(p)
                obj = instance(rng.choice(trees), p, s.az(rng.uniform(0, 2 * pi)), 1.0)
                obj.scale = (0.46, 0.46, rng.uniform(0.59, 0.72))
                obj["motion"] = "Gum"
                footing(obj, "plantings")
        if i % 4 == 1:
            for offset in (22, 54, 81):
                p = coast[i] + inward * (offset + rng.uniform(-4, 4))
                if grass(p):
                    park.plant(p, rng.uniform(9.0, 15.4), minimum=7.1)
        if i % 2 == 0:
            p = coast[i] + inward * 16.9
            if grass(p):
                reuse(rng.choice(shrubs), p, s.az(i * 1.16), rng.uniform(1.46, 2.26))


def jetty():
    """Long Park Bulvar landing. The pier plan includes steps and side berths."""
    row = [s.pt(*p, 0.57) for p in s.data["piers"][0]]
    origin = (row[0] + row[-2]) * 0.5
    nose = (row[9] + row[11]) * 0.5
    u = s.unit(nose - origin)
    v = s.left(u)
    length = (nose - origin).length
    # Support steel below the deck, and a central strip in the paving.
    s.box(origin.lerp(nose, 0.5) + Z * 0.012, length, 0.62, 0.031, s.ivory, u)
    for side in (-1, 1):
        for x in (3.9, 4.45):
            a = origin + v * (x * side)
            s.box(a + u * (length * 0.5) + Z * 0.017, length, 0.142, 0.04, s.steel, u)
        a = origin + v * (6.3 * side)
        s.box(a + u * (length * 0.5) - Z * 0.415, length, 0.41, 0.34, s.iron, u)
    for j in range(6, int(length), 8):
        p = origin + u * j
        s.box(p - Z * 0.66, 17.4, 0.48, 0.259, s.steel, v)
        for x in (-6.3, 0.0, 6.3):
            a = p + v * x
            s.rod(a - Z * 2.61, a - Z * 0.66, 0.418, LEAD, 10)
        if j % 24 == 6:
            for side in (-1, 1):
                lamp_base = p + v * (6.5 * side)
                s.rod(lamp_base, lamp_base + Z * 0.7, 0.173, s.iron, 8, 0.129)
                s.rod(lamp_base, lamp_base + Z * 5.71, 0.106, s.iron, 7, 0.057)
                arm = lamp_base + Z * 5.57 - v * side * 0.753
                s.rod(lamp_base + Z * 5.33, arm, 0.058, s.iron, 5)
                s.box(arm, 0.64, 0.357, 0.152, s.iron, v)
                s.box(arm - Z * 0.099, 0.513, 0.34, 0.12, s.pearl, v)
                bench(lamp_base + u * 3.4, u, -v * side)
    s.flush("Park Bulvar · jetty and open piles")
