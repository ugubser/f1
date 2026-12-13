"""Wide runoffs and independent survey paths for a permanent venue."""

from math import ceil
import json

from circuit import floor_at, ground_index
import studio as s
from trackside import Z, Road, Graphics, ground_material, footing


def landscape():
    """Fit roads, fields, planting and stepped water edges to one terrain surface."""
    s.group("01   /   Landscape and access")
    turf = ground_material("Turf · circuit", "89994f", "trackside/sparse_grass_diff_1k.jpg", 0.37, 0.35)
    meadow = ground_material("Turf · short grass", "84994a", "trackside/sparse_grass_diff_1k.jpg", 0.36, 0.38)
    distant = s.mat("Turf · fields", "7b8a57")
    materials = dict(
        forest=s.leaf[4],
        orchard=s.leaf[1],
        farmland=s.mat("Turf · crops", "999859"),
        industrial=s.mat("Works", "888980"),
        grass=meadow,
        meadow=turf,
        carpark=s.mat("Service yard", "817f76"),
        path=s.mat("Access path", "a7a395"),
        street=s.mat("Access road", "565758"),
    )
    earth = s.mesh(
        "Landform",
        [(x, -z, y) for x, z, y in s.data["ground"]],
        s.data["faces"],
        [turf, meadow, distant, *(materials.get(k, meadow) for k in s.data["surfaces"])],
        s.data["field"],
    )
    earth["support_layer"] = "terrain"
    base = ground_index([earth])
    s.sea.name = "Open sea"
    water = s.mat("Water", "294744", 0.2, 0.12, grain=0.64)
    s.box(s.pt(230, -380, -1), 8600, 8200, 0.16, water)
    s.flush("Open water")
    return lambda p: floor_at(base, p.x, p.y)


def envelope(offsets, width):
    """Preserve usable lanes on both surveys, including passing and tyre overhang.

    A sliding maximum protects a wheelbase either side of the sample. Blend the
    boundary to keep the painted edge smooth as the lines cross one another.
    """
    n = len(offsets)
    result = {}
    for d in (-1, 1):
        edge = []
        for i, other in enumerate(offsets):
            extra = max(0, width[i] - 12.24 - abs(other)) * 0.5
            edge.append(6.12 + max(0, d * other) + extra)
        safe = [max(edge[(i + j) % n] for j in range(-5, 6)) for i in range(n)]
        result[d] = [sum(safe[(i + j) % n] for j in range(-5, 6)) / 11 for i in range(n)]
    return result


def survey_variant(variant, names):
    """Drape a second recorded line on the same asphalt, without changing plan coordinates."""
    deck = ground_index([s.bpy.data.objects["Road   •   Racing surface"]])
    points = [[x, round(floor_at(deck, x, -south) + 1.42, 4), south] for x, south in variant["path"]]
    chart = dict(
        path=points,
        pit=[],
        service_bounds=[0, 0],
        service_offsets=[],
        landmarks=[(j, name) for j, name in zip(variant["turns"], names, strict=True)],
    )
    s.scene["survey_variants"] = json.dumps({str(variant["session"]): chart}, separators=(",", ":"))


class Autodrome(Road):
    def __init__(self, widths, walls, floor, directory):
        from trackside import interpolate

        super().__init__({-1: {0: 7}, 1: {0: 7}}, walls, Graphics(directory), floor)
        offsets = s.data.get("variant", {}).get("lateral", [0.0] * s.N)
        self.edge = envelope(offsets, interpolate(widths, s.N))
        for d in (-1, 1):
            for i in range(s.N):
                self.wall[d][i] = max(self.wall[d][i], self.edge[d][i] + 1.75)
        self.blue = s.mat("Runoff paint", "32789a", grain=4)
        self.buff = s.mat("Runoff paint", "d8c671", grain=4)
        self.olive = s.mat("Runoff paint", "5e7649", grain=4)
        self.maroon = s.mat("Runoff paint", "932635", grain=4)

    def signs(self, marks):
        """Single-sided distance boards oriented across the approach, outside the white line."""
        feet = []
        for station, d, label in marks:
            direction = self.right[station]
            point = self.at(station, d * (self.limit(station, d) + 1.68))
            point.z = max(self.floor(point), point.z)
            for x in (-0.4, 0.4):
                p = point + direction * x
                base = p.copy()
                base.z = self.floor(p) - 0.08
                feet.append(base)
                s.rod(base, p + Z * 0.56, 0.035, s.steel, 5)
            center = point + Z * 0.5
            s.box(center, 1.28, 0.11, 0.66, s.white, direction)
            self.graphics.panel(center - s.left(direction) * 0.061, direction, 1.26, 0.65, label)
        footing(s.flush("Distance markers"), "braking board posts", feet)

    def stripes(self, start, stop, d, width, color, gap=0.0, level=0.015):
        for i in range(start, stop):

            def ends(j):
                k = d * (self.limit(j, d) + gap)
                return [self.at(j, k, level), self.at(j, k + width * d, level)]

            s.poly(ends(i)[::d] + ends(i + 1)[::-d], color)

    def link(self, start, stop, d, finish, *, material=None):
        """Painted service-road fork. 'finish' produces a point on the secondary lane."""
        for i in range(start, stop):

            def pair(j):
                p = finish(j)
                q = self.at(j, d * self.limit(j, d), -0.005)
                return [q, p]

            s.poly(pair(i)[::d] + pair(i + 1)[::-d], material or self.pavement)

    def grid(self, front, count, finish=0):
        for j in range(count):
            i = front - j * 8
            offset = 2.75 if j % 2 else -2.75
            self.across(i, offset - 1.32, offset + 1.32, 0.135)
            for d in (-1, 1):
                self.marking(i - 2, i, offset + 1.31 * d, 0.115)
            self.across(i - 1, offset - 0.17, offset + 0.17, 0.12, self.gold)
        for j in (front + 2, finish):
            self.across(j, -self.limit(j, -1), self.limit(j, 1), 0.25)
        l = -self.limit(finish, -1)
        length = self.limit(finish, 1) - l
        pieces = ceil(length / 0.29)
        for j in range(pieces):
            a = l + j * length / pieces
            b = a + length / pieces + 0.002
            s.box(
                self.at(finish, (a + b) * 0.5, 0.027) + s.heading(finish) * 0.30,
                b - a,
                0.27,
                0.01,
                s.black if j % 2 else self.up,
                self.right[finish],
            )
        s.flush("Grid and start line")


