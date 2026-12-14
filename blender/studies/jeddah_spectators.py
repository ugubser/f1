"""Main stand, Central A–D and the lit wheel behind the Turn 8 apron."""

from math import cos, sin, tau

import studio as s
from floodlights import bank
from gondolas import cabins
from jeddah_club import video
from jeddah_paddock import ALLOY, FRAME, GLASS
from trackside import Z, footing

MOON = s.neon("Spectrum · white rim", "e8f4ff", 3.7)
ROSE = s.neon("Spectrum · pink wheel", "ff2673", 3.9)
BLUE = s.neon("Spectrum · sapphire", "608aff", 3.25)
ROOF = s.mat("Grandstand · charcoal membrane", "34313b", grain=2.1)


def wheel(v, lights):
    c = s.pt(-306.5, -1351)
    u = s.unit(s.pt(1, -0.23))
    w = s.left(u)
    radius = 27.4
    n = 36
    c.z = v.floor(c) + 30.68
    v.exclude(c, u, 2 * radius + 3, 20)
    s.scene["wheel"] = [c.x, c.z, -c.y, w.x, w.z, -w.y]
    s.box(c - Z * 30.44, 28, 16.43, 1.86, ALLOY, u)
    feet = []
    for d in (-1, 1):
        hub = c + w * d * 3.05
        legs = []
        for k in (-1, 1):
            p = c + u * k * 12.7 + w * d * 7.78
            p.z = v.floor(p) - 0.18
            legs.append(p)
            feet.append(p)
            s.box(p + Z * 1.23, 3.37, 3.31, 2.88, s.iron, u)
            s.rod(p, hub, 0.79, ALLOY, 9, 0.48)
            s.rod(p + w * d * 0.78, hub + w * d * 0.46, 0.115, ROSE, 6)
            s.rod(p + u * k * 0.79, hub + u * k * 0.47, 0.107, MOON, 6)
        for f in (0.22, 0.43, 0.68):
            s.rod(*(p.lerp(hub, f) for p in legs), 0.19, FRAME, 6)
        s.rod(c, hub, 1.29, FRAME, 18)
        for r, t, mat in [(2.24, 0.14, ALLOY), (2.06, 0.32, ROSE), (1.64, 0.39, MOON)]:
            s.rod(hub, hub + w * d * t, r, mat, 32)
    footing(s.flush("The fair · A frames and pedestal"), "Ferris wheel piers", feet)

    def at(j, d, r=radius):
        a = tau * j / n
        return c + (u * cos(a) + Z * sin(a)) * r + w * d

    for j in range(n):
        s.rod(at(j, -1.61, 25.14), at(j, 1.61, 25.14), 0.117, FRAME, 6)
        for k in (-1, 1):
            y = k * 1.61
            p = at(j, y)
            inner = at(j, y, 25.14)
            s.rod(p, at(j + 1, y), 0.124, ALLOY, 6)
            s.rod(p, at(j + 1, y, 25.14), 0.073, FRAME, 5)
            s.rod(inner, at(j + 1, y, 25.14), 0.11, ALLOY, 6)
            s.rod(p, at(j, k * 1.06), 0.189, ALLOY, 7)
            s.rod(p, c + w * y, 0.094, ALLOY, 6)
            s.rod(at(j, y, 2.3), at(j + 3, y, 25.13), 0.038, ALLOY, 4)
            t = k * 1.774
            for r, m in ((27.42, MOON), (21.15, ROSE), (14.11, ROSE), (8.61, MOON)):
                s.rod(at(j, t, r), at(j + 1, t, r), 0.096, m, 5)
            s.rod(at(j, t, 1.35), at(j, t, 10.05), 0.173, MOON, 6)
            s.rod(at(j, t, 10.05), at(j, t, 27.43), 0.103, MOON if j % 3 == 0 else ROSE, 6)
    s.flush("WheelRim · concentric rose and white LEDs")
    cabins(at, n, ALLOY, GLASS, s.white, FRAME, ROSE, MOON)
    for k in (-1, 1):
        lights.pool(c + w * k * 7 - Z * 18, 5.47, 33, (1, 0.18, 0.37), size=13)
    # The vertical strip just to the right of the wheel on the outbound run.
    p = s.pt(-241, -1309)
    p.z = v.floor(p) - 0.13
    v.exclude(p, u, 12, 12)
    s.rod(p, p + Z * 55.2, 1.11, FRAME, 12, 0.82)
    for j in range(8):
        a = s.az(j * tau / 8)
        s.rod(p + a * 1.13, p + a * 0.84 + Z * 55, 0.123, ROSE if j % 3 else BLUE, 6)
    for j in range(6):
        s.rod(
            p + Z * (54 + j * 0.43), p + Z * (54.36 + j * 0.43), 1.75 - j * 0.27, MOON if j % 2 else ROSE, 12
        )
    footing(s.flush("Festival · illuminated drop tower"), "Fair tower", [p])


