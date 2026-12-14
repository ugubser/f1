"""Four corners of the Jeddah skyline, from race-week views along the Corniche."""

import studio as s
from architecture import city, rounded_tower
from jeddah_paddock import ALLOY, FRAME
from trackside import Z

SILVER = s.mat("Golden Tower · aluminium", "9fabb9", 0.24, 0.6)
SMOKE = s.mat("Glazing · Golden Tower", "303950", 0.19, 0.63)
CURTAIN = s.mat("Glazing · azure veil", "3f5b70", 0.18, 0.64)
VIOLET = s.neon("Spectrum · uplight", "8452fc", 2.58)
PIN = s.neon("Spectrum · pearl points", "ffe6b4", 1.54)
SAPPHIRE = s.neon("Spectrum · satin blue", "badaff", 1.36)
SUN = s.neon("Spectrum · hotel lights", "ffbf58", 2.84)
CORE = s.mat("Almasa · concrete", "8b776e", grain=2.3)
STEEL = s.mat("Almasa · exposed steel", "65423b", 0.77, 0.39)
BRICK = s.mat("Corniche · apartments", "d0b099", grain=5)


def golden(v, lights):
    # The tall blade stands on the east side of the first chicane. A dark
    # notch at the top interrupts an otherwise continuous stack of ledges.
    c = s.pt(-44, -414)
    u = s.unit(s.pt(-0.27, -0.96))
    w = s.left(u)
    v.exclude(c, u, 74, 58)
    s.box(c + Z * 3.64, 73.2, 55.7, 10.81, SMOKE, u)
    s.box(c + Z * 8.74, 74.08, 56.2, 0.74, SILVER, u)
    for k in range(-6, 7):
        for d in (-1, 1):
            q = c + u * k * 5.58 + w * d * 27.94
            s.box(q + Z * 4.21, 0.42, 0.63, 8.41, ALLOY, u)
            s.box(q + Z * 4.21 + w * 0.35 * d, 0.24, 0.135, 8.29, VIOLET, u)
    for i in range(-4, 5):
        s.box(c + u * i * 7.45 + Z * 9.46, 4.56, 8.6, 1.85, FRAME, u)
    s.box(c + Z * 100.36, 41.1, 30.32, 204.74, SMOKE, u)
    floor = 3.87
    for k in range(50):
        z = 9.25 + floor * k
        ledge = 0.57 if k % 5 else 0.88
        s.box(c + Z * z, 41.1 + ledge, 30.32 + ledge, 0.281, SILVER, u)
        s.box(c + Z * (z - 0.26), 41.39, 30.51, 0.25, FRAME, u)
        for d in (-1, 1):
            a = c + w * d * 15.24 + Z * (z + 1.92)
            if k == 44 and d == 1:
                s.box(a - u * 9.5 + w * 1.31, 22.1, 3.2, 5.64, s.nightglass, u)
                s.box(a - u * 9.5 + w * 2.98, 21.88, 0.17, 0.18, PIN, u)
            for i in range(-6, 7):
                p = a + u * i * 3.042
                if s.rng.random() < 0.19:
                    s.box(p + w * d * 0.13, 2.57, 0.13, 2.48, s.choice(s.rooms), u)
                s.box(p + w * d * 0.44 - Z * 1.76, 0.37, 0.17, 0.172, SAPPHIRE, u)
            for i in range(-4, 5):
                b = c + u * d * 20.66 + w * i * 3.13 + Z * (z + 1.93)
                s.box(b, 0.296, 0.24, 3.85, FRAME, u)
                if k % 2:
                    s.box(b + u * d * 0.36, 0.24, 0.29, 0.19, PIN, u)
    for d in (-1, 1):
        for k in range(-7, 7):
            a = c + w * 15.53 * d + Z * 105.9 + u * (k + 0.5) * 3.04
            s.box(a, 0.112, 0.24, 192.91, SILVER, u)
        for k in (-1, 1):
            a = c + u * k * 20.55 + w * d * 15.19
            s.box(a + Z * 105.9, 0.68, 0.73, 197.91, SILVER, u)
            s.box(a + Z * 207.9, 0.37, 0.37, 0.21, s.hot, u)
        lights.pool(c + w * d * 28 + Z * 11.09, 8.48, 34, (0.29, 0.099, 1), size=18)
    s.box(c + Z * 205.2, 40.87, 30.06, 5.42, SILVER, u)
    for i in range(5):
        s.box(c + Z * (203.1 + i), 41.47, 30.8, 0.39, SMOKE, u)
    s.flush("Golden Tower · LED curtain and crown")


