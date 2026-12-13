"""The Hungaroring pit complex before and after the summer 2024 demolition.

Use the same datum for both periods. X runs from pit-in to pit-out, Y
from the fast lane into the paddock and Z up from the garage threshold.
"""

from itertools import groupby, pairwise
from math import sin

import studio as s
from trackside import Z, attribute, footing
from workshop import Pit, signal_bridge, transporters

P = s.pt(*s.data["pit"][502])
U = s.unit(s.pt(*s.data["pit"][722]) - P)
V = -s.left(U)
white = s.mat("White aluminium", "f3f5f2", 0.27, 0.23)
seam = s.mat("Zinc flashing", "b8bcbf", 0.34, 0.35)
shadow = s.mat("Galvanised roof lining", "68676c", 0.6, 0.12)
glass = s.mat("Curtain wall · smoke", "293643", 0.14, 0.44)
sky = s.mat("Curtain wall · sky", "526776", 0.19, 0.42)
blue = s.mat("Curtain wall · blue", "364f5c", 0.16, 0.49)
anthracite = s.mat("Pit façades · graphite", "202027", 0.38, 0.2)
concrete = s.mat("Pale cast concrete", "afaead", 0.83)
oxide = s.mat("Pit façades · ruby", "941a38", 0.32, 0.15)
deep = s.mat("Pit façades · burgundy", "5e142d", 0.37, 0.2)
green = s.mat("Super Gold · bottle green", "17392f", 0.46, 0.3)
red = s.mat("Budapest · cerise", "da1934", 0.57)
grass = s.mat("Budapest · tricolour", "00865e", 0.55)
solar = s.mat("Roof · photovoltaic panels", "41505b", 0.23, 0.48)
FACADE = (glass, sky, blue, glass, blue, glass, sky)


def at(x, y, z=0):
    return P + U * x + V * y + Z * z


def box(x, y, z, w, d, h, material):
    s.box(at(x, y, z), w, d, h, material, U)


def panel(v, x, y, z, w, h, tile, count=1):
    v.graphics.panel(at(x, y, z), -U, w, h, tile, count)


def cloth(base, u, colours, scale=1.0):
    """Three horizontal bands with the leading edge pinned to the mast."""
    s.rod(base, base + Z * (3.81 * scale), 0.042 * scale, seam, 6)
    with s.local_mesh():
        points = []
        for i, col in enumerate(colours):
            for j in range(11):
                indices = [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]
                for a, b in indices:
                    points.append((a / 11, b / 3))
                s.poly(
                    [
                        base
                        + scale
                        * (
                            Z * (3.74 - b * 0.365 - 0.011 * a)
                            + u * 0.184 * a
                            + s.left(u) * (0.12 * sin(a * 0.8 + b * 0.42))
                        )
                        for a, b in indices
                    ],
                    col,
                )
        attribute(s.flush("Mogyoród · flags"), points, "Flags")


def official_layout(modern):
    """Numbered race boxes and through aisles in pit-entry order."""
    if modern:
        slots = list("DCBA")
        for i in range(1, 37):
            slots.append(i)
            if i in (6, 12, 18, 24, 30):
                slots.append(None)
        teams = (3, 2, 0, 1, 4, 5, 9, 7, 6, 8)
        return slots, dict(zip(range(7, 37), [j for t in teams for j in (t,) * 3], strict=True)), -51.36, 7.62
    slots = []
    for i in range(6, 60):
        slots.append(i)
        if i in (23, 39, 55):
            slots.append(None)
    teams = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9)
    return slots, dict(zip(range(6, 56), [j for t in teams for j in (t,) * 5], strict=True)), -23.8, 4.9


