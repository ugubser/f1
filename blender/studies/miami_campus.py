"""Track-facing construction for the 2024 Miami Gardens campus.

All dimensions are local to a surveyed service lane, berth, terrace or
road deck. Nothing in these fixtures is used for replay alignment.
"""

from math import sin

import studio as s
from miami_survey import GARAGES, LIMITER
from trackside import Z, footing


def letters(title, at, direction, size, color, slant=0):
    """Upright solid lettering, readable from the apron or the grandstand."""
    curve = s.bpy.data.curves.new("Campus lettering", "FONT")
    curve.body = title
    curve.align_x = curve.align_y = "CENTER"
    curve.shear = slant
    curve.size = size
    curve.extrude = 0.018
    curve.resolution_u = 4
    curve.materials.append(color)
    ob = s.bpy.data.objects.new(title, curve)
    s.coll.objects.link(ob)
    ob.location = at
    ob.rotation_euler = (
        s.Matrix([direction, Z, -s.left(direction)]).transposed().to_euler()
    )


def stadium(v, p, east, south):
    """Perimeter catwalk, skylight seams, corner video boards and north sign."""
    steel = s.mat("Stadium · aluminium", "aebcc0", 0.43, 0.54)
    shadow = s.mat("Stadium · truss shadow", "424d5d")
    warm = s.mat("Concert · gold", "ffc658", 0.33, 0.42)
    porcelain = s.mat("Canopy · edge", "e0e7e6", 0.43)
    rib = s.mat("Canopy · seam", "d8dcdb", 0.65)
    for d in (-1, 1):
        for u, outer, width, depth, runs in [
            (east * d, south * d, 274, 124, 52),
            (-south * d, east * d, 247, 137, 46),
        ]:
            mid = p(0, 0, 55.66) + outer * depth
            s.box(mid - Z * 0.65 - outer * 0.42, width, 0.72, 1.61, porcelain, u)
            for z in (-1.55, -1.15):
                s.box(mid + Z * z - outer * 0.21, width, 0.43, 0.083, steel, u)
            # A thin leading edge, with returned brackets and shadowed
            # underside visible looking up from the grid.
            for i in range(runs):
                a = mid + u * (width * ((i + 0.5) / runs - 0.5))
                s.rod(
                    a - outer * 0.74 - Z * 1.26,
                    a - 4.8 * outer - Z * 0.16,
                    0.095,
                    steel,
                    5,
                )
                s.box(a - Z * 1.29 - outer * 0.12, 0.086, 0.35, 0.61, shadow, u)
                s.box(a + Z * 0.611 - 8 * outer, 0.111, 15.7, 0.062, rib, u)
                if i % 3 == 0:
                    s.box(a - 5.1 * outer - Z * 0.42, 1.68, 0.89, 0.8, shadow, u)
                    for j in range(4):
                        q = a + u * (j - 1.5) * 0.392 - 5.1 * outer - Z * 0.85
                        s.box(q, 0.31, 0.54, 0.13, s.white, u)
        for side in (-1, 1):
            center = p(d * 90, side * 75, 44.7)
            outward = s.unit(east * d + south * side)
            u = s.left(-outward)
            s.box(center, 26.4, 1.42, 14.92, shadow, u)
            v.graphics.panel(center - outward * 0.75, u, 26.05, 14.61, "video")
            for arm in (-1, 1):
                top = center + u * arm * 9.4
                s.rod(top + Z * 7.3, top + Z * 11, 0.21, steel)
    # The circular sign hangs below the roof, above the Paddock Club.
    face = p(0, -113, 43.6)
    for delta in (-8.2, 8.2):
        mid = face + east * delta + south * 1.65
        s.rod(mid - Z * 6.9, mid + Z * 12.2, 0.3, steel)
        s.rod(mid, face, 0.37, shadow)
    cap = face - south * 1.03
    s.rod(face + south * 1.44, cap, 11.51, shadow, 72)
    s.rod(cap, cap - south * 0.35, 11.34, warm, 72)
    s.rod(
        cap - south * 0.35,
        cap - south * 0.51,
        10.74,
        s.mat("Indigo badge", "10335b"),
        72,
    )
    letters("Hard Rock", cap - south * 0.85 + Z * 0.91, -east, 6.1, warm, 0.15)
    letters("S T A D I U M", cap - south * 0.86 - Z * 4.95, -east, 1.86, s.white)
    s.flush("Stadium · suspended scoreboards, apron sign and soffits")


