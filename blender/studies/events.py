"""Grandstands and event structures in metres. Local -Y faces the audience / road."""

from math import ceil, cos, pi, sin

import bpy
import studio as s
from trackside import Z, attribute, instance, footing


def palette(prefix, colors):
    return [s.mat(f"{prefix} {i}", c) for i, c in enumerate(colors.split())]


class Crowd:
    """Build short rows once. Each row shares geometry across the circuit."""

    COUNT = 6
    PITCH = 0.57

    def __init__(self):
        self.shirts = palette("Supporter", "cc2135 ec3c2d 253550 121c2d f68329 168575 577190 f4ece1 2a779c")
        self.skin = palette("Complexion", "583627 815536 b77747 d19568 eac298 d4ab7d")
        self.seat = palette("Bucket", "2663a7 2774bd 4088c4 124a86")
        self.rows = {}

    def spectator(self, x, standing, phase):
        shirt = s.choice(self.shirts + [s.white, s.black, s.navy])
        skin = s.choice(self.skin)
        waist = s.V((x, s.uniform(-0.07, 0.055), 0.9 if standing else 0.5))
        shoulder = waist + s.V((s.uniform(-0.04, 0.04), -0.043, s.uniform(0.42, 0.53)))
        # Tapered torso, articulated thighs and lower legs, neck, cap and peak.
        s.rod(waist - Z * 0.08, shoulder, 0.155, shirt, 6, 0.218)
        hair = s.choice([s.bark, s.black, s.cedar, s.iron])
        head = shoulder + Z * 0.235
        s.rod(shoulder, head, 0.076, skin, 5)
        s.rod(head - Z * 0.108, head + Z * 0.11, 0.093, skin, 7, 0.12)
        s.rod(head + Z * 0.055, head + Z * 0.134, 0.123, hair, 7, 0.089)
        if s.rng.random() < 0.8:
            cap = s.choice([s.white, shirt, s.red, s.black, s.azure])
            s.rod(head + Z * 0.048, head + Z * 0.149, 0.13, cap, 7, 0.089)
            s.box(head + Z * 0.059 - s.Y * 0.111, 0.196, 0.172, 0.021, cap)
        raised = s.choice([-1, 0, 0, 0, 0, 1])
        for d in (-1, 1):
            k = s.X * d
            hip = waist + k * 0.081
            knee = s.V((x + d * 0.092, -0.022 if standing else -0.282, 0.44))
            foot = s.V((x + d * 0.117, -0.033 if standing else -0.32, 0.053))
            s.rod(hip, knee, 0.085, s.slate, 4)
            s.rod(knee, foot, 0.064, s.slate, 4)
            s.box(foot - s.Y * 0.036, 0.122, 0.194, 0.089, s.black)
            joint = shoulder + k * 0.182
            elbow = joint + k * 0.043 - s.Y * 0.065 + Z * (0.2 if d == raised else -0.242)
            hand = elbow - s.Y * 0.15 + Z * (0.251 if d == raised else -0.126)
            s.rod(joint, elbow, 0.065, shirt, 5, 0.055)
            s.rod(elbow, hand, 0.051, skin, 4, 0.038)
            s.rod(hand, hand + Z * 0.062, 0.052, skin, 5)
        return shoulder.z, phase

    def build(self, standing, filled, variant):
        uv, anchors = [], []
        for i in range(self.COUNT):
            x = self.PITCH * (i - 0.5 * (self.COUNT - 1))
            anchors.append(s.V((x, 0, 0)))
            if not standing:
                chair = s.choice(self.seat)
                s.box(s.V((x, 0, 0.365)), 0.49, 0.45, 0.07, chair)
                s.box(s.V((x, 0.213, 0.594)), 0.49, 0.068, 0.49, chair)
                s.box(s.V((x, 0, 0.179)), 0.08, 0.14, 0.36, s.iron)
            uv.extend([(0, 0)] * (len(s.verts) - len(uv)))
            if i == 0 or s.rng.random() < filled:
                shoulder, phase = self.spectator(x, standing, s.uniform(0, 6.28))
                for a, _, z in s.verts[len(uv) :]:
                    # Only hands above their shoulder and away from the head wave.
                    weight = z - shoulder if z > shoulder and abs(x - a) > 0.17 else -min(1, max(0, z - 0.38))
                    uv.append((phase, weight))
        name = "Fans_%s_%s_%s" % ("bank" if standing else "seats", round(filled * 100), variant)
        ob = s.flush(name)
        attribute(ob, uv, "Fans")
        ob.data["footings"] = [c for p in anchors for c in p]
        mesh = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        return mesh

    def row(self, p, u, length, occupancy=0.93, standing=False, layer="seats"):
        width = self.COUNT * self.PITCH
        n = int((length + 0.008) / width)
        for j in range(n):
            k = (standing, occupancy, s.rng.randrange(8))
            if k not in self.rows:
                with s.local_mesh():
                    self.rows[k] = self.build(*k)
            ob = instance(self.rows[k], p + u * (j - (n - 1) * 0.5) * width, u)
            ob["motion"] = "Fans"
            footing(ob, "spectator rows", layer=layer, tolerance=(0.055, 0.15))


