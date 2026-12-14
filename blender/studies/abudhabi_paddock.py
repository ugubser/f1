"""Main garages and race control, team villas, shade structures and Shams Tower."""

from math import pi, sin, tau

import studio as s
from floodlights import bank
from trackside import Z, attribute, footing
from workshop import Pit

BONE = s.mat("Marina · ceramic", "eeeae0", 0.38)
LIME = s.mat("Reef limestone", "d7c1a1", grain=3)
CABLE = s.mat("Marina · galvanized", "b2b5bc", 0.31, 0.47)
SAIL = s.mat("Roof · sailcloth", "f0f0ec", 0.46, 0.0, 0.12)
DARK = s.mat("Marina · shadow", "262731")
GREEN = s.mat("UAE · green", "107340")
TINT = s.mat("Glazing · sea blue", "243e5b", 0.18, 0.53)
AMBER = s.neon("Spectrum · uplight", "f4b371", 1.22)
IVORY = s.neon("Spectrum · edge", "ffebd1", 1.06)
LED = s.neon("Spectrum · ribbon", "80dbfa", 2.24)
U = s.unit(s.pt(-0.9908, 0.135))
V = s.left(U)
BASE = s.pt(-147.58, 44.82)
VILLAS = {
    188732000 + i
    for i in (697, 698, 699, 703, 705, 706, 707, 709, 710, 712, 714, 715, 716, 717, 718, 719, 720, 721)
}
STOPS = [371, 394, 415, 438, 460, 482, 506, 527, 550, 571]


def q(x, y=0.0, z=0.0):
    return BASE - U * x + V * y + Z * z


def block(x, y, z, w, d, h, m):
    s.box(q(x, y, z), w, d, h, m, U)


def flag(top, height, wind=s.unit(s.pt(0.95, 0.28))):
    coords = []
    for j, mat in enumerate((GREEN, s.white, s.black)):
        for i in range(12):
            face = []
            for x, y in [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]:
                a, b = x / 12, y / 3
                sway = 0.19 * sin(8.3 * a + 0.6 * b) * a
                face.append(top + height * (wind * 2 * a + s.left(wind) * sway - Z * (b + 0.084 * a)))
                coords.append((a, b))
            s.poly(face, s.red if i < 3 else mat)
    attribute(s.flush("Emirates · ensign"), coords, "Flags")


def pavilion(c, u, width, depth, rise, mast=True, sail=SAIL):
    """Cable-supported fabric with a dipped hem and radially cut gores."""
    w = s.left(u)
    peak = c + Z * rise + w * (depth * 0.053)

    def point(x, y, r):
        a = c + u * (x * width * 0.5) + w * (y * depth * 0.5)
        sag = 0.83 * (1 - x * x) + 0.42 * (1 - y * y)
        return peak.lerp(a, r) - Z * (sag * r + sin(r * pi) * rise * 0.232)

    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for (x, y), (a, b) in s.ring(corners):
        last = None
        for i in range(9):
            line = [point(x + (a - x) * i / 8, y + (b - y) * i / 8, k / 6) for k in range(7)]
            if last:
                s.poly([peak, last[1], line[1]], sail)
                for j in range(1, 6):
                    s.poly([last[j], last[j + 1], line[j + 1], line[j]], sail)
                s.rod(last[-1], line[-1], 0.086, CABLE, 4)
            if i == 0:
                for p, t in zip(line, line[1:]):
                    s.rod(p, t, 0.105, CABLE, 5)
                s.rod(line[-1] - Z * 0.42, peak - Z * 0.21, 0.061, CABLE, 4)
            last = line
    if mast:
        s.rod(peak - Z * (rise + 1.1), peak + Z * 0.73, 0.111, CABLE, 6)
        s.rod(peak + Z * 0.72, peak + Z * 0.96, 0.091, IVORY, 5)
    s.flush("Cable roofs · catenary edges")