def hospitality(v, at, u, width):
    """Open spectator decks with glass rails, roof boxes and a start-line screen."""
    outward = -s.left(u)
    blue = s.mat("Reflective curtain wall · suites", "315065", 0.27, 0.43)
    anodized = s.mat("Paddock · brushed steel", "bdc8c9", 0.42, 0.38)
    ivory = s.mat("Paddock · soffit", "ecebe7", 0.67)
    gold = s.mat("Paddock · gold", "f5b335", 0.48, 0.29)
    for j in range(37):
        x = -104 + (j + 0.5) * width
        for z in (6, 10.71, 15.92):
            point = at(x, 20.47, z)
            s.box(point + Z * 0.46, width - 0.04, 0.098, 0.93, blue, u)
            s.box(point + Z * 0.95, width, 0.17, 0.058, ivory, u)
            for k in range(5):
                end = point + u * (k / 5 - 0.5) * width
                s.box(end + Z * 0.49, 0.049, 0.166, 1.02, anodized, u)
            for dz, color in [(-0.07, gold), (-0.29, s.iron)]:
                s.box(point + Z * dz + outward * 0.78, width, 0.19, 0.11, color, u)
            if z == 10.71:
                v.graphics.panel(
                    point + Z * 0.41 + outward * 0.073, u, width - 0.11, 0.68, "tyre"
                )
            if z == 15.92:
                for k in (-1, 1):
                    q = point - outward * 2.37 + u * k * width * 0.25
                    s.rod(q, q + Z * 2.32, 0.031, anodized, 5)
                    s.rod(q + Z * 2.09, q + Z * 2.37, 1.46, ivory, 8, 0.12)
                # Canopy edge trusses follow the real column grid.
                for k in (-1, 1):
                    q = point - outward * 3.62 + Z * 3.6
                    s.rod(q, q - Z * 0.59 + u * k * width * 0.5, 0.062, anodized, 5)
        if j % 2 == 1:
            p = at(x, 21.6, 5.23)
            s.box(p, 3.05, 0.14, 0.11, s.iron, u)
            s.box(p - Z * 0.047, 2.86, 0.091, 0.062, ivory, u)
    # Grid-facing TV with a raised truss and stage returns on the roof.
    p = at(109, 22.12, 23.03)
    for sign in (-1, 1):
        q = p + u * sign * 8.03
        s.box(q - Z * 2.51, 0.43, 0.92, 9.42, s.iron, u)
        s.rod(q + Z * 2.13, q - outward * 4.91 - Z * 7.16, 0.2, anodized, 6)
    s.box(p, 19.84, 1.62, 11.46, ivory, u)
    s.box(p + outward * 0.824, 19.41, 0.12, 11, s.iron, u)
    v.graphics.panel(p + outward * 0.904, u, 19.23, 10.8, "video")
    s.flush("Paddock Club · hospitality rails, roof cabanas and grid TV")


