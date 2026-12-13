"""Landmarks on the former Silverstone airfield, away from Hamilton Straight."""

from math import cos, sin, pi
import studio as s
from trackside import Z

pearl = s.mat("Stand canopy", "ececea", 0.53, 0.09)
graphite = s.mat("Powder coated steel", "353941", 0.39, 0.31)
slate = s.mat("Club glass", "28444f", 0.23, 0.39)
sky = s.mat("Suite reflections", "4d7185", 0.23, 0.36)
linen = s.mat("Airfield · limestone", "b8ae8b")
copper = s.mat("Club brick", "8a5943")
leaf = s.mat("British racing green", "0d543d")
dark = s.mat("Woodcote cladding", "263a3a", 0.34, 0.26)


alloy = s.mat("Seamed aluminium", "c3c6c5", 0.34, 0.31)
board = s.mat("Grey timber", "918e85", 0.7)
cedar = s.mat("Weathered cedar", "70675f", 0.76)
feldspar = s.mat("Lime render", "ddd9d1", 0.74)
ink = s.mat("Entrance surround", "172830", 0.27, 0.36)


class Site:
    """An oriented footprint. Origin is the centre, y runs away from the spectators."""

    def __init__(self, v, x, y, dx, dy, w, d):
        self.p = s.pt(x, y)
        self.u = s.unit(s.pt(dx, dy))
        self.n = s.left(self.u)
        levels = [
            v.floor(self.p + self.u * (a * w) + self.n * (b * d)) for a in [-0.5, 0, 0.5] for b in [-0.5, 0, 0.5]
        ]
        self.p.z = max(levels) + 0.09
        self.drop = max(levels) - min(levels) + 0.49
        v.exclude(self.p, self.u, w + 0.82, d + 1.24)

    def at(self, x, y, z=0):
        return self.p + self.u * x + self.n * y + Z * z

    def box(self, x, y, z, w, d, h, m):
        s.box(self.at(x, y, z), w, d, h, m, self.u)

    def base(self, w, d, m=s.concrete):
        self.box(0, 0, -self.drop * 0.5, w, d, self.drop + 0.05, m)


