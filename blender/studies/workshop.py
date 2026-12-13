"""Reusable open pit garages, equipment, control desks and light gantries.

The local positive X axis reads left to right when viewed from pit lane.
Positive Y always goes into the paddock. Rooflines and paddock buildings
are constructed separately for each circuit.
"""

from math import sin, pi, ceil

import studio as s
from events import palette
from park import library, reuse
from trackside import Z, footing, instance


class Pit:
    def __init__(self, venue):
        self.v = venue
        self.staff = library(
            [
                "engineer-in-hard-hat",
                "oil-rig-worker",
                "tourist-with-camera",
                "woman-in-casual-clothes",
                "middle-aged-man",
            ]
        )
        self.trim = palette(
            "Garage strips", "305ad4 22c8b7 e6162b ff8000 007c60 3292c8 097be3 5777ea 34ea40 d9ddda"
        )
        self.screen = s.mat("Timing screens", "23668f", 0.17, glow=0.31)
        tread = s.mat("Slicks", "23242b", 0.94)

        def cart():
            for x in (-0.76, 0.76):
                for y in (-0.35, 0.35):
                    p = s.V((x, y, 0))
                    s.rod(p, p + Z * 1.48, 0.034, s.steel, 5)
            for z in (0.38, 1.12):
                for j in range(4):
                    p = s.V(((j - 1.5) * 0.38, 0, z))
                    for half, r, mat in [(0.173, 0.346, tread), (0.178, 0.21, s.iron), (0.18, 0.1, s.black)]:
                        s.rod(p - s.X * half, p + s.X * half, r, mat, 14)

        self.tyres = s.prototype(cart)
        self.tyres.name = "Static_wheel_carts"

    def garage(self, n, p, u, width=24.0, reach=6.1, doors=2):
        """Open bays sharing one service area. p is the sill at pavement height."""
        v = self.v
        w = s.left(u)
        color = self.trim[n]
        v.exclude(p + w * 4.5, u, width, 10.5)

        def q(x, y, z):
            return p + u * x + w * y + Z * z

        def block(x, y, z, dx, dy, dz, m):
            s.box(q(x, y, z), dx, dy, dz, m, u)

        block(0, 4.46, -0.32, width, 10.24, 0.64, s.concrete)
        block(0, 8.65, 1.92, width, 0.47, 4.4, s.iron)
        block(0, 4.49, 4.38, width, 12.06, 0.78, s.white)
        surface = s.flush(f"Workshop {n + 1:02d} · sill and opening")
        surface["support_layer"] = "garage"
        for door in range(doors):
            x = ((door + 0.5) / doors - 0.5) * width
            half = width / (2 * doors) - 0.26
            side = -1 if x < 0 else 1
            block(x, -0.09, 3.68, half * 2 + 0.18, 0.77, 0.73, s.iron)
            v.graphics.panel(q(x, -0.49, 3.68), u, half * 2 - 0.21, 0.67, f"team{n}")
            block(x, 0.94, 3.83, half * 1.85, 0.23, 0.11, s.lamp)
            for y in (2.9, 5.2, 7.4):
                block(x, y, 3.84, half * 1.74, 0.37, 0.12, s.lamp)
            for d in (-1, 1):
                a = x + d * half
                block(a, 4.1, 1.97, 0.38, 8.64, 4.13, s.iron)
                block(a, -0.28, 1.97, 0.38, 0.23, 4.13, color)
                block(a, 4.04, 2.3, 0.44, 8.14, 0.58, color)
                for y in (2.8, 5.1):
                    block(a - d * 0.75, y, 0.62, 1.07, 2.06, 1.24, color)
                    block(a - d * 0.75, y, 1.28, 1.09, 2.1, 0.07, s.iron)
                    for j in range(4):
                        block(a - d * 0.76, y - 1.05, 0.32 + j * 0.24, 0.87, 0.06, 0.047, s.chrome)
                block(x + d * half * 0.47, 7.89, 1.41, half - 0.34, 0.88, 2.82, color)
                block(x + d * half * 0.47, 7.42, 2.01, half - 0.53, 0.09, 0.96, self.screen)
            block(x + side * (half - 0.52), 0.26, 0.49, 0.27, 0.37, 0.98, s.red)
            for j in (-1, 1):
                foot = q(x + j * half * 0.61, 1.29, -0.008)
                ob = instance(self.tyres, foot, u)
                footing(ob, "wheel carts", layer="garage")
                worker = s.choice(["engineer-in-hard-hat", "oil-rig-worker"])
                reuse(
                    self.staff[worker],
                    q(x + j * 0.86, s.uniform(0.55, 2.57), -0.006),
                    u,
                    s.uniform(0.87, 1.01),
                    "garage",
                )

            # Folded air booms and yellow feed points over the outer service apron.
            if not x:
                continue
            boom = q(side * 2.1, -reach, 3.49)
            for h in (3.42, 3.96):
                s.rod(q(side * 3.37, 0.26, h), boom, 0.074, s.steel, 6)
            s.box(boom, 0.28, 0.41, 0.22, s.gold, u)

            def hose(j):
                t = j / 12
                return boom + u * (side * 1.12 * t) + w * ((reach + 0.22) * t * t) - Z * (2.4 * sin(t * pi * 0.62))

            for j in range(12):
                s.rod(hose(j), hose(j + 1), 0.032, s.black, 5)
        s.flush(f"Workshop {n + 1:02d} · services")

    def desk(self, n, p, u, pitch=2.62):
        """The reference point is the front edge of the wall, facing the race."""
        color = self.trim[n]
        w = s.left(u)
        span = 5 * pitch + 0.22
        s.box(p + w * 0.77 + Z * 0.52, span, 1.02, 1.05, s.iron, u)
        s.box(p + w * 0.72 + Z * 2.48, span + 0.56, 1.73, 0.17, s.white, u)
        s.box(p - w * 0.16 + Z * 2.45, span + 0.57, 0.12, 0.32, color, u)
        for j in range(-2, 3):
            c = p + u * (j * pitch)
            s.box(c + w * 0.47 + Z * 1.63, pitch - 0.046, 0.148, 1.04, s.iron, u)
            s.box(c + w * 0.96 + Z * 1.13, pitch - 0.05, 0.81, 0.061, s.white, u)
            for d in (-1, 1):
                screen = c + w * 0.56 + Z * 1.64 + u * (d * pitch * 0.24)
                s.box(screen, pitch * 0.42, 0.06, 0.82, self.screen, u)
                for k in range(4):
                    s.box(
                        screen + w * 0.038 + Z * (0.25 - k * 0.13),
                        pitch * (0.19 + 0.05 * k),
                        0.016,
                        0.036,
                        s.white if k % 2 else color,
                        u,
                    )
            s.box(c - u * pitch * 0.48 + w * 0.78 + Z * 1.21, 0.068, 0.18, 2.46, s.chrome, u)
            s.box(c + w * 1.24 + Z * 0.79, 0.59, 0.21, 1.57, s.black, u)
            s.box(c + w * 1.07 + Z * 0.72, 0.61, 0.51, 0.93, s.slate, u)
            if (n + j) % 4:
                top = c + w * 1.056 + Z * 1.57
                s.rod(top - Z * 0.54, top, 0.18, color, 6, 0.24)
                s.rod(top + Z * 0.08, top + Z * 0.36, 0.122, s.bark, 7)
                s.rod(top + Z * 0.29, top + Z * 0.41, 0.138, s.iron, 8, 0.094)
                for d in (-1, 1):
                    e = top + u * (d * 0.2)
                    elbow = e - Z * 0.23 + w * 0.022
                    s.rod(e, elbow, 0.08, color, 5)
                    s.rod(elbow, elbow - w * 0.31 - Z * 0.09, 0.062, s.bark, 5)
                    ear = top + Z * 0.232 + u * d * 0.11
                    s.rod(ear, ear + u * d * 0.054, 0.079, s.black, 7)
        s.flush("Pit wall · engineer headsets and timing desk")