def garages(v, staff, modern):
    slots, allocation, left, pitch = official_layout(modern)
    rear = 31.06 if modern else 28.76
    centres = {}

    def middle(i):
        return left + (i + 0.5) * pitch

    for team, items in groupby(enumerate(slots), lambda entry: allocation.get(entry[1])):
        if team is None:
            continue
        group = list(items)
        x = 0.5 * (middle(group[0][0]) + middle(group[-1][0]))
        centres.setdefault(team, []).extend(middle(i) for i, n in group)
        staff.garage(team, at(x, 10.55), -U, pitch * len(group) - 0.06, reach=4.27, doors=len(group))
    for i, n in enumerate(slots):
        x = middle(i)
        if n is None:
            for d in (-1, 1):
                box(x + d * (pitch / 2 - 0.18), (10.45 + rear) / 2, 1.76, 0.37, rear - 10.45, 5.59, seam)
                for j in range(5):
                    box(x + d * (pitch / 2 - 0.44), 11 + j * 3.47, 4.31, 0.28, 1.36, 0.06, s.lamp)
            box(x, (rear + 10) / 2, 4.74, pitch, rear - 10, 0.61, shadow)
            continue
        # Shutters along the paddock. The old doors are narrower, with
        # separate aisles through the team workshops at 23 and 39.
        box(x, (18.91 + rear) / 2, 1.68, pitch, rear - 18.91, 6.16, anthracite)
        box(x, rear, 1.91, pitch - 0.58, 0.15, 3.88, shadow)
        for j in range(8):
            box(x, rear + 0.12, 0.23 + j * 0.478, pitch - 0.81, 0.095, 0.451, seam)
        if n not in allocation:
            box(x, 14.05, 1.85, pitch, 9.91, 5.91, anthracite)
            for j in range(10):
                box(x, 9.02, 0.2 + 0.385 * j, pitch - 0.7, 0.18, 0.361, shadow)
            title = "FOM" if n in (5, 6) else "FIA" if modern else "APEX"
            s.label(title, at(x, 8.89, 2.61), -U, 0.79, white)
        box(x, 9.02, 4.46, pitch, 2.41, 0.59, anthracite)
        box(x, 8.01, 4.04, pitch - 0.02, 0.52, 0.94, anthracite)
        box(x, 7.7, 4.08, 1.25, 0.16, 0.98, white)
        s.label(str(n), at(x, 7.58, 4.08), -U, 0.72, anthracite)
        if n in allocation:
            box(x, 7.7, 3.55, pitch - 0.28, 0.14, 0.107, staff.trim[allocation[n]])
    # Continue the level floor under the final doors as the east end
    # of the service lane drops away. Extend the rear wall to the ground.
    for i in range(len(slots) - 9, len(slots)):
        x = middle(i)
        box(x, 19.6, -0.88, pitch, 18.31, 1.51, shadow)
    s.flush("Numbered pit doors and paddock access")
    for team, bays in centres.items():
        x = sum(bays) / len(bays)
        j = 502 + round(x)
        k = s.nearest(s.pt(*s.data["pit"][j]))[0]
        staff.desk(team, v.road.roadside(k, 1, 0.53), -s.heading(k), pitch=2.4)
    # Support trucks face the paddock service road. Keep a clear gap
    # between the through-aisles and between adjacent transporter cabs.
    fleet = []
    for team, bays in centres.items():
        x = sum(bays) / len(bays)
        for shift in (-7.05, -2.35, 2.35, 7.05):
            fleet.append((team, at(x + shift, 42.1), V))
    transporters(v, staff, fleet)


def railing(x, y, z, width, steps, colour=seam):
    for h in (0.12, 0.63, 1.16):
        box(x, y, z + h, width, 0.072, 0.061, colour)
    for j in range(steps + 1):
        box(x + width * (j / steps - 0.5), y, z + 0.59, 0.054, 0.071, 1.23, colour)


def terrace(v, x, y, z, width, name, people=True):
    box(x, y + 0.88, z - 0.163, width, 2.49, 0.326, concrete)
    slab = s.flush(name)
    layer = "gallery_" + ("modern" if s.coll.get("era") == "modern" else "classic")
    slab["support_layer"] = layer
    railing(x, y - 0.26, z, width, round(width / 1.68))
    if people:
        v.crowd.row(at(x, y + 0.51, z), -U, width - 0.47, 0.81, True, layer)
    s.flush(name + " · railings")