def gantry(v, station, tile, side=-1, tip=9, height=6.23, depth=1.78):
    """Over-track advertising on the long single-sided steel cantilevers."""
    r = v.road
    u = r.right[station]
    f = s.left(u)
    root = r.roadside(station, side, 1.48)
    head = root + Z * (height + 1.29)
    width = r.barrier(station, side) + 1.48 + tip
    c = head - u * (side * width * 0.5)
    legs = []
    for d in (-1, 1):
        p = root + f * (d * depth * 0.34)
        p.z = v.floor(p) - 0.13
        legs.append(p)
        q = head + f * (d * depth * 0.34)
        s.rod(p, q + Z * 1.18, 0.28, s.slate, 8)
        s.box(p + Z * 1.13, 0.92, 0.72, 2.32, s.concrete, u)
        s.rod(q - Z * 2.54, q - u * (side * 3.44), 0.17, s.steel, 6)
        for z in (-1.09, 1.09):
            s.rod(q + Z * z, q - u * (side * width) + Z * z, 0.105, s.steel, 6)
        count = ceil(width / 1.62)
        for j in range(count):
            a = q - u * (side * width * j / count)
            b = q - u * (side * width * (j + 1) / count)
            dz = Z * (1.09 if j % 2 else -1.09)
            s.rod(a - dz, b + dz, 0.096, s.steel, 4)
    footing(s.flush(f"Arm {station} · mast and braces"), "sign piers", legs)
    v.exclude(root, u, 2.71, 2.52)
    for d in (-1, 1):
        p = c + f * (depth * 0.5 + 0.05) * d
        s.box(p, width + 0.27, 0.18, 2.76, s.iron, u)
        v.graphics.panel(p + f * (d * 0.1), -u * d, width + 0.21, 2.72, tile, max(1, round(width / 12)))
    s.box(
        c + u * (side * width * 0.5) - f * (depth * 0.5 + 0.01) - Z * (height * 0.5 + 0.56),
        1.73,
        0.18,
        height + 1.66,
        s.iron,
        u,
    )
    v.graphics.panel(
        c + u * (side * width * 0.5) - f * (depth * 0.5 + 0.12) - Z * (height * 0.5 + 0.56),
        u,
        1.73,
        height + 1.65,
        tile,
    )
    s.box(c - Z * 1.27, width + 0.25, depth, 0.23, s.slate, u)
    s.flush(f"Arm {station} · sign faces")


def street_lamps(v, runs, *, height=13.7, twins=False):
    bases = []
    for start, stop, side, interval in runs:
        for i in range(start, stop, interval):
            p = v.road.roadside(i, side, 3.91)
            if v.occupied(p, 0.7):
                continue
            p.z = v.floor(p) - 0.1
            if p.z < -0.74:
                continue
            u = v.road.right[i]
            f = s.left(u)
            bases.append(p)
            top = p + Z * height
            s.rod(p, top, 0.126, s.steel, 6, 0.065)
            s.rod(p, p + Z * 1.28, 0.21, s.slate, 6, 0.184)
            s.box(p + Z * 0.28, 0.59, 0.61, 0.72, s.concrete, u)
            for d in (-1, 1) if twins else (-side,):
                q = top + u * (d * 1.8) + Z * 0.32
                s.rod(top - Z * 0.71, q, 0.046, s.steel, 5)
                s.rod(top, q, 0.047, s.steel, 5)
                s.box(q, 0.93, 0.53, 0.19, s.steel, u)
                s.box(q - Z * 0.095, 0.78, 0.43, 0.052, s.pearl, u)
            for d in (-0.15, 0.15):
                s.rod(top + f * d, top + f * d + Z * 0.74, 0.022, s.steel, 4)
    if bases:
        footing(s.flush("Circuit luminaires"), "lamp posts", bases)


def guard_rail(v, intervals):
    """Galvanized three-course Armco behind the catch fence and openings."""
    bases = []
    for a, b, d in intervals:
        for i in range(a, b, 4):
            p = v.road.roadside(i, d, 0.69)
            q = v.road.roadside(min(i + 4, b), d, 0.69)
            ground = p.copy()
            ground.z = v.floor(p) - 0.096
            bases.append(ground)
            s.rod(ground, p + Z * 1.06, 0.1, s.steel, 5)
            for j in range(3):
                c = p + Z * (0.21 + j * 0.32)
                e = q + Z * (0.21 + j * 0.32)
                s.poly([c - Z * 0.14, e - Z * 0.14, e + Z * 0.14, c + Z * 0.14], s.steel)
                s.rod(c + Z * 0.115, e + Z * 0.115, 0.036, s.chrome, 4)
    if bases:
        footing(s.flush("Service side · guard rail"), "guard posts", bases)