def signal_bridge(v, station, center=0, spans=None, height=7.68):
    """Spanning steel start gantry. All lenses are unlit, independent of replay time."""
    r = v.road
    c = r.at(station)
    u = r.right[station]
    f = s.left(u)
    left, right = spans or (r.barrier(station, -1) + 0.83, r.barrier(station, 1) + 0.83)
    length = left + right
    a = c - u * left
    for x in (0, length):
        for d in (-1, 1):
            p = a + u * x + f * d * 0.68
            s.box(p + Z * (height * 0.5), 0.32, 0.31, height + 1.69, s.iron, u)
            s.box(p + Z * 0.7, 0.48, 0.55, 2.1, s.slate, u)
    for d in (-1, 1):
        p = a + f * d * 0.68 + Z * height
        for h in (0, 1.04):
            s.rod(p + Z * h, p + u * length + Z * h, 0.105, s.iron, 6)
        num = ceil(length)
        for j in range(num):
            q = p + u * (j * length / num)
            s.rod(q + Z * (j % 2), q + u * (length / num) + Z * ((j + 1) % 2), 0.062, s.steel, 4)
    s.box(a + u * length * 0.5 + Z * (height + 0.44) - f * 0.77, length + 0.23, 0.19, 1.22, s.black, u)
    red = s.mat("Start lenses", "551c23", 0.18)
    for k in range(5):
        p = c + u * ((k - 2) * 0.76 + center) + Z * (height - 1.01)
        s.box(p, 0.683, 0.68, 2.14, s.black, u)
        for j in range(4):
            lens = p + Z * (j * 0.456 - 0.704) - f * 0.341
            s.rod(lens, lens - f * 0.18, 0.215, s.iron, 12)
            s.rod(lens - f * 0.17, lens - f * 0.19, 0.172, red if j < 2 else s.glass, 12)
    s.flush("Suspended starting lights")