def wall(x, y, z, width, height, count, back=False):
    """Glazing with two depths of mullions and a continuous transom."""
    d = 1 if back else -1
    box(x, y, z, width, 0.35, height, anthracite)
    pitch = width / count
    for i in range(count):
        k = x + pitch * (i + 0.5 - count / 2)
        box(k, y + d * 0.19, z, pitch - 0.09, 0.091, height - 0.21, FACADE[i % 7])
        box(k - pitch * 0.5, y + d * 0.23, z, 0.062, 0.13, height - 0.07, seam if not i % 5 else anthracite)
    box(x, y + d * 0.265, z + height * 0.29, width, 0.076, 0.075, seam)
    box(x, y + d * 0.27, z - height * 0.35, width, 0.13, 0.12, anthracite)


def tent(x, y, z, length, depth, rise):
    corners = [
        at(x + a * length, y + b * depth, z) for a, b in [(-0.5, -0.5), (-0.5, 0.5), (0.5, 0.5), (0.5, -0.5)]
    ]
    a = at(x - length * 0.5 + depth * 0.44, y, z + rise)
    b = at(x + length * 0.5 - depth * 0.44, y, z + rise)
    for points in [
        [corners[0], corners[1], a],
        [corners[1], corners[2], b, a],
        [corners[2], corners[3], b],
        [corners[3], corners[0], a, b],
    ]:
        s.poly(points, white)
    for d in (-1, 1):
        for i in range(round(length / 4.5) + 1):
            t = i / round(length / 4.5) - 0.5
            base = at(x + t * length, y + d * depth * 0.5, z)
            s.rod(base - Z * 3.71, base, 0.079, seam, 6)
            s.rod(base, at(x + t * (length - depth * 0.88), y, z + rise), 0.051, seam, 6)
        box(x, y + d * depth * 0.5, z - 0.05, length, 0.09, 0.195, white)
    for i in (-1, 1):
        s.rod(at(x + i * (length - 0.04) / 2, y, z), at(x + i * (length - 0.04) / 2, y, z - 3.72), 0.07, seam, 6)
    s.rod(a, b, 0.084, white, 6)