def diamond(v):
    """Only the open floors and construction crane visible in the 2023 photos."""
    pts = [s.pt(*p) for p in s.data["landmarks"]["1244131504"][:-1]]
    a = s.pt(-146.2, -1751)
    v.exclude(a, s.X, 59, 51)
    s.box(a - Z * 0.29, 56.1, 47.05, 2.14, CORE)
    s.rod(a, a + Z * 67.4, 7.81, CORE, 16)
    for j in range(17):
        z = 0.74 + j * 4.09
        angle = j * 0.008

        def rotate(p):
            d = p - a
            return a + s.az(angle) * d.x + s.left(s.az(angle)) * d.y + Z * z

        floor = [rotate(p) for p in pts]
        s.solid(floor, [p + Z * 0.33 for p in floor], CORE)
        for i, p in enumerate(floor):
            b = p.lerp(a + Z * z, 0.088)
            if j < 16:
                s.rod(b, b + Z * 4.23, 0.43, CORE, 7)
                if i % 4 == 1:
                    s.rod(b, b.lerp(a + Z * z, 0.57) + Z * 4.14, 0.243, CORE, 6)
            else:
                s.rod(b, b + Z * 1.67, 0.078, STEEL, 5)
        if j > 13:
            for p, q in s.ring(floor):
                s.span(p + Z * 0.98, q + Z * 0.98, 0.12, 0.58, STEEL)
                s.rod(p, p + Z * 1.73, 0.08, STEEL, 5)
    q = a + s.pt(0, 4, 66.3)
    u = s.az(-0.24)
    w = s.left(u)
    for i in range(9):
        base = q + Z * 2.41 * i
        for e in (-1, 1):
            for d in (-1, 1):
                p = base + w * e * 0.87 + u * d * 0.87
                s.rod(p, p + Z * 2.41, 0.093, s.yellow, 6)
                s.rod(p, p + Z * 2.41 - u * d * 1.74, 0.072, s.yellow, 5)
                s.rod(p, p + Z * 2.41 - w * e * 1.74, 0.072, s.yellow, 5)
    head = q + Z * 20.21
    s.box(head - u * 11.54, 5.34, 3.23, 2.78, CORE, u)
    s.box(head + u * 2, 2.12, 2.25, 2.43, SMOKE, u)
    for j in range(-6, 17):
        p = head + u * (j * 2.23)
        s.rod(p, p + 2.23 * u, 0.161, s.yellow, 5)
        s.rod(p + Z * 1.26, p + Z * 1.26 + u * 2.23, 0.117, s.yellow, 5)
        s.rod(p, p + Z * 1.26 + u * 2.23, 0.101, s.yellow, 5)
    s.rod(head, head + Z * 5.86, 0.202, s.yellow)
    for x in (-12.42, 13.8, 36):
        s.rod(head + Z * 5.86, head + u * x, 0.052, FRAME)
    s.box(head + u * 37.8, 0.53, 0.53, 0.55, s.hot, u)
    s.flush("Almasa · unfinished floors, rebar and crane")