def garage_row(v, lane, pit):
    # FIA 2024 drawing. Four inspection doors, 3 per constructor,
    # the central passage, then FOM, Apex and VIP access. Fit the
    # centres to the dwell positions to remove the map's slight skew.
    centers = [stop - 277.23 for stop in STOPS]
    for team, (k, j) in enumerate(zip(centers, STOPS)):
        h = lane(j, 0).z - 0.017
        pit.garage(team, q(k, 0, h), U, width=20.57, reach=5.45, doors=3)
        for t in (-1, 1):
            p = lane(j, 5.02, 0.033) + U * t * 2.88
            s.box(p, 0.157, 3.65, 0.019, s.white, U)
            s.box(p - U * t * 0.49, 1.06, 0.148, 0.019, pit.trim[team], U)
        s.flush(f"Box {team + 1:02d} · service marks")
        station = round((k - 49.76) / 1.005)
        pit.desk(team, v.road.roadside(station, 1, 0.55), U, 2.73)
    for start, n, lab in [(54.05, 4, "FIA"), (306.7, 2, "FOM"), (320.4, 2, "APEX"), (334.1, 2, "F1 VIP")]:
        for j in range(n):
            k = start + (j + 0.5) * 6.85
            block(k, 4.5, 1.1, 6.76, 9, 6.14, DARK)
            for r in range(13):
                block(k, -0.108, 0.31 + r * 0.24, 6.43, 0.241, 0.23, CABLE)
            s.label(lab, q(k, -0.247, 3.78), U, 0.827, BONE)
    for j in range(16):
        x = 55 + j * 18.396
        block(x, -0.11, 2.03, 0.29, 0.61, 4.24, BONE)
    block(182.2, 16.3, 0.54, 364.4, 14.55, 7.02, LIME)
    block(181, 4.24, -1.47, 363, 11.53, 2.87, s.concrete)
    block(182.2, 9.2, 4.78, 364.4, 25.98, 1.37, BONE)
    block(182.2, -3.84, 4.81, 364.4, 0.32, 0.95, DARK)
    v.graphics.panel(q(182.2, -4.03, 4.86), U, 362, 0.87, "etihad", 65)
    s.flush("Forty garages · service corridor")


def galleries(v, lights):
    v.exclude(q(182, 10), U, 375, 34)
    block(181, 13.3, 11.12, 364, 23.2, 11.63, TINT)
    for j in range(16):
        k = 11.32 + 22.64 * j
        for level in range(3):
            z = 5.54 + level * 4.07
            block(k, 8, z, 22.64, 26.7, 0.51, BONE)
            block(k, -5.12, z + 0.14, 22.64, 0.46, 0.77, BONE)
            block(k, 1.11, z + 2.14, 22.28, 0.2, 3.52, TINT)
            for i in range(8):
                x = k + 2.78 * (i - 3.5)
                if (i * 13 + level * 5 + j) % 6 < 3:
                    block(x, 0.93, z + 1.99, 2.68, 0.28, 2.94, s.choice(s.rooms))
                block(x + 1.34, 0.8, z + 2.01, 0.108, 0.3, 3.65, DARK)
                block(x, -5.125, z + 0.77, 0.067, 0.077, 1.33, CABLE)
                block(x, -1.89, z + 3.69, 1.47, 0.12, 0.061, s.lamp)
            for h in (0.78, 1.41):
                block(k, -5.125, z + h, 22.64, 0.079, 0.078, CABLE)
            p = q(k, -2.61, z + 0.255)
            support = s.flush("Paddock Club · stepped decks")
            support["support_layer"] = "suites"
            v.crowd.row(p, U, 20.7, 0.73, True, "suites")
            for side in (-1, 1):
                block(k + side * 11.14, -3.96, z + 2.13, 0.43, 0.51, 4.03, BONE)
        if j % 2 == 1:
            block(k, 26.06, 7.42, 6.54, 7.2, 18.53, LIME)
            block(k, 29.81, 10.23, 4.47, 0.43, 11.87, TINT)
        lights.pool(q(k, -8, 14.4), 3.84, 30, (1, 0.77, 0.51), size=17)
    block(181, 8.97, 17.38, 365, 28.8, 0.77, BONE)
    s.flush("Paddock Club · sixteen suites")
    for j in range(20):
        k = 9.08 + j * 18.16
        for x in (-9.08, 9.08):
            for y in (-3.73, 20.27):
                s.rod(q(k + x, y, 17.41), q(k + x, y, 22.35), 0.102, CABLE, 6)
                s.rod(q(k + x, y, 20.36), q(k + x, y + (-3.25 if y < 0 else 3.25), 22.35), 0.093, CABLE, 5)
        for i in range(4):
            block(k + (i - 1.5) * 4.28, 3.37, 18.34, 2.63, 1.77, 1.2, LIME)
        bank(q(k, -6.94, 21.83), -V, 4, 1, 0.83)
        pavilion(q(k, 8.27, 22.35), U, 18.16, 30.53, 5.84)
        if j % 4 == 1:
            p = q(k, 9.85, 27.96)
            s.rod(p, p + Z * 5.62, 0.082, CABLE, 6)
            s.flush("Club flagstaff")
            flag(p + Z * 5.61, 2.03)


