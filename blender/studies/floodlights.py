"""Shared banks of lamps for permanent night circuits."""

from math import ceil

import studio as s
from clearance import on_runoff
from trackside import Z, footing

WHITE = (0.938, 0.963, 1.0)
SHELL = s.mat("Light visor · aluminium", "adb4c2", 0.28, 0.45)
MOUNT = s.mat("Light mast · galvanized", "969fae", 0.27, 0.47)


class Lighting:
    """Use one soft pool for several neighbouring reflectors in both renderers."""

    def __init__(self):
        self.pools = []

    def pool(self, point, energy, reach, color=WHITE, size=13, watts=None):
        self.pools.extend([point.x, point.z, -point.y, *color, energy, reach])
        light = s.light("Floodlight pool", point, watts or energy * 820, size, color)
        light.data.shape = "DISK"

    def save(self):
        s.scene["lighting_pools"] = self.pools

    def track(self, road, step=23, height=15.6, shift=5.4):
        # Alternate the centres on the two sides. The lateral component
        # gives metal and paint two distinct highlights on a fast straight.
        count = 2 * ceil(s.N / (2 * step))
        for j in range(count):
            k = round(j * s.N / count)
            side = 1 if j % 2 else -1
            self.pool(road.at(k, shift * side, height), 6.88, 46, size=19.1)

    def lane(self, start=48, end=None, step=25):
        pit = s.data["pit"]
        for point in pit[start:end:step]:
            self.pool(s.pt(*point) + Z * 9.4, 4.68, 29.2, (1.0, 0.979, 0.911), size=13.3)


def bank(head, toward, cols=6, rows=1, pitch=0.86):
    """Raked light faces and individual hoods on a crossarm."""
    toward = s.unit(toward)
    u = s.left(toward)
    for i in range(rows):
        p = head + Z * (i * 0.95)
        s.box(p, cols * pitch + 0.26, 0.18, 0.19, MOUNT, u)
        for j in range(cols):
            c = p + u * (pitch * (j - (cols - 1) / 2))
            c += toward * 0.22
            s.box(c, 0.73, 0.37, 0.68, s.iron, u)
            s.box(c + Z * 0.35 + toward * 0.24, 0.81, 0.63, 0.071, SHELL, u)
            led = c + toward * 0.28 - Z * 0.04
            v = (Z * 0.81 + toward * 0.59) * 0.347
            x = u * 0.332
            s.poly([led - x - v, led + x - v, led + x + v, led - x + v], s.tube)
            s.box(c - Z * 0.36, 0.7, 0.3, 0.053, SHELL, u)


def towers(v, runs, *, spacing=35, height=21.6, setback=1.9, paired=False):
    """Follow the fence by its own length so one bend cannot bunch the lights."""
    s.group("10   /   Floodlights" if paired else "08   /   Floodlights")
    r = v.road
    r.floodlight_masts = []
    feet = []
    for start, end, side in runs:
        previous = None
        for k in range(start, end):
            anchor = r.roadside(k, side)
            if previous is not None and (previous - anchor).length < spacing:
                continue
            wall = s.unit(r.roadside(k + 2, side) - r.roadside(k - 2, side))
            p = anchor + wall.cross(Z) * (setback * side)
            if v.occupied(p, 0.96) or on_runoff(r.runoff, p, 0.78):
                continue
            if any((p - q).length < 14 for q in feet):
                continue
            previous = anchor
            p.z = v.floor(p) - 0.13
            feet.append(p)
            h = height + (1.6 if len(feet) % 4 == 0 else 0.0)
            head = p + Z * h
            r.floodlight_masts.append((k % s.N, head))
            u = s.unit(s.line[k] - p)
            s.box(p + Z * 0.48, 1.17, 1.14, 1.17, s.concrete, wall)
            s.rod(p + Z * 0.92, head + Z * 0.32, 0.254, MOUNT, 9, 0.144)
            for z in (2, h - 4.43, h - 1.15):
                s.rod(p + Z * z, p + Z * (z + 0.137), 0.242, s.slate, 8)
            for d in (-1, 1):
                s.rod(head - Z * 1.9, head + s.left(u) * d * 1.84, 0.067, MOUNT, 5)
            s.box(p + wall * 0.38 + Z * 1.49, 0.49, 0.78, 1.08, SHELL, wall)
            if paired:
                # A bank facing into the oncoming field and a second bank
                # aimed along the straight. Their visors overlap in plan.
                for sign in (-1, 1):
                    normal = s.unit(u + sign * wall * 0.55)
                    bank(head + Z * (0.99 if sign > 0 else 0), normal, cols=5)
            else:
                bank(head, u, rows=2 if r.barrier(k, side) > 40 else 1)
            v.exclude(p, wall, 1.5, 1.5)
    obj = s.flush("Musco · perimeter masts")
    footing(obj, "floodlight bases", feet)
    obj["mast_count"] = len(feet)


def approaches(v, pole, bulb):
    feet = []
    for width, road in s.data["boulevards"]:
        length = 0.0
        for a, b in zip(road, road[1:]):
            a, b = s.pt(*a), s.pt(*b)
            axis = s.unit(b - a)
            step = (b - a).length
            if step < 0.05:
                continue
            while length < step:
                p = a + axis * length + s.left(axis) * (0.66 * width + 1.0)
                length += 53
                if v.occupied(p, 1) or not v.road.outside(p, 9):
                    continue
                if any((p - other).xy.length < 16 for other in feet):
                    continue
                p.z = v.floor(p) - 0.17
                feet.append(p)
                top = p + Z * 12.6
                s.rod(p, top, 0.13, pole, 5, 0.071)
                for side in [-1, 1]:
                    head = top + s.left(axis) * side * 2.1 + Z * 0.66
                    s.rod(top, head, 0.075, pole, 5)
                    s.box(head, 0.66, 1.22, 0.29, bulb, axis)
            length -= step
    footing(s.flush("Approach lights"), "highway lights", feet)