def classic_paddock(v):
    """The low white Paddock Club marquees between two glass end towers."""
    box(115.84, 17.94, 4.62, 279.3, 22.5, 0.59, shadow)
    for x, width in [(-5.1, 38.2), (231.03, 48)]:
        box(x, 19.17, 7.78, width, 22.17, 5.95, anthracite)
        wall(x, 7.76, 7.76, width, 4.68, round(width / 2.1))
        wall(x, 30.41, 7.68, width, 4.2, round(width / 2.32), True)
        for d in (-1, 1):
            for j in range(9):
                box(x + d * (width / 2 + 0.02), 9.19 + j * 2.36, 7.76, 0.21, 2.24, 4.64, FACADE[j % 7])
        box(x, 18.81, 10.74, width + 1.61, 24.8, 0.41, concrete)
        box(x, 6.52, 10.42, width + 1.4, 0.36, 1.34, anthracite)
        box(x, 18.36, 11.08, width - 5, 2.15, 1.1, glass)
        terrace(v, x, 7.48, 10.96, width, "Paddock Club · end terrace")
        s.label("HUNGARORING      ·      BUDAPEST", at(x, 6.304, 10.4), -U, 1.12, white)
        tent(x, 18.75, 14.57, width + 1.31, 24.68, 3.71)
        for a in (-1, 1):
            box(x + a * (width / 2 - 0.13), 28.83, 11.7, 0.76, 0.81, 2.41, seam)
    for x, w in [(61.1, 93.6), (157.32, 97.5)]:
        box(x, 22.52, 6.04, w, 12.4, 2.59, glass)
        wall(x, 16.12, 6.47, w, 2.71, round(w / 2.62))
        terrace(v, x, 7.14, 4.93, w, "Paddock Club · hospitality rail")
        tent(x, 17.86, 8.47, w, 22.85, 2.48)
        for i in range(17):
            k = x + w * (i - 8) / 17
            box(k, 10.19, 5.61, 2.51, 0.83, 1.36, white)
            box(k, 10.19, 6.34, 2.63, 0.91, 0.12, shadow)
            box(k, 27.18, 5.61, 2.31, 1.42, 1.31, seam)
    # The control suite on the timing line projects towards the track.
    box(11.38, 12.26, 10.11, 9.61, 13.1, 11.15, anthracite)
    for i in range(5):
        wall(11.38, 5.53, 5.77 + i * 2.05, 9.52, 1.97, 5)
    for i in range(6):
        x = 8.2 + i
        s.rod(at(x, 12.71, 15.27), at(x, 12.71, 17.53 + i % 4), 0.061, seam, 6)
        if i % 2:
            s.rod(at(x, 12.71, 16.91), at(x, 12.71, 17.46), 0.16, white, 6)
    for j in range(4):
        x = 14.44 + j * 1.7
        box(x, 14.75, 9.68, 1.3, 3, 4.29, seam)
    for j in range(38):
        x = 15 + j * 5
        palette = (red, white, grass) if j % 6 == 0 else (red,) * 3 if j % 2 else (white,) * 3
        cloth(at(x, 7.77, 8.34), U, palette, 0.73)
    box(115.6, 6.6, 5.21, 279.67, 0.34, 1.47, shadow)
    for x, w, key in [(-12.6, 22.63, "depot"), (65.55, 103, "tyre"), (155.5, 77, "tyre"), (219.7, 51.25, "depot")]:
        panel(v, x, 6.39, 5.23, w, 1.34, key, round(w / 6.4))
    s.flush("1990s pit building · hospitality, control and marquees")


def ribbon(guide, y, height, material):
    """Trace a folded fascia through a series of eased level changes."""
    for (a, z), (b, h) in pairwise(guide):
        count = max(1, round((b - a) * 1.1)) if z != h else 1
        steps = [j / count for j in range(count + 1)]
        levels = [(a + (b - a) * u, z + (h - z) * (u * u * (3 - 2 * u))) for u in steps]
        for (left, low), (right, high) in pairwise(levels):
            bottom = [
                at(left, y - 0.23, low),
                at(left, y + 0.23, low),
                at(right, y + 0.23, high),
                at(right, y - 0.23, high),
            ]
            s.solid(bottom, [p + Z * height for p in bottom], material)