def villas(v, lights):
    for key, h, _, _, pts in s.data["houses"]:
        if key not in VILLAS:
            continue
        space = [(s.pt(*p) - BASE) for p in pts]
        xs = [-d.dot(U) for d in space]
        ys = [d.dot(V) for d in space]
        x, y = (min(xs) + max(xs)) * 0.5, (min(ys) + max(ys)) * 0.5
        w, d = max(xs) - min(xs) - 0.32, max(ys) - min(ys) - 0.32
        v.exclude(q(x, y), U, w + 0.37, d + 0.46)
        block(x, y, h + 3.8, w, d, 12.71, LIME)
        block(x, y, h + 10.13, w + 0.32, d + 0.36, 0.4, BONE)
        block(x, y, h + 10.61, w - 1.84, d - 1.81, 0.91, DARK)
        for side in (-1, 1):
            a = y + side * d * 0.5
            for k in range(3):
                z = h + 1.73 + k * 3.23
                length = w * 0.26
                for col in (-1, 0, 1):
                    block(
                        x + col * length * 1.14,
                        a,
                        z,
                        length,
                        0.184,
                        2.4,
                        TINT if col or k == 2 else s.rooms[0],
                    )
                if k:
                    block(x, a + side * 0.54, z - 1.26, w - 0.36, 1.65, 0.28, BONE)
                    block(x, a + side * 1.26, z - 0.56, w - 0.49, 0.084, 1.01, TINT)
                for t in (-1, 1):
                    block(x + t * (w * 0.5 - 0.29), a + side * 0.39, z, 0.62, 2.04, 3.38, BONE)
            block(x, a + side * 0.26, h + 3.28, w + 1.23, 1.68, 0.32, BONE)
            block(x, a + side * 0.62, h + 3.04, w - 0.32, 0.081, 0.12, IVORY)
        s.flush("Paddock · three-storey team villa")
        if key % 3 == 1:
            lights.pool(q(x, y - 9, h + 9), 5.91, 31, (1, 0.69, 0.42), size=10)


def race_control(v, lights):
    # The cylinder at the entry end of the paddock building.
    block(27, 6, 3.07, 53.81, 14.25, 8.4, LIME)
    block(24.15, -2.22, 7.46, 37.74, 5.29, 4.33, TINT)
    block(24.15, -4.77, 9.59, 39.17, 1.52, 0.31, BONE)
    block(24.15, -4.75, 5.69, 39.17, 1.33, 0.29, BONE)
    s.label("R A C E    C O N T R O L", q(24, -4.98, 7.67), U, 1.17, BONE)
    for i in range(11):
        block(6.1 + 3.58 * i, -4.93, 7.66, 0.123, 0.24, 4.1, CABLE)
    for level in range(5):
        p = q(3.58, 7.46, level * 4.01)
        s.rod(p, p + Z * 3.98, 7.63, TINT, 38)
        s.rod(p + Z * 3.74, p + Z * 4.11, 8.32, BONE, 38)
    for k in (2.1, 7.4, 13.5, 18.6):
        s.rod(q(k, 11, 19.76), q(k, 11, 26.7), 0.126, CABLE, 7)
    s.flush("Control · glazed corner")
    # Projecting finish-line rostrum.
    for z, h, c in [(6.36, 1.4, DARK), (7.16, 0.28, AMBER), (11.41, 0.31, CABLE)]:
        block(55.2, -5.92, z, 13.69, 5.48, h, c)
    block(55.2, -6.44, 9.17, 13.34, 0.46, 4.29, DARK)
    v.graphics.panel(q(55.2, -6.69, 9.27), U, 12.68, 3.43, "event")
    s.flush("Winners' balcony")
    lights.pool(q(28, -8, 12), 5.17, 26, (0.61, 0.75, 1.0), size=8)


