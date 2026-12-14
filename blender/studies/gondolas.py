"""Eight-sided observation wheel cabins with level pivots for Godot."""

from math import tau

import studio as s
from trackside import Z


def cabins(at, seats, body, glass, roof, frame, odd, even):
    for j in range(seats):
        p = at(j, 0)
        # The exported bounding-box centre is the bearing. Symmetric roof
        # and floor extents keep the pivot on the two moving stub axles.
        s.rod(p - Z * 1.03, p - Z * 0.45, 1.09, body, 8, 1.16)
        s.rod(p - Z * 0.46, p + Z * 0.76, 1.12, glass, 8)
        s.rod(p + Z * 0.76, p + Z * 1.03, 1.22, roof, 8, 0.95)
        s.rod(p - Z * 0.86, p - Z * 0.73, 1.16, odd if j % 2 else even, 8)
        for k in range(8):
            a = p + s.az(k * tau / 8) * 1.111
            s.rod(a - Z * 0.51, a + Z * 0.81, 0.051, frame, 5)
        s.flush("WheelPod · white gondola")
