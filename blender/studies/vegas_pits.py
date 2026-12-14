"""Grand Prix Plaza, public roof deck and single-sided paddock spine."""

import studio as s
from trackside import Z, footing
from workshop import Pit, pit_fences, signal_bridge

# The Red Bull crew is closest to the FIA bays. Approximate the two
# internal passage widths from the gaps between groups of stationary fixes.
STOPS = (271, 292, 317, 339, 361, 383, 403, 425, 447, 467)
PITCH = 6.99
FASCIA = s.mat("Paddock · pearl enamel", "c7c9cf", 0.31, 0.46)
GLASS = s.mat("Glazing · suites", "303651", 0.21, 0.5)
TERRACE = s.mat("Paddock · charcoal", "38353d", 0.57, 0.28)


def garage(v, lane):
    s.group("05   /   Grand Prix Plaza and East Harmon")
    pit = Pit(v)
    u = s.unit(lane(492, 0) - lane(251, 0))
    w = s.left(u)
    origin = lane(366, -12.26)
    origin.z = 6.37

    def q(x, y=0, z=0):
        return origin + u * (x - 366) + w * y + Z * z

    def block(x, y, z, dx, dy, dz, m):
        s.box(q(x, y, z), dx, dy, dz, m, u)

    v.exclude(q(372, 16), u, 305, 34)
    # Four service doors, thirty workshop openings, race operations,
    # the intervening access passages and the two guest garages.
    for team, j in enumerate(STOPS):
        pit.garage(team, q(j), u, PITCH * 3 - 0.19, reach=5.34, doors=3)
        pit.desk(team, v.road.roadside((j - 269) % s.N, -1, 0.31), u, 2.71)
        p = lane(j, -5.45, 0.02)
        s.box(p, 5.86, 2.39, 0.013, TERRACE, u)
        for d in [-1, 1]:
            a = p + u * (1.88 * d) + Z * 0.012
            s.box(a, 0.2, 2.54, 0.008, pit.trim[team], u)
            for side in [-1, 1]:
                s.box(a + w * (1.27 * side), 0.95, 0.16, 0.008, s.white, u)
        # Compressed air feeds, pause marks and the wheel-change rectangle.
        for pos in [-7.71, -3.84, 3.84, 7.71]:
            a = lane(round(j + pos), -9.25, 0.022)
            s.box(a, 0.08, 5.74, 0.01, s.white, u)
        block(j, 1.13, 4.61, 20.84, 0.59, 0.15, pit.trim[team])
    s.flush("Box markings and sill lights")
    for a, b in [(220, 260.42), (302.42, 306.56), (477.45, 522)]:
        num = round((b - a) / PITCH)
        for i in range(num):
            j = a + (b - a) * (i + 0.5) / num
            block(j, 5.9, 1.94, (b - a) / num, 11.73, 4.09, s.slate)
            block(j, 0.032, 1.92, (b - a) / num - 0.53, 0.12, 3.81, s.meshblack)
            for h in range(1, 12):
                block(j, -0.07, h * 0.3, (b - a) / num - 0.54, 0.092, 0.052, s.steel)
            block(j, -0.22, 3.64, 6.28, 0.41, 0.81, s.iron)
            v.graphics.panel(q(j, -0.436, 3.62), u, 5.95, 0.76, "wing" if j < 260 else "city")
    # Large glazed bays on both lounge levels, recessed mullions, narrow
    # overhanging fascia and guests at the illuminated front rail.
    block(371, 21.22, 1.04, 302, 23.35, 6.66, TERRACE)
    block(371, 17.52, 10.04, 301.3, 29.62, 11.41, TERRACE)
    for h in (4.41, 9.59, 14.66):
        block(371, 14.52, h, 302.55, 36.15, 0.75, FASCIA)
        block(371, -3.52, h, 302.73, 0.16, 0.74, s.iron)
        block(371, -3.66, h + 0.32, 302.98, 0.19, 0.082, s.pearl)
        if h < 14:
            block(371, -3.43, h + 0.85, 302.54, 0.12, 0.82, s.glass)
            block(371, -3.43, h + 1.29, 302.6, 0.16, 0.053, s.chrome)
            surface = s.flush(f"Paddock Club · terrace {h}")
            layer = "Plaza " + str(h)
            surface["support_layer"] = layer
            v.crowd.row(q(371, -2.65, h + 0.377), u, 299, 0.88, True, layer)
            v.crowd.row(q(371, -1.31, h + 0.377), u, 299, 0.74, True, layer)
            for j in range(86):
                x = 221.63 + j * 3.515
                block(x, 2.61, h + 2.65, 3.46, 0.47, 4.58, GLASS if j % 5 else s.rooms[j % 3])
                block(x, 2.3, h + 4.59, 3.32, 0.14, 0.13, s.pearl)
                block(x, 2.29, h + 1.08, 3.33, 0.09, 0.17, s.gold)
                block(x - 1.7, 2.29, h + 2.61, 0.16, 0.28, 4.66, s.chrome)
                if j % 3 == 0:
                    block(x, -2.54, h + 2.61, 0.34, 0.48, 4.66, s.steel)
            v.graphics.panel(q(371, -3.662, h - 0.12), u, 300, 0.64, "depot" if h < 6 else "city", 20)
    for i in range(22):
        x = 226.75 + i * 13.74
        block(x, 32.68, 8.51, 13.11, 0.61, 11.44, GLASS)
        block(x, 32.93, 6.67, 13.18, 0.24, 0.16, s.ice)
        block(x, 32.93, 10.8, 13.18, 0.24, 0.16, s.gold)
    for x in [226, 509]:
        block(x, 26.77, 8.59, 12.53, 13.71, 19.54, FASCIA)
        for j in range(8):
            block(x, 33.73, 2.8 + j * 1.96, 10.84, 0.12, 0.78, s.rooms[j % 5])
    s.flush("Three levels · silver fascia and east galleries")
    roof(v, q, u, w, block)
    paddock(v, q, u, w, block)
    exits(v, lane)
    signal_bridge(v, 68, spans=(7.21, 10.72), height=7.78)
    return pit.staff


