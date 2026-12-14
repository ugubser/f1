"""Temporary facilities for the 2024 race. Distances refer to the race lap.

Deck lengths and rake are estimates. Use chords for the long banks so that
they face the street rather than following every change of the racing line.
"""

import studio as s
from trackside import Z, footing
from vegas_lights import CYAN, GOLD, PINK


def alignment(v, k, d, offset, length):
    r = v.road
    half = round(length * 0.42)
    a = r.roadside((k - half) % s.N, d)
    b = r.roadside((k + half) % s.N, d)
    p = r.at(k, offset * d)
    u = s.unit(b - a) * -d
    w = s.left(u)
    ground = [v.floor(p + u * (i * length / 8) + w * y) for i in range(-4, 5) for y in [0, 9]]
    p.z = max(max(ground) - 0.37, p.z)
    return p, u


def bank(v, name, k, d, setback, length, rows, sign, trim, deck=2.1):
    pos = alignment(v, k, d, setback, length)
    p, u, w = v.stand(name, k, d, setback, length, rows, deck=deck, banner=sign, footprint=pos)
    high = p + w * (0.84 * rows) + Z * (deck + rows * 0.405)
    # Back fence, numbered section markers, stair stringers and work
    # lights on the back row. Keep the temporary seating open to the sky.
    s.box(high + Z * 0.43, length, 0.1, 1.33, s.navy, u)
    for z in (0.97, 1.12):
        s.box(high + Z * z, length + 0.04, 0.17, 0.077, trim, u)
    n = round(length / 15)
    for j in range(n + 1):
        a = high + u * ((j / n - 0.5) * length)
        s.rod(a - Z * 0.26, a + Z * 2.55, 0.06, s.steel, 6)
        s.box(a + Z * 2.58 - w * 0.37, 0.98, 0.95, 0.14, s.iron, u)
        s.box(a + Z * 2.48 - w * 0.43, 0.91, 0.81, 0.08, s.tube, u)
        if j == n:
            continue
        q = a + u * (0.5 * length / n) + Z * 0.51
        s.box(q - w * 0.08, 2.75, 0.17, 0.74, s.black, u)
        s.label(f"{j + 1:02d}", q - w * 0.18, u, 0.73, s.pearl)
    s.flush(name + " · LED rails")


def lounge(v, name, k, d, setback, length, levels, sign, trim, depth=10.2):
    pos = alignment(v, k, d, setback, length)
    p, u, w = v.hospitality(
        name, k, d, setback, length, levels=levels, sign=sign, roof=False, depth=depth, footprint=pos
    )
    for j in range(levels + 1):
        a = p + Z * (1.0 + j * 3.42)
        s.box(a - w * 0.12, length + 0.21, 0.4, 0.18, trim, u)
        if j == levels:
            break
        # Light from within the suites and small lights between mullions.
        bays = round(length / 8.5)
        for i in range(bays):
            q = a + u * (length * ((i + 0.5) / bays - 0.5)) + w * 2.8
            s.box(q + Z * 2.81, length / bays - 0.6, 0.083, 0.21, s.gold, u)
            s.box(q + Z * 3.15 - w * 1.49, 1.87, 0.39, 0.084, s.tube, u)
    s.screen(p + Z * (2.24 + levels * 3.42) + w * 0.35, u, min(length - 2, 32), 2.31, name, trim, s.black)
    s.flush(name + " · suite lighting")


def harmon(v):
    s.group("08a  /   East Harmon · Grand Prix Plaza")
    bank(v, "PG1 · main grandstand", 59, 1, 15.6, 251, 32, "zero", s.pearl, 3.1)
    lounge(v, "SKYBOX", 65, 1, 46.5, 167, 5, "club", GOLD)
    lounge(v, "EAST HARMON", 238, 1, 16, 57, 3, "club", s.hot)
    # Four separate runs, with a break for the footbridge before Turn 4.
    lounge(v, "PG2", 502, 1, 18.7, 46, 2, "bull", s.hot)
    lounge(v, "RED BULL", 576, 1, 17.1, 59, 3, "bull", s.hot)
    lounge(v, "PG3", 644, 1, 14.8, 41, 3, "bull", s.hot)
    lounge(v, "VEGAS CLUB", 635, -1, 24, 65, 2, "club", GOLD)
    s.group("08b  /   Koval Lane · Flamingo and South Koval")
    lounge(v, "SOUTH KOVAL", 801, -1, 15.6, 82, 3, "club", s.pearl)
    lounge(v, "CHAMPIONS CLUB", 930, -1, 15.6, 106, 3, "event", CYAN)
    bank(v, "Flamingo", 1287, -1, 13.9, 156, 20, "city", s.hot)
    lounge(v, "FLAMINGO", 1434, -1, 15, 64, 2, "zone", PINK)
    for k, d, r, w in [(304, 1, 36, 18), (436, 1, 18, 14), (865, 1, 19, 11), (1278, 1, 16, 11), (1486, 1, 14, 11)]:
        v.screen(k, d, r, w)


