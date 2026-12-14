"""Mapped podiums, raised hotel wings and roof signage around the Strip."""

from math import ceil, pi, tau

import studio as s
from events import Venue
from trackside import Z, footing

WARM = s.neon("Spectrum · brass", "e9a148", 1.49)
PINK = s.neon("Spectrum · Flamingo", "fd3677", 1.68)
CYAN = s.neon("Spectrum · cobalt", "4566ed", 2.11)
IVORY = s.neon("Spectrum · limestone", "f5d3ab", 0.96)
CORNICE = s.mat("Cast stone · Paradise", "d9c4a1", 0.67)
BRONZE = s.mat("Glazing · amber", "765136", 0.27, 0.55)
BLUE = s.mat("Glazing · smoke", "1e2a44", 0.33, 0.64)
ROYAL = s.mat("Glazing · bronze", "503228", 0.25, 0.54)
ROOF = s.mat("Gravel ballast", "46414b", 0.68)
GREEN = s.mat("Patinated copper", "517f77", 0.44, 0.45)

# Find resort towers by the centres of the measured contours. The index of
# a connected region can change when a scan is reprocessed.
HOTELS = [
    (-391, -1867, "Wynn", BRONZE, WARM),
    (-961, -1647, "T I", ROYAL, WARM),
    (-615, -1558, "PALAZZO", CORNICE, WARM),
    (-713, -1224, "THE VENETIAN", CORNICE, WARM),
    (-849, -1065, "HARRAH’S", s.slate, PINK),
    (-1256, -1263, "", BRONZE, WARM),
    (-845, -945, "LINQ", BLUE, CYAN),
    (-928, -716, "Flamingo", s.stone, PINK),
    (-1352, -770, "CAESARS PALACE", CORNICE, IVORY),
    (-1272, -598, "CAESARS PALACE", CORNICE, WARM),
    (-698, -462, "HORSESHOE", s.slate, s.hot),
    (-973, -578, "CROMWELL", ROYAL, PINK),
    (-1385, -356, "B E L L A G I O", CORNICE, WARM),
    (-1454, -117, "", CORNICE, WARM),
    (-835, -285, "P A R I S", CORNICE, IVORY),
    (-912, -18, "planet hollywood", BLUE, CYAN),
    (-1155, -28, "THE COSMOPOLITAN", BLUE, s.pink),
    (-1325, 3, "", BLUE, s.indigo),
    (-1419, 237, "ARIA", BLUE, CYAN),
    (-629, 100, "Elara", ROYAL, s.gold),
    (-726, 281, "Grand Chateau", CORNICE, WARM),
]


def building(v, ring, top, wall, cap, feet):
    levels = [v.floor(p) for p in ring]
    low = min(levels)
    base = sum(levels) / len(levels)
    if top < base + 1.6:
        return
    feet.append(ring[levels.index(low)] + Z * (low - 0.2))
    s.solid([p + Z * (low - 0.2) for p in ring], [p + Z * top for p in ring], wall, cap)
    v.frontages.add(ring)
    return base