def enclosure(stage, c, u, width, depth):
    """Record the actual deck perimeter for offline clearance tests."""
    stage["enclosure"] = [*c, *u, width, depth]
    return stage


class Venue:
    def __init__(self, road):
        self.road = road
        self.graphics = road.graphics
        self.floor = road.floor
        self.crowd = Crowd()
        self.reserve = []
        self.plinth = None

    def exclude(self, c, u, w, d):
        """Keep planting out of oriented building footprints, including the roof edge."""
        self.reserve.append((c, u, s.left(u), w * 0.5, d * 0.5))

    def occupied(self, p, pad=1):
        for c, u, v, w, d in self.reserve:
            delta = p - c
            if abs(delta.dot(u)) < w + pad and abs(delta.dot(v)) < d + pad:
                return True
        return False

    def stand(
        self,
        name,
        station,
        side,
        radius,
        length,
        rows,
        roof="open",
        rise=0.405,
        occupancy=0.93,
        deck=1.64,
        banner=None,
        yaw=0.0,
        footprint=None,
    ):
        c = self.road.at(station, radius * side)
        u = s.heading(station, 10) * -side
        u = u * cos(yaw) + s.left(u) * sin(yaw)
        if footprint is not None:
            c, u = footprint
        v = s.left(u)
        step = 0.84
        depth = step * rows
        self.exclude(c + v * depth * 0.5, u, length + 2.4, depth + 3)
        sections = max(1, round(length / 15))
        bay = length / sections
        top = deck + rows * rise
        feet = []
        for j in range(sections + 1):
            center = c + u * (j * bay - length * 0.5)
            a = center + Z * (deck - 0.27)
            b = center + v * depth + Z * (top - 0.27)
            s.rod(a, b, 0.132, s.iron, 5)
            for frac in (0.03, 0.5, 0.96):
                peak = a.lerp(b, frac)
                p = peak.copy()
                p.z = self.floor(p) - 0.11
                feet.append(p)
                s.rod(p, peak, 0.096, s.steel, 6)
            if j < sections:
                for t in (0, 1):
                    edge = (a, b)[t]
                    s.rod(edge - u * 0.07, edge + u * (bay + 0.07), 0.088, s.steel, 5)
                    far = edge + u * bay
                    s.rod(edge, far - Z * ((deck, top)[t] - 0.27), 0.055, s.steel, 4)
                    s.rod(far, edge - Z * ((deck, top)[t] - 0.27), 0.055, s.steel, 4)
            if j in (0, sections):
                for k in (0, 0.65, 1.22):
                    s.rod(a + Z * k, b + Z * k, 0.052, s.steel, 5)
                for k in range(0, rows + 1, 2):
                    post = a.lerp(b, k / rows)
                    s.rod(post, post + Z * 1.3, 0.045, s.steel, 5)
        # Permanent stands have a solid stepped end wall. Temporary
        # bleachers retain an open undercroft and the same audited piers.
        if self.plinth is not None:
            for j in range(sections):
                start = c + u * (j * bay - length * 0.5 + 0.08)
                end = start + u * (bay - 0.16)
                ring = [start + v * 0.28, end + v * 0.28, end + v * (depth - 0.28), start + v * (depth - 0.28)]
                foundation, cap = [], []
                for k, q in enumerate(ring):
                    height = (deck if k < 2 else top - rise) - 0.44
                    peak = q + Z * height
                    ground = q.copy()
                    ground.z = min(self.floor(q) - 0.21, peak.z - 0.11)
                    foundation.append(ground)
                    cap.append(peak)
                s.solid(foundation, cap, self.plinth)
                # Expansion joints and a continuous low concrete sill.
                s.box((cap[0] + cap[1]) * 0.5 - v * 0.064, bay - 0.2, 0.32, 0.28, s.concrete, u)
                if deck > 4.0:
                    levels = int(deck / 3.0)
                    for level in range(levels):
                        q = (cap[0] + cap[1]) * 0.5 - Z * (level * 2.82 + 1.34)
                        s.box(q - v * 0.07, bay - 0.51, 0.16, 1.46, s.slate, u)
                        for k in range(8):
                            s.box(
                                q - v * 0.17 + u * ((k / 7 - 0.5) * (bay - 0.37)), 0.115, 0.073, 1.55, s.steel, u
                            )
        footing(s.flush(name + " · undercroft"), "stand piers", feet)
        for j in range(rows):
            p = c + v * ((j + 0.5) * step) + Z * (deck + j * rise)
            s.box(p - Z * 0.085, length, step, 0.17, s.iron, u)
            s.box(p - v * 0.396 - Z * rise * 0.5, length, 0.044, rise, s.steel, u)
        enclosure(s.flush(name + " · seating tiers"), c + v * depth * 0.5, u, length, depth)["support_layer"] = (
            "seats"
        )
        for j in range(rows):
            for k in range(sections):
                p = c + v * ((j + 0.5) * step) + Z * (deck + j * rise) + u * ((k + 0.5) * bay - length * 0.5)
                self.crowd.row(p, u, bay - 1.08, occupancy)
        front = c + Z * (deck - 0.38)
        s.box(front, length, 0.16, 0.82, s.navy, u)
        if banner:
            self.graphics.panel(front - v * 0.117, u, length, 0.77, banner, round(length / 5))
        for k in range(sections + 1):
            a = front + u * (k * bay - length * 0.5)
            b = a + v * depth + Z * (rows * rise)
            for i in range(0, rows, 2):
                post = a.lerp(b, i / rows)
                s.rod(post, post + Z * 1.45, 0.032, s.chrome, 4)
            s.rod(a + Z * 1.42, b + Z * 1.42, 0.036, s.steel, 5)
        for h in (0.64, 0.96, 1.38):
            s.box(front + Z * h, length, 0.065, 0.062, s.steel, u)
        if roof != "open":
            high = c + Z * (top + 3.35)
            lip = high + v * (depth * 0.41 if roof == "partial" else -1.16)
            back = high + v * (depth + 0.9) - Z * 0.95
            for j in range(sections + 1):
                off = u * (j * bay - length * 0.5)
                a, b = lip + off, back + off
                # Transfer the load into the rear piers and brace the
                # cantilever. Deck fascia stays visible under the sail.
                leg = c + off + v * (depth * 0.96) + Z * (top - 0.79)
                s.rod(leg, b + Z * 0.52, 0.136, s.steel, 7)
                s.rod(a - Z * 0.21, b - Z * 0.25, 0.114, s.white, 5)
                s.rod(a - Z * 0.65, b - Z * 0.88, 0.068, s.steel, 5)
                for k in range(10):
                    p = a.lerp(b, k / 10)
                    q = a.lerp(b, (k + 1) / 10)
                    s.rod(
                        p - Z * (0.21 if k % 2 else 0.65 + 0.023 * k),
                        q - Z * (0.21 if (k + 1) % 2 else 0.65 + 0.023 * (k + 1)),
                        0.037,
                        s.steel,
                        5,
                    )
                s.rod(b - Z * 3.16, a.lerp(b, 0.53) - Z * 0.19, 0.082, s.steel, 5)
                if j % 2 == 0:
                    s.rod(a, a - Z * (a.z - c.z - deck - max(0, (a - c).dot(v)) * rise / step), 0.068, s.white, 6)
                if j < sections:
                    fabric(a, b, u, bay, 2.35 if roof == "scallop" else 0.16)
                    s.rod(a - Z * 0.28, a + u * bay - Z * 0.28, 0.13, s.white, 6)
                    s.rod(b, b + u * bay, 0.18, s.steel, 6)
                    s.rod(a - Z * 0.83, a + u * bay - Z * 0.83, 0.075, s.iron, 6)
                    spans = ceil(bay / 0.8)
                    for k in range(spans):
                        p = a + u * bay * (k / spans)
                        q = a + u * bay * ((k + 1) / spans)
                        s.rod(
                            p - Z * (0.28 if k % 2 else 0.83),
                            q - Z * (0.83 if k % 2 else 0.28),
                            0.039,
                            s.steel,
                            4,
                        )
                    s.panel(b - Z * 2.28, b - Z * 2.28 + u * bay, 2.35, s.navy)
        # Each flight has a pair of half-steps between the seat platforms.
        for section in range(1, sections):
            base = c + u * (section * bay - length * 0.5)
            for i in range(rows):
                p = base + v * ((i + 0.77) * step) + Z * (deck + i * rise)
                s.box(p + Z * (rise * 0.25), 1.04, step * 0.47, rise * 0.50, s.steel, u)
                s.box(p - v * (step * 0.212) + Z * (rise * 0.50), 0.94, 0.054, 0.031, s.gold, u)
        s.flush(name + " · cover and aisles")
        return c, u, v

    def embankment(self, start, stop, side, rows, setback=3.1, aisle=3.4):
        """Short terraces follow the barrier, leaving access between bays."""
        count = max(1, round((stop - start) / 32))
        step = (stop - start) / count
        for n in range(count):
            i = round(start + (n + 0.5) * step)
            u = s.heading(i, 12)
            normal = -s.left(u) * side
            # A straight bench across a tight bend can cut the barrier at
            # its ends. Project the local guard profile onto the bench normal.
            span = round(step * 0.66)
            radius = max(
                (self.road.roadside(j, side) - s.line[i]).dot(normal) for j in range(i - span, i + span + 1)
            )
            self.lawn(i, side, radius + setback, step - aisle, rows)

    def lawn(self, station, side, setback, length, rows, pitch=0.16):
        # Turf-covered spectator embankment with independent level footings.
        c = self.road.at(station, side * setback)
        u = s.heading(station, 12) * -side
        v = s.left(u)
        self.exclude(c + v * rows * 0.49, u, length, rows)
        for i in range(rows):
            p = c + v * i + Z * (i * pitch)
            s.box(p - Z * (1 + i * pitch * 0.5), length, 1.0, 2 + i * pitch, self.road.grass, u)
        enclosure(s.flush("Grassed spectator bank"), c + v * (rows - 1) * 0.5, u, length, rows)[
            "support_layer"
        ] = "seats"
        for i in range(rows):
            self.crowd.row(c + v * i + Z * (i * pitch), u, length, 0.65, True)

    def hospitality(
        self,
        name,
        station,
        side,
        setback,
        length,
        *,
        levels=2,
        depth=10.0,
        roof=True,
        sign="event",
        yaw=0.0,
        footprint=None,
    ):
        c = self.road.at(station, side * setback)
        u = s.heading(station, 10) * -side
        u = u * cos(yaw) + s.left(u) * sin(yaw)
        if footprint is not None:
            c, u = footprint
        v = s.left(u)
        section = max(1, round(length / 8.5))
        self.exclude(c + v * depth * 0.5, u, length, depth)
        feet = []
        for k in range(section + 1):
            a = c + u * (k / section - 0.5) * length
            for d in (0, depth - 0.12):
                p = a + v * d
                p.z = self.floor(p) - 0.12
                feet.append(p)
                s.rod(p, a + v * d + Z * (3.42 * levels + 1.05), 0.104, s.white, 6)
        footing(s.flush(name + " · columns"), "suite supports", feet)
        for j in range(levels):
            p = c + Z * (1 + j * 3.42)
            s.box(p + v * depth * 0.5 - Z * 0.17, length, depth, 0.34, s.white, u)
        enclosure(s.flush(name + " · floor"), c + v * depth * 0.5, u, length, depth)["support_layer"] = "seats"
        for j in range(levels):
            p = c + Z * (1 + j * 3.42)
            s.flush(name + " · glazing")
            self.crowd.row(p + v * 0.58, u, length - 0.45, 0.65, True)
            s.box(p + v * (depth * 0.5 + 1.5) + Z * 1.6, length - 0.12, depth - 3, 3.2, s.glasses[2], u)
            for k in range(1, section * 3):
                a = p + u * (k / (section * 3) - 0.5) * length
                s.box(a + v * 2.92 + Z * 1.62, 0.084, 0.17, 3.25, s.steel, u)
            s.box(p + Z * 0.93, length, 0.077, 0.092, s.white, u)
            s.box(p + Z * 0.37, length, 0.14, 0.82, s.navy, u)
            self.graphics.panel(p - v * 0.089 + Z * 0.37, u, length, 0.81, sign, max(1, round(length / 5)))
        a = c + Z * (levels * 3.42 + 1)
        s.box(a + v * depth * 0.5, length + 0.44, depth + 0.81, 0.28, s.white, u)
        if roof:
            for k in range(section):
                p = a + u * ((k / section - 0.5) * length) + Z * 0.24
                fabric(p - v * 0.66, p + v * (depth + 0.33), u, length / section, 2.2)
        s.flush(name)
        return c, u, v

    def bridge(
        self, station, label, width=4.5, clearance=5.8, tilt=0, spans=None, *, reverse=None, repeat=None
    ):
        """Box truss and screened pedestrian deck, with a separate face toward traffic."""
        u = self.road.right[station]
        u = u * cos(tilt) + s.left(u) * sin(tilt)
        v = s.left(u)
        c = self.road.at(station, 0, clearance)
        left_span, right_span = spans or (
            self.road.barrier(station, -1) + 2.3,
            self.road.barrier(station, 1) + 2.3,
        )
        length = left_span + right_span
        center = c + u * (right_span - left_span) * 0.5
        s.box(center + Z * 0.23, length, width, 0.46, s.iron, u)
        feet = []
        for off in (-left_span + 0.46, right_span - 0.46):
            for d in (-1, 1):
                p = c + u * off + v * d * width * 0.38
                base = p.copy()
                base.z = self.floor(base) - 0.14
                feet.append(base)
                s.rod(base, p + Z * 0.5, 0.24, s.steel, 7)
                s.box(base + Z * 0.67, 1, 1, 1.6, s.concrete, u)
        footing(s.flush(f"Crossing {station} · deck"), "bridge piers", feet)
        for d in (-1, 1):
            a = c - u * left_span + v * (width * 0.5 - 0.086) * d + Z * 0.42
            for h in (0, 2.42):
                s.rod(a + Z * h, a + Z * h + u * length, 0.112, s.steel, 6)
            n = ceil(length / 1.6)
            for j in range(n):
                s.rod(
                    a + u * (length * j / n) + Z * (2.42 * (j % 2)),
                    a + u * (length * (j + 1) / n) + Z * (2.42 * ((j + 1) % 2)),
                    0.077,
                    s.steel,
                    5,
                )
            p = center + Z * 1.52 + v * (width * 0.5 + 0.04) * d
            s.box(p, length, 0.16, 2.84, s.iron, u)
            tile = reverse if d > 0 and reverse else label
            count = repeat or max(1, round(length / 9))
            self.graphics.panel(p + v * 0.1 * d, -u * d, length, 2.81, tile, count)
        s.flush(f"Crossing {station} · truss")
        return center, u

    def screen(self, station, side, distance, width=10, yaw=0.8):
        p = self.road.at(station, distance * side)
        p.z = self.floor(p) - 0.12
        u = -s.heading(station) * side * cos(yaw) + self.road.right[station] * sin(yaw)
        h = width * 0.56
        s.rod(p, p + Z * 8, 0.31, s.iron, 7)
        s.box(p + Z * 1.1, 3.8, 2.7, 2.3, s.slate, u)
        q = p + Z * (5 + h * 0.5)
        s.box(q, width, 0.57, h, s.black, u)
        self.graphics.panel(q - s.left(u) * 0.31, u, width - 0.3, h - 0.35, "video")
        self.graphics.panel(q + s.left(u) * 0.31, -u, width - 0.3, h - 0.35, "video")
        for d in (-1, 1):
            a = p + u * d * 1.52 + Z * 0.46
            s.rod(a, q + u * d * 3.35 - Z * h * 0.5, 0.135, s.steel, 6)
            s.box(q + u * d * (width * 0.5 - 0.1), 0.196, 0.71, h, s.steel, u)
        self.exclude(p, u, width, 3.8)
        footing(s.flush("Infield TV"), "display footings", [p])

    def tent(self, c, width, depth, u=s.X, height=3):
        v = s.left(u)
        p = c + Z * height
        s.box(c + Z * (height * 0.5 - 0.44), width - 0.22, depth - 0.22, height + 0.84, s.plaster, u)
        s.box(p - Z * 0.11, width, depth, 0.34, s.white, u)
        corners = [
            p + u * (x * width * 0.5) + v * (y * depth * 0.5) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]
        for a, b in s.ring(corners):
            s.poly([a, b, p + Z * min(width, depth) * 0.38], s.white)
        self.exclude(c, u, width, depth)


