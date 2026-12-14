"""The fork inside T16, sunken pit exit beneath T1 and climbing T2 access road."""

import autodrome as track
import studio as s
from abudhabi_paint import INK, YAS, WHITE
from trackside import footing

LINING = s.mat("Underpass · glazed tile", "e0dcd3", 0.42)
SEAM = s.mat("Underpass · expansion joints", "63696c", 0.54)
JADE = s.neon("Spectrum · portal", "29e0d2", 1.75)
START, END = 657, 802


def lining(r, lane, side, width, ceiling):
    def edge(i, z, setback=0.0):
        return lane(i, side * (width + setback), z)

    def parapet(j):
        height = max(1.05, ceiling + 0.31 - max(START - j, j - END) * 0.094)
        top = edge(j, height)
        base = edge(j, 0.0, 0.43)
        base.z = r.floor(base) - 0.092
        feet.append(base)
        return top, edge(j, height, 0.43), base

    feet = []
    for i in range(606, 1036):
        if i < START or i >= END:
            a, b = [parapet(j) for j in (i, i + 1)]
            s.poly([a[0], a[1], b[1], b[0]], LINING)
            s.poly([a[1], a[2], b[2], b[1]], SEAM)
            top = a[0], b[0]
        else:
            top = [edge(j, ceiling + 0.29) for j in (i, i + 1)]
        s.poly([edge(i, -0.53), top[0], top[1], edge(i + 1, -0.53)], LINING)
        for lo, hi, mat in [(0.07, 0.19, INK), (0.22, 0.48, YAS), (0.5, 0.55, WHITE)]:
            s.poly(
                [edge(i, lo, -0.028), edge(i, hi, -0.028), edge(i + 1, hi, -0.028), edge(i + 1, lo, -0.028)],
                mat,
            )
        if START <= i < END:
            for lo, hi, mat in [(1.26, 1.31, SEAM), (2.59, 2.64, SEAM), (3.86, 3.92, JADE)]:
                s.poly(
                    [
                        edge(i, lo, -0.032),
                        edge(i, hi, -0.032),
                        edge(i + 1, hi, -0.032),
                        edge(i + 1, lo, -0.032),
                    ],
                    mat,
                )
            if i % 4 == 0:
                s.rod(edge(i, 0.58, -0.01), edge(i, ceiling, -0.01), 0.024, SEAM, 4)
        s.poly(
            [
                lane(i, side * 3.04, -0.016),
                edge(i, -0.02, 0.08),
                edge(i + 1, -0.02, 0.08),
                lane(i + 1, side * 3.04, -0.016),
            ],
            INK,
        )
    footing(s.flush("T1 · open cut and tiled walls"), "retaining walls", feet)


def underpass(r, lane, lights):
    """Concrete tub with a continuous soffit. The return wall follows the change of grade."""
    width = 3.48
    ceiling = 4.77
    for side in (-1, 1):
        lining(r, lane, side, width, ceiling)
    for i in range(START, END):
        for z, mat in [(ceiling, SEAM), (ceiling + 0.28, s.concrete)]:
            s.poly([lane(i, -3.88, z), lane(i, 3.88, z), lane(i + 1, 3.88, z), lane(i + 1, -3.88, z)], mat)
        if i % 4 == 0:
            u = s.unit(lane(i, 1) - lane(i, -1))
            s.box(lane(i, 0, ceiling - 0.055), 7.16, 0.21, 0.16, s.iron, u)
            for side in (-1, 1):
                s.box(lane(i, 2.45 * side, ceiling - 0.16), 1.08, 0.45, 0.08, s.tube, u)
    for i in (START, END):
        u = s.unit(lane(i, 1) - lane(i, -1))
        s.box(lane(i, 0, ceiling + 0.29), 7.86, 0.7, 0.95, s.concrete, u)
        s.box(lane(i, 0, ceiling + 0.15), 7.65, 0.71, 0.16, JADE, u)
        for x in (-3.51, 3.51):
            s.box(lane(i, x, 2.44), 0.62, 0.76, 5.16, INK, u)
            for j in range(5):
                s.box(lane(i, x, 0.45 + 0.87 * j), 0.65, 0.79, 0.46, JADE, u)
    s.flush("T1 · underpass and portal lights")
    for i in range(START + 2, END, 10):
        lights.pool(lane(i, 0, 4.32), 1.7, 7.3, (0.73, 0.88, 1), size=3.07, watts=348)


def build(r, lights):
    lane = track.service_lane(
        r, 208, 623, width=3.12, depth=10.9, taper=34, grade=(222, 1024), markings=(51, 1083)
    )
    track.branches(
        r,
        lane,
        [(4884, 4940, 0, 56), (4940, 5036, 56, 150), (5036, 5080, 150, 172), (5080, 5131, 172, 224)],
        "T16 · right fork",
    )
    track.branches(
        r,
        lane,
        [(686, 733, 1031, 1081), (733, 789, 1081, 1140), (789, 819, 1140, 1172)],
        "T2 · climbing exit",
        side=-1,
    )
    runs = [*range(5131, s.N), *range(319)]
    s.scene["divider"] = [5131.0, 1.0, *[r.barrier(k, 1) - 1.35 for k in runs]]
    prev = None
    for i, k in enumerate(runs):
        j = 225 + round(i * 1.005)
        pair = [r.roadside(k, 1, 0.089, -0.08), lane(j, -3.05, -0.057)]
        if prev:
            s.poly(prev + pair[::-1], r.pavement)
        prev = pair
    s.flush("Timing desks · apron")
    for lo, hi, col in [(-3.01, -1.96, YAS), (2.77, 4.09, YAS), (4.09, 4.25, s.white)]:
        for j in range(264, 587):
            s.poly(
                [lane(j, lo, 0.012), lane(j, hi, 0.012), lane(j + 1, hi, 0.012), lane(j + 1, lo, 0.012)], col
            )
    for j in (238, 591):
        u = s.unit(lane(j, 3) - lane(j, 0))
        s.box(lane(j, 0, 0.029), 6.08, 0.32, 0.016, WHITE, u)
        s.box(lane(j + 1, 0, 0.029), 6.08, 0.32, 0.016, YAS, u)
    s.flush("Pit speed limit")
    underpass(r, lane, lights)
    terrace(r)
    return lane


def terrace(r):
    """Close the exposed side of the upper road over the rising pit exit."""
    bases = []
    for a, b in [(418, 686), (730, 819)]:
        previous = None
        for j in range(a, b + 1):
            edge = r.roadside(j, -1, 0.224, -0.075)
            base = edge.copy()
            base.z = r.floor(edge) - 0.12
            bases.append(base)
            if previous:
                s.poly([*previous, base, edge], s.concrete)
            previous = edge, base
    footing(s.flush("T2 · terrace abutment"), "T2 embankment", bases)