def shams(v, lights):
    c = s.pt(335.44, -48.6)
    v.exclude(c, U, 40, 39)
    # The concave white base, widening blue observation floors and
    # radial steel collar are visible throughout the start straight.
    rings = [
        (-2, 11.82),
        (1, 11.87),
        (7, 10.57),
        (13, 10.19),
        (19, 10.55),
        (25, 11.28),
        (31, 12.45),
        (37, 14.01),
        (43, 15.35),
        (49, 16.55),
        (53, 17.19),
    ]
    for j, ((lo, a), (hi, b)) in enumerate(zip(rings, rings[1:])):
        mat = s.mat("Shams · mirror", "162437", 0.16, 0.58) if lo >= 31 else BONE
        s.rod(c + Z * lo, c + Z * hi, a, mat, 48, b)
        if lo >= 31:
            s.rod(c + Z * hi, c + Z * (hi + 0.14), b + 0.17, CABLE, 48)
        for k in range(24):
            t = (k + 0.5 * (j % 2)) * tau / 24
            p = c + s.az(t) * (a + 0.13) + Z * lo
            for d in (-1, 1):
                s.rod(
                    p, c + s.az(t + d * pi / 24) * (b + 0.13) + Z * hi, 0.06, CABLE if lo < 31 else s.iron, 5
                )
    for a, b, r1, r2, m in [
        (53, 53.7, 18.18, 18.24, IVORY),
        (53.7, 55.1, 18.17, 17.89, s.slate),
        (55.1, 57.9, 16.5, 16.56, s.rooms[0]),
        (58, 59, 18.51, 18.38, BONE),
    ]:
        s.rod(c + Z * a, c + Z * b, r1, m, 48, r2)
    for i in range(48):
        u = s.az(i * tau / 48)
        s.rod(c + u * 16.64 + Z * 55, c + u * 16.64 + Z * 58, 0.093, s.steel, 5)
        s.rod(c + u * 17.3 + Z * 58.21, c + u * 20.28 + Z * 59.32, 0.094, CABLE, 5)

        def top(j, t):
            return c + s.az(j * tau / 48) * (20.34 * (1 - t) + 0.34) + Z * (59.35 + 8.68 * t**2)

        for j in range(8):
            s.poly([top(i, j / 8), top(i + 1, j / 8), top(i + 1, (j + 1) / 8), top(i, (j + 1) / 8)], SAIL)
        if i % 3 == 0:
            for j in range(8):
                s.rod(top(i, j / 8), top(i, (j + 1) / 8), 0.076, CABLE, 5)
    s.rod(c + Z * 65, c + Z * 80, 0.179, BONE, 8, 0.088)
    s.flush("Shams · diagrid and observation gallery")
    flag(c + Z * 79.8, 4.38)
    for i in range(4):
        u = s.az(i * pi / 2)
        lights.pool(c + u * 21 + Z * 16, 8.48, 46, (1, 0.844, 0.655), size=14)
    lights.pool(c + Z * 79, 13.44, 60, (0.89, 0.91, 1), size=21)
    # Two long photovoltaic arrays flank the neck of the tower.
    w = s.unit(s.pt(0.123, 1))
    u = s.left(w)
    for side in (-1, 1):
        for i in range(11):
            p = c + w * (side * (i * 9.92 + 21.5))
            base = p.copy()
            base.z = v.floor(p) - 0.13
            s.rod(base, p + Z * 9.24, 0.46, CABLE, 7, 0.36)
            for d in (-1, 1):
                s.rod(p + Z * 6.2, p + u * (d * 7.7) + Z * 9.14, 0.16, CABLE, 6)
            s.box(p + Z * 9.34, 20.34, 9.74, 0.43, BONE, u)
            for k in range(9):
                s.box(p + Z * 9.61 + u * (k - 4) * 2.19, 2.06, 9.55, 0.19, TINT, u)
            footing(s.flush("Solar collector canopy"), "PV support", [base])
        v.exclude(c + w * side * 74, u, 22, 116)


def build(v, lane, lights):
    s.group("03   /   Paddock")
    pit = Pit(v)
    garage_row(v, lane, pit)
    race_control(v, lights)
    galleries(v, lights)
    villas(v, lights)
    shams(v, lights)
    return pit.staff
