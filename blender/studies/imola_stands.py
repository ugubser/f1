"""Imola's permanent stands, temporary terraces, wheel and Prato spectator banks."""

from math import ceil, cos, sin, tau

import studio as s
from events import hillside, palette
from imola_paddock import CREAM, PANES, SOLAR, ZINC
from palazzina import flag, rail
from trackside import Z, footing


def ruota(v):
    """Via Malsicura. An open 32 m portable wheel on paired A-frames."""
    hub = s.pt(-94, 38)
    u = s.unit(s.pt(0.46, 0.887))
    w = s.left(u)
    hub.z = v.floor(hub) + 16.6
    s.scene["wheel"] = [hub.x, hub.z, -hub.y, w.x, w.z, -w.y]
    v.exclude(hub, u, 33.6, 14)
    feet = []
    s.rod(hub - w * 2.68, hub + w * 2.68, 0.74, ZINC, 18)
    for d in (-1, 1):
        bearing = hub + w * d * 2.34
        s.rod(bearing - w * d * 0.63, bearing, 1.14, CREAM, 32)
        s.rod(bearing, bearing + w * d * 0.48, 1.47, s.navy, 32)
        for sign in (-1, 1):
            p = hub + u * sign * 7.4 + w * d * 5.82
            p.z = v.floor(p) - 0.13
            feet.append(p)
            s.box(p + Z * 0.61, 2.54, 2.14, 1.53, ZINC, u)
            s.rod(p, bearing, 0.386, CREAM, 8, 0.239)
            s.rod(p + u * sign * 0.71, bearing, 0.088, CREAM, 6)
        for f in (0.14, 0.33, 0.6):
            s.rod(feet[-2].lerp(bearing, f), feet[-1].lerp(bearing, f), 0.124, CREAM, 6)
        center = hub + w * d * 4.09 - Z * 15.98
        s.box(center, 12.8, 4.6, 0.96, CREAM, u)
        rail(
            center - u * 6.35 + w * d * 2.21 + Z * 0.46,
            center + u * 6.35 + w * d * 2.21 + Z * 0.46,
        )
        for y in (-1, 1):
            for j in range(6):
                s.box(
                    center + u * y * (6.57 + j * 0.38) - Z * (0.19 * j + 0.17),
                    0.44,
                    2.8,
                    0.93,
                    ZINC,
                    u,
                )
    s.box(hub - Z * 16.1, 13.3, 4.2, 0.99, ZINC, u)
    footing(s.flush("Malsicura · wheel base"), "wheel legs", feet)

    def spoke(j, offset, radius=14.6):
        theta = j * tau / 24
        return hub + (u * cos(theta) + Z * sin(theta)) * radius + w * offset

    for j in range(24):
        for d in (-1, 1):
            a = spoke(j, 1.38 * d)
            b = spoke(j + 1, 1.38 * d)
            s.rod(a, b, 0.098, s.white, 7)
            s.rod(
                spoke(j, 1.38 * d, 14.27),
                spoke(j + 1, 1.38 * d, 14.27),
                0.061,
                CREAM,
                6,
            )
            s.rod(a, spoke(j + 1, 1.38 * d, 14.27), 0.045, ZINC, 5)
            s.rod(hub + w * d * 1.39, a, 0.033 if j % 2 else 0.107, CREAM, 5)
            s.rod(
                spoke(j, d * 1.38, 7.78), spoke(j + 1, d * 1.38, 7.78), 0.048, ZINC, 6
            )
            if j % 2 == 0:
                for side in (-1, 1):
                    s.rod(
                        hub + w * d * 1.39,
                        spoke(j + side * 0.127, 1.38 * d),
                        0.047,
                        CREAM,
                        6,
                    )
                for k in range(3, 15):
                    shift = 0.127 if k % 2 else -0.127
                    s.rod(
                        spoke(j + shift, d * 1.38, k - 1),
                        spoke(j - shift, d * 1.38, k),
                        0.032,
                        ZINC,
                        4,
                    )
        s.rod(spoke(j, -1.38, 14.27), spoke(j, 1.38, 14.27), 0.068, CREAM, 6)
    s.flush("WheelRim · Ruota panoramica")
    for j in range(24):
        p = spoke(j, 0)
        s.box(p, 1.83, 1.92, 1.5, PANES[2], u)
        for d in (-1, 1):
            s.box(p + Z * d * 0.826, 2.05, 2.11, 0.32, CREAM, u)
            s.rod(p + w * d * 0.95, p + w * d * 1.42, 0.094, ZINC, 6)
            for x in (-0.9, -0.34, 0.34, 0.9):
                s.box(p + u * x + w * d * 0.958, 0.047, 0.07, 1.56, CREAM, u)
            s.box(p + u * d * 0.907, 1.91, 0.055, 0.096, CREAM, w)
        s.flush("WheelPod · cabina")


