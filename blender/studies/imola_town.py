"""From the terracotta roofs along Via dei Colli to Imola's skyline."""

from math import pi

import studio as s
from events import palette
from imola_paddock import CREAM, PANES, ROSSO, VERDE
from palazzina import flag, rail
from trackside import Z, footing

STUCCO = palette(
    "Facciate", "f4e3bd e5ad7c af644e ebc98d dad2b9 e7d8c3 cf8561 eac69d ede2cd"
)
COTTO = palette("Coppi", "a44527 94452e 8c4c38 a15032 ab5937 c36c44 9f5034 bb5534")
SHUTTER = palette("Persiane", "394532 49372b 443433 305644 384541 5b3829")
MASONRY = s.mat("Historic centre · cotto", "bc734e", grain=5)
# These mapped "buildings" divide the tribune, sometimes into individual
# ticket sectors. Modelled together with the other stands and the pit block.
OMIT = {
    *range(60890958, 60890963),
    487546420,
    1022596379,
    *range(1037159899, 1037159907),
    *range(1038096681, 1038096687),
    *range(1038100020, 1038100027),
}
# Estimated storeys from the approach to both Rivazza turns, roof excluded.
VILLAS = {
    60205506: 3,
    60205528: 2,
    60205531: 3,
    60205507: 2,
    60205519: 3,
    60205529: 3,
    60205534: 3,
    60205539: 2,
    60205536: 2,
    60206489: 3,
    60206491: 3,
    60206495: 2,
    60206485: 3,
    60206492: 3,
    60206494: 2,
    60206493: 2,
}
CHURCHES = {
    149902656: 18.4,
    149921400: 16.1,
    149934821: 16.3,
    149935788: 17.2,
    149935790: 15.1,
}


def tiles(points, top, shade, near):
    """Hips over four-sided houses, overhanging eaves and terra-cotta ridge caps."""
    edges = [(b - a).xy.length for a, b in s.ring(points)]
    if len(points) != 4 or min(edges) < 2.8 or max(edges) > 68:
        return
    j = edges.index(max(edges))
    outline = points[j:] + points[:j]
    c = sum(outline, s.V()) * 0.25
    eaves = [p + s.unit(p - c) * 0.45 + Z * (top + 0.028) for p in outline]
    a, b, d, e = eaves
    short = min((a - e).length, (b - d).length)
    pitch = min(3.4, short * 0.181)
    end = min(0.432, short * 0.41 / max(edges))
    l, r = (a + e) * 0.5 + Z * pitch, (b + d) * 0.5 + Z * pitch
    p, q = l.lerp(r, end), r.lerp(l, end)
    s.poly([a, b, q, p], shade)
    s.poly([b, d, q], shade)
    s.poly([d, e, p, q], shade)
    s.poly([e, a, p], shade)
    if near:
        s.rod(p, q, 0.113, COTTO[4], 6)
        for i, tip in enumerate((p, q, q, p)):
            s.rod(eaves[i], tip, 0.086, COTTO[3], 6)
        for x, y in s.ring(eaves):
            s.span(x - Z * 0.09, y - Z * 0.09, 0.15, 0.205, COTTO[1])
        flue = l.lerp(r, 0.33)
        u = s.unit(b - a)
        s.box(flue + Z * (0.48 - pitch * 0.5), 0.59, 0.66, pitch + 1.22, STUCCO[2], u)
        for h in (1.08, 1.32):
            s.box(flue + Z * h, 0.87, 0.81, 0.12, CREAM, u)


def loggia(v, p, u, length, fans):
    out = -s.left(u)
    c = p + out * 0.83
    with s.local_mesh():
        s.box(c - Z * 0.119, length, 1.86, 0.238, CREAM, u)
        s.flush("Via dei Colli · terrazze")["support_layer"] = "seats"
    for sign in (-1, 1):
        a = p + u * sign * (length * 0.5 - 0.053)
        rail(a, a + out * 1.66)
    rail(p - u * length * 0.5 + out * 1.66, p + u * length * 0.5 + out * 1.66)
    if fans:
        v.crowd.row(c + out * 0.25, u, length - 0.32, 0.82, True)
        flag(c - u * (length * 0.5 - 0.12) + out * 0.78, u, 0.83, length < 8.68)
    else:
        for sign in (-1, 1):
            center = c + u * length * 0.32 * sign + out * 0.65
            s.box(center + Z * 0.19, 1.24, 0.34, 0.42, COTTO[5], u)
            s.box(center + Z * 0.51, 1.31, 0.38, 0.27, s.leaf[1], u)