def pit_marks(lane):
    """The entry line precedes the left kink. The out line follows all ten teams."""
    for j in LIMITER:
        right = s.unit(lane(j, 2) - lane(j, -2))
        fwd = s.left(right)
        p = lane(j, 0, 0.025)
        s.box(p, 6.94, 0.32, 0.014, s.white, right)
        target = p + right * 4.41 + Z * 1.61
        s.rod(target - Z * 2.28, target, 0.048, s.steel, 6)
        s.rod(target, target - fwd * 0.156, 0.48, s.red, 24)
        s.rod(target - fwd * 0.16, target - fwd * 0.17, 0.388, s.white, 24)
        letters("80", target - fwd * 0.19, right, 0.48, s.black)
        if j == LIMITER[1]:
            s.rod(
                target - fwd * 0.24 - (right + Z) * 0.32,
                target - fwd * 0.24 + (right + Z) * 0.32,
                0.045,
                s.black,
                5,
            )
    for j in GARAGES:
        p = lane(j, 5.4, 0.025)
        axis = s.unit(lane(j + 1, 0) - lane(j - 1, 0))
        for d in (-1, 1):
            for sign in (-1, 1):
                a = p + s.left(axis) * d * 1.45 + axis * sign * 3.33
                s.box(a - axis * sign * 0.51, 1.14, 0.114, 0.022, s.white, axis)
                s.box(a - s.left(axis) * d * 0.32, 0.12, 0.72, 0.022, s.white, axis)
            s.box(p + axis * d * 1.8, 0.087, 2.47, 0.014, s.yellow, axis)
    s.flush("Pit lane · speed stripes and ten team service boxes")


BRIDGE = (
    s.mat("Turnpike · steel", "176466", 0.54, 0.31),
    s.mat("Turnpike · edge", "297b76", 0.46, 0.33),
    s.mat("Turnpike · shadow", "2f393c"),
    s.mat("Florida · drip edge", "878780", grain=5.2),
)


def expressway(point, i, width, girders, high):
    """Cross frames, drainage, expansion joints and stiffeners over the T14–16 ramp."""
    u = s.unit(point(i + 1) - point(i))
    span = width - 2.2
    end = span / 2
    # Constrain the detail to the portions visible from the circuit.
    web, lip, bolt, drip = BRIDGE
    for d in (-1, 1):
        gutter = d * (width * 0.5 - 0.21)
        s.rod(point(i, gutter, -0.49), point(i + 1, gutter, -0.49), 0.102, drip, 7)
        s.rod(point(i, gutter, -0.78), point(i + 1, gutter, -0.78), 0.041, s.steel, 5)
        if i % 2 == 0:
            p = point(i, gutter, -0.5)
            s.box(p, 0.12, 0.15, 0.68, bolt, u)
            s.box(p + Z * 0.78, 0.081, 0.47, 1.19, drip, u)
    for j in range(girders):
        d = -end + j * span / (girders - 1)
        w = d + span / (girders - 1)
        a, b = point(i, d, -1.513), point(i + 1, d, -1.513)
        mid = (a + b) / 2
        s.rod(a, b, 0.087, web if high else drip, 4)
        s.box(mid + Z * 0.64, 0.13, 0.52, 1.04, lip if high else drip, u)
        if j + 1 < girders and i % 2 == 0:
            s.rod(
                point(i, d, -0.45), point(i, w, -1.31), 0.093, web if high else drip, 4
            )
            s.rod(
                point(i, w, -0.45), point(i, d, -1.31), 0.093, web if high else drip, 4
            )
    if i % 7 == 0:
        s.box(
            point(i, 0, -0.88), 0.27, width - 1.14, 1.03, web if high else s.concrete, u
        )
        s.box(point(i, 0, 0.01), 0.14, width - 1.14, 0.035, bolt, u)