def old_pits(v):
    """National pit lane, two long runs of roller shutters with the control room between."""
    s.group("05   /   Woodcote and the National pit straight")
    for x, y, w, count in [(-45.42, 35.31, 118.4, 23), (104.35, 23.14, 121.6, 24)]:
        site = Site(v, x, y, -0.996, 0.088, w, 18.25)
        box, p = site.box, site.at
        site.base(w, 18.06)
        box(0, 0, 2.34, w, 18, 4.72, pearl)
        pitch = w / count
        for i in range(count):
            a = (i + 0.5) * pitch - w * 0.5
            for side in [-1, 1]:
                box(a, side * 9.08, 1.95, pitch - 0.28, 0.19, 3.99, ink)
                for j in range(8):
                    box(a, side * 9.22, 0.35 + j * 0.431, pitch - 0.52, 0.14, 0.401, alloy)
            box(a, -9.31, 3.81, pitch - 0.51, 0.31, 0.44, leaf)
            box(a, -9.51, 4.56, pitch - 0.2, 0.23, 0.64, pearl)
            box(a, -9.68, 4.51, 0.79, 0.13, 0.42, ink)
            s.label(f"{count - i + (0 if x < 0 else 23)}", p(a, -9.76, 4.51), site.u, 0.329)
            if x < 0:
                box(a, -8.91, 6.63, pitch - 0.08, 3.48, 3.05, slate if i % 3 else sky)
                box(a, -10.79, 6.54, 0.138, 0.21, 3.23, alloy)
                box(a, -10.72, 7.09, pitch, 0.13, 0.082, graphite)
            else:
                box(a, 0, 4.95, 0.13, 18.32, 0.23, alloy)
        if x < 0:
            box(0, 0.25, 6.35, w, 15.15, 3.6, dark)
            box(0, -10.2, 5.16, w, 2.8, 0.55, pearl)
            box(0, 0, 8.33, w + 0.81, 22.43, 0.47, alloy)
            box(0, -11.3, 8.25, w + 0.72, 0.31, 0.72, leaf)
            v.graphics.panel(p(0, -11.49, 8.24), site.u, w, 0.72, "city", 15)
        else:
            box(0, 0.14, 4.86, w, 18.9, 0.23, alloy)
            for j in range(4):
                box((j - 1.5) * 26, 0.28, 5.13, 22.2, 2.43, 0.4, sky)
        s.flush("National garages and hospitality suites")
    # Raised glass-fronted control room above Woodcote.
    site = Site(v, -118.1, 44.2, -0.995, 0.104, 24.24, 18.2)
    site.base(24.2, 18.1)
    for j in range(4):
        z = 1.8 + 3.74 * j
        site.box(0, 0, z, 24, 18, 3.72, pearl)
        site.box(0, -9.21, z + 0.29, 23.77, 1.46, 2.33, slate if j < 2 else sky)
        site.box(0, -9.65, z + 1.69, 24.8, 4.41, 0.43, alloy)
        for k in range(11):
            site.box(k * 2.3 - 11.5, -10.01, z + 0.04, 0.11, 0.31, 2.92, graphite)
    site.box(0, 0, 15.05, 25.84, 23.12, 0.48, alloy)
    site.box(0, -10.34, 8.28, 22.03, 1.15, 2.2, ink)
    v.graphics.panel(site.at(0, -10.93, 8.28), site.u, 21.05, 2.17, "city", 2)
    s.rod(site.at(0, 0, 15.05), site.at(0, 0, 22.31), 0.105, graphite, 6)
    s.flush("Old race control")
    for i in range(22):
        k = 2584 + i * 14
        for d in (-1, 1):
            r = v.road
            x = 2.79 * d
            r.across(k + 2 * (d == 1), x - 1.34, x + 1.34, 0.09, pearl)
            for side in (-1, 1):
                r.marking(k - 2 + 2 * (d == 1), k + 2 * (d == 1), x + side * 1.35, 0.082)
    v.road.across(2705, -6.97, 6.97, 0.25)
    s.flush("Painted national grid")
    site = Site(v, -168, 42, -0.966, 0.257, 60.2, 18.36)
    site.base(60, 18)
    for k in range(3):
        site.box(0, 0, 2.02 + 3.69 * k, 60, 18, 3.73, slate)
        site.box(0, -7.92, 3.79 + 3.69 * k, 60.84, 6.14, 0.67, pearl)
        for i in range(30):
            site.box(-29 + 2 * i, -9.12, 2.02 + 3.69 * k, 0.11, 0.47, 3.67, graphite)
    site.box(0, 0, 11.39, 61.43, 22.91, 0.49, dark)
    site.box(27.6, -9.86, 7.23, 7.11, 3.62, 14.94, s.red)
    v.graphics.panel(site.at(1, -11.09, 7.53), site.u, 45.02, 1.07, "zero", 7)
    s.flush("Woodcote media centre")