def modern_paddock(v):
    """Dark glazing, recessed burgundy services and a folded aluminium ribbon."""
    # Continuous concrete plates, with an exposed two-storey corner
    # above the western emergency vehicle exit.
    for z, w, y, d in [(4.97, 342.94, 19.27, 25.47), (9.78, 343.06, 19.12, 25.78), (14.96, 346.15, 18.65, 27.7)]:
        box(120.06, y, z, w, d, 0.54, white)
        box(120.06, y, z - 0.34, w - 0.17, d - 0.18, 0.181, shadow)
    box(111.28, 20.13, 9.87, 317.52, 17.34, 9.73, anthracite)
    box(119.3, 21.7, 15.92, 257, 14.02, 2.56, deep)
    for k in range(3):
        box(118.21, 17.65 + k * 3.12, 17.22, 243.23, 0.16, 0.15, seam)
        for i in range(18):
            box(14.9 + i * 12.41, 17.77 + 3.19 * k, 17.64, 6.41, 2.72, 0.84, shadow)
            for j in range(3):
                p = at(12.81 + i * 12.41 + j * 2.075, 17.77 + 3.19 * k, 18.06)
                s.rod(p, p + Z * 0.15, 0.85, anthracite, 12)
                s.rod(p + Z * 0.15, p + Z * 0.22, 0.29, seam, 8)
    for x, w in [(-29.76, 38.99), (84.8, 158.8), (217.21, 105.98)]:
        wall(x, 10.86, 7.34, w, 4.64, round(w / 1.94))
        wall(x, 10.87, 12.39, w, 4.68, round(w / 1.94))
    wall(115.7, 29.1, 7.52, 323.55, 4.29, 153, True)
    wall(115.7, 29.1, 12.41, 323.55, 4.46, 153, True)
    # Glazed ends of the viewing boxes and two open galleries.
    for x, f in [(-47.65, -1), (269.99, 1)]:
        for j in range(10):
            y = 11.3 + j * 1.86
            for h in (7.38, 12.42):
                box(x, y, h, 0.19, 1.8, 4.21, FACADE[(j + 1) % 7])
                box(x + 0.1 * f, y - 0.87, h, 0.12, 0.065, 4.65, seam)
    for z in [5.24, 10.05]:
        for x, w in [(-30.51, 37.51), (146.47, 278.8)]:
            terrace(v, x, 7.32, z, w, "Club promenade · glass balustrades")
        for i in range(53):
            x = -50.5 + 6.5 * i
            if -12 < x < 8:
                continue
            box(x, 8.27, z + 2.17, 0.18, 0.19, 4.62, white)
            box(x, 30.51, z + 2.17, 0.21, 0.21, 4.62, seam)
    for i in range(8):
        y = 7.51 + i * 3.21
        box(290.79, y, 9.92, 0.19, 0.24, 9.82, white)
        if i in (2, 4, 6):
            s.rod(at(290.8, y, 10), at(290.8, y + 3.21, 14.73), 0.11, white, 6)
    # Fold the bright line down over the centre and up to either end.
    path = [(-52.9, 14.45), (79.34, 14.45), (91.67, 9.32), (186.01, 9.32), (198.15, 14.45), (293.14, 14.45)]
    ribbon(path, 4.85, 1.04, white)
    ribbon(path, 5.09, 0.19, shadow)
    for i in range(80):
        x = -48 + i * 4.21
        box(x, 7.29, 14.52, 0.43, 3.98, 0.21, seam)
        box(x, 7.29, 14.38, 0.19, 3.34, 0.09, s.lamp)
    # Deep red recess in the control room at the timing line.
    box(-2.62, 8.5, 9.77, 16.3, 3.21, 9.61, deep)
    for x in (-10.51, 5.27):
        box(x, 6.23, 9.67, 0.79, 2.67, 9.63, oxide)
    box(-2.62, 6.22, 14.17, 16.38, 2.72, 0.7, red)
    s.label("HUNGARO", at(-2.62, 6.79, 12.37), -U, 1.66, white)
    s.label("R I N G", at(-2.14, 6.79, 10.86), -U, 1.68, white)
    for pos in (-38, 44, 129, 212, 270):
        panel(v, pos, 6.41, 4.95, 18.4, 0.84, "depot", 4)
    railing(114.89, 31.54, 15.23, 327.61, 191, white)
    s.flush("Rebuilt paddock · folded ribbon, gallery, cooling plant and control")


def roof_sheet(x0, x1, y0, y1, z0, z1, h, m):
    a = [at(x0, y0, z0), at(x0, y1, z1), at(x1, y1, z1), at(x1, y0, z0)]
    s.solid(a, [p + Z * h for p in a], m)


