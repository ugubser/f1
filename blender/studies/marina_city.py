"""Window grids, hotel towers, the financial district and Marina Centre."""

from math import pi
from random import Random

import studio as s
from marina_civic import CIVIC
from marina_front import FRONT, PLATINUM, CERULEAN, WARM, PURPLE, GLAZING
from trackside import Z, footing

# Use the tall parts above the shared low buildings. Other parts in the
# extract include underground infrastructure and overlapping roof surfaces.
PODIUMS = {
    155987124: 18.2,
    303311927: 18.7,
    747734200: 17,
    393090489: 28,
    742205653: 19.14,
    46594821: 22.5,
    46594816: 19.08,
    46595138: 21,
    46594815: 20,
    106193386: 26,
    106193390: 44,
    427064883: 174.4,
    427064886: 181,
    46595145: 72,
    46595146: 180.5,
    46595147: 180.5,
    46595148: 180.5,
    102938119: 180.5,
    48035153: 197.4,
    155988210: 158,
}
STACKS = {
    172373821: ("Conrad Centennial", 98.58, 21),
    393090488: ("Pan Pacific", 117.66, 18.2),
    393090400: ("Pan Pacific · lifts", 130, 117),
    326926564: ("Ritz-Carlton", 140, 14),
    742205656: ("PARKROYAL · east", 73.14, 18.7),
    742205665: ("PARKROYAL · west", 66.78, 19.08),
    741934166: ("Mandarin Oriental", 69.96, 19.08),
    172364973: ("Fairmont", 88, 0),
    172364974: ("Raffles City Tower", 158, 0),
    172364975: ("Swissôtel The Stamford", 226, 0),
    46595387: ("Ocean Financial Centre", 245, 0),
    106193384: ("Bank of China", 174, 0),
    172915345: ("One Raffles Quay", 245, 0),
    172915353: ("One Marina Boulevard", 179, 0),
    172916312: ("Battery Road", 168, 0),
    325793730: ("Maybank", 175, 0),
    325793737: ("One Raffles Place · east", 215, 0),
    325793773: ("One Raffles Place · west", 283, 0),
    326926563: ("Cecil Street", 145, 0),
    1075244649: ("UOB Plaza", 280, 0),
    1075244650: ("Banking hall", 162, 0),
    407705571: ("Republic Plaza", 280, 0),
    1157548672: ("Market Street", 280, 0),
    1566589608: ("Ocean arcade", 195, 0),
    1566724027: ("Robinson Road", 180, 0),
    1566865514: ("Collyer Quay", 242, 0),
}
SKIP = FRONT | CIVIC | {49890775, 452647613, 452647616, 1492514975}
STEEL = s.mat("Deep curtain · steel", "32435c", 0.32, 0.58)
WARM_GLASS = s.mat("Deep curtain · bronze", "473548", 0.3, 0.52)
INDIGO = s.mat("Deep curtain · navy", "1f304a", 0.29, 0.46)
STAIR = s.neon("Suite · night lobbies", "b69069", 0.19)
DIM = s.neon("Suite · low light", "756353", 0.18)
PINK = s.neon("Spectrum · red marker", "ff2632", 2.8)
CLADDING = s.mat("Hotel · terracotta fins", "a98767", 0.55, 0.15)
LINING = s.mat("Hotel · limestone fins", "c9c2a5", 0.61, 0.1)
SILVER = s.mat("Etched aluminium", "8c969b", 0.39, 0.51)
MALL = {
    303311927,
    747734200,
    393090489,
    46594821,
    155987124,
    742205653,
    -9964358,
    -2298319,
}
SUNTEC = {46595145, 46595146, 46595147, 46595148, 102938119}
HOTELS = {
    172373821,
    393090488,
    326926564,
    742205656,
    742205665,
    741934166,
    172364973,
    172364975,
}


