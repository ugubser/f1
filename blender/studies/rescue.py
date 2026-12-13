"""Air ambulance station. All sizes in metres, +X towards the nose."""

from math import cos, pi, sin

import studio as s
from trackside import Z, footing

white = s.mat("Rescue · markings", "f6f5f1", 0.31, 0.15)
paved = s.mat("Rescue · landing surface", "575357", 0.84)
yellow = s.mat("Rescue · safety yellow", "ffdc00", 0.29, 0.25)
glass = s.mat("Rescue · glazing", "223343", 0.16, 0.43)
red = s.mat("Rescue · markings red", "e61621", 0.35)
iron = s.mat("Rescue · graphite", "202028", 0.33, 0.29)


def pad(v, outline, u, *, occupied=False):
    """Level the mapped pad. Set the skids on its actual finished surface."""
    pts = [s.pt(*p) for p in outline[:-1]]
    c = sum(pts, s.V()) / len(pts)
    bottom = []
    for p in pts:
        p.z = v.floor(p) - 0.11
        bottom.append(p)
    if (pts[1] - pts[0]).cross(c - pts[0]).z < 0:
        bottom.reverse()
    c.z = max(p.z for p in bottom) + 0.22
    radius = sum((p - c).xy.length for p in pts) / len(pts)
    s.solid(bottom, [s.V((q.x, q.y, c.z)) for q in bottom], paved, white)
    s.rod(c, c + Z * 0.014, radius - 0.52, paved, 64)
    s.box(c + Z * 0.022, radius * 1.41, radius * 0.47, 0.017, white, u)
    s.box(c + Z * 0.024, radius * 0.47, radius * 1.41, 0.021, white, u)
    for x in (-1, 1):
        s.box(c + u * x * 0.83 + Z * 0.043, 0.41, 2.89, 0.02, red, u)
    s.box(c + Z * 0.044, 1.31, 0.39, 0.019, red, u)
    slab = footing(s.flush("Medical · landing circle"), "landing pads", bottom)
    slab["support_layer"] = "helipad"
    v.exclude(c, u, radius * 2 + 4, radius * 2 + 4)
    if occupied:
        air_ambulance(c + Z * 0.055, s.unit(s.left(u) + u * 0.32))


