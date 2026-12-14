"""Maroon kerbs, the 2024 gravel revisions and the three painted sectors."""

import studio as s
from trackside import Z, fence_uv, footing

WALL = {int(d): dict(enumerate(m["wall"])) for d, m in s.data["margins"].items()}
GRAVEL = {int(d): m["gravel"] for d, m in s.data["margins"].items()}
WHITE = s.mat("Enamel · chalk", "f4f0ed", grain=7)
WINE = s.mat("Enamel · burgundy", "871337", grain=6)
BERRY = s.mat("Enamel · raspberry", "b20e4d", grain=6)
ORANGE = s.mat("Enamel · tangerine", "f97424", grain=5)
POPPY = s.mat("Enamel · poppy", "ef244b", grain=5)
VIOLET = s.mat("Enamel · ultramarine", "3b37ad", grain=5)
CYAN = s.mat("Enamel · sky", "4496ce", grain=5)
AQUA = s.mat("Enamel · ice", "77cce1", grain=5)
LIME = s.mat("Enamel · lime", "7fc154", grain=5)
GREEN = s.mat("Enamel · jade", "0caf87", grain=5)
INDIGO = s.mat("Enamel · indigo", "181a51", grain=5)
OCHRE = s.mat("Enamel · ochre", "e6c569", grain=5)

# Width follows the filmed white lines, retaining a margin for presentation offsets.
# fmt: off
WIDTH = {0:14.8, 284:14.8, 492:14.55, 654:13.64, 732:12.76, 820:13.2, 945:12.64,
         1115:13.35, 1219:12.81, 1474:12.77, 1652:13.2, 1780:13.1, 1900:12.9,
         2048:12.72, 2184:13.9, 2274:12.83, 2536:13.2, 2692:12.65, 2830:12.44,
         3099:13.45, 3271:12.77, 3529:12.48, 3720:12.7, 4115:12.52, 4392:12.91,
         4661:12.59, 4899:13.65, 5067:14.65, 5192:14.8}
# The nine 2 m gravel additions are distinct from the broad, older beds.
STRIPS = [
    (805,927,-1), (1093,1215,1), (1320,1439,-1), (1738,1817,-1),
    (1898,2044,-1), (3781,3887,-1), (3979,4083,-1), (4174,4297,-1), (4490,4604,1),
]
LOW = [(3177,3275,1), (3560,3700,-1)]
KERBS = [
    (566,701,-1,1.42), (716,811,1,1.29), (962,1023,1,1.39), (997,1114,-1,1.31),
    (1220,1333,1,1.23), (1439,1644,-1,1.48), (1655,1749,1,1.29), (1817,1902,1,1.3),
    (2049,2142,1,1.4), (2141,2213,-1,1.26), (2217,2344,1,1.41), (2402,2527,-1,1.4),
    (2530,2643,1,1.28), (2653,2813,-1,1.38), (2840,2925,1,1.33), (2936,3010,-1,1.42),
    (2987,3091,1,1.36), (3080,3172,-1,1.32), (3370,3487,-1,1.31),
    (3703,3799,1,1.31), (3898,3985,1,1.32), (4097,4189,1,1.28), (4324,4426,1,1.48),
    (4412,4500,-1,1.28), (4604,4761,1,1.42), (4760,4867,-1,1.45),
    (4861,4971,1,1.24), (4979,5112,-1,1.39),
]
BEDS = {
    -1: [(662,938),(1245,1578),(1605,2050),(2455,2845),(2890,3037),(3680,4444),(4798,5192)],
    1: [(956,1350),(2053,2312),(2735,2998),(3080,3628),(4338,4756)],
}
# fmt: on


def colour(k, side):
    if k >= (4929 if side == -1 else 4852) or k < (716 if side == -1 else 662):
        return BERRY
    if k < (2100 if side == -1 else 2051):
        return ORANGE
    if k < (3647 if side == -1 else 3622):
        return VIOLET
    return POPPY


def paint_width(k, side):
    if side == 1 and (k >= 5200 or k <= 413):
        return 2.1
    if side == -1 and (k < 620 or k > 5095):
        return 5.8
    return 4.78