def stage(v):
    """Festival stage on the inside of the T-Mobile zone, facing the Sphere."""
    u = -s.X
    w = s.left(u)
    a = s.pt(-69, -1081)
    a.z = v.floor(a)
    v.exclude(a, u, 49, 23)
    feet = []
    for x in (-21.5, -16, 16, 21.5):
        for y in (-9, 9):
            p = a + u * x + w * y
            b = p.copy()
            b.z = v.floor(b) - 0.1
            feet.append(b)
            s.rod(b, p + Z * 16.8, 0.43, s.slate, 6)
            s.rod(p + Z * 1.4 - w * 0.34, p + Z * 16.9 - w * 0.34, 0.14, PINK, 6)
    footing(s.flush("Stage uprights"), "stage feet", feet)
    s.box(a + Z * 0.68, 45, 19, 1.67, s.navy, u)
    s.box(a + Z * 16.72, 45.4, 20.4, 0.96, s.black, u)
    for d in (-1, 1):
        q = a + w * d * 10.27
        s.box(q + Z * 16.66, 45.45, 0.15, 0.61, PINK, u)
        v.graphics.panel(q + Z * 16.74 + w * d * 0.1, -u * d, 45.28, 0.57, "mobile", 4)
        q = a + u * d * 19 - w * 9
        s.box(q + Z * 8.7, 4.3, 0.5, 14.5, s.black, u)
        for j in range(12):
            s.box(q + Z * (j * 1.13 + 2.65) - w * 0.32, 3.9, 0.21, 0.61, PINK if j % 2 == 0 else s.indigo, u)
    s.box(a + Z * 9 + w * 4, 33.1, 1, 14, s.black, u)
    v.graphics.panel(a + Z * 8.72 + w * 3.4, u, 25, 13, "video")
    s.screen(a + Z * 10 + w * 4.6, -u, 31, 9.5, "T   STAGE", s.white, PINK, 4)
    for i in range(-6, 7):
        p = a + Z * 16.1 + u * (i * 2.49) - w * 7.81
        s.rod(p, p - Z * 0.97 - w * 0.46, 0.46, s.iron)
        s.rod(p - Z * 0.97 - w * 0.46, p - Z * 1.11 - w * 0.54, 0.37, s.tube if i % 2 == 0 else PINK)
    s.flush("T-Mobile · stage and sound arrays")


def sphere(v):
    s.group("08c  /   T-Mobile Zone · Sphere")
    bank(v, "SG1", 1645, 1, 15.8, 126, 23, "mobile", PINK)
    bank(v, "SG6", 1654, -1, 14.55, 117, 18, "mobile", PINK)
    bank(v, "SG5", 1768, -1, 14.8, 47, 13, "mobile", PINK)
    bank(v, "SG2", 1838, 1, 13.65, 66, 24, "mobile", PINK)
    bank(v, "SG3", 1939, 1, 14.05, 79, 26, "mobile", PINK)
    bank(v, "SG4", 1998, 1, 19, 34, 19, "mobile", PINK)
    lounge(v, "CLUB MAGENTA", 1906, -1, 20, 63, 2, "mobile", PINK)
    lounge(v, "T-MOBILE", 2114, 1, 20, 49, 2, "mobile", PINK)
    for k, d, r, w in [(1548, -1, 26, 15), (1789, 1, 17, 14), (1969, -1, 19, 12), (2182, 1, 18, 13)]:
        v.screen(k, d, r, w)
    stage(v)


def strip(v):
    s.group("08d  /   Las Vegas Boulevard and West Harmon")
    # The long terrace is on the lake side of the Boulevard. Three
    # independent decks follow the kerb and allow for the access routes.
    for k, w in [(4564, 66), (4640, 73), (4718, 72)]:
        lounge(v, "B E L L A G I O", k, 1, 12.2, w, 2, "club", GOLD, 12.36)
    lounge(v, "CAESARS PALACE", 4185, 1, 19, 83, 2, "club", GOLD)
    bank(v, "HG2", 5763, 1, 15.1, 79, 18, "air", s.pearl)
    bank(v, "HG1", 5871, 1, 16, 79, 23, "city", s.hot)
    v.screen(5693, 1, 17, 13)
    v.screen(5948, 1, 14, 11)