def tifosi(v):
    red = palette("Maglie · Ferrari", "e82925 c50912 e22519 b01415 fa2e1d")
    v.crowd.shirts.extend(red * 3)
    v.crowd.seat = palette("Tribune · Imola", "e1dfd4 cdc9bc be2427 535f68")


def tribuna(
    v, name, a, b, rows, *, permanent=True, lift=1.63, banner=None, flags=0, rise=0.404
):
    """Keep the whole terrace above the slope, even across the long uphill sections."""
    u, length = s.unit(b - a), (b - a).xy.length
    n = s.left(u)
    c = (a + b) * 0.5
    intervals = ceil(length / 6)
    c.z = max(
        v.floor(a.lerp(b, j / intervals) + n * (i * 0.84)) - i * rise
        for j in range(intervals + 1)
        for i in range(0, rows + 1, 2)
    )
    v.plinth = s.concrete if permanent else None
    v.stand(
        name,
        0,
        -1,
        0,
        length,
        rows,
        deck=lift,
        rise=rise,
        occupancy=0.952,
        footprint=(c, u),
        banner=banner,
    )
    v.plinth = None
    for j in range(flags):
        root = c + u * length * ((j + 0.38) / flags - 0.5) + n * (rows * 0.84 - 0.24)
        flag(
            root + Z * (lift + (rows - 1) * rise), u, s.uniform(0.94, 1.32), j % 3 != 0
        )
    if flags:
        s.flush(name + " · pennoni")
    return c + Z * (lift + (rows - 1) * rise), u, n, length


def bleachers(v, name, k, side, length, rows, gap, flags=0):
    """Temporary open frame sections parallel to the local fence chord."""
    half = round(length * 0.5)
    a = v.road.roadside(k + side * half, side)
    b = v.road.roadside(k - side * half, side)
    u = s.unit(b - a)
    n = s.left(u)
    c = (a + b) * 0.5
    outer = max(
        (v.road.roadside(i, side) - c).dot(n) for i in range(k - half - 6, k + half + 7)
    )
    c += n * (outer + gap)
    return tribuna(
        v,
        name,
        c - u * length * 0.5,
        c + u * length * 0.5,
        rows,
        flags=flags,
        permanent=False,
        lift=1.96,
        rise=0.367,
    )


def main_stands(v):
    top, u, n, length = tribuna(
        v,
        "Partenza 1 · Tribuna A",
        s.pt(-101.3, 8.3),
        s.pt(-263.1, -29.3),
        13,
        lift=1.81,
        banner="sea",
    )
    # The central TV gallery projects beyond the back of A. The white
    # cantilever follows the front edge of the photovoltaic array.
    gallery = top + n * 15.13
    s.box(gallery - Z * 4.23, 32.14, 8.62, 9.94, s.concrete, u)
    s.box(gallery + Z * 1.67, 32.15, 8.61, 2.37, PANES[2], u)
    s.box(gallery + Z * 3.02, 32.75, 8.91, 0.39, CREAM, u)
    v.exclude(gallery, u, 33.1, 9.4)
    lip = top - n * 1.86 + Z * 4.63
    back = top + n * 11.88 + Z * 3.25
    s.solid(
        [
            p + u * t * (length / 2 + 0.52) - Z * 0.42
            for p, t in ((lip, -1), (lip, 1), (back, 1), (back, -1))
        ],
        [
            p + u * t * (length / 2 + 0.52)
            for p, t in ((lip, -1), (lip, 1), (back, 1), (back, -1))
        ],
        CREAM,
    )
    for j in range(17):
        shift = u * length * (j / 16 - 0.5)
        s.box(back + shift - Z * 2.04 - n * 1.57, 0.38, 0.54, 5.28, ZINC, u)
        s.rod(lip + shift - Z * 0.47, back + shift - Z * 0.71, 0.22, ZINC, 6)
        s.rod(
            back + shift - Z * 2.94 - n * 1.57,
            lip.lerp(back, 0.32) + shift - Z * 0.52,
            0.107,
            ZINC,
            6,
        )
        if j % 2 == 0:
            p = lip + shift + n * 2.36
            s.rod(p - Z * 9.55, p - Z * 0.54, 0.124, ZINC, 8)
    for j in range(66):
        a = lip + u * length * (j / 66 - 0.5) + Z * 0.036
        for i in range(6):
            q = a + (back - lip) * ((i + 0.08) / 6)
            delta = (back - lip) * (0.924 / 6)
            width = u * (length / 66 - 0.091)
            s.poly([q, q + width, q + width + delta, q + delta], SOLAR)
    s.flush("Partenza 1 · galleria e fotovoltaico")

    high, u, n, length = tribuna(
        v,
        "Partenza 2 · Tribuna M",
        s.pt(13.6, 38.4),
        s.pt(-73.5, 18.2),
        11,
        lift=2.16,
        banner="city",
    )
    edge = high + Z * 3.42 - n * 0.77
    span = length / 10
    for j in range(11):
        a = edge + u * (j - 5) * span
        b = a + n * 10.75
        s.rod(a, b, 0.123, CREAM, 6)
        s.rod(a, a - Z * 7.91 + n * 1.04, 0.084, CREAM, 6)
        s.rod(b, b - Z * 4.04 - n * 1.02, 0.164, ZINC, 6)
        if j < 10:
            # Pointed white pagodas, one peak per bay.
            peak = (a + b + u * span) * 0.5 + Z * 2.82
            for p, q in s.ring([a, a + u * span, b + u * span, b]):
                s.poly([p, q, peak], s.white)
                s.rod(p, peak, 0.058, CREAM, 5)
                s.rod(p, q, 0.077, CREAM, 5)
            s.rod(peak, peak + Z * 0.62, 0.043, ZINC, 5)
    s.flush("Partenza 2 · dieci vele bianche")
    tribuna(
        v, "Partenza 3/4 · Tribuna I", s.pt(242.8, 24.8), s.pt(123.4, 44), 9, flags=9
    )
    # This is the narrow strip beside the tower. Keep Viale Dante and
    # the ramp up to its bridge open behind the end of the grandstand.
    tribuna(
        v,
        "Partenza 5",
        s.pt(-294, -69.8),
        s.pt(-244.3, -64.4),
        10,
        permanent=False,
        flags=4,
    )
    ruota(v)


