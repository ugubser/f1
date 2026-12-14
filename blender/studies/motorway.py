"""The M-11 through Valdebebas and its separate IFEMA access flyover."""

from math import ceil
import studio as s
from trackside import footing

Z = s.Z
deck = s.mat("M-11 · road deck", "606064", grain=4)
pier = s.mat("M-11 · retaining wall", "a89f92", grain=1.8)
lining = s.mat("M-11 · acoustic panels", "59413b", grain=6)
trim = s.mat("M-11 · capping", "88817b", grain=2)
grey = s.mat("M-11 · lamp trays", "3e4247")
shadow = s.mat("M-11 · underdeck", "625f5d", grain=3)


def tunnel(v, start, end, name, sign):
    """Follow the actual bends inside the cutting, including the climb out."""
    r = v.road
    run = list(range(start, end, 2)) + [end]
    feet = []
    for a, b in zip(run, run[1:]):

        def row(k, z, span=16):
            return [r.at(k, d * span, z) for d in (-1, 1)]

        # The racing tunnels sit below the mapped decks. Recessed
        # horizontal panel bands and light bars carry through the curve.
        s.poly(row(a, 5.46)[::-1] + row(b, 5.46), shadow)
        s.poly(row(a, 6.11) + row(b, 6.11)[::-1], pier)
        for d in (-1, 1):

            def wall(k, offset, z):
                return r.roadside(k, d, offset, z)

            base = wall(a, 0.85, 0)
            bottom = min(-0.23, v.floor(base) - base.z - 0.16)
            feet.append(base + Z * bottom)
            for lo, hi, material in ((bottom, 0.92, pier), (0.92, 4.64, lining), (4.64, 5.61, grey)):
                s.poly(
                    [wall(a, 0.85, lo), wall(b, 0.85, lo), wall(b, 0.85, hi), wall(a, 0.85, hi)][::d],
                    material,
                )
            s.poly(
                [r.at(a, d * 16, 6.11), r.at(b, d * 16, 6.11), r.at(b, d * 16, 5.46), r.at(a, d * 16, 5.46)],
                pier,
            )
            for z in (1.42, 2.28, 3.14, 4.0, 4.63):
                s.rod(wall(a, 0.82, z), wall(b, 0.82, z), 0.033, trim, 4)
            s.rod(wall(a, 0.81, 0.98), wall(a, 0.81, 5.47), 0.041, trim, 5)
            x = d * 5.75
            s.rod(r.at(a, x, 5.36), r.at(b, x, 5.36), 0.13, grey, 5)
            if (a - start) % 4 == 0:
                s.rod(r.at(a, x, 5.22), r.at(b, x, 5.22), 0.079, s.lamp, 6)
            if (a - start) % 12 == 0:
                s.rod(wall(a, 0.74, 3.98), wall(a, 0.74, 4.42), 0.061, s.lamp, 5)
        if (a - start) % 4 == 0:
            s.span(*row(a, 5.38, 8.38), 0.23, 0.27, grey)
    footing(s.flush(name + " · wall panels, soffit and lights"), "underpass bases", feet)
    for k, ahead in [(start, -1), (end, 1)]:
        u = r.right[k]
        f = s.left(u)
        wt = 32.18
        pos = r.at(k, 0, 6.22) + f * (ahead * 0.14)
        s.box(pos, wt, 0.6, 1.72, pier, u)
        if sign:
            v.graphics.panel(pos + f * (0.315 * ahead), -ahead * u, wt, 1.69, sign, 4)
        for dz in (0.96, 1.84):
            s.rod(pos + Z * dz - u * 16, pos + Z * dz + u * 16, 0.06, s.steel, 6)
        for j in range(-16, 17, 2):
            s.box(pos + Z * 1.36 + u * j, 0.085, 0.083, 1.14, s.steel, u)
        for d in (-1, 1):
            x = d * (r.barrier(k, d) + 0.85)
            p = r.at(k, x, 5.46)
            q = r.at(k, d * 16, 5.46)
            s.poly([p, q, q - Z * 7.15, p - Z * 7.15], pier)
            # A diagonal splay returns to the open-air wall.
            tail = r.roadside(k + ahead * 14, d, 2.82, 1.13)
            s.poly([p, tail, tail - Z * 3.66, p - Z * 7.16], trim)
            s.rod(p, tail, 0.12, pier, 6)
            s.box(p + u * d * 1.25 - Z * 2.56, 2.47, 0.48, 5.68, pier, u)
            if sign:
                v.graphics.panel(
                    p + u * d * 1.26 + f * (ahead * 0.26) - Z * 2.11, -ahead * u, 2.4, 4.19, "zero"
                )
    s.flush(name + " · mouths and wing walls")
    # No trees rooted on top of the deck.
    for k in range(start, end + 1, 19):
        v.exclude(s.line[k], s.heading(k), 21, 35)