def roof(v, q, u, w, block):
    # Long illuminated roof screen. Lay out the two raked red strokes in
    # the plane of the deck, including their open centre and leading edge.
    block(369, 14.72, 15.4, 132, 30.42, 0.54, s.iron)
    for j in range(14):
        block(307 + j * 9.4, 14.72, 15.83, 0.19, 30.6, 0.38, s.steel)
    for path in [
        [(302, 1), (321, 22), (326, 25), (332, 26), (392, 26), (383, 17), (335, 17), (331, 16), (317, 1)],
        [(323, 1), (334, 13), (378, 13), (370, 5), (343, 5), (338, 1)],
        [(374, 1), (400, 26), (432, 26), (406, 1)],
    ]:
        lower = [q(x, y, 15.96) for x, y in path]
        s.solid(lower, [p + Z * 0.32 for p in lower], s.meshblack, s.hot)
    # Public ice rink and rooftop terraces shown in the race-week kit.
    block(266, 15, 15.27, 55, 19, 0.34, s.ice)
    for d in [-1, 1]:
        block(266, 15 + d * 9.45, 15.81, 55, 0.22, 1.05, FASCIA)
        block(266 + d * 27.41, 15, 15.81, 0.23, 19, 1.05, FASCIA)
    for x in range(239, 299, 7):
        block(x, -0.71, 15.6, 0.15, 0.15, 1.17, s.steel)
    for d in [-1, 1]:
        block(371, 14.6 + 17.44 * d, 15.53, 302, 0.16, 1.14, s.glass)
        block(371, 14.6 + 17.44 * d, 16.14, 302, 0.124, 0.08, s.pearl)
    for x in [447, 462, 477, 492]:
        block(x, 16, 17.16, 14.8, 13.71, 4.31, s.nightglass)
        block(x, 16, 19.32, 15, 14.22, 0.42, FASCIA)
        for y in [8.96, 23.13]:
            block(x, y, 18.62, 14.96, 0.12, 0.27, s.pink)
    for x in range(442, 501, 6):
        block(x, 1.76, 15.81, 0.13, 0.13, 1.6, s.iron)
        block(x, 1.76, 16.7, 3.45, 3.46, 0.28, s.pearl)
    s.flush("Roof screen, rink and night club")


def paddock(v, q, u, w, block):
    # The courtyard tapers towards T2, leaving an access aisle at both
    # ends of the paddock and a clear line to the hairpin exit road.
    for j in range(10):
        x = 253 + 22.15 * j
        for y in [51.2, 63.44]:
            p = q(x, y)
            if s.nearest(p)[1] < 31 or s.nearest(p + u * 11)[1] < 27:
                continue
            v.exclude(p, u, 22.16, 12.22)
            block(x, y, 1.68, 20.63, 11.19, 7.16, s.slate)
            block(x, y, 5.38, 20.83, 11.47, 0.44, FASCIA)
            block(x, y - 5.58, 2.54, 20.17, 0.18, 3.92, GLASS)
            block(x, y - 5.86, 4.68, 20.18, 0.46, 0.18, s.rooms[(j + 2) % 5])
            v.graphics.panel(q(x, y - 5.8, 3.71), u, 12.2, 1.76, f"team{j}")
    s.flush("Back-of-house hospitality")


def exits(v, lane):
    r = v.road
    pit_fences(
        v,
        [
            (
                [r.roadside(5884, -1)] + [lane(j, -max(3.57, 10.36 - (j - 6) * 0.14)) for j in range(6, 178)],
                "time",
            ),
            (
                [lane(j, -3.57) for j in range(515, 635)]
                + [lane(j, -(3.57 + 0.145 * (j - 635))) for j in range(635, 660)]
                + [r.roadside(416, -1)],
                "drive",
            ),
        ],
    )
    for j in (188, 503):
        p = lane(j, -4.36)
        foot = p.copy()
        foot.z = v.floor(p) - 0.11
        u = s.unit(lane(j + 1, 0) - lane(j - 1, 0))
        s.rod(foot, p + Z * 4.6, 0.122, s.steel, 8)
        s.box(p + Z * 3.47, 0.83, 0.45, 1.51, s.iron, u)
        for k in range(2):
            a = p + Z * (3.15 + k * 0.61)
            s.rod(a, a - u * 0.36, 0.245, s.glass if k else s.ice, 12)
        footing(s.flush("Release signals"), "pit signals", [foot])