def build(v):
    s.group("04   /   Tribune, prati e ruota panoramica")
    main_stands(v)
    for j, (k, length, rows) in enumerate(
        ((1232, 53, 13), (1325, 106, 15), (1479, 66, 15)), 1
    ):
        bleachers(v, f"Villeneuve {j}", k, -1, length, rows, 5.8, 5)
    tribuna(
        v,
        "Villeneuve 3 · uscita",
        s.pt(-927, 568),
        s.pt(-925, 614),
        13,
        permanent=False,
        flags=3,
    )
    tribuna(
        v,
        "Tosa 1 · sud",
        s.pt(-1158.4, 862.5),
        s.pt(-1211.5, 859.8),
        12,
        lift=2.12,
        flags=5,
    )
    tribuna(
        v, "Tosa 1 · curva", s.pt(-1214.5, 855), s.pt(-1233.22, 841.13), 11, flags=2
    )
    hillside(v, 1910, 2011, 1, 5.1, 18, occupancy=0.864, name="Prato Tosa · inferiore")
    hillside(v, 2011, 2146, 1, 5.1, 13, occupancy=0.864, name="Prato Tosa · superiore")
    hillside(v, 2146, 2213, 1, 5.1, 7, occupancy=0.76, name="Prato Tosa · salita")
    for k in (2265, 2317):
        bleachers(v, "Tosa 2", k, 1, 47, 15, 6.5, 4)
    for j, (a, b) in enumerate(
        (
            ((-449, 294), (-429.6, 302.4)),
            ((-423.9, 303.6), (-387.8, 319.4)),
            ((-383.8, 318.5), (-347.7, 334.1)),
        ),
        1,
    ):
        tribuna(v, f"Acque Minerali {j}", s.pt(*a), s.pt(*b), 11, flags=4)
    bleachers(v, "Acque Minerali 4", 2934, -1, 65, 15, 6.8, 4)
    bleachers(v, "Acque Minerali 5", 3145, 1, 57, 12, 5.7, 4)
    bleachers(v, "Gresini 4", 3467, -1, 55, 13, 6.7, 5)
    for j, k in enumerate((3598, 3663, 3731), 1):
        bleachers(v, f"Gresini {j}", k, 1, 58, 14, 5.8, 4)
    tribuna(v, "Rivazza 2 · alta", s.pt(549.9, 93.2), s.pt(519.9, 106.9), 12, flags=3)
    tribuna(v, "Rivazza 2 · bassa", s.pt(582.8, 77.2), s.pt(551.7, 91.2), 12, flags=3)
    hillside(v, 4320, 4376, -1, 5.34, 10, length=19, name="Prato Rivazza · tornante")
    hillside(
        v, 4410, 4501, -1, 5.9, 14, occupancy=0.915, name="Prato Rivazza · collina"
    )
    for k in (4542, 4602, 4662, 4722):
        bleachers(v, "Rivazza 1", k, -1, 56.6, 20, 5.8, 8)
    for k, side, gap, width in (
        (94, -1, 7, 9),
        (340, -1, 36, 12),
        (1283, 1, 11, 10),
        (1848, -1, 7, 10),
        (2092, -1, 8.9, 13),
        (3020, 1, 12, 10),
        (3522, 1, 15, 11),
        (3670, -1, 9, 10),
        (4131, -1, 10, 9),
        (4437, 1, 10, 13),
        (4609, 1, 34, 12),
    ):
        v.screen(k, side, v.road.barrier(k, side) + gap, width=width, yaw=0.4)