def sail(v, lights):
    # 65 levels including the podium. The seaward and city edges finish at
    # different heights. Staggered fins catch the light like a diagonal net.
    pts = [s.pt(*p) for p in s.data["landmarks"]["1041158265"][:-1]]
    c = sum(pts, s.pt(0, 0)) / 4
    u = s.unit(pts[0] - pts[1])
    w = s.left(u)
    v.exclude(c, u, 145, 101)
    s.solid([p - Z * 3 for p in pts], [p + Z * 15.86 for p in pts], CURTAIN)
    for j in range(4):
        for p, q in s.ring(pts):
            s.span(p + Z * (j * 3.91 + 3.98), q + Z * (j * 3.91 + 3.98), 1.41, 0.55, ALLOY)

    def point(x, y, z):
        return c + u * x + w * (y + 4) + Z * z

    def height(x):
        return 254.9 + x * 0.213

    corners = [(-42, -16.5), (42, -16.5), (42, 16.5), (-42, 16.5)]
    s.solid([point(x, y, 13.71) for x, y in corners], [point(x, y, height(x)) for x, y in corners], SMOKE)
    for j in range(61):
        z = 16.94 + j * 3.91
        for d in (-1, 1):
            a = point(0, d * 16.78, z)
            s.box(a, 84.12, 1.83, 0.38, SILVER, u)
            s.box(a + Z * 0.71, 84.08, 0.24, 1.34, CURTAIN, u)
            for k in range(-10, 11):
                x = k * 3.92
                p = a + u * x
                if z + 2.68 > height(x):
                    continue
                if (k + j) % 3 == 0:
                    s.box(p + w * d * 0.52 + Z * 2.12, 3.27, 0.27, 2.93, s.rooms[(j + 2 * k) % 4], u)
                if (k + j) % 2 == 0:
                    for i in (-1, 1):
                        b = p + w * d * 1.1
                        s.rod(b, b + Z * 3.91 + u * i * 1.94, 0.112, ALLOY, 5)
                    s.box(p + w * d * 1.13 + Z * 2.01, 0.88, 0.21, 1.14, SUN, u)
            q = point(d * 42.19, 0, z)
            s.box(q, 0.88, 33.2, 0.341, ALLOY, u)
            for k in range(-4, 5):
                if (k + j) % 2 == 0:
                    s.box(q + u * d * 0.47 + w * k * 3.74 + Z * 2.07, 0.27, 0.94, 1.17, SUN, u)
    for a, b in s.ring(corners):
        p = point(*a, height(a[0]))
        q = point(*b, height(b[0]))
        s.rod(p, q, 0.42, PIN, 6)
        s.rod(point(*a, 15), p, 0.63, SILVER, 6)
        s.rod(point(*a, 15) + w * 0.51, p + w * 0.51, 0.294, SUN, 6)
        lights.pool(point(*a, 21), 6.19, 59, (1, 0.78, 0.49), size=19)
    s.flush("Sail · angled parapet and staggered balcony lights")


def hotels(v, lights):
    # Indicative lower blocks along the east service road and beyond T27.
    clusters = [
        (209, 375, 47, 29, 15, -0.34),
        (261, 424, 31, 39, 11, -0.29),
        (256, 617, 46, 32, 13, 0.23),
        (215, 695, 37, 28, 11, 0.36),
        (-135, -655, 37, 26, 10, -0.2),
        (-92, -574, 34, 33, 9, 0.17),
        (186, 1167, 56, 34, 37, 0.39),
        (225, 1254, 43, 38, 27, 0.39),
        (133, 1315, 42, 36, 26, 0.35),
    ]
    for x, y, width, depth, floors, angle in clusters:
        c = s.pt(x, y)
        u = s.az(angle)
        v.exclude(c, u, width + 4, depth + 4)
        if floors > 12:
            rounded_tower(c, u, width, depth, floors, 4.1, SMOKE, BRICK)
        else:
            s.tower(c, width, depth, floors * 3.56, BRICK, u)
            s.flush("Corniche · hotel blocks")
        lights.pool(c + Z * 14 - s.X * 26, 5.15, 44, (1.0, 0.63, 0.31), size=18)
    return clusters


def build(v, lights):
    s.group("10   /   Waterfront towers and the east district")
    golden(v, lights)
    diamond(v)
    sail(v, lights)
    clusters = hotels(v, lights)
    # Dedicated clubhouse and concert space use their own models.
    omit = {1258744092, 1258945353}
    footprints = [(s.pt(x, y), max(width, depth) * 0.78) for x, y, width, depth, _, _ in clusters]
    for key, _, _, _, coords in s.data["houses"]:
        if key in omit:
            continue
        pts = [s.pt(*p) for p in coords]
        mid = sum(pts, s.pt(0, 0)) / len(pts)
        if any((mid - c).length < radius for c, radius in footprints):
            omit.add(key)
    city(v, omit)
    for key, _, _, distance, coords in s.data["houses"]:
        if key not in omit and distance < 1400:
            v.blocks.add([s.pt(*p) for p in coords])