def hillside(
    v,
    a,
    b,
    d,
    offset,
    rows,
    *,
    gap=3.6,
    length=25,
    rise=0.289,
    roof=None,
    occupancy=0.65,
    name="Spectator bank",
):
    """Lay short level grass benches on a rising or falling hillside."""
    r = v.road
    pieces = max(1, round((b - a) / length))
    for j in range(pieces):
        lo = round(a + (b - a) * j / pieces)
        hi = round(a + (b - a) * (j + 1) / pieces)
        l = r.roadside(lo, d, offset)
        f = r.roadside(hi, d, offset)
        u = s.unit(f - l) * -d
        n = s.left(u)
        width = (f - l).xy.length - gap
        if width < 7.9:
            continue
        # Tangent at the fence, with a separate check for bowed sections.
        c = (l + f) * 0.5
        margin = min((c - r.roadside(i, d)).dot(n) for i in range(lo, hi + 1, 2))
        c += n * max(0, offset - margin)
        v.exclude(c + n * rows * 0.5, u, width + 1, rows + 2)
        high = -100.0
        feet = []
        for i in range(rows):
            q = c + n * (i + 0.5)
            low = []
            for x, y in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
                p = q + u * (width * 0.5 * x) + n * (y * 0.5)
                p.z = v.floor(p) - 0.23
                low.append(p)
            high = max(high + rise, max(p.z for p in low) + 0.51, v.floor(q) + 0.22)
            q.z = high
            top = [s.V((p.x, p.y, high)) for p in low]
            s.solid(low, top, r.grass)
            feet.extend(low)
            v.crowd.row(q, u, width - 1.42, occupancy, True)
        deck = enclosure(s.flush(name), c + n * (rows * 0.5), u, width, rows)
        deck["support_layer"] = "seats"
        footing(deck, "hillstand feet", feet)
        if roof:
            q = c + n * (rows * 0.34) + Z * (high + 3.97 - c.z)
            roof(q, u, width + 2.19, rows * 0.75)