def classic_stand(v):
    """Dark open steel lattice and slim front posts below a single white plane."""
    foot = []
    for i in range(19):
        x = -32 + i * 14.62
        back = at(x, -53.21, 16.11)
        front = at(x, -26.24, 19.72)
        for y in (-29.34, -53.21):
            c = at(x, y)
            c.z = v.floor(c) - 0.23
            foot.append(c)
            peak = at(x, y, 15.91 if y < -40 else 18.44)
            s.rod(c, peak, 0.16, green, 8)
            s.rod(peak, peak + Z * 1.86, 0.134, green, 8)
            for sign in [-1, 1]:
                if not 0 <= i + sign <= 18:
                    continue
                s.rod(peak - Z * 2.08, peak + U * sign * 3.07, 0.098, green, 6)
        for h in (0, 1.68):
            s.rod(back + Z * h, front + Z * h, 0.117, green, 6)
        for k in range(16):
            a = back.lerp(front, k / 16)
            b = back.lerp(front, (k + 1) / 16)
            s.rod(a + Z * (k % 2 * 1.68), b + Z * ((k + 1) % 2 * 1.68), 0.08, green, 6)
            if i < 18:
                s.rod(a + Z * 1.61, a + Z * 1.61 + U * 14.62, 0.071, green, 5)
        s.rod(front, front + V * 2.52 + Z * 1.99, 0.11, green, 6)
        if i < 18:
            roof_sheet(x, x + 14.62, -54.34, -23.66, 17.79, 21.87, 0.15, shadow)
            roof_sheet(x, x + 14.62, -54.34, -23.66, 17.95, 22.03, 0.09, white)
            for k in range(6):
                roof_sheet(x + 2.43 * k, x + 2.43 * k + 0.091, -54.34, -23.66, 18.01, 22.09, 0.052, seam)
            s.rod(front, front + U * 14.62, 0.11, green, 7)
            for k in range(5):
                end = front + U * k * 2.924
                s.rod(end + Z * (k % 2 * 1.62), end + U * 2.924 + Z * ((k + 1) % 2 * 1.62), 0.071, green, 6)
    box(99.58, -23.63, 21.88, 263.32, 0.16, 0.61, white)
    box(99.58, -52.5, 13.46, 262.9, 0.24, 2.11, green)
    footing(s.flush("Super Gold · tubular steel and pitched roof"), "Super Gold columns", foot)


def modern_stand(v):
    """Twenty-one roof sections. The crease sits above the leaning piers."""
    foot = []
    for i in range(22):
        x = -34.2 + i * 12.85
        base = at(x, -55.8)
        base.z = v.floor(base) - 0.25
        foot.append(base)
        # A raked concrete blade, tapering above the hospitality floor.
        bottom = [base + U * a + V * b for a, b in ((-0.62, -1.36), (-0.62, 1.36), (0.62, 1.36), (0.62, -1.36))]
        top = [
            at(x + a, -49.7 + b, 22.11) for a, b in ((-0.44, -1.17), (-0.44, 1.17), (0.44, 1.17), (0.44, -1.17))
        ]
        s.solid(bottom, top, concrete)
        end = at(x, -67.6)
        end.z = v.floor(end) - 0.15
        foot.append(end)
        s.rod(end, at(x, -64.51, 23.31), 0.16, anthracite, 8)
        s.rod(end, at(x, -55.18, 13.02), 0.11, seam, 6)
        if i == 21:
            continue
        # The far wing is shorter. Leave the dark triangular fascia exposed
        # at each end, including the open ends of the concrete concourse.
        for a, b, za, zb in [(-67.3, -49.7, 23.45, 21.02), (-49.7, -22.94, 21.02, 24.6)]:
            roof_sheet(x, x + 12.85, a, b, za, zb, 0.43, shadow)
            roof_sheet(x, x + 12.85, a, b, za + 0.46, zb + 0.46, 0.15, white)
            roof_sheet(x, x + 0.065, a, b, za + 0.61, zb + 0.61, 0.054, seam)
            box(x + 6.425, a, za + 0.21, 12.89, 0.12, 0.63, white)
            if i in (0, 20):
                e = x - 0.08 if not i else x + 12.93
                roof_sheet(e - 0.13, e + 0.13, a, b, za - 0.24, zb - 0.24, 0.94, white)
            for j in range(4):
                y = a + (b - a) * (j + 1) / 4
                z = za + (zb - za) * (j + 1) / 4
                box(x + 6.42, y, z, 12.86, 0.047, 0.09, seam)
        for j in range(5):
            y = -65.15 + 2.68 * j
            t = (y + 67.3) / 17.6
            z = 23.45 - 2.43 * t + 0.66
            for k in range(6):
                roof_sheet(x + 0.13 + 2.1 * k, x + 2.16 + 2.1 * k, y, y + 2.57, z, z - 0.355, 0.093, solar)
        for j in range(3):
            c = at(x + 1.72 + j * 4.19, -24.19, 24.04)
            s.rod(c, c - Z * 0.53, 0.064, white, 5)
            s.box(c - Z * 0.58, 0.55, 0.32, 0.21, s.lamp, U)
    footing(s.flush("Red grandstand · 21 roof modules and concrete blades"), "New grandstand supports", foot)
    box(100.72, -22.84, 24.68, 270, 0.25, 0.92, white)
    box(100.72, -55.9, 13.69, 269.85, 17.64, 0.69, concrete)
    box(100.72, -54.48, 15.12, 268.1, 16.9, 0.43, white)
    box(100.72, -46.11, 15.66, 268.2, 0.11, 0.86, sky)
    railing(100.72, -45.96, 15.36, 267.4, 143, white)
    box(101.89, -55.97, 18.14, 218.11, 9.13, 4.04, deep)
    for i in range(10):
        x = 3.84 + 21.79 * i
        wall(x, -51.26, 18.32, 20.87, 3.03, 11, True)
        box(x, -50.84, 16.64, 20.98, 0.98, 0.28, oxide)
    s.flush("Press gallery · cantilever and ribbon windows")
    # Orthographic lettering on the front slope reads from the pit roof.
    from mathutils import Matrix

    text = s.bpy.data.curves.new("Roof identity", "FONT")
    text.body = "H U N G A R O R I N G"
    text.align_x = "CENTER"
    text.align_y = "CENTER"
    text.size = 11.91
    text.extrude = 0.014
    text.materials.append(shadow)
    label = s.bpy.data.objects.new("Hungaroring · roof", text)
    s.coll.objects.link(label)
    label.location = at(100.72, -34.5, 23.76)
    normal = (Z - V * 0.13378).normalized()
    slope = normal.cross(U).normalized()
    label.rotation_euler = Matrix([U, slope, normal]).transposed().to_euler()