def residence(v, idx, pts, center, base, height, distance):
    shade = s.choice(SHUTTER)
    storeys = max(1, round(height / 3.39))
    step = height / storeys
    detailed = distance < 106
    facing = s.unit(s.line[s.nearest(center)[0]] - center)
    for a, b in s.ring(pts):
        length = (b - a).length
        if length < 2.54:
            continue
        u = s.unit(b - a)
        out = -s.left(u)
        view = out.dot(facing)
        if not detailed and view < -0.11:
            continue
        bays = max(1, round(length / 3.47))
        pitch = length / bays
        width = min(1.22, pitch * 0.44)
        s.span(a + Z * (base + height), b + Z * (base + height), 0.54, 0.23, CREAM)
        for i in range(storeys):
            p = a + Z * (base + 0.19 + i * step)
            portico = i > 0 and detailed and view > 0.24 and length > 5.36
            for j in range(bays):
                c = p + u * pitch * (j + 0.5) + out * 0.07
                door = portico or (i == 0 and j == bays // 2)
                glass = c + Z * (1.19 if door else 1.63)
                s.box(glass, width, 0.13, 2.36 if door else 1.58, s.choice(PANES), u)
                if not detailed:
                    continue
                s.box(
                    glass + out * 0.094, 0.064, 0.07, 2.35 if door else 1.58, CREAM, u
                )
                s.box(c + Z * 2.53, width + 0.35, 0.36, 0.16, CREAM, u)
                for d in (-1, 1):
                    s.box(
                        glass + u * d * width * 0.724,
                        width * 0.426,
                        0.175,
                        2.38 if door else 1.61,
                        shade,
                        u,
                    )
                if portico and (i + j + idx) % 3 == 0:
                    lip = c + Z * 2.55 + out * 0.52
                    s.box(lip, width + 0.66, 1.19, 0.1, CREAM, u)
                    for k in (-2, -1, 0, 1, 2):
                        s.box(
                            lip + u * k * 0.36 + Z * 0.06,
                            0.16,
                            1.19,
                            0.057,
                            VERDE if idx % 2 else ROSSO,
                            u,
                        )
            if portico:
                loggia(
                    v,
                    p + u * length * 0.5,
                    u,
                    min(length * 0.83, 12.45),
                    idx in VILLAS and i == storeys - 1,
                )


def skyline(v):
    """Brick campanili behind the mature trees when looking down the straight."""
    feet = []
    # San Cassiano, San Lorenzo, the round campanile at Santa Maria in Regola.
    for x, y, height, radius, round_tower in (
        (-418.7, -1056.5, 38.6, 3.43, False),
        (-260.3, -909.6, 29.3, 2.31, False),
        (-22.4, -931.2, 28.8, 2.52, True),
    ):
        p = s.pt(x, y)
        p.z = v.floor(p) - 0.22
        feet.append(p)
        if round_tower:
            s.rod(p, p + Z * height, radius, MASONRY, 18)
        else:
            s.box(
                p + Z * height * 0.5,
                2 * radius,
                2 * radius,
                height,
                MASONRY,
                s.az(0.58),
            )
        for i in range(8 if round_tower else 4):
            u = s.az(0.58 + i * pi / (4 if round_tower else 2))
            q = p - s.left(u) * radius + Z * (height - 4.39)
            for side in (-1, 1) if not round_tower else (0,):
                jamb = q + u * side * (radius * 0.39)
                s.box(jamb, radius * 0.48, 0.18, 3.97, s.iron, u)
                s.rod(
                    jamb + Z * 1.97,
                    jamb + Z * 1.97 - s.left(u) * 0.09,
                    radius * 0.24,
                    s.iron,
                    10,
                )
        for h in (-7.53, -7.02, -0.53, 0.02):
            if round_tower:
                s.rod(
                    p + Z * (height + h),
                    p + Z * (height + h + 0.35),
                    radius + 0.35,
                    CREAM,
                    16,
                )
            else:
                s.box(
                    p + Z * (height + h),
                    radius * 2 + 0.72,
                    radius * 2 + 0.72,
                    0.36,
                    CREAM,
                    s.az(0.58),
                )
        peak = p + Z * (height + 3.23)
        s.rod(
            p + Z * height, peak, radius * 1.34, COTTO[3], 8 if round_tower else 4, 0.18
        )
        s.rod(peak, peak + Z * 2.8, 0.093, s.iron, 5)
    for x, y, radius, height in ((-440, -1041, 6.1, 21.1), (-186, -928, 4.74, 18.32)):
        c = s.pt(x, y)
        c.z = v.floor(c) - 0.18
        feet.append(c)
        s.rod(c, c + Z * height, 1.11 * radius, MASONRY, 12)
        s.cupola(c + Z * height, radius, COTTO[2])
    # Four round corner towers and the square central keep of the Rocca.
    towers = [
        s.pt(*p) for p in ((-843, -1111), (-799, -1162), (-753, -1139), (-789, -1079))
    ]
    center = sum(towers, s.V()) * 0.25
    center.z = v.floor(center) - 0.16
    feet.append(center)
    s.box(center + Z * 11.12, 14.6, 13.4, 22.6, MASONRY, s.az(0.71))
    for p, q in s.ring(towers):
        p.z = v.floor(p) - 0.16
        q.z = v.floor(q) - 0.16
        feet.append(p)
        s.span(p + Z * 5.03, q + Z * 5.03, 4.94, 11.24, MASONRY)
        s.rod(p, p + Z * 12.62, 7.41, MASONRY, 16, 6.23)
        s.rod(p + Z * 12.62, p + Z * 14.37, 6.99, COTTO[0], 16)
        for i in range(20):
            u = s.az(pi * i / 10)
            s.box(p + u * 6.57 + Z * 14.81, 0.77, 1.22, 1.06, MASONRY, u)
    footing(s.flush("Rocca Sforzesca e campanili"), "skyline foundations", feet)


def build(v):
    s.group("05   /   Via dei Colli e il centro storico")
    anchors = []
    villas = set()
    for idx, _, height, distance, ring in s.data["houses"]:
        if idx in OMIT:
            continue
        pts = [s.pt(*p) for p in ring]
        c = sum(pts, s.V()) / len(pts)
        if distance < 135 and (
            v.occupied(c, 1) or any(v.occupied(p, 0.38) for p in pts)
        ):
            continue
        if distance < 214:
            u = s.unit(
                max((b - a for a, b in s.ring(pts)), key=lambda edge: edge.length)
            )
            ex, ey = (
                max(abs((p - c).dot(axis)) for p in pts) for axis in (u, s.left(u))
            )
            v.exclude(c, u, ex * 2, ey * 2)
        z = [v.floor(p) for p in pts]
        low = min(z) - 0.18
        base = max(z) - 0.01
        anchors.append(pts[z.index(min(z))] + Z * low)
        if idx in VILLAS:
            villas.add(idx)
            height = VILLAS[idx] * 3.21
        elif idx in CHURCHES:
            height = CHURCHES[idx]
        elif idx == 1024662573:
            height = 4.66
        top = base + height
        wall = MASONRY if idx in CHURCHES else s.choice(STUCCO)
        roof = s.choice(COTTO)
        s.solid([p + Z * low for p in pts], [p + Z * top for p in pts], wall, roof)
        if idx == 1024662573:
            # Medical centre immediately beside the emergency helicopter pad.
            s.box(c + Z * (top + 0.09), 18.36, 16, 0.28, CREAM)
            for angle in (0, pi / 2):
                s.box(c + Z * (top + 0.27), 7.2, 2.3, 0.06, ROSSO, s.az(angle))
        elif height > 20:
            for a, b in s.ring(pts):
                u = s.unit(b - a)
                for i in range(1, round(height / 3.2)):
                    q = Z * (base + 3.2 * i) - s.left(u) * 0.13
                    s.span(a + q, b + q, 0.42, 0.84, PANES[2])
        else:
            tiles(pts, top, roof, distance < 143)
            if distance < 237:
                residence(v, idx, pts, c, base, height, distance)
        if len(anchors) == 288:
            footing(s.flush("Imola · case e tetti"), "house foundations", anchors)
            anchors.clear()
    if anchors:
        footing(s.flush("Imola · case e tetti"), "house foundations", anchors)
    print("Rivazza · villas", len(villas), "obscured", sorted(set(VILLAS) - villas))
    skyline(v)