def facade(ix, points, base, top, distance, accent=None):
    """A stable layout per address, with dark lift cores and adjacent lit rooms."""
    rng = Random(ix)
    height = top - base
    if height < 3.3:
        return
    hotel = ix in HOTELS
    mall = ix in MALL
    close = distance < 98 or ix in STACKS or ix in PODIUMS
    far = distance > 641 and not close
    tint = rng.choice([s.rooms[0], s.rooms[1]]) if hotel else rng.choice(s.rooms)
    finish = rng.choice([SILVER, LINING, s.slate])
    if hotel:
        finish = LINING if ix in (172373821, 326926564) else PLATINUM
    if ix == 48035153:
        finish = LIME
    pitch = 3.43 if hotel else 5.29 if mall else 4.09
    floors = max(1, round(height / pitch))
    pitch = height / floors
    repeat = rng.choice([4, 5, 7])
    chance = rng.uniform(0.212, 0.518) if height > 50 else 0.31
    for a, b in s.ring(points):
        length = (b - a).length
        if length < 1.04:
            continue
        u = s.unit(b - a)
        w = -s.left(u)
        if close:
            s.span(a + Z * (top - 0.35), b + Z * (top - 0.35), 1.15, 0.71, finish)
            if accent:
                s.span(a + Z * top, b + Z * top, 1.16, 0.169, accent)
        if length < 2.56 or far and length < 5:
            continue
        count = max(1, round(length / (4.8 if far else 3.21 if hotel else 4.32)))
        width = length / count
        gap = 0.19 if hotel else 0.104
        shell = a + w * 0.082
        if close and length > 7:
            for j in range(0, count, 2 if ix not in HOTELS else 1):
                p = a + u * j * width + w * 0.19
                s.box(
                    p + Z * (base + height / 2),
                    0.181 if not mall else 0.58,
                    0.42,
                    height,
                    finish,
                    u,
                )
        for j in range(floors):
            z = base + (j + 0.24) * pitch
            if close and (mall or hotel or j % repeat == 0):
                p = shell + Z * (z - pitch * 0.171)
                color = s.steel if mall else finish
                s.panel(
                    p - w * 0.014,
                    p + u * length - w * 0.014,
                    0.46 if mall else 0.28,
                    color,
                )
                if hotel and ix in {172364975, 742205665, 741934166, 393090488}:
                    s.span(p, p + u * length, 1.24, 0.198, finish)
                    s.span(
                        p + Z * 0.66, p + Z * 0.66 + u * length, 1.04, 0.094, s.chrome
                    )
                if mall:
                    s.span(
                        p + Z * (pitch * 0.58),
                        p + u * length + Z * (pitch * 0.58),
                        2.34,
                        0.64,
                        finish,
                    )
                    s.span(
                        p + Z * (pitch * 0.49),
                        p + u * length + Z * (pitch * 0.49),
                        2.21,
                        0.089,
                        WARM if j == 0 else s.gold,
                    )
            lit = rng.random() < chance
            for i in range(count):
                if i % repeat == 0:
                    lit = rng.random() < chance
                strength = 0.61 if lit else 0.134
                if rng.random() > strength:
                    continue
                p = shell + u * (i + gap) * width + Z * z
                m = rng.choice([tint, tint, STAIR, s.rooms[3], DIM])
                if hotel and i in (count // 2, count // 2 + 1):
                    continue
                s.panel(
                    p,
                    p + u * width * (1 - 2 * gap),
                    pitch * (0.493 if hotel else 0.58),
                    m,
                )
                if close and mall:
                    s.box(
                        p + Z * (pitch * 0.29) + u * width * 0.34 + w * 0.11,
                        0.091,
                        0.134,
                        pitch * 0.64,
                        s.steel,
                        u,
                    )


LIME = s.neon("Suite · Millenia spandrel", "ac9f83", 0.3)


def building(v, ix, points, height, distance, name, base=0):
    if len(points) < 3 or height < 1.82:
        return
    center = sum(points, s.V()) / len(points)
    if base == 0 and (distance < 135 or ix in STACKS):
        v.frontages.add(points)
    if base:
        foot = [p + Z * (base - 0.38) for p in points]
    else:
        foot = [p + Z * (v.floor(p) - 0.19) for p in points]
    level = max(0.8, min(3.4, min(p.z for p in foot) + 0.16)) if not base else 0.8
    top = height + level
    peak = [p + Z * top for p in points]
    tone = [INDIGO, STEEL, WARM_GLASS, s.nightglass, s.slate][ix % 5]
    if ix in MALL:
        tone = GLAZING
    elif ix in HOTELS or ix in SUNTEC:
        tone = INDIGO
    elif height < 30:
        tone = [s.stone, s.slate, s.plaster, s.concrete, CLADDING][ix % 5]
    s.solid(foot, peak, tone, s.iron)
    low = base or level
    accent = WARM if ix in HOTELS else CERULEAN if ix in SUNTEC else None
    if ix == 155988210:
        accent = PURPLE
    if ix == 48035153:
        accent = s.pearl
    facade(ix, points, low, top, distance, accent)
    if height > 68 and distance < 1220:
        if ix not in (48035153, 393090488, 172364975, 155988210):
            s.box(center + Z * (top + 1.75), 8.38, 6.91, 3.54, s.steel)
            s.rod(
                center + Z * (top + 3.41), center + Z * (top + 8.19), 0.174, s.steel, 5
            )
            s.box(center + Z * (top + 8.22), 0.52, 0.58, 0.71, PINK)
        for a in peak[:: max(1, len(peak) // 3)]:
            s.rod(a, a + Z * 0.78, 0.29, PINK, 5)
    label = name if distance < 334 or ix in STACKS else "Distant city lights"
    ob = s.flush(label)
    if not base:
        footing(ob, "city foundations", foot)
    return top


def skyline(v):
    s.group("11   /   Raffles Boulevard and the financial district")
    houses = s.data["houses"]
    for ix, z, h, d, coords in houses:
        if ix in SKIP or h < 1.5:
            continue
        points = [s.pt(*p) for p in coords]
        if d < 100:
            p = sum(points, s.V()) / len(points)
            if v.occupied(p, 1.1) and ix not in PODIUMS and ix not in MALL:
                continue
        building(v, ix, points, PODIUMS.get(ix, h), d, "Marina · %d" % ix)
    for ix, kind, h, minimum, coords in s.data["structures"]:
        if ix not in STACKS:
            continue
        name, height, base = STACKS[ix]
        points = [s.pt(*xy) for xy in coords]
        # Parts have independent winding. Orient glazing away from the footprint.
        if sum(a.x * b.y - a.y * b.x for a, b in s.ring(points)) < 0:
            points.reverse()
        building(v, ix, points, height, 148, name, base)
    millenia()
    crowns()
    skywalk(v)


def millenia():
    """The luminous truncated pyramid is the end marker on Raffles Boulevard."""
    c = s.pt(-427.69, -100.46, 198.21)
    u = s.az(-0.486)
    w = s.left(u)
    order = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    lower = [c + u * x * 20.59 + w * y * 20.31 for x, y in order]
    top = [c + u * x * 7.64 + w * y * 7.27 + Z * 24.93 for x, y in order]
    s.solid(lower, top, LIME, s.steel)
    for (a, b), (q, p) in zip(s.ring(lower), s.ring(top)):
        for j in range(16):
            r = a.lerp(b, j / 16)
            t = q.lerp(p, j / 16)
            s.rod(r, t, 0.125, s.pearl if j % 4 == 0 else WARM, 5)
        for k in range(4):
            h = k / 4
            s.rod(a.lerp(q, h), b.lerp(p, h), 0.158, PLATINUM, 5)
        s.box(a - Z * 88, 0.88, 1.19, 175, LIME, u)
        s.box(a - Z * 36, 2.39, 2.66, 1.83, s.pearl, u)
        s.box(a - Z * 93, 2.39, 2.66, 1.83, s.pearl, u)
    s.flush("Millenia · lantern crown")


def crowns():
    for key, title, c, u, z, w in [
        (155988210, "CENTENNIAL", s.pt(-430, -188.5), s.az(-0.517), 156.41, 21.53),
        (172373821, "CONRAD", s.pt(-588.37, -189.35), s.az(-0.533), 96.2, 8.91),
        (326926564, "THE RITZ-CARLTON", s.pt(-452.8, 132.3), s.az(-0.532), 137.5, 9.34),
        (393090488, "PAN PACIFIC", s.pt(-607.23, -64.16), s.az(0.201), 113.52, 22.64),
        (742205656, "PARKROYAL", s.pt(-792, 12), s.az(-0.524), 70.37, 9.61),
        (172364975, "SWISSÔTEL", s.pt(-1195.66, -173.64), s.az(-0.11), 222.33, 24.11),
    ]:
        for d in (-1, 1):
            p = c + s.left(u) * w * d + Z * z
            mat = PINK if key == 172373821 else s.pearl
            s.box(p, 36, 1.54, 4.09, INDIGO, u)
            s.label(title, p + s.left(u) * d * 0.822, -u * d, 3.19, mat)
    c = s.pt(-611, -90, 129.42)
    s.rod(c, c + Z * 3.32, 11.7, s.nightglass, 36)
    s.rod(c + Z * 3.22, c + Z * 3.72, 12.04, s.ice, 36)
    s.rod(c + Z * 3.72, c + Z * 6.44, 11.96, s.slate, 36, 5.1)
    for i in range(24):
        a = c + s.az(i * pi / 12) * 11.6
        s.rod(a, a + Z * 3.3, 0.142, PLATINUM, 6)
    s.flush("Marina Centre · rooftop signs")


def skywalk(v):
    # The mall polygon spans both sides of the street. Only elevated volumes
    # pass above the fence. Truss piers sit behind the run-off and pit masks.
    r = v.road
    # OSM 474174793 spans Marina Square at level 1. The next two
    # pedestrian links at Esplanade and CityLink are below the track.
    k, width, span, z = 1429, 17.41, 56.61, 12.72
    u = s.heading(k)
    w = r.right[k]
    center = r.at(k, 0, z)
    feet = []
    for d in (-1, 1):
        p = center + w * d * (r.barrier(k, d) + 4.19)
        a = p.copy()
        a.z = v.floor(a) - 0.12
        feet.append(a)
        s.rod(a, p, 1.12, s.concrete, 8, 0.89)
        s.box(p - Z * 0.81, 5.22, width, 1.02, s.concrete, w)
        v.exclude(a, w, 2.52, 2.82)
        a = center + u * d * (width * 0.5)
        s.box(a + Z * 1.57, span, 0.62, 3.25, GLAZING, w)
        for x in range(-9, 10):
            t = a + w * (x * span / 19)
            s.box(t + Z * 1.49, 0.18, 0.72, 3.22, s.ivory, w)
            s.rod(
                t + w * 1.31 + Z * 2.97 + u * d * 0.29,
                t - w * 1.31 + u * d * 0.29,
                0.11,
                s.steel,
                5,
            )
        s.box(a + Z * 3.14, span, 0.77, 0.29, WARM, w)
    s.box(center - Z * 0.45, span, width, 0.98, PLATINUM, w)
    s.box(center + Z * 3.36, span, width, 0.48, s.slate, w)
    footing(s.flush("Raffles · elevated passage"), "walkway columns", feet)