def garage_ramp(v, modern):
    # The pit surface follows the downhill timing trace, while garage
    # thresholds stay level. Retain all measured road-side wheel heights.
    end = 793 if modern else 758

    def section(j):
        centre = s.pt(*s.data["pit"][j])
        axis = s.unit(s.pt(*s.data["pit"][j + 1]) - s.pt(*s.data["pit"][j - 1]))
        kerb = centre - s.left(axis) * 4.96 + Z * 0.021
        return [kerb, at(j - 502, 10.52, 0.003)]

    for j in range(694, end):
        s.poly(section(j) + section(j + 1)[::-1], s.concrete)
    a, b = section(end)
    d = b + V * 20
    for c, e in [(a, b), (b, d)]:
        s.poly([c, e, e - Z * 1.86, c - Z * 1.86], shadow)
    s.flush("Workshop threshold · graded return")


def race_day(v, modern):
    r = v.road
    for start, stop, d in [(0, 264, -1), (0, 264, 1), (4188, s.N, -1), (3996, s.N, 1)]:
        # Align the far edge of the atlas to the shared line at the stripe.
        for i in range(start, stop):
            a, b = (i, i + 1) if d < 0 else (i + 1, i)
            t = (i % 4 if d < 0 else 3 - i % 4) / 4
            tile = ("air" if i < 4108 and i > 3992 else "computer") if modern else "tyre"
            v.graphics.quad(
                [r.roadside(j, d, -0.018, h) for j, h in [(a, 0.016), (b, 0.016), (b, 1.021), (a, 1.021)]],
                tile,
                t,
                t + 0.25,
            )
    board = "computer" if modern else "tyre"
    if modern:
        panel(v, 0, 6.37, 5.26, 11.1, 1.03, "city", 2)
    for pos in (26, 233, 4128):
        # Narrow footbridge with open sides behind the sponsor fascia.
        k = pos
        across = r.right[k]
        f = s.left(across)
        a, b = r.barrier(k, -1) + 0.91, r.barrier(k, 1) + 0.87
        if k == 233:
            # Mapped footbridge spans the service lane as well as the track.
            a, b = 18.78, 22.08
        p = r.at(k, (b - a) / 2, 8.43 if k == 26 else 8.25)
        width = a + b
        if k != 26:
            for x in (-a, b):
                post = r.at(k, x)
                post.z = v.floor(post) - 0.12
                peak = r.at(k, x, 8.21)
                if x < 0:
                    s.rod(post, peak, 0.17, shadow, 8)
                else:
                    s.rod(r.at(k, x, -0.18), peak, 0.17, shadow, 8)
        if k == 233:
            # Open staircase from the pit-exit bank.
            bottom = r.at(k, -27.2)
            bottom.z = v.floor(bottom) - 0.07
            top = r.at(k, -a, 7.26)
            for j in range(33):
                pt = bottom.lerp(top, (j + 0.5) / 33)
                s.box(pt, 2.16, 0.32, 0.225, anthracite, f)
                if j % 2:
                    continue
                for side in (-1, 1):
                    q = pt + f * side
                    s.rod(q, q + Z * 1.21, 0.044, seam, 5)
            for side in (-1, 1):
                s.rod(bottom + f * side + Z * 1.21, top + f * side + Z * 1.21, 0.062, seam, 6)
                s.rod(bottom + f * side - Z * 0.13, top + f * side - Z * 0.13, 0.12, anthracite, 5)
        s.box(p, width, 1.92 if k == 26 else 0.78, 2.42, anthracite, across)
        for d in (-1, 1):
            v.graphics.panel(
                p + f * d * (0.985 if k == 26 else 0.42),
                across * (-d),
                width + 0.21,
                2.44,
                board,
                3 if k == 233 else 2,
            )
    s.flush("Finish straight · overhead boards")


