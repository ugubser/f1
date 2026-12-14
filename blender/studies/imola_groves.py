"""Umbrella pines around Acque Minerali, riverside woodland and the Tosa farms."""

from math import ceil, floor, tau

import park
import studio as s
from artwork import canopy
from clearance import on_runoff
from mathutils.bvhtree import BVHTree
from parco import plane
from trackside import Z


def trees(index, leaf, trunks):
    if index < 5:
        return plane(index, leaf, trunks)
    if index == 5:
        return park.broadleaf(index, leaf, trunks)
    # Stone pines have a high fork with an almost horizontal crown, quite
    # distinct from the narrow poplars on the other side of the Santerno.
    bark = s.mat("Pino domestico · scorza", "504233" if index == 6 else "55453b")
    bend = s.az(index * 2.3) * s.uniform(0.46, 1.12)
    fork = bend + Z * s.uniform(7.22, 8.44)
    s.rod(-Z * 0.21, fork * 0.61, 0.386, bark, 10, 0.272)
    s.rod(fork * 0.6, fork, 0.291, bark, 9, 0.196)
    clusters = []
    for j in range(10):
        u = s.az(index + j * 2.399)
        root = fork * s.uniform(0.71, 0.98)
        lip = fork + u * s.uniform(3.44, 4.88) + Z * s.uniform(2.58, 3.41)
        joint = root.lerp(lip, 0.53) - Z * 0.43
        s.rod(root, joint, 0.136, bark, 6, 0.103)
        s.rod(joint, lip, 0.109, bark, 6, 0.048)
        s.rod(joint, lip + s.left(u) * 1.71 - u * 0.94, 0.072, bark, 5, 0.025)
        clusters.append((lip, s.uniform(0.86, 1.09), u))
        if j % 2 == 0:
            clusters.append((lip - u * 2.84 + Z * 1.22, 1.18, u))
    return park.prototype(canopy(s, f"Pino_{index}", leaf, clusters, thickness=0.62))


class Groves(park.Park):
    def __init__(self, v):
        super().__init__(v, trees)
        pts = [(x, -y, 0) for _, tri in s.data["ponds"] for x, y in tri]
        self.water = BVHTree.FromPolygons(
            pts, [(i, i + 1, i + 2) for i in range(0, len(pts), 3)], all_triangles=True
        )
        self.mixed = self.gums

    def plant(self, p, height, *, minimum=4.9, reserve=4.22):
        if on_runoff(self.water, p, 1.38):
            return None
        return super().plant(p, height, minimum=minimum, setback=reserve)

    def belt(self, start, end, side, offset, gap, height, *, pine=False):
        self.gums = self.mixed[-2:] if pine else self.mixed[:6]
        for i in range(start, end, gap):
            j = round(i + s.uniform(-gap * 0.28, gap * 0.28))
            p = self.road.roadside(j, side, offset + s.uniform(-1.42, 1.72))
            self.plant(p, height * s.uniform(0.84, 1.14))

    def orchard(self, outline):
        """Clip parallel rows to the field boundary, including non-convex fields."""
        pts = [s.pt(*p) for p in outline]
        u = s.unit(max((b - a for a, b in s.ring(pts)), key=lambda d: d.length))
        n = s.left(u)
        ring = [(p.dot(u), p.dot(n)) for p in pts]
        begin, end = min(y for _, y in ring), max(y for _, y in ring)
        for y in range(ceil(begin + 1.5), floor(end), 7):
            xs = sorted(
                x1 + (x2 - x1) * (y - y1) / (y2 - y1)
                for (x1, y1), (x2, y2) in s.ring(ring)
                if (y1 <= y < y2) or (y2 <= y < y1)
            )
            for a, b in zip(xs[::2], xs[1::2], strict=True):
                for x in range(ceil(a + 1.4), floor(b), 6):
                    p = u * x + n * y
                    k, gap = s.nearest(p)
                    if gap <= 266 and not (2140 < k < 2390 and gap < 54):
                        self.plant(p, s.uniform(3.47, 5.82), minimum=4.26)