def pavilion(v):
    """Wraparound glazing, rounded balcony ends and fabric canopy on the BRDC clubhouse."""
    site = Site(v, -260.78, 105.6, -0.725, -0.689, 35.72, 16.85)

    def oval(z, r, center=9):
        return [
            site.at(a * center + r * cos(t), r * sin(t), z)
            for a in (1, -1)
            for t in [(i / 12 - 0.5) * pi + (pi if a == -1 else 0) for i in range(13)]
        ]

    def slab(z, r, h, m):
        s.solid(oval(z, r), oval(z + h, r), m)

    slab(-site.drop, 8.57, site.drop + 0.06, s.concrete)
    for j in range(3):
        z = j * 4.13
        slab(z, 7.58, 4.06, slate)
        slab(z - 0.04, 9.19, 0.49, alloy)
        slab(z + 0.44, 9.12, 0.61, sky)
        for h in (0.59, 1.19, 1.54):
            for a, b in s.ring(oval(z + h, 9.16)):
                s.rod(a, b, 0.049, s.chrome, 5)
        for a, b in s.ring(oval(z + 0.3, 7.65)):
            m = max(1, round((b - a).length / 2))
            for k in range(m):
                p = a.lerp(b, k / m)
                s.rod(p, p + Z * 3.83, 0.071, leaf, 6)
    slab(12.04, 9.23, 0.56, pearl)
    for x in [-13, -6, 1, 8, 14]:
        p = site.at(x, 0, 16.39)
        s.rod(p - Z * 4, p + Z * 0.37, 0.079, pearl, 6)
        for y in [-10, 10]:
            for side in [-1, 1]:
                e = site.at(x + side * 3.6, y, 14.69)
                s.poly([p, e, site.at(x, y, 14.23)], pearl)
                s.poly([p, site.at(x + side * 3.6, 0, 15.11), e], pearl)
                s.rod(e, p, 0.082, alloy, 5)
    for k in [-13, -4, 5, 14]:
        s.rod(site.at(k, 0, 12.17), site.at(k, 0, 19.34), 0.083, pearl, 6)
    s.flush("BRDC · Brooklands Clubhouse")
    for x, y, ux, uy, width, depth, name in [
        (-168, 187, 0.743, 0.669, 51, 15.49, "Brooklands"),
        (-231, 62, -0.855, 0.517, 51, 12.46, "Woodcote"),
        (-145, 1598, -0.968, -0.25, 22, 19, "Stowe"),
    ]:
        hall = Site(v, x, y, ux, uy, width, depth)
        hall.base(width, depth, copper)
        for j in range(3):
            z = 1.93 + 3.66 * j
            hall.box(0, 0, z, width, depth, 3.74, dark if j == 0 else slate)
            hall.box(0, -depth * 0.5, z + 1.42, width + 0.46, 3.08, 0.58, pearl)
            for k in range(round(width / 2.2)):
                hall.box(2.2 * k - width * 0.5 + 0.4, -depth * 0.5, z, 0.19, 1.01, 3.58, alloy)
        hall.box(0, 0, 11.02, width + 1.05, depth + 2.94, 0.66, graphite)
        v.graphics.panel(hall.at(0, -depth * 0.5 - 1.56, 7.06), hall.u, width, 0.76, "city", round(width / 6.85))
        s.flush(name + " · observation suites")