def blocks(v):
    s.group("06a  /   Paradise · mapped street blocks")
    omit = {1198427833, 976405284, 27831699, 364846544, 402543933, 402543930, 114697074}
    feet = []
    for ix, _, height, dist, coords in s.data["houses"]:
        if ix in omit:
            continue
        ring = [s.pt(*xy) for xy in coords]
        mid = sum(ring, s.V()) / len(ring)
        if -214 < mid.x < 116 and -185 < -mid.y < 150:
            continue
        if (mid - s.pt(-77, -1262)).length < 91 or (mid - s.pt(-626, -864)).length < 32:
            continue
        if dist < 115 and any(Venue.occupied(v, p, 2.3) for p in [mid, *ring]):
            continue
        # The 35-metre cut already models high hotel rooms. Leave the
        # casino floors visible below their wings and rooftop equipment.
        near = -1800 < mid.x < 810 and -2010 < -mid.y < 726
        if near:
            height = min(height, 30.4)
        base = sum(v.floor(p) for p in ring) / len(ring)
        top = base + height
        wall = [s.slate, s.stone, s.concrete, s.meshblack, CORNICE, BLUE][ix % 6]
        if building(v, ring, top, wall, ROOF, feet) is None:
            continue
        if dist < 371:
            roof_plant(ring, top, ix)
        if dist > 540 and height < 30:
            continue
        trim = (WARM, CYAN, IVORY, s.pearl, PINK)[ix % 5]
        for a, b in s.ring(ring):
            u = s.unit(b - a)
            w = -s.left(u)
            length = (a - b).length
            if dist < 73:
                storefront(v, a, b, base, top, trim, ix)
            if length < 8:
                continue
            if dist < 201 or height > 22:
                s.span(a + Z * (top - 0.41), b + Z * (top - 0.41), 0.48, 0.22, trim)
            if length < 15 or dist > 280:
                continue
            count = max(1, round(height / 4.2))
            for j in range(count):
                z = base + (j + 0.26) * height / count
                c = a + Z * z + w * 0.09
                s.panel(
                    c, c + u * length, height / count * 0.47, s.rooms[(ix + j) % 5] if (ix + j) % 5 == 0 else BLUE
                )
            if dist < 139 and length > 25:
                n = ceil(length / 7)
                for j in range(n):
                    a0 = a + u * (j + 0.5) * length / n + w * 0.56
                    s.box(a0 + Z * (base + 3.63), length / n - 0.27, 0.97, 0.39, s.slate, u)
                    s.box(a0 + w * 0.48 + Z * (base + 3.69), length / n - 0.29, 0.08, 0.19, trim, u)
    footing(s.flush("Resort podiums and local streets"), "building bases", feet)