def fabric(front, back, u, width, rise):
    n = 12 if rise > 0.4 else 3
    for j in range(n):

        def point(k, t):
            a = k / n
            return front.lerp(back, t) + u * (a * width) + Z * rise * sin(pi * a) * (0.85 + 0.15 * sin(pi * t))

        for k in range(2):
            s.poly(
                [point(j, k * 0.5), point(j + 1, k * 0.5), point(j + 1, (k + 1) * 0.5), point(j, (k + 1) * 0.5)],
                s.white,
            )
        a = point(j, 0)
        b = point(j + 1, 0)
        s.poly([a - Z * 0.36, b - Z * 0.36, b, a], s.plaster)


def curved_stand(venue, name, guide, level, rows, *, rise=0.405, break_at=10, banner=None):
    """Continuous spectator terraces following a surveyed front curve.

    The guide follows the front with the stand on the left. Adjacent
    sections share a mitre, so the aisles do not open out into wedges.
    """
    path = [s.pt(*xy, level) for xy in guide]
    axes = [s.unit(b - a) for a, b in zip(path, path[1:])]
    normals = [s.left(u) for u in axes]
    across = [normals[0]]
    for a, b in zip(normals, normals[1:]):
        across.append((a + b) / (1 + a.dot(b)))
    across.append(normals[-1])
    depth = rows * 0.84 + 1.84
    top = rows * rise + 1.4
    for j, (a, b, u, n) in enumerate(zip(path, path[1:], axes, normals)):

        def pair(d, h):
            return a + across[j] * d + Z * h, b + across[j + 1] * d + Z * h

        width = (b - a).length
        rear, far = pair(depth, top)
        mid = (a + b) * 0.5 + n * depth * 0.5
        venue.exclude(mid, u, max(width, (far - rear).length) + 1, depth + 2)
        feet = []
        for offset in (0, depth * 0.5, depth):
            for edge in pair(offset, top * offset / depth - 0.19):
                q = edge.copy()
                q.z = venue.floor(q) - 0.106
                feet.append(q)
                s.rod(q, edge, 0.177, s.concrete, 6)
        s.rod(a - Z * 0.23, rear - Z * 0.23, 0.18, s.steel, 6)
        s.rod(b - Z * 0.23, far - Z * 0.23, 0.18, s.steel, 6)
        for left, right in [(a, b), (far, rear)]:
            low = min(venue.floor(left), venue.floor(right)) - 0.4
            s.poly([left, right, s.V((right.x, right.y, low)), s.V((left.x, left.y, low))], s.concrete)
            for h in [0.22, 0.64, 1.1]:
                s.rod(left + Z * h, right + Z * h, 0.033, s.chrome, 5)
            for i in range(8):
                p = left.lerp(right, i / 7)
                s.rod(p, p + Z * 1.1, 0.046, s.steel, 5)
        if banner:
            venue.graphics.panel(
                (a + b) * 0.5 - Z * 0.45 - n * 0.022, u, width, 0.84, banner, max(1, round(width / 5))
            )
        footing(s.flush(name + " · struts"), "stand piers", feet)
        for k in range(rows):
            offset = k * 0.84 + (1.84 if k >= break_at else 0)
            h = k * rise + (1.4 if k >= break_at else 0)
            near_left, near_right = pair(offset, h)
            end_l, end_r = pair(offset + 0.84, h)
            s.poly([near_left, near_right, end_r, end_l], s.steel)
            s.poly([near_left - Z * rise, near_right - Z * rise, near_right, near_left], s.iron)
            if k == break_at:
                l0, r0 = pair(offset - 1.84, h - 1.4)
                s.poly([l0, r0, near_right - Z * 1.4, near_left - Z * 1.4], s.concrete)
                s.poly([near_left - Z * 1.4, near_right - Z * 1.4, near_right, near_left], s.slate)
                s.rod(near_left + Z * 1.05, near_right + Z * 1.05, 0.05, s.steel, 5)
            left, right = pair(offset + 0.42, h)
            venue.crowd.row((left + right) * 0.5, u, (right - left).length - 1.63)
            # White stair nosing and yellow half-step on the radial aisle.
            s.box(left - Z * 0.12, 0.98, 0.82, 0.26, s.white, u)
            s.box(left + n * 0.184 + Z * 0.065, 0.94, 0.41, 0.13, s.concrete, u)
            s.box(left + Z * 0.137, 0.94, 0.055, 0.021, s.gold, u)
        deck = enclosure(s.flush(name + " · rake"), mid, u, width, depth)
        deck["support_layer"] = "seats"