def escapade(v):
    """Timber-clad wings shelter cantilevered balconies overlooking Copse."""
    s.group("06   /   Escapade, from Copse to Maggotts")
    omit = set()
    for idx, _, _, _, footprint in s.data["houses"]:
        if not (1526537312 <= idx <= 1526537404 or idx == 1412625067):
            continue
        pts = [s.pt(*p) for p in footprint]
        center = sum(pts, s.V()) / len(pts)
        if not (359 < center.x < 569 and -683 < center.y < -168):
            continue
        # Use the long axis to face the track, even when the building
        # is skewed away from the local road tangent for a better view.
        a, b = max(s.ring(pts), key=lambda edge: (edge[1] - edge[0]).length)
        n = s.unit(b - a)
        if n.x < 0:
            n = -n
        u = -s.left(n)
        width = max((p - center).dot(u) for p in pts) - min((p - center).dot(u) for p in pts)
        depth = max((p - center).dot(n) for p in pts) - min((p - center).dot(n) for p in pts)
        if depth < 12 or width < 4.5:
            continue
        omit.add(idx)
        c = (min((p - center).dot(n) for p in pts) + max((p - center).dot(n) for p in pts)) * 0.5
        e = (min((p - center).dot(u) for p in pts) + max((p - center).dot(u) for p in pts)) * 0.5
        center += n * c + u * e
        depth = min(depth, 26.7)
        width = min(width, 11.3)
        if not v.road.outside(center - n * (depth * 0.5 + 1.2), 1.2):
            center += n * 3.67
        house = Site(v, center.x, -center.y, u.x, -u.y, width, depth)
        box, p = house.box, house.at
        house.base(width, depth, graphite)
        box(0, 1.38, 1.6, width * 0.94, depth - 2.9, 3.31, feldspar)
        box(0, depth * 0.19, 4.61, width, depth * 0.6, 2.95, board)
        half = width * 0.5
        lip = -depth * 0.5
        for j in range(2):
            z = 3.03 + j * 3.18
            off = 0.69 if j else -0.57
            box(off, lip + 4.1, z + 1.49, width * 0.79, 5.2, 3.11, ink)
            box(off, lip + 1.43, z + 1.41, width * 0.74, 0.16, 2.66, sky if idx % 2 else slate)
            box(off, lip + 2.97, z, width * 0.85, 6.69, 0.29, graphite)
            box(off, lip + 0.49, z + 0.19, width * 0.81, 1.77, 0.18, board)
            box(off, lip - 0.32, z + 0.62, width * 0.84, 0.049, 0.73, slate)
            box(off, lip - 0.36, z + 1.12, width * 0.85, 0.051, 0.06, pearl)
            for k in range(-2, 3):
                box(off + width * 0.168 * k, lip + 1.29, z + 1.48, 0.093, 0.16, 2.78, ink)
            if not j:
                continue
            for d in (-1, 1):
                x = d * half
                wall = [
                    p(x, lip + 2.6, 1.66),
                    p(x, lip - 0.56, 9.63),
                    p(x, depth * 0.42, 8.15),
                    p(x, depth * 0.5, 3.07),
                ]
                s.solid(wall, [q - u * 0.33 * d for q in wall], board if j else cedar)
        for d in (-1, 1):
            x = d * (half - 0.18)
            for k in range(16):
                y = lip + (depth - 0.95) * k / 16
                s.rod(
                    p(x + d * 0.229, y, 3.41 + max(0, 2.3 - k)),
                    p(x + d * 0.229, y, 9.38 - k * 0.112),
                    0.032,
                    cedar,
                    4,
                )
        top = [
            p(x, y, z)
            for x, y, z in [
                (-half, lip - 0.66, 9.8),
                (half, lip - 0.66, 9.8),
                (half, lip + 7.4, 9.46),
                (-half, lip + 7.4, 9.46),
            ]
        ]
        s.solid([q - Z * 0.31 for q in top], top, ink, alloy)
        box(0, 4.51, 7.42, width * 0.87, 9.6, 0.34, alloy)
        box(0, 6.5, 8.12, width * 0.47, 4.27, 1.62, cedar)
    s.flush("Trackside residences · box frames and recessed terraces")
    club = Site(v, 475, 630, 0.135, 0.991, 30, 25.56)
    club.base(30, 25)
    for k in range(3):
        club.box(0, 0, 1.77 + 3.64 * k, 28.6, 25, 3.6, slate)
        club.box(-1, -1, 3.51 + 3.64 * k, 33.81, 27.7, 0.49, pearl)
        for j in range(14):
            club.box(-13 + j * 2, -12.62, 1.74 + 3.64 * k, 0.16, 0.18, 3.66, ink)
    club.box(3.79, 4.6, 12.71, 17.21, 12.04, 3.82, board)
    s.label("E S C A P A D E", club.at(0, -14.96, 7.18), club.u, 0.918)
    s.flush("Escapade · club and roof deck")
    return omit