def towers(v):
    s.group("06b  /   Resorts · measured towers")
    feet = []
    for index, (cut, top, coords) in enumerate(s.data["towers"]):
        ring = [s.pt(*p) for p in coords]
        center = sum(ring, s.V()) / len(ring)

        def distance(entry, center=center):
            return (center - s.pt(*entry[:2])).length

        option = min(HOTELS, key=distance)
        name, material, trim = option[2:] if distance(option) < 54 else ("", BLUE, WARM)
        if building(v, ring, top, material, ROOF, feet) is None:
            continue
        roof_plant(ring, top, index)
        low = max(14, cut - 3) + v.floor(center)
        height = top - low
        if height < 4:
            continue
        station, dist = s.nearest(center)
        facing = s.line[station]
        upper = None
        score = 0
        # Glazing and external stone fins follow each individual polygon
        # edge. Keep the same floor pitch at the corners of all wings.
        floors = max(3, round(height / 3.71))
        pitch = height / floors
        orange = name == "P A R I S"
        classical = name.startswith(("CAESARS", "B E L", "P A R", "THE VENETIAN", "PALAZZO"))
        for a, b in s.ring(ring):
            width = (b - a).length
            u = s.unit(b - a)
            w = -s.left(u)
            midpoint = (a + b) * 0.5
            facing_weight = w.dot(s.unit(facing - midpoint))
            if width > 18 and width * (facing_weight + 0.1) > score:
                score = width * (facing_weight + 0.1)
                upper = midpoint, u, w, width
            for dz, reach, shade in [
                (-0.2, 0.76, trim),
                (-1.6, 0.84, CORNICE if classical else s.chrome),
                (-4.3, 0.46, trim),
            ]:
                p = a + Z * (top + dz)
                s.span(p, p + u * width, reach, 0.45, shade)
            if width < 5.2:
                continue
            detail = dist < 490 or classical
            stride = 1 if detail else 3
            for j in range(0, floors, stride):
                h = low + pitch * (j + 0.2)
                p = a + Z * h + w * 0.105
                m = BLUE if classical else s.nightglass
                if (j + index) % 5 == 1:
                    m = s.rooms[(index + j // 5) % 5]
                if orange:
                    m = ROYAL
                s.panel(p, p + u * width, pitch * (stride - 0.47), m)
                if classical and j in (floors - 3, 1):
                    s.span(p, p + u * width, 1.26, 0.66, CORNICE)
                    s.span(p + Z * 0.35, p + u * width + Z * 0.35, 1.44, 0.21, trim)
            n = ceil(width / (3.96 if classical else 7.72 if detail else 16))
            for j in range(n):
                p = a + u * j * width / n + w * 0.19
                if classical:
                    color = CORNICE
                    if orange:
                        color = WARM
                    s.box(p + Z * (low + height * 0.5), 1.17, 1.31, height, color, u)
                    s.box(p + Z * (top + 1.13), 1.61, 1.69, 2.37, CORNICE, u)
                    s.rod(p + Z * (low + 1), p + Z * (top - 4), 0.083, trim, 4)
                    if j % 3 == 0:
                        s.rod(p + Z * (top + 1.4), p + Z * (top + 4.81), 0.98, BRONZE, 5, 0.062)
                else:
                    s.box(p + Z * (low + height * 0.5), 0.39, 0.45, height, s.steel, u)
                    if j == 0:
                        s.rod(p + Z * low, p + Z * top, 0.142, trim, 5)
            if detail and width > 18:
                for j in range(1, round(width / 3.33)):
                    p = a + u * (j * 3.33) + w * 0.8 + Z * (top - 0.12)
                    s.box(p, 0.26, 0.26, 0.26, s.pearl, u)
        if upper and name and height > 31:
            p, u, w, width = upper
            h = min(6.44, width / (len(name) * 0.66))
            panel = p + Z * (top + 1.68) + w * 0.51
            s.box(panel, width * 0.91, 0.77, h + 1.3, ROOF, u)
            s.label(name, panel + w * 0.42, u, h, s.hot if "CAESARS" in name else s.pearl)
        if len(feet) >= 16:
            footing(s.flush("Tower wings and cornices"), "hotel bases", feet)
            feet = []
    if feet:
        footing(s.flush("Upper hotel towers"), "hotel bases", feet)


def sign(v, k, d, offset, name, color, width, height, screen=None):
    """A freestanding billboard with a base, light box and side LEDs."""
    u = -d * s.heading(k)
    w = s.left(u)
    p = v.road.at(k, d * offset)
    p.z = v.floor(p) - 0.14
    v.exclude(p, u, width + 1, 3.41)
    s.box(p + Z * 3.34, width * 0.57, 3.34, 6.79, s.iron, u)
    for x in (-0.32, 0.32):
        q = p + u * (width * x)
        s.rod(q, q + Z * height, 0.36, s.steel, 7)
    c = p + Z * (height * 0.76)
    s.box(c, width + 0.4, 1.81, height * 0.71, ROOF, u)
    lit = c - w * 0.96
    s.box(lit, width, 0.08, height * 0.67, s.indigo if screen else BLUE, u)
    for y in (-0.32, 0.32):
        s.box(lit + Z * height * y, width, 0.26, 0.26, color, u)
    s.label(name, lit - w * 0.09, u, min(width / (len(name) * 0.72), height * 0.22), color)
    if screen:
        v.graphics.panel(lit - w * 0.1 + Z * (height * 0.19), u, width * 0.89, height * 0.18, screen)
    footing(s.flush("Video walls · " + name), "marquee bases", [p])


def boulevard(v):
    s.group("06c  /   Illuminated hotel entrances and street-level displays")
    for entry in [
        (3235, 1, 33, "TREASURE ISLAND", s.pearl, 25, 26, None),
        (3346, -1, 27, "PALAZZO", s.gold, 19, 31, "club"),
        (3627, -1, 23, "VENETIAN", s.pearl, 21, 33, "city"),
        (3797, -1, 22, "HARRAH’S", s.pink, 18, 24, "strip"),
        (3902, 1, 37, "CAESARS", s.gold, 18, 22, None),
        (3973, -1, 27, "LINQ", s.ice, 27, 25, "neon"),
        (4053, 1, 26, "THE FORUM SHOPS", s.pearl, 31, 31, None),
        (4169, -1, 22, "Flamingo", s.pink, 19, 32, "event"),
        (4235, 1, 27, "CAESARS PALACE", s.hot, 32, 24, None),
        (4301, -1, 24, "CROMWELL", s.pearl, 16, 29, "city"),
        (4431, -1, 24, "HORSESHOE", s.gold, 29, 31, "wing"),
        (4546, -1, 23, "GRAND BAZAAR", s.pink, 32, 23, "event"),
        (4609, -1, 27, "PARIS", s.pearl, 23, 18, "strip"),
        (4894, -1, 22, "MIRACLE MILE", s.pearl, 27, 24, "neon"),
        (4942, 1, 24, "THE COSMOPOLITAN", s.pearl, 33, 24, "event"),
        (5008, -1, 24, "planet hollywood", s.gold, 29, 40, "wing"),
        (5191, -1, 32, "HARMON CORNER", s.white, 24, 24, "city"),
        (5394, 1, 27, "GRAND CHATEAU", s.pearl, 19, 14, None),
    ]:
        sign(v, *entry)
    # Distinctive curved video fascia above the shops on the NE corner.
    c = s.pt(-1010, 97, 15.6)
    for i in range(26):
        a, b = [s.az(2.74 + j * 0.077) for j in (i, i + 1)]
        p, q = c + a * 28, c + b * 28
        s.panel(p - Z * 4, q - Z * 4, 26, s.iron)
        s.panel(p + a * 0.39 + Z * 12, q + b * 0.39 + Z * 12, 15, s.indigo)
        for h in (2, 10, 27):
            s.rod(p + a * 0.5 + Z * h, q + b * 0.5 + Z * h, 0.178, s.ice, 6)
        s.rod(p + a * 0.15, p + a * 0.15 + Z * 11, 0.2, s.chrome, 5)
    s.flush("Video walls · Harmon Corner")
    s.label("HARMON     CORNER", c - s.X * 28.62 + Z * 9, -s.Y, 2.18, s.pearl)


def storefront(v, a, b, base, top, trim, key):
    mid = (a + b) * 0.5
    k, d = s.nearest(mid)
    u = s.unit(b - a)
    w = -s.left(u)
    length = (b - a).length
    if not (2336 < k < 5581 and d < 72 and (s.line[k] - mid).dot(w) > 2 and length > 2.2):
        return
    # Recessed glass, narrow illuminated awning edge, entrance columns.
    # Short faces on clipped buildings are individual shop windows too.
    lip = min(base + 4.21, top - 0.6)
    if lip < base + 1.67:
        return
    q = mid + w * 0.24
    s.box(q + Z * ((base + lip) * 0.5), length - 0.04, 0.25, lip - base + 0.3, s.nightglass, u)
    s.box(q + Z * lip + w * 0.22, length, 0.82, 0.39, s.slate, u)
    s.box(q + Z * (lip + 0.01) + w * 0.64, length + 0.025, 0.085, 0.14, trim, u)
    n = max(1, round(length / 4))
    for j in range(n):
        x = u * ((j / n - 0.5) * length)
        door = q + x + u * (0.5 * length / n)
        s.box(door + Z * (lip - 0.57) + w * 0.17, length / n - 0.39, 0.12, 0.53, s.rooms[(j + key) % 5], u)
        s.rod(
            q + x + w * 0.19 + Z * (base - 0.33),
            q + x + w * 0.19 + Z * (lip - 0.13),
            0.129,
            IVORY if j % 4 == 0 else CORNICE,
            6,
        )
    if top - lip < 2.2:
        return
    for j in range(n + 1):
        q0 = q + u * ((j / n - 0.5) * length) + w * 0.09
        s.box(q0 + Z * ((top + lip) * 0.5), 0.22, 0.29, top - lip, CORNICE, u)
        if j == 0:
            continue
        q1 = q0 - u * (length * 0.5 / n)
        for z in range(1, int((top - lip) / 3.61) + 1):
            s.box(q1 + Z * (lip + z * 3.61 - 1.74), length / n - 0.34, 0.21, 2.48, s.rooms[(key + j + z) % 5], u)
    s.box(q + Z * (top - 0.23), length, 0.63, 0.28, trim, u)


def venetian(v):
    """Campanile and the two open arcade levels alongside the outdoor canal."""
    s.group("06d  /   Venetian · Campanile and loggias")
    c = s.pt(-911.55, -1291.96)
    c.z = v.floor(c) - 0.15
    u = s.az(0.151)
    w = s.left(u)
    v.exclude(c, u, 19.3, 19.3)
    brick = s.mat("Belltower · red brick", "ac5440", 0.76, grain=3)
    s.box(c + Z * 30.8, 15.82, 15.82, 62.2, brick, u)
    for h, width, depth in [
        (3.25, 17.5, 6.9),
        (62.6, 17.42, 1.66),
        (67.3, 14.5, 8.5),
        (72.47, 16.56, 2.03),
        (76.1, 13.45, 6.6),
        (79.2, 14.4, 1.24),
    ]:
        s.box(c + Z * h, width, width, depth, BRONZE if h == 67.3 else CORNICE, u)
    for h, width in [(6.51, 17.65), (60.45, 16.42), (62.88, 17.66), (71.93, 16.82), (73.45, 16.76), (79.3, 14.84)]:
        s.box(c + Z * h, width, width, 0.35, IVORY, u)
    for side in [u, w, -u, -w]:
        along = s.left(side)
        for x in [-7.18, -4.7, -2.3, 0, 2.3, 4.7, 7.18]:
            a = c + side * 7.99 + along * x
            s.box(a + Z * 33.67, 0.43, 0.4, 53.84, brick, along)
            if abs(x) > 6:
                s.box(a + Z * 33.67 + side * 0.21, 0.123, 0.06, 53.74, WARM, along)
        for h in range(6):
            a = c + side * 7.97 + along * 5.94 + Z * (11 + h * 8.45)
            s.box(a, 0.76, 0.14, 1.86, BLUE, along)
            s.box(a + Z * 0.85, 0.91, 0.22, 0.12, IVORY, along)
        for i in range(6):
            a = c + side * 7.61 + along * (i - 2.5) * 2.86 + Z * 63
            s.rod(a, a + Z * 8.22, 0.35, CORNICE, 7)
            if i == 5:
                continue
            s.arch(a + Z * 5.77, a + along * 2.86 + Z * 5.77, 1.75, 0.34, IVORY)
            s.rod(a + side * 0.37, a + side * 0.37 + Z * 6.67, 0.067, IVORY, 5)
        a = c + side * 6.77 + Z * 76.1
        s.box(a, 10.3, 0.12, 4.38, BRONZE, along)
        s.label("V", a + side * 0.1, along, 4.33, s.gold)
        left = c + (side + along) * 7.26 + Z * 79.68
        right = c + (side - along) * 7.26 + Z * 79.68
        apex = c + Z * 91.76
        s.poly([left, right, apex], GREEN)
        s.rod(left, apex, 0.104, WARM)
    s.rod(c + Z * 91, c + Z * 94, 0.28, s.gold, 7, 0.095)
    footing(s.flush("Campanile · fluted brick and stone belfry"), "bell tower", [c])
    # Face the roadway to the west. The two tiers have different arch rhythms.
    p = s.pt(-941.5, -1265.5)
    p.z = v.floor(p)
    u = s.az(1.17 + pi)
    w = s.left(u)
    v.exclude(p + w * 12, u, 33, 31)
    for level in range(2):
        n = 6 if not level else 12
        pitch = 30.0 / n
        base = p + Z * (0.47 + level * 7.95)
        s.box(base + w * 9.42, 30.78, 19.95, 0.94, IVORY, u)
        for i in range(n + 1):
            q = base + u * (i * pitch - 15)
            s.rod(q, q + Z * 7.52, 0.27, CORNICE, 8)
            s.box(q + Z * 5.24, 0.83, 0.83, 0.4, IVORY, u)
            if i < n:
                s.arch(q + Z * 5.26, q + u * pitch + Z * 5.26, 2.17, 0.39, CORNICE)
                s.arch(q + Z * 5.21 - w * 0.42, q + u * pitch + Z * 5.21 - w * 0.42, 2.07, 0.06, WARM)
        for side in [-1, 1]:
            q = base + u * 15 * side
            for j in range(1, 6):
                z = q + w * j * 3.78
                s.rod(z, z + Z * 7.45, 0.28, CORNICE, 8)
                s.arch(z + Z * 5.5, z - w * 3.78 + Z * 5.5, 2.06, 0.27, IVORY)
    s.box(p + w * 9.51 + Z * 23.31, 30.71, 19.68, 14.42, CORNICE, u)
    for h in [16.66, 29.45, 30.54]:
        s.box(p + w * 9.51 + Z * h, 31.38, 20.33, 0.47, IVORY, u)
    for j in range(6):
        q = p + u * ((j - 2.5) * 4.87) - w * 0.48 + Z * 22.44
        s.box(q, 2.61, 0.22, 6.93, BRONZE, u)
        s.box(q - Z * 3.44, 3.2, 0.48, 0.51, WARM, u)
    s.flush("Doge’s Palace · stone arcades")


def forum(v):
    s.group("06e  /   Roman portico and the Colosseum")
    # The front of the Forum Shops is a succession of curved bays.
    for x, y, radius, angle in [(-1085.5, -1008, 20.1, 0.13), (-1078, -1064, 21.41, 0.25)]:
        p = s.pt(x, y)
        p.z = v.floor(p)
        s.rod(p - Z * 0.57, p + Z * 21.86, radius - 2, CORNICE, 32)
        for h in [6.1, 17.49, 21.72]:
            s.rod(p + Z * h, p + Z * (h + 0.38), radius + 0.52, IVORY, 36)
        for j in range(15):
            u = s.az((j - 7) * 0.156 - angle)
            q = p + u * radius
            s.rod(q, q + Z * 17.7, 0.54, CORNICE, 9)
            s.rod(q + u * 0.54, q + u * 0.54 + Z * 17.4, 0.09, IVORY, 6)
            for h in [0.33, 6.64, 16.73]:
                s.rod(q + Z * h, q + Z * (h + 0.61), 0.91, CORNICE, 8)
            if j < 14:
                tip = p + s.az((j - 6) * 0.156 - angle) * radius
                s.arch(q + Z * 13, tip + Z * 13, 2.82, 0.23, WARM)
        s.screen(
            p + Z * 19.76 + s.az(-angle) * (radius + 0.17),
            s.az(pi * 0.5 - angle),
            17.57,
            2.76,
            "THE FORUM SHOPS",
            WARM,
        )
        v.exclude(p, s.X, radius * 2, radius * 2)
    s.flush("Limestone arcade, pilasters and roof signs")
    p = s.pt(-1229, -891)
    p.z = v.floor(p)
    for h in [6.2, 15.45, 24.71]:
        for i in range(62):
            a = p + s.az(i * tau / 62) * 51.5 + Z * h
            b = p + s.az((i + 1) * tau / 62) * 51.5 + Z * h
            s.rod(a - Z * 6, a + Z * 3, 0.51, CORNICE)
            s.arch(a, b, 2.54, 0.42, IVORY)
            s.rod(a + Z * 3.15, b + Z * 3.15, 0.61, CORNICE)
    s.flush("The Colosseum · three orders")


def roof_plant(ring, top, key):
    """Air intakes, paired fans and elevator cores on large flat roofs."""
    from architecture import Frontages

    a, b = max(s.ring(ring), key=lambda pair: (pair[0] - pair[1]).length)
    length = (b - a).length
    if length < 23:
        return
    roof = Frontages()
    roof.add(ring)
    u = s.unit(b - a)
    w = s.left(u)
    for i in range(0, int(length - 17), 17):
        p = a + u * (9 + i) + w * (8.1 + (key % 3) * 1.4) + Z * top
        if not all(roof.blocked(p + u * x + w * y, 0) for x in [-6.0, 6.0] for y in [-3, 3]):
            continue
        s.box(p + Z * 0.32, 10.58, 4.68, 0.78, ROOF, u)
        if (i + key) % 5 == 0:
            s.box(p + Z * 1.98, 10.1, 4.25, 4.04, s.slate, u)
            s.box(p + Z * 4.09, 10.16, 4.33, 0.27, s.iron, u)
            s.box(p + Z * 4.37 + u * 4, 0.29, 0.29, 0.39, s.hot, u)
            continue
        s.box(p + Z * 0.92, 10.1, 4.32, 0.56, s.slate, u)
        for x in (-3.25, 0, 3.25):
            q = p + u * x + Z * 1.14
            s.rod(q, q + Z * 0.45, 1.49, s.steel, 10)
            s.rod(q + Z * 0.44, q + Z * 0.51, 1.25, s.meshblack, 10)
            s.rod(q + Z * 0.46, q + Z * 0.65, 0.32, s.steel, 5)