def build(v):
    s.group("08   /   Pini, pioppi e frutteti")
    wood = Groves(v)
    # Individual lines of pines on the two sides of the steep climb, by the
    # yellow bridge and down the road to Alta. Leave the gaps at the houses.
    for a, b, d, gap, size in (
        (1097, 1191, -1, 11, 16.2),
        (1638, 1726, -1, 12, 14.5),
        (2445, 2568, -1, 12, 15.5),
        (2710, 2893, 1, 13, 18.1),
        (2820, 2898, -1, 14, 17.4),
        (3214, 3430, -1, 11, 17.2),
        (3315, 3512, 1, 14, 16.2),
        (3763, 3940, -1, 12, 16.1),
        (3859, 4047, 1, 14, 14.8),
        (4375, 4463, -1, 18, 14.3),
    ):
        wood.belt(a, b, d, 7.6, gap, size, pine=True)
    for a, b, side, offset, height in (
        (537, 826, -1, 7.2, 16.8),
        (587, 713, 1, 18.4, 15.5),
        (700, 1168, 1, 6.4, 19.4),
        (838, 1000, -1, 11.7, 15.8),
        (1146, 1532, 1, 8.4, 17.76),
        (1488, 1652, -1, 10.92, 16.3),
        (1594, 1832, 1, 6.5, 18.3),
        (1668, 1780, -1, 7.6, 15.3),
        (1830, 1898, 1, 43.1, 16.7),
        (1898, 2137, 1, 29.7, 12.72),
        (1888, 1950, -1, 7.9, 11.3),
        (2042, 2260, -1, 6.76, 15.6),
        (2260, 2493, -1, 10.11, 12.6),
        (2379, 2527, 1, 8.1, 13.73),
        (2573, 2838, -1, 8.34, 17.6),
        (2662, 2869, 1, 10.84, 16.83),
        (2859, 3001, 1, 7.19, 19.8),
        (2998, 3180, -1, 19.53, 19.3),
        (3131, 3344, -1, 9.21, 15.5),
        (3228, 3375, 1, 8.83, 17.81),
        (3438, 3501, 1, 7.26, 14.34),
        (3644, 3878, -1, 6.44, 16.7),
        (3790, 4052, 1, 6.73, 15.95),
        (3830, 3990, -1, 8.34, 15.44),
        (4015, 4189, -1, 7.8, 17.29),
        (4369, 4456, 1, 10.9, 14.11),
        (4552, 4842, -1, 35, 16.43),
    ):
        wood.belt(a, b, side, offset, 7, height)
        if height > 15:
            wood.belt(a, b, side, offset + 8.1, 8, 1.06 * height)
    wood.gums = wood.mixed[:6]
    # Plane trees between the spectator bank and the water, the approach
    # to Tosa, the garden walls on the descent and the return to the pit.
    for a, b, width, count in (
        ((-1157, 762), (-1216, 834), 12, 65),
        ((-1252, 811), (-1088, 925), 19, 104),
        ((-1175, 738), (-1015, 576), 16, 95),
        ((-1187, 619), (-1011, 322), 24, 189),
        ((-585, 670), (-553, 476), 16, 94),
        ((-521, 425), (-551, 404), 18, 24),
        ((-810, 794), (-683, 783), 12, 64),
        ((77, 447), (355, 343), 12, 111),
        ((315, 227), (439, 133), 10, 56),
        ((475, 123), (574, 87), 11, 59),
        ((633, 64), (794, -36), 12, 43),
        ((750, -38), (606, -155), 9, 28),
        ((490, -182), (220, -72), 10, 105),
    ):
        for i in range(count):
            p = s.pt(*a).lerp(s.pt(*b), i / count)
            p += s.az(s.uniform(0, tau)) * s.uniform(0.28, width)
            wood.plant(p, s.uniform(10.77, 17.87))
    for tag, high in (("trees", 17.66), ("woodland", 19.46)):
        for xy in s.data[tag]:
            p = s.pt(*xy)
            k, distance = s.nearest(p)
            if distance > 770 or (k < 530 or k > 4425) and distance < 112 and p.y > 0:
                continue
            if 4150 < k < 4350 and distance < 119:
                # Keep the low houses on the outside of Rivazza visible.
                high_point = 10.85
            else:
                high_point = high
            wood.plant(p, s.uniform(0.53, 1.07) * high_point, minimum=5.31)
    # Densify the woodland between the running track and the mineral springs.
    for x, y, width, depth, count in (
        (-685, 217, 290, 241, 670),
        (-640, 374, 247, 205, 440),
        (-449, 447, 102, 96, 95),
        (-423, 525, 141, 92, 165),
        (-770, 46, 220, 160, 328),
        (-810, 488, 208, 68, 155),
        (-921, 358, 148, 240, 218),
        (-904, 593, 143, 156, 173),
        (-1081, 537, 183, 202, 232),
        (-877, 147, 158, 298, 244),
        (-102, 289, 212, 47, 116),
        (260, 142, 213, 117, 159),
        (420, 49, 179, 144, 149),
        (346, -239, 291, 46, 121),
        (654, -160, 96, 109, 56),
    ):
        for _ in range(count):
            p = s.pt(x + s.uniform(-0.5, 0.5) * width, y + s.uniform(-0.5, 0.5) * depth)
            wood.plant(p, s.uniform(10.21, 19.21), minimum=5.38)
    wood.gums = wood.mixed[2:4]
    for ring in s.data["orchards"]:
        wood.orchard(ring)
    for a, b, side in (
        (691, 907, 1),
        (1040, 1179, 1),
        (1592, 1720, -1),
        (2540, 2810, -1),
        (2677, 2940, 1),
        (3224, 3416, -1),
        (3786, 4053, 1),
        (3857, 3963, -1),
    ):
        wood.undergrowth(a, b, side, 4.31, 5)
    s.bpy.data.orphans_purge(do_recursive=True)