def trap(side, k, _start, _end, edge, far):
    for a, b, d in STRIPS:
        if d == side and a <= k <= b:
            return edge + 1.5, edge + 3.5
    if any(a <= k < b for a, b in BEDS[side]):
        return min(edge + 12.5, far - 4.1), far - 1.8
    return far, far


def kerbs(r):
    """Each lowered strip gets a shallower lip, including the T10 exit."""
    low = [row for row in STRIPS if row[0] != 4490] + LOW
    r.kerbs(KERBS + [(4490, 4604, 1, 1.46)], (WHITE, WINE))
    r.kerbs([(a, b, d, 1.48) for a, b, d in low], (WHITE, WINE), height=0.031)


def weave(r, a, b, side, start, width, palette, pitch=6):
    """Broken interlocking lozenges. Clip each band independently on a taper."""
    for k in range(a, b):
        t = (k // pitch) % 16
        shift = abs(8 - t)
        for j, index in enumerate(palette):
            if index is None:
                continue
            lo = start + width * j
            hi = lo + width + 0.002
            face = []
            for i in (k, k + 1):
                available = r.barrier(i, side) - r.limit(i, side) - 0.18
                for edge in (lo, hi):
                    d = r.limit(i, side) + min(available, edge)
                    face.append(r.at(i, side * d, 0.008))
            if (face[0] - face[1]).length + (face[2] - face[3]).length > 0.05:
                material = index[(shift + j) % len(index)]
                s.poly([face[0], face[1], face[3], face[2]][::side], material)


def carpet(r):
    """Serrated colour blocks between the berry edges of the long front straight."""
    diamond = [BERRY, WHITE, CYAN, INDIGO, AQUA, WHITE, BERRY]
    for k in range(5049, s.N + 626):
        # Eight rows share a stepped motif, mirrored about the centre seam.
        phase = (k - 5049) // 2
        for j in range(8):
            x = abs(j - 3.5)
            u = abs((phase + 7) % 14 - 7) + x
            v = abs((phase + 14) % 14 - 7) + x
            m = diamond[int(u)] if u < 3.8 else diamond[int(v) + 2] if v < 3.8 else CYAN
            if max(u, v) > 9.7:
                m = AQUA

            def edge(i):
                span = min(4.54, r.barrier(i, -1) - r.limit(i, -1) - 0.91)
                return [r.at(i, -r.limit(i, -1) - 0.72 - span * t / 8, 0.009) for t in (j, j + 1)]

            s.poly(edge(k)[::-1] + edge(k + 1), m)
    s.flush("Main straight · blue kilim")


def paint(r):
    left = set()
    right = set()
    for a, b, d in STRIPS:
        (left if d < 0 else right).update(range(a, b))
    for side in [-1, 1]:
        for k in range(s.N):
            if side == 1 and (414 <= k < 548 or 4684 <= k < 4830 or 5060 <= k < 5200):
                continue
            gravel = k in (left if side < 0 else right)
            section = []
            for i in (k, k + 1):
                x, end = r.limit(i, side), r.barrier(i, side) - 0.1
                for w in ((3.5 if gravel else 0), (5.55 if gravel else paint_width(i, side))):
                    section.append(r.at(i, side * min(end, x + w), 0.001))
            if (section[0] - section[1]).length > 0.04:
                s.poly([section[0], section[1], section[3], section[2]][::side], colour(k, side))
    s.flush("Three sectors · painted aprons")
    carpet(r)
    flame = (OCHRE, ORANGE, WHITE, OCHRE, BERRY, POPPY)
    leaf = (WHITE, LIME, GREEN, GREEN, LIME, WHITE)
    cold = (CYAN, VIOLET, INDIGO, CYAN, WHITE, AQUA)
    for a, b, side in [
        (677, 925, -1),
        (987, 1238, 1),
        (1387, 1513, -1),
        (1604, 2023, -1),
        (2110, 2265, 1),
        (2520, 2778, -1),
        (3134, 3465, 1),
        (3706, 4291, -1),
        (4403, 4659, 1),
        (4848, 5065, -1),
    ]:
        # The pattern widens on the outside of the fast right-handers.
        motif = [leaf, cold, flame, cold, leaf] if a < 3660 else [cold, flame, leaf, flame, cold, leaf, flame]
        weave(r, a, b, side, 5.62, 1.56 if a >= 3660 else 1.02, motif, pitch=7)
    s.flush("Lusail · woven colour fields")
    for k in range(2130, 2226, 12):
        r.graphics.quad(
            [
                r.at(i, -(r.limit(i, -1) + w), 0.017)
                for i, w in [(k, 1.59), (k + 12, 1.59), (k + 12, 4.52), (k, 4.52)]
            ],
            "sea",
        )
    chevrons(r)
    r.marking(0, s.N, lambda i: -r.limit(i, -1) + 0.083, 0.167)
    for a, b in [(0, 414), (598, 4684), (4791, s.N)]:
        r.marking(a, b, lambda i: r.limit(i, 1) - 0.083, 0.167)
    for a, b in [(414, 598), (4684, 4791)]:
        r.marking(a, b, lambda i: r.limit(i, 1) - 0.083, 0.167, period=5, paint=3)
    r.marking(4692, 4788, lambda i: 3.25 + (i - 4692) * 0.033, 0.196)
    s.flush("Limit lines and service forks")
    r.grid(229, 20)


def sponsor(k, side):
    for until, left, right in [
        (684, "air", "air"),
        (1020, "auto24", None),
        (1372, "time", "time"),
        (1672, None, "time"),
        (2064, "energy", None),
        (2376, "sea", "sea"),
        (2588, "sea", None),
        (3040, None, "cloud"),
        (3388, "cloud", "energy"),
        (3628, "energy", "energy"),
        (3952, "visitqa", "exchange"),
        (4212, "auto24", None),
        (4700, "tyre", "tyre"),
        (4932, "tyre", None),
        (5200, "city", None),
        (s.N, "air", "air"),
    ]:
        if k < until:
            return left if side == -1 else right


def divider(r):
    """A low vertical wire panel sits between the circuit and the timing desks."""
    for i in range(5200, s.N + 413):
        for low, high in [(1.03, 2.11), (2.11, 2.96)]:
            s.poly(
                [r.roadside(j, 1, 0.063, z) for j, z in [(i, low), (i, high), (i + 1, high), (i + 1, low)]],
                r.cloth,
            )
    fence_uv(s.flush("Mesh fence · pit wall"))
    for i in range(5200, s.N + 413, 3):
        a = r.roadside(i, 1, 0.056, 1.0)
        b = r.roadside(min(s.N + 413, i + 3), 1, 0.056, 1.0)
        s.box(a + Z * 0.98, 0.073, 0.099, 2.06, s.steel, s.heading(i))
        for z in (1.11, 1.95):
            s.rod(a + Z * z, b + Z * z, 0.032, s.steel, 5)
    s.flush("Pit wall · stainless cap and uprights")


def chevrons(r):
    """The raised maroon boards flank the merge, with a white line on each fork."""
    feet = []
    for k, d in [(452, -1), (481, 1), (505, -1), (536, 1), (557, -1), (598, 1)]:
        u = r.right[k]
        forward = s.heading(k)
        # Keep the third row clear of the 150 m marker, with service
        # vehicles passing down the near side of the first two signs.
        p = r.at(k, d * (r.limit(k, d) + (1.76 if d < 0 else 11.68 - (k - 481) * 0.041)), 0.449)
        s.box(p, 1.92, 0.074, 0.82, WINE, u)
        r.graphics.panel(p - forward * 0.058, u, 1.89, 0.77, "air")
        for dx in (-0.54, 0.54):
            base = p + u * dx
            base.z = r.floor(base) - 0.11
            feet.append(base)
            s.rod(base, p + u * dx, 0.039, s.iron, 5)
    footing(s.flush("Trackside · diagonal spillway boards"), "pit exit markers", feet)
    for k in range(414, 598):

        def branch(i):
            a = r.limit(i, 1) + 0.01
            edge = a + 0.64 + 3.4 * (598 - i) / 184.0
            return [r.at(i, a, 0.006), r.at(i, edge, 0.006)]

        if k > 534:
            s.poly(branch(k) + branch(k + 1)[::-1], BERRY if k < 590 else ORANGE)
    r.marking(414, 598, lambda i: r.limit(i, 1) + 0.65 + 3.4 * (598 - i) / 184.0, 0.18)
    r.marking(5200, s.N + 413, lambda i: r.limit(i, 1) + 0.33, 0.11)
    s.flush("Separation line · pit return")