def deck_run(v, part, lanes, path):
    """Bridge the two boxes by separate lanes with central and shoulder rails."""
    # End the approach inside the roundabout lane, clear of the island.
    if part == 3:
        path = path[:-1]
    points = [s.pt(*p) for p in path]
    axes = [s.unit(points[min(j + 1, len(path) - 1)] - points[max(0, j - 1)]) for j in range(len(path))]
    lateral = [s.left(u) for u in axes]
    half = 1.77 * lanes + 1.19
    feet = []
    probes = []
    for j in range(0, len(points), 7):
        v.exclude(points[j], axes[j], 25, half * 2 + 3)
    # Return the ends of the deck into a full abutment. The final metre
    # sits on terrain even at a merge where the surface is cut back.
    for k in (0, -1):
        lip = [points[k] + lateral[k] * half * d for d in (-1, 1)]
        base = [s.V((q.x, q.y, v.floor(q) - 0.12)) for q in lip]
        feet.extend(base)
        s.poly(lip + base[::-1], pier)
    for j, (a, b) in enumerate(zip(points, points[1:])):

        def at(k, x, h=0):
            return points[k] + lateral[k] * x + Z * h

        def strip(left, right, z, m):
            s.poly([at(j, left, z), at(j + 1, left, z), at(j + 1, right, z), at(j, right, z)], m)

        strip(-half, half, 0, deck)
        strip(half, -half, -0.89, shadow)
        for x in range(lanes + 1):
            border = x == 0 or x == lanes
            if part == 3 and j >= len(points) - 4:
                continue
            if border or j % 4 == 1:
                dx = 3.54 * (x - lanes * 0.5)
                strip(dx - 0.067, dx + 0.067, 0.027, s.white)
        for d in (-1, 1):
            x = d * half
            if part == 3 and j >= len(points) - 4:
                # Turn the parapet down before the mouth of the junction.
                s.poly([at(j, x), at(j + 1, x), at(j + 1, x, -0.89), at(j, x, -0.89)], pier)
                continue
            s.poly([at(j, x, 0.31), at(j + 1, x, 0.31), at(j + 1, x, -0.89), at(j, x, -0.89)], pier)
            s.rod(at(j, x, 0.54), at(j + 1, x, 0.54), 0.106, s.steel, 5)
            s.rod(at(j, x, -0.72), at(j, x, 0.77), 0.055, s.slate, 4)
        # Keep the interior of the local deck free, including the taper
        # underneath the third level. Sample the through lanes at each bay.
        if part < 2 and (-687 < a.x < -567 or -209 < a.x < -61):
            for stripe in range(lanes):
                probes.extend(at(j, 3.54 * (stripe + 0.5 - lanes * 0.5)))
        if j % 11 == 0 and part in (0, 1, 2):
            p = at(j, half - 0.1, 0.08)
            u = axes[j]
            s.rod(p, p + Z * 10.33, 0.104, trim, 6, end=0.062)
            s.rod(p + Z * 10.3, p + Z * 11.22 - lateral[j] * 2, 0.069, s.steel, 6)
            s.box(p + Z * 11.22 - lateral[j] * 2.19, 0.3, 0.83, 0.18, s.slate, u)
        k, dist = s.nearest(a)
        if j % 7 or dist < 24:
            continue
        base = a.copy()
        base.z = v.floor(a) - 0.16
        if a.z - base.z <= 1.13:
            continue
        # The rising slip road is supported clear of the lower motorways.
        if part == 2 and -230 < a.x < -97:
            continue
        if part in (3, 4) and -307 < a.x < -162:
            continue
        feet.append(base)
        s.rod(base, a - Z * 0.92, 0.84, pier, 9)
        s.box(a - Z * 1.04, half * 1.55, 1.97, 0.65, trim, lateral[j])
    ob = s.flush(f"M-11 · {part + 1} · carriageway")
    if feet:
        footing(ob, "motorway piers", feet)
    if probes:
        ob.data["clear_above"] = probes


def build(v):
    s.group("03   /   Autovía de acceso al aeropuerto")
    tunnel(v, 1552, 1624, "Cárcavas", None)
    tunnel(v, 3971, 4086, "Norte", "zero")
    for i, (n, route) in enumerate(s.data["motorway"]):
        deck_run(v, i, n, route)
    roundabout(v)


def roundabout(v):
    """Calle de Francisco Umbral. Close both ends against the protected race road."""
    points = [s.pt(*p) for p in s.data["west_access"]]
    normals = [s.left(s.unit(points[min(48, k + 1)] - points[max(0, k - 1)])) for k in range(49)]

    def at(k, x, h=0):
        return points[k] + normals[k] * x + Z * h

    # Widen through the merge. The central island remains behind the
    # concrete barrier that cuts the old roundabout on race weekend.
    feet = []
    for j in range(48):
        s.poly([at(j, -4.31), at(j + 1, -4.31), at(j + 1, 4.31), at(j, 4.31)], deck)
        if j % 4 < 2:
            s.span(at(j, 0, 0.02), at(j + 1, 0, 0.02), 0.15, 0.028, s.white)
        for side in [-1, 1]:
            a, b = [at(k, side * 4.31) for k in (j, j + 1)]
            low = [s.V((p.x, p.y, v.floor(p) - 0.19)) for p in (a, b)]
            feet.extend(low)
            s.poly([a, b, low[1], low[0]], pier)
            if side > 0 or not 16 <= j < 31:
                s.rod(a + Z * 0.06, b + Z * 0.06, 0.15, trim, 5)
                s.span(at(j, side * 3.98, 0.026), at(j + 1, side * 3.98, 0.026), 0.16, 0.023, s.white)
        if j % 5 == 0:
            v.exclude(at(j, 0), s.left(normals[j]), 9.2, 10.6)
    for j in (0, 48):
        for i in range(8):
            p = at(j, (i - 3.5) * 1.06, 0.32)
            s.box(p, 1.08, 0.84, 0.69, s.white if i % 2 else s.red, normals[j])
        a, b = at(j, -4.31), at(j, 4.31)
        s.poly([a, b, b - Z * 1.54, a - Z * 1.54], pier)
    ob = s.flush("Calle de Francisco Umbral · glorieta")
    footing(ob, "roundabout kerbs", feet)
    ob.data["clear_above"] = [
        value for j in range(1, 48) for offset in (-3.15, 3.15) for value in at(j, offset)
    ]
