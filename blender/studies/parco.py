"""Lombardy poplars and mature mixed woods of the Parco di Monza."""

from math import pi
from mathutils.kdtree import KDTree

import studio as s
import park
from trackside import footing, instance

Z = s.Z


def plane(index, leaves, trunks):
    """Old broad-crowned trees overhang the access roads and the cutting."""
    bark = trunks[index % len(trunks)]
    bark.diffuse_color = s.rgb(("686052", "4a443b", "635946", "48443b")[index % 4])
    if index in (0, 4):
        return park.broadleaf(index + 2, leaves, trunks)
    elbow = s.az(0.86 * index) * 0.47 + Z * s.uniform(2.27, 4.13)
    s.rod(-Z * 0.25, elbow, 0.46, bark, 9, 0.29)
    for j in range(5):
        u = s.az(2 * pi * j / 5 + index)
        s.rod(-Z * 0.06 + u * 0.43, elbow * 0.23, 0.19, bark, 4, 0.085)
    clusters = []
    for j in range(8):
        u = s.az(index * 1.23 + j * 2.399)
        d = j / 8
        run = (4.53 - 2.65 * d) * s.uniform(0.85, 1.21)
        lip = elbow + u * run + Z * (2.55 + d * 4.71)
        fork = elbow.lerp(lip, 0.54) - Z * 0.31
        s.rod(elbow, fork, 0.197, bark, 5, 0.121)
        s.rod(fork, lip, 0.123, bark, 5, 0.054)
        s.rod(fork, fork + s.left(u) * (1.12 - 0.63 * d) + Z * 2.18, 0.097, bark, 5, 0.041)
        clusters.append((lip + Z, s.uniform(0.95, 1.23), u))
    clusters.append((elbow + Z * 7.29, 1.24, s.az(index)))
    return park.foliage(index, leaves, clusters)


def brush(leaf):
    trees = []
    for j in range(4):
        with s.local_mesh():
            clusters = []
            for i in range(4):
                u = s.az(j + i * 2.399)
                tip = Z * s.uniform(0.71, 1.52) + u * 0.71
                s.rod(-Z * 0.13, tip, 0.088, s.bark, 5, 0.021)
                clusters.append((tip, s.uniform(0.28, 0.52), u))
            trees.append(park.foliage("copse" + str(j), leaf, clusters))
    return trees


def build(v):
    s.group("07   /   Bosco di Biassono e Serraglio")
    wood = park.Park(v, plane)
    copse = brush(wood.gums[0].materials[-1])
    ring = s.data["oval"]["points"]
    bank = KDTree(len(ring))
    for k, p in enumerate(ring):
        bank.insert(s.pt(*p), k)
    bank.balance()

    def clear(p):
        _, k, r = bank.find((p.x, p.y, 0))
        return r > (22.6 if 438 < k < 530 else 16.24 if 203 < k < 1661 else 6.72)

    # The darkest parts of the lap are the walk to Lesmo and the
    # straight to Ascari. Vary crown height and keep open the two bores.
    for a, b, d, offset, spacing, height in [
        (329, 639, -1, 9.7, 7, 17.9),
        (718, 843, -1, 6.54, 5, 17.1),
        (934, 1060, 1, 13.4, 8, 15.8),
        (1064, 1304, -1, 6.7, 6, 18.7),
        (1054, 1160, 1, 6.14, 6, 16.7),
        (1302, 1892, -1, 7.84, 6, 19.4),
        (1245, 1895, 1, 6.8, 6, 21.3),
        (1880, 2087, -1, 6.7, 5, 21.45),
        (2088, 2154, -1, 15, 8, 16.86),
        (2195, 2486, -1, 6.9, 5, 18.7),
        (2180, 2710, 1, 6.65, 5, 20.46),
        (2452, 2792, -1, 6.85, 5, 17.41),
        (2640, 2940, 1, 6.2, 6, 18.65),
        (2790, 3091, -1, 8.7, 6, 19.8),
        (2940, 3524, 1, 6.12, 5, 20.28),
        (3107, 3525, -1, 6.03, 5, 18.49),
        (3553, 3834, 1, 5.73, 5, 20.1),
        (3551, 3930, -1, 6.2, 5, 19.54),
        (3920, 4116, 1, 11.3, 6, 15.47),
        (4091, 4295, -1, 6.55, 5, 18.91),
        (4299, 4709, -1, 13.5, 8, 21.32),
        (4408, 4801, 1, 10.5, 7, 19.92),
        (4770, 5190, 1, 6.3, 5, 19.47),
        (5093, 5344, -1, 8.92, 5, 18.3),
        (5381, 5760, -1, 17.4, 8, 20.2),
    ]:
        for i in range(a, b, spacing):
            q = v.road.roadside(i, d, offset + s.uniform(-1.98, 4.82))
            if clear(q):
                wood.plant(q, height * s.uniform(0.62, 1.21), minimum=4.43)
            if i % 3 or 2861 < i < 3829:
                q = v.road.roadside(i + 2, d, offset + s.uniform(6, 10))
                if clear(q):
                    wood.plant(q, height * s.uniform(0.75, 1.22))
        for i in range(a, b, 3):
            p = v.road.roadside(i, d, s.uniform(2.73, 5.87))
            if not clear(p) or not v.road.outside(p, 1.44) or v.occupied(p, 1.11):
                continue
            p.z = v.floor(p) - 0.051
            scale = s.uniform(0.76, 2.09) if 2570 <= i < 3800 else s.uniform(0.49, 1.37)
            shrub = instance(s.choice(copse), p, s.az(s.uniform(0, pi * 2)), scale)
            shrub["motion"] = "Gum"
            footing(shrub, "plantings")
    # Larger trees immediately behind the walls shelter the lower road.
    # Leave a gap for the level service passage and both end galleries.
    for side in (-1, 1):
        for k in range(3183, 3811, 7):
            p = v.road.roadside(k, side, s.uniform(8.36, 14.19))
            if clear(p):
                wood.plant(p, s.uniform(22.65, 27.13))
    # Mapped individual trees take priority over the sampled woodland
    # interiors. Maintain relief around the pool and the old banking.
    for source, h in [("trees", 15.5), ("woodland", 17.32)]:
        for coords in s.data[source]:
            p = s.pt(*coords)
            if clear(p):
                wood.plant(p, h * s.uniform(0.71, 1.23), minimum=5.27)
    s.bpy.data.orphans_purge(do_recursive=True)