def air_ambulance(centre, u):
    """Parked twin-engine rescue helicopter with a shrouded tail rotor."""
    v = s.left(u)

    def p(x, y, z):
        return centre + u * x + v * y + Z * z

    # Joined elliptical sections taper into the nose and tail. Split the
    # glazing at the cockpit centre post and the two sliding cabin doors.
    previous = []
    for x, width, z, height in [
        (-3.06, 0.32, 1.76, 0.43),
        (-2.34, 0.72, 1.51, 0.89),
        (-1.59, 0.89, 1.48, 1.05),
        (-1.43, 0.91, 1.49, 1.07),
        (-0.19, 0.93, 1.5, 1.09),
        (-0.08, 0.932, 1.5, 1.09),
        (1.1, 0.901, 1.48, 1.07),
        (1.2, 0.88, 1.47, 1.05),
        (1.87, 0.74, 1.36, 0.85),
        (2.42, 0.5, 1.2, 0.49),
        (2.64, 0.19, 1.16, 0.18),
        (2.67, 0.03, 1.15, 0.04),
    ]:
        section = [p(x, width * cos(j * pi / 10), z + height * sin(j * pi / 10)) for j in range(20)]
        for j, a in enumerate(previous):
            view = (x in (-0.19, 1.1) and j in [19, 0, 1, 2, 7, 8, 9, 10]) or (x in (1.87, 2.42) and 0 <= j < 10)
            s.poly([a, previous[(j + 1) % 20], section[(j + 1) % 20], section[j]], glass if view else yellow)
        previous = section
    s.poly(previous, yellow)
    s.rod(p(1.19, 0, 2.53), p(1.9, 0, 2.21), 0.045, yellow, 6)
    s.rod(p(1.9, 0, 2.21), p(2.44, 0, 1.7), 0.044, yellow, 6)
    feet = []
    for side in (-1, 1):
        a, b = p(-1.93, 0.99 * side, 0.068), p(1.62, 0.99 * side, 0.068)
        s.rod(a, b, 0.07, iron, 8)
        s.rod(b, b + u * 0.42 + Z * 0.19, 0.07, iron, 8)
        for x in (-1.17, 1.03):
            q = p(x, 0.99 * side, 0)
            feet.append(q)
            s.rod(q + Z * 0.068, p(x, 0.43 * side, 0.84), 0.061, iron, 6)
        s.rod(p(-2.02, 0.4 * side, 2.35), p(0.63, 0.4 * side, 2.43), 0.36, yellow, 12, end=0.31)
        s.rod(p(-2.34, 0.4 * side, 2.46), p(-1.46, 0.4 * side, 2.47), 0.167, iron, 10)
        s.rod(p(0.605, 0.4 * side, 2.48), p(0.69, 0.4 * side, 2.48), 0.226, iron, 10)
        for z in (0.94, 1.03):
            s.box(p(-0.1, 0.84 * side, z), 3.07, 0.052, 0.068, red, u)
        s.box(p(-1.01, 0.932 * side, 1.14), 0.28, 0.047, 0.041, iron, u)
        for j in range(6):
            s.box(p(-1.56 + j * 0.09, 0.749 * side, 2.41), 0.046, 0.038, 0.22, iron, u)
    # Conical boom, horizontal stabilizer and an open ring at the fin.
    s.rod(p(-2.4, 0, 1.83), p(-6.96, 0, 2.1), 0.48, yellow, 12, end=0.185)
    s.box(p(-5.6, 0, 1.95), 0.58, 3.03, 0.103, yellow, u)
    for side in (-1, 1):
        s.box(p(-5.66, side * 1.46, 2.05), 0.56, 0.076, 0.55, yellow, u)
        s.box(p(-5.67, side * 1.46, 2.32), 0.52, 0.08, 0.12, red, u)

    def rim(j, r, y):
        return p(-7.42 + r * cos(j * pi / 12), y, 2.06 + r * sin(j * pi / 12))

    for i in range(24):
        profile = [(0.55, -0.156), (0.85, -0.156), (0.85, 0.156), (0.55, 0.156)]
        for a, b in s.ring(profile):
            s.poly([rim(i, *a), rim(i + 1, *a), rim(i + 1, *b), rim(i, *b)], yellow)
    s.rod(p(-7.42, -0.19, 2.06), p(-7.42, 0.19, 2.06), 0.135, iron, 8)
    for i in range(10):
        s.rod(p(-7.42, 0, 2.06), rim(2.4 * i, 0.56, 0), 0.037, iron, 5)
    for points, paint in [
        ([(-7.67, 2.74), (-6.86, 2.57), (-7.49, 3.79), (-7.97, 3.76)], yellow),
        ([(-7.97, 3.76), (-7.49, 3.79), (-7.55, 3.92), (-8.01, 3.91)], red),
        ([(-7.62, 1.31), (-7.84, 0.87), (-7.5, 0.89), (-6.94, 1.42)], yellow),
    ]:
        s.solid([p(x, 0.08, z) for x, z in points], [p(x, -0.08, z) for x, z in points], paint)
    s.rod(p(-0.46, 0, 2.5), p(-0.46, 0, 3.25), 0.113, iron, 10)
    s.rod(p(-0.46, 0, 3.09), p(-0.46, 0, 3.23), 0.35, iron, 10)
    for i in range(4):
        angle = i * pi / 2 + 0.39
        direction = u * cos(angle) + v * sin(angle)
        pivot = p(-0.46, 0, 3.18)
        for radius, length, colour in [(0.43, 0.48, white), (2.81, 4.3, iron), (5.08, 0.25, yellow)]:
            s.box(pivot + direction * radius, length, 0.24, 0.052, colour, direction)
    footing(s.flush("Air ambulance · stationary"), "helicopter skids", feet, layer="helipad")