def museum(v):
    """Converted hangar with an iridescent front screen and deep metal reveals."""
    site = Site(v, -443, 506, 0.986, -0.103, 38.32, 101)
    site.base(38.32, 101)
    site.box(0, 0, 5.42, 38.2, 101.08, 10.83, alloy)
    for side in (-1, 1):
        a, b = site.at(side * 20.12, 51.97, 10.59), site.at(0, 51.97, 13.98)
        c, d = site.at(side * 20.12, -52, 10.59), site.at(0, -52, 13.98)
        s.poly([a, b, d, c], graphite)
        s.poly([a, b, b - Z * 3.44], alloy)
        s.poly([c, d, d - Z * 3.44], sky)
        for i in range(51):
            x = i * 1.997 - 49.8
            site.box(19.14 * side, x, 5.41, 0.37, 0.138, 10.81, pearl)
            s.rod(site.at(20.11 * side, x, 10.63), site.at(0, x, 14.02), 0.055, alloy, 5)
    accents = [s.mat("Anodised sheet", m, 0.25, 0.46) for m in ["80999c", "71899a", "a09ba3", "97a3a3", "b2adbb"]]
    for i in range(36):
        x = (i - 17.5) * 1.06
        site.box(x, -50.76, 5.27, 1.02, 0.4, 10.54, slate if abs(x) < 5 else accents[(i // 3) % len(accents)])
    site.box(4.78, -51, 10.77, 29.28, 0.27, 2.61, ink)
    s.label("SILVERSTONE MUSEUM", site.at(4.78, -51.22, 10.78), site.u, 1.67)
    s.flush("Museum · hangar doors and rainscreen")


def hangars(v):
    s.group("07   /   Airfield and driving schools")
    museum(v)
    # Twin bays of the Stowe complex. The white barrel above the
    # training area is on the outside of Hangar Straight.
    for x, y, u, n, w, d in [
        (-34, 1197, 0.25, -0.968, 103, 13),
        (-214, 1506, -0.495, -0.869, 92, 34),
        (124, 1126, 0.28, -0.96, 65, 36),
        (-256, 687, 0.04, 1, 40, 27),
        (-325, 658, 1, -0.08, 106, 36),
        (-24, 99, 0.995, -0.093, 84, 17),
    ]:
        hall = Site(v, x, y, u, n, w, d)
        hall.base(w, d)
        hall.box(0, 0, 3.28, w, d, 6.56, linen)
        for k in range(round(w / 6)):
            a = (k - (round(w / 6) - 1) * 0.5) * 6
            hall.box(a, -d * 0.5, 2.87, 5.71, 0.27, 5.68, ink if k % 4 == 0 else alloy)
            hall.box(a, -d * 0.5 - 0.16, 4.86, 5.44, 0.13, 0.67, sky)
        for j in range(12):

            def roof(k, sign):
                return hall.at(
                    sign * (w * 0.5 + 0.62), (d * 0.5 + 0.56) * cos(k * pi / 12), 6.52 + 3.18 * sin(k * pi / 12)
                )

            s.poly([roof(j, -1), roof(j + 1, -1), roof(j + 1, 1), roof(j, 1)], pearl if j in (4, 7) else graphite)
            for side in (-1, 1):
                s.poly([roof(j, side), roof(j + 1, side), hall.at(side * (w * 0.5 + 0.62), 0, 6.53)], alloy)
        for k in range(round(w / 3)):
            a = 3 * k - w * 0.5
            for j in range(8):

                def lip(k):
                    return hall.at(a, (d * 0.5 + 0.55) * cos(k * pi / 8), 6.57 + 3.21 * sin(k * pi / 8))

                s.rod(lip(j), lip(j + 1), 0.064, alloy, 5)
        s.flush("Hangar and service doors")
    school = Site(v, 165, 1360, 0.203, 0.981, 30.5, 27.1)
    school.base(31, 24)
    school.box(0, 2, 5.28, 30.96, 23.83, 10.57, alloy)
    for z, r, h, m in [
        (-0.82, 12.78, 11.44, pearl),
        (10.15, 13.2, 0.54, alloy),
        (10.7, 8.28, 3.9, sky),
        (14.55, 10.75, 0.54, pearl),
    ]:
        s.rod(school.at(0, 0, z), school.at(0, 0, z + h), r, m, 36)
    school.box(0, -12.78, 6.23, 16.82, 0.3, 3.73, pearl)
    s.label("P O R S C H E", school.at(0, -12.96, 6.82), school.u, 1.62, s.red)
    s.label("Experience Centre", school.at(0, -12.96, 5.42), school.u, 0.88, ink)
    for i in range(33):
        p = school.at(8.36 * cos(i * pi / 16.5), 8.36 * sin(i * pi / 16.5), 10.55)
        s.rod(p, p + Z * 4.14, 0.07, s.steel, 5)
    s.flush("Porsche Experience Centre · drum and viewing gallery")


def build(v):
    import architecture

    old_pits(v)
    pavilion(v)
    houses = escapade(v)
    hangars(v)
    skip = {
        227332429,
        227342443,
        1412628537,
        227342448,
        227342445,
        227342451,
        227342453,
        227342460,
        227342442,
        227342461,
        360603862,
        169922886,
        169741718,
        1563730888,
        605869294,
        359389591,
        437429280,
        1412625066,
        359423684,
        169852620,
        169922678,
        436789622,
        804928141,
        359275250,
        804928149,
    }
    architecture.city(v, omit=skip | houses)