def wing_walls(v):
    """Skewed concrete abutments for the lowest deck, with sloping returns.

    The crossing is oblique. Its centre sits above the back straight
    on the right at station 3535 and reaches the opposite wall at 3564.
    """
    r = v.road
    precast = [
        s.mat("Florida · MSE", color, grain=3.2)
        for color in ("bcae97", "cbbfa6", "bbaf9d", "d5c9b5")
    ]
    ledge = s.mat("Florida · cap", "d3d0c8", grain=3.1)
    joint = s.mat("Florida · seal", "726a61")
    mesh = s.mat("Florida · backfill", "a78c61", grain=8)
    bases = []
    for side, center, entry, exit_ in ((1, 3535, 3503, 3575), (-1, 3564, 3518, 3604)):

        def wall(i, shift=0, side=side, center=center, entry=entry, exit_=exit_):
            q = r.roadside(i, side, 0.91 + shift)
            h = min(
                1,
                (i - entry) / (center - 7 - entry),
                (exit_ - i) / (exit_ - center - 7),
            )
            q.z = 1.43 + h * (7.28 - 1.43)
            return q

        for i in range(entry, exit_):
            p, q = wall(i), wall(i + 1)
            v.exclude(p, s.heading(i), 2.6, 3.1)
            pa, qa = p.copy(), q.copy()
            pa.z, qa.z = v.floor(p) - 0.15, v.floor(q) - 0.15
            bases.extend([pa, qa])
            # Every retaining panel has its own bearing height. Horizontal
            # joints cross the stepped grid in alternate half bays.
            away = s.left(s.heading(i)) * side
            for level in range(5):
                lo = pa.lerp(p, level / 5)
                hi = qa.lerp(q, level / 5)
                top = pa.lerp(p, (level + 1) / 5)
                end = qa.lerp(q, (level + 1) / 5)
                tile = precast[(i // 4 + level * 3) % 4]
                s.poly([lo, hi, end, top][::side], tile)
                s.rod(top + away * 0.013, end + away * 0.013, 0.023, joint, 4)
                if (i + 2 * level) % 4 == 0:
                    s.rod(lo, top, 0.034, joint, 4)
            s.rod(p, q, 0.18, ledge, 4)
            # Carry the bank back down behind the facing. The deck
            # bears directly on the central cap, clear of the road.
            if abs(i - center) < 8:
                s.poly([p, q, wall(i + 1, 3.3), wall(i, 3.3)][::-side], ledge)
            else:
                base, end = wall(i, 5.31), wall(i + 1, 5.31)
                base.z, end.z = v.floor(base) - 0.13, v.floor(end) - 0.13
                s.poly([p, q, end, base][::-side], mesh)
            if abs(i - center) > 12 and i % 5 == 0:
                s.rod(p, p + Z * 1.13, 0.045, s.steel, 6)
                if i + 5 < exit_ and abs(i + 5 - center) > 12:
                    for level in [0.54, 1.09]:
                        s.rod(p + Z * level, wall(i + 5) + Z * level, 0.035, s.steel, 6)
            if i in (center - 6, center + 6):
                s.rod(pa + away * 0.15, p + away * 0.15, 0.16, ledge)
                for j in range(5):
                    a = pa.lerp(p, j / 5 + 0.06) + away * 0.15
                    s.rod(a, a + Z * 0.083, 0.177, s.steel)
    footing(
        s.flush("Turnpike · skew abutments and embankment returns"), "ramp walls", bases
    )


def pontoons(at):
    """Piled teak boardwalk with occasional floating fingers between the hulls."""
    seam = s.mat("Dock · joint", "82634d")
    ash = s.mat("Dock · plank", "cca074", grain=4)
    cap = s.mat("Dock · pile cap", "f4efde")
    for i in range(1362, 1590):
        for x in (12.38, 15.3, 19.76, 23.35):
            s.rod(at(i, x, 1.734), at(i + 1, x, 1.734), 0.028, seam, 4)
        s.span(at(i, 12.32, 1.719), at(i, 23.44, 1.719), 0.033, 0.013, seam)
    for k, i in enumerate(
        [1366, 1385, 1401, 1419, 1437, 1455, 1474, 1495, 1517, 1540, 1565, 1585]
    ):
        u = s.unit(at(i, 28, 0) - at(i, 24, 0))
        p = at(i, 23.84, 1.71)
        # Short fingers on the tight end where the boats converge.
        span = 8 if i > 1510 else 13.5
        s.box(p + u * (span / 2) - Z * 0.24, span, 1.46, 0.49, seam, u)
        for j in range(int(span * 2)):
            s.box(
                p + u * (0.25 + j * 0.5),
                0.47,
                1.55,
                0.086,
                ash if j % 3 else s.cedar,
                u,
            )
        for j in [0.42, span - 0.25]:
            a = p + u * j
            s.rod(a - Z * 0.67, a + Z * 1.32, 0.17, s.navy, 8)
            s.rod(a + Z * 1.29, a + Z * 1.39, 0.2, cap, 8)
        for d in (-1, 1):
            for j in range(2):
                a = p + u * (1.44 + 4 * j) + s.left(u) * d * 0.76
                s.rod(a, a + Z * 0.17, 0.058, s.chrome)
                s.rod(a + Z * 0.17 - u * 0.16, a + Z * 0.17 + u * 0.16, 0.051, s.chrome)
        # Trackside flagstaff and windswept fabric, repeated only at alternate berths.
        if k % 2 == 0:
            mast = at(i, 15.18, 1.71)
            h = 6.3 if k % 4 == 0 else 5.48
            s.rod(mast, mast + Z * h, 0.072, cap, 6, 0.043)
            for j in range(6):

                def corner(step, low, mast=mast, h=h):
                    return (
                        mast
                        + s.X * (0.369 * step)
                        + s.Y * (0.14 * sin(step * 1.4) - step * 0.061)
                        + Z * (h - low - step * 0.029 + 0.062 * sin(step * 1.25))
                    )

                s.poly(
                    [
                        corner(j, 0),
                        corner(j + 1, 0),
                        corner(j + 1, 1.23),
                        corner(j, 1.23),
                    ],
                    s.navy if k % 4 == 0 else s.coral,
                )
    s.flush("MIA Marina · teak fingers, cleats and nautical flags")


def aft_deck(p, u, length, berth):
    """Give the stern-to yachts different flybridges and canvas sunshades."""
    h = length / 40
    beam = length * 0.079
    rail = s.left(u)
    cloth = (s.navy, s.white, s.blue, s.white)[berth % 4]
    roof = p + Z * (8.2 * h) + u * (length * 0.25)
    for side in (-1, 1):
        a = roof + rail * (beam * side)
        for k in (-1, 1):
            b = a + u * (length * 0.09 * k)
            s.rod(b, b + u * 0.33 + Z * 1.43, 0.044, s.chrome, 5)
        s.rod(
            a - u * length * 0.1 + Z * 0.36,
            a + u * length * 0.09 + Z * 0.36,
            0.035,
            s.chrome,
            4,
        )
        s.box(a - rail * side * 0.31 + Z * 0.21, length * 0.15, 0.51, 0.43, s.white, u)
    s.box(roof + u * 0.32 + Z * 1.45, length * 0.22, 2.14 * beam, 0.096, cloth, u)
    if berth % 3 != 1:
        mast = roof + u * length * 0.36
        s.rod(mast, mast + Z * 3.64, 0.063, s.chrome, 5, 0.027)
        s.rod(mast + Z * 1.81 - rail, mast + Z * 1.81 + rail, 0.079, s.white, 5)
        s.box(mast + Z * 2.07, 0.47, 1.46, 0.22, s.white, u)


def stage(p):
    """Light ladders, hung line arrays, speaker grilles and top truss."""
    frame = s.mat("Stage · graphite", "202127", 0.47, 0.41)
    mesh = s.mat("Stage · grille", "353943", 0.79)
    head = [s.mat("Stage · lens", c, glow=0.41) for c in ("ffc154", "76d8fa", "ff5971")]
    for facing in (-1, 1):
        for k in range(14):
            a = p + s.X * 3.76 * facing + s.Y * (k - 7) * 2.78 + Z * 17.17
            b = a + s.Y * 2.78
            for h in (-0.28, 0.28):
                s.rod(a + Z * h, b + Z * h, 0.079, frame, 5)
            for j in range(4):
                x = a + s.Y * (j * 0.695)
                s.rod(
                    x + Z * (0.28 if j % 2 else -0.28),
                    x + s.Y * 0.695 + Z * (-0.28 if j % 2 else 0.28),
                    0.078,
                    s.steel,
                    5,
                )
            spot = a + s.Y * 1.49 - Z * 0.58
            s.rod(spot, spot + s.X * 0.38 * facing, 0.31, frame, 8)
            s.rod(
                spot + s.X * 0.38 * facing,
                spot + s.X * 0.408 * facing,
                0.24,
                head[k % 3],
                8,
            )
        for side in (-1, 1):
            for j in range(15):
                a = (
                    p
                    + s.X * 3.47 * facing
                    + s.Y * (16.5 * side)
                    + Z * (16.04 - 1.01 * j)
                )
                s.box(a, 0.55, 3.58, 0.97, frame)
                s.box(a + s.X * 0.289 * facing, 0.051, 3.4, 0.86, mesh)
                for m in (-1, 1):
                    c = a + s.X * 0.32 * facing + s.Y * m
                    s.rod(c, c + s.X * 0.03 * facing, 0.365, s.black, 12)
    s.flush("Beach Club · video wall rig")


def terrace(lip, u, bay, k):
    """Outdoor boxes on the upper level, shades above and teak slats below."""
    inward = s.left(u)
    cloth = (s.coral, s.white, s.white, s.white, s.coral)[k % 5]
    width = min(4.69, bay * 0.9)
    for j in (-1, 1):
        root = lip + u * (j * width * 0.5) + inward * 1.31
        s.box(root + Z * 1.75, 0.092, 0.12, 3.55, s.white, u)
        s.rod(root + Z * 3.52, root + Z * 3.82 + inward * 5.51, 0.064, s.white, 5)
        s.rod(root + Z * 2.75, root + Z * 3.57 + inward * 1.01, 0.057, s.white, 5)
    # A shallow ribbed, pitched fabric canopy with a scalloped valance.
    base = lip + Z * 3.52
    for j in range(8):
        a = base + u * (j / 8 - 0.5) * width
        b = a + u * (width / 8)
        s.poly([a, b, b + inward * 3.8 + Z * 0.37, a + inward * 3.8 + Z * 0.37], cloth)
        s.poly(
            [
                a + inward * 3.8 + Z * 0.37,
                b + inward * 3.8 + Z * 0.37,
                b + inward * 6.75 + Z * 0.26,
                a + inward * 6.75 + Z * 0.26,
            ],
            cloth,
        )
        s.poly([a, b, b - Z * 0.24, (a + b) / 2 - Z * 0.31, a - Z * 0.24], cloth)
    for j in range(7):
        a = lip + u * (j - 3) * width / 8 + inward * 4.55 + Z * 0.325
        s.box(a, width * 0.093, 2.37, 0.22, s.cedar, u)
    s.box(lip + inward * 4.55 + Z * 0.13, width * 0.85, 2.4, 0.29, s.slate, u)


def yacht_club(v):
    """Covered bays and lounge rows between the fan plaza and the moorings."""
    # The central path descends from the curved quay to the plaza.
    # Keep a gap between the chairs and the stairs.
    teak = s.mat("Dock · plank", "b58560", grain=4)
    for j in range(4):
        s.box(
            s.pt(-641, 251.1 + j * 0.49, 0.9 + 0.061 * (4 - j)),
            19,
            0.5,
            0.122 * (4 - j),
            teak,
        )
    for x, y, count, u in [(-620, 256.6, 3, s.X), (-677.65, 283, 3, -s.Y)]:
        side = s.left(u)
        for j in range(count):
            c = s.pt(x, y, 1.52) + u * (j - (count - 1) / 2) * 6.58
            s.box(c - Z * 0.76, 6.58, 9, 1.52, teak, u)
            for d in (-1, 1):
                for f in (-1, 1):
                    q = c + u * (3.16 * d) + side * (4.28 * f)
                    s.rod(q, q + Z * 4.08, 0.097, s.white, 5)
                p = c + u * (3.28 * d) + Z * 4.04
                s.poly(
                    [
                        p - side * 4.5,
                        p + side * 4.5,
                        p + side * 4.5 - u * 3.28 * d + Z * 0.81,
                        p - side * 4.5 - u * 3.28 * d + Z * 0.81,
                    ],
                    s.blue,
                )
                s.box(
                    c + side * (d * 4.44 + 0.01) + Z * 3.86, 6.56, 0.11, 0.42, s.navy, u
                )
                s.box(c + side * d * 3.92 + Z * 0.31, 5.34, 0.95, 0.63, s.white, u)
                v.crowd.row(c + side * d * 2.66, u, 4.66, 0.84, True)
            s.box(c + Z * 0.52, 3.55, 1.38, 1.06, s.navy, u)
            s.box(c + Z * 1.1, 3.78, 1.61, 0.11, s.white, u)
    s.flush("Yacht Club · shore cabanas and stairs")["support_layer"] = "seats"


def boardwalk(v, edge, parasol):
    """Two pools and a dance floor between the concert rig and the VIP terrace."""
    teak = s.mat("Dock · plank", "b68664", grain=3.5)
    red = s.mat("Club · vermilion", "f63727")
    top = 1.35
    rim = [s.pt(p.x, -p.y, top) for p in edge] + [
        s.pt(549, 104, top),
        s.pt(516, 149, top),
        s.pt(516, 227, top),
    ]
    s.solid([q - 1.9 * Z for q in rim], rim, teak)
    for j in range(8):
        h = (8 - j) * 0.171
        s.box(s.pt(539.21 + j * 0.39, 189, top + h / 2), 0.4, 32, h, s.slate)
    s.flush("Beach Club · timber deck and stairs")["support_layer"] = "seats"
    # Keep the access aisles between the water and the grandstand open.
    for cx, cy, width, length in [(589, 198, 22, 37), (561, 146, 16, 24)]:
        p = s.pt(cx, cy, top)
        s.box(p + Z * 0.2, width + 2.4, length + 2.4, 0.41, s.white)
        s.box(p + Z * 0.41, width, length, 0.08, s.aqua)
        for d in (-1, 1):
            q = p + s.X * (width * 0.5 + 3.85) * d
            for j in range(2, length, 2):
                a = q + s.Y * (j - length / 2)
                s.box(a + Z * 0.21, 2.66, 1.23, 0.43, s.white)
                s.box(a + Z * 0.47, 2.54, 1.16, 0.093, red)
                s.box(a + Z * 0.63 + s.X * 0.99 * d, 0.54, 1.16, 0.29, s.white)
                if j % 4 == 0:
                    a += s.Y - s.X * 0.77 * d
                    s.rod(a, a + Z * 2.69, 0.058, s.white, 6)
                    s.rod(a + Z * 2.46, a + Z * 2.78, 1.78, red, 8, 0.17)
            for j in range(4, length, 8):
                a = q + s.Y * (j - length / 2) + s.X * 5.58 * d
                if a.x < 550 or (a.y > -160 and a.x > 574):
                    continue
                for side in (-1, 1):
                    b = a + s.X * (side * 2.07)
                    for f in (-1, 1):
                        c = b + s.Y * (f * 2.85)
                        s.rod(c, c + Z * 3.19, 0.09, s.white, 6)
                    s.box(b + Z * 3.1, 0.19, 6.12, 0.2, s.white)
                for k in range(10):
                    s.box(
                        a + s.Y * ((k - 4.5) * 0.616) + Z * 3.21,
                        4.35,
                        0.61,
                        0.14,
                        red if k % 4 else s.white,
                    )
                s.box(a + Z * 0.46, 2.85, 3.9, 0.94, s.white)
                s.box(a + Z * 0.99, 2.78, 3.83, 0.12, s.mint)
    for x, y, nx, ny in [
        (552, 229, 6, 4),
        (615, 186, 3, 6),
        (585, 172, 4, 1),
        (548, 119, 4, 2),
    ]:
        for j in range(nx):
            for k in range(ny):
                p = s.pt(x + j * 5.82, y + k * 5.5, top)
                parasol(v, p, s.X, s.white if (j + k) % 5 else red)
                v.crowd.row(p + s.Y * 2.14, s.X, 3.53, 0.61, True)
    # Rows facing the stage, with two lateral aisles for access to the bars.
    for j in range(12):
        for y in (174, 183, 192, 201):
            v.crowd.row(s.pt(545 + j * 1.42, y, top), -s.Y, 7.13, 0.73, True)
    s.flush("Beach Club · umbrellas, daybeds and poolside cabanas")