def build(v):
    s.group("03   /   Pit straight and main terrace")
    v.graphics.flush("Permanent track panels")
    staff = Pit(v)
    # The seat banks are shared. The different front posts, roof,
    # hospitality decks and workshop bays belong to their own collections.
    from events import Crowd

    spectators = v.crowd
    v.crowd = Crowd()
    v.crowd.seat = [red, red, oxide, deep]
    v.plinth = concrete
    v.stand(
        "Main grandstand",
        106,
        -1,
        15,
        260,
        26,
        deck=2.08,
        rise=0.431,
        occupancy=0.94,
        footprint=(at(99.57, -29.31), U),
    )
    v.plinth = None
    v.crowd = spectators
    signal_bridge(v, 26, height=7.17)
    s.flush("Main stand and gantry")
    v.exclude(at(100, -45), U, 273, 49)
    initial = list(v.reserve)
    reserve = []
    for modern in (False, True):
        v.reserve = initial.copy()
        s.group("04   /   2025   ·   Rebuilt pit complex" if modern else "04   /   2024   ·   Super Gold")
        coll = s.coll
        coll["era"] = "modern" if modern else "classic"
        garages(v, staff, modern)
        garage_ramp(v, modern)
        if modern:
            modern_paddock(v)
            modern_stand(v)
        else:
            classic_paddock(v)
            classic_stand(v)
        race_day(v, modern)
        v.graphics.flush("Pit straight · event panels")
        for obj in coll.objects:
            obj["era"] = coll["era"]
            for key in ("rest_on", "support_layer"):
                if obj.get(key) == "garage":
                    obj[key] = "garage_" + coll["era"]
        reserve.extend(v.reserve[len(initial) :])
        if modern:
            s.bpy.context.view_layer.update()
            coll.hide_render = True
            s.bpy.context.view_layer.layer_collection.children[coll.name].hide_viewport = True
    v.reserve = initial + reserve
    v.exclude(at(119.46, 21.5), U, 349, 35)
    s.group("05   /   Paddock service road")
    return staff.staff