def main_stand(v, lights):
    points = s.data["landmarks"]["1154622779"]
    a = s.pt(*points[5])
    u = s.unit(s.pt(*points[0]) - a)
    w = -s.left(u)
    a.z = 0.97
    for name, x, length in (("Main A", 67, 132), ("Main B", 205, 132)):
        c = a + u * x
        v.stand(name, 12, 1, 16, length, 18, deck=2.19, banner="banner", footprint=(c, -u))
        h = 2.19 + 18 * 0.405 + 4.72
        top = c + Z * h + w * 6.86
        s.box(top, length + 0.66, 17.72, 0.38, ROOF, u)
        for offset in (-8.72, 8.72):
            s.box(top + w * offset, length + 0.69, 0.28, 0.74, ALLOY, u)
            s.box(top + w * offset * 1.021, length + 0.7, 0.21, 0.082, MOON, u)
        feet = []
        for j in range(12):
            p = top + u * ((j - 5.5) * length / 11)
            b = p + w * 8.62
            f = b.copy()
            f.z = v.floor(f) - 0.143
            feet.append(f)
            s.rod(f, b, 0.225, ALLOY)
            s.rod(b - Z * 4.28, p - w * 2.41 - Z * 0.11, 0.12, s.steel, 6)
            for dy in (-0.4, -1.13):
                s.rod(b + Z * dy, p - w * 8.67 + Z * dy, 0.104, FRAME, 6)
            for k in range(15):
                x1 = b - w * (k * 1.14)
                s.rod(
                    x1 - Z * (0.41 if k % 2 else 1.11),
                    x1 - w * 1.14 - Z * (1.11 if k % 2 else 0.41),
                    0.043,
                    ALLOY,
                    5,
                )
            if j % 2 == 0:
                bank(p - w * 8.79 + Z * 0.33, -w, cols=4)
                lights.pool(p - w * 6.23 - Z * 2.39, 4.22, 27, (0.85, 0.89, 1), size=13)
            if j < 11:
                s.box(p + u * 6 - w * 0.43 - Z * 0.54, 9.14, 0.23, 0.11, s.pearl, u)
        footing(s.flush(name + " · roof beams"), "grandstand pylons", feet)
        for j, letter in enumerate("SAUDI" if name == "Main B" else "ARABIA"):
            ob = s.label(letter, top - u * (j - 2.5) * 21.45 + Z * 0.253, -u, 13.71, s.pearl)
            ob.rotation_euler = s.Matrix([-u, w, Z]).transposed().to_euler()


# Temporary decks, front edges read against the 2024 event map.
CENTRAL = [
    ("A", -208, -902, 86, 19, -0.341),
    ("B", -271, -986, 109, 21, -1.47),
    ("C", -330, -1289, 77, 18, -1.731),
    ("D", -264, -1402, 70, 18, -2.56),
]


def central(v, lights):
    for name, x, y, width, rows, angle in CENTRAL:
        p = s.pt(x, y)
        p.z = v.floor(p) + 0.22
        u = s.az(angle)
        v.stand("Central " + name, 935, 1, 14, width, rows, deck=2.41, banner="event", footprint=(p, u))
        for j in (-1, 0, 1):
            lights.pool(
                p + u * j * width * 0.35 + s.left(u) * 2 + Z * 13, 3.67, 31, (0.82, 0.79, 1), size=17
            )
        for j in range(10):
            a = p + u * (j - 4.5) * width * 0.1 + s.left(u) * (rows * 0.84 - 0.28) + Z * (2.4 + rows * 0.405)
            s.rod(a, a + Z * 1.7, 0.093, s.white)
            s.rod(a + Z * 1.6, a + u * width * 0.1 + Z * 1.6, 0.104, ROSE if name in "CD" else BLUE)
        s.flush("Central " + name + " · rim")
    for x, y, size, a in [
        (-278, -841, 9.4, 0),
        (-325, -1120, 10, 1.66),
        (-342, -1193, 10, 1.94),
        (-219, -1448, 10, 1.66),
        (-364, -1454, 10, 0.39),
        (-231, -714, 9, 0.25),
    ]:
        video(v, lights, s.pt(x, y), s.az(a), size)


def build(v, lights):
    s.group("06   /   Main grandstand and Central festival")
    main_stand(v, lights)
    wheel(v, lights)
    central(v, lights)
