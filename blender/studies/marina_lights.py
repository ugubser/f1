"""Temporary race lighting around Marina Bay. One lit side changes at corners."""

import studio as s
from trackside import Z, footing
from workshop import signal_bridge

# Direction, not mirror symmetry. The lamps switch sides as the lap runs
# through Republic Boulevard, Raffles, the Padang and the underpasses.
RUNS = [
    (0, 298, 1),
    (307, 486, -1),
    (487, 724, -1),
    (716, 892, 1),
    (883, 1050, -1),
    (1070, 1307, -1),
    (1315, 1438, 1),
    (1442, 1689, -1),
    (1688, 1920, 1),
    (1920, 2112, 1),
    (2096, 2508, -1),
    (2504, 2652, -1),
    (2648, 2781, 1),
    (2858, 2987, 1),
    (2980, 3234, -1),
    (3234, 3484, -1),
    (3482, 3638, 1),
    (3632, 3760, 1),
    (3750, 4172, -1),
    (4178, 4272, 1),
    (4273, 4550, 1),
    (4549, 4733, 1),
    (4731, 4864, 1),
]


def floodlights(v):
    s.group("06a  /   Circuit lighting")
    r = v.road

    # The inner pit divider takes no masts. Keep the lamp row outside the
    # pit exit on the short stretch up to T2.
    def face(k, d):
        offset = r.barrier(k, d)
        if d < 0 and k <= 388:
            offset += 12.55
        return offset

    fixtures = 0
    normal_feet = []
    bridge_feet = []
    for a, b, d in RUNS:
        deck = 2980 <= a < 3234
        steps = round((b - a) / 2.96)
        stations = [round(a + (b - a) * i / steps) for i in range(steps + 1)]

        def rail(k):
            return r.at(k, d * (face(k, d) - 1.45), 10.12)

        for i, k in enumerate(stations):
            g = r.right[k % s.N]
            f = s.left(g)
            q = rail(k)
            if i:
                # A triangular lattice beam carries the power and safety lines.
                j = stations[i - 1]
                p = rail(j)
                for dx, z in [(-0.25, 0.33), (0.25, 0.33), (0, -0.16)]:
                    s.rod(
                        p + r.right[j] * dx + Z * z,
                        q + g * dx + Z * z,
                        0.046,
                        s.steel,
                        4,
                    )
                for sign in (-1, 1):
                    s.rod(
                        p + Z * 0.33 + r.right[j] * sign * 0.25,
                        p.lerp(q, 0.5) - Z * 0.16,
                        0.03,
                        s.iron,
                        4,
                    )
                    s.rod(
                        p.lerp(q, 0.5) - Z * 0.16,
                        q + Z * 0.33 + g * sign * 0.25,
                        0.03,
                        s.iron,
                        4,
                    )
            if i % 9 == 0 or i == steps:
                top = r.at(k, d * (face(k, d) + 1.04), 10.49)
                base = top.copy()
                if deck:
                    base.z = s.line[k % s.N].z - 0.37
                    bridge_feet.append(base)
                else:
                    base.z = v.floor(base) - 0.11
                    normal_feet.append(base)
                s.rod(base, top, 0.126, s.steel, 7, 0.083)
                s.box(base + Z * 0.61, 0.73, 0.74, 1.22, s.concrete, f)
                s.rod(top, q + Z * 0.28, 0.074, s.steel, 5)
                s.rod(top - Z * 1.87, q - Z * 0.08, 0.059, s.steel, 5)
                s.rod(top - Z * 0.08, base + Z * 1.02, 0.028, s.black, 4)
                v.exclude(base, f, 0.77, 0.84)
            if i == steps:
                continue
            # Two diode banks on a tilted, finned housing.
            q -= Z * 0.34
            s.box(q, 0.76, 1.05, 0.19, s.meshblack, f)
            for sign in (-1, 1):
                p = q + g * (sign * 0.247) - Z * 0.247
                s.poly(
                    [
                        p + f * x + g * y + Z * (-0.32 * x + 0.18 * d * y)
                        for x, y in [
                            (-0.344, -0.205),
                            (-0.344, 0.205),
                            (0.344, 0.205),
                            (0.344, -0.205),
                        ]
                    ],
                    s.tube,
                )
            fixtures += 1
        frame = s.flush(f"LED truss · {a}")
        feet = bridge_feet if deck else normal_feet
        footing(
            frame,
            "Esplanade light feet" if deck else "lighting masts",
            feet,
            layer="river deck" if deck else "terrain",
        )
        feet.clear()
    s.scene["floodlights"] = fixtures
    # Keep the same location and scale in Cycles as the runtime light pools.
    for i in range(0, s.N, 18):
        light = s.light(
            "Marina Bay · road fill", r.at(i, 0, 8.78), 3510, 12, (1.0, 0.975, 0.934)
        )
        light.data.shape = "RECTANGLE"
        light.data.size_y = 16
    for row in s.data["pit"][85:670:18]:
        s.light("Pit lane · area", s.pt(*row) + Z * 7.1, 2670, 11, (0.92, 0.966, 1))


def panels(v):
    from autodrome import gantry

    r = v.road
    signal_bridge(v, 69)
    v.graphics.panel(
        r.at(69, 1.9, 8.12) - s.heading(69) * 0.898, r.right[69], 17.43, 1.21, "city"
    )
    # Overhead panels are visual references for the braking and speed
    # changes. The trusses at the bridges can use the existing road decks.
    for k, art, d, lift in [
        (174, "city", 1, 6.68),
        (279, "tourism", 1, 6.52),
        (562, "sea", 1, 6.39),
        (695, "sea", -1, 6.6),
        (1090, "energy", -1, 6.62),
        (1281, "energy", 1, 6.53),
        (1565, "depot", 1, 6.25),
        (1996, "zero", 1, 6.47),
        (2317, "air", 1, 6.51),
        (2574, "energy", -1, 6.49),
        (3291, "tyre", -1, 6.52),
        (3690, "time", 1, 6.76),
        (4179, "time", -1, 6.62),
        (4780, "city", 1, 6.32),
    ]:
        # The TV camera at T1 sees the slogan on the back of the red bridge.
        options = {"reverse": "bridge", "repeat": 1} if art == "tourism" else {}
        gantry(v, k, art, side=d, tip=r.barrier(k, -d) + 0.5, height=lift, **options)
    for k, d, num in [
        (186, 1, 150),
        (236, 1, 100),
        (286, 1, 50),
        (810, -1, 100),
        (855, -1, 50),
        (1542, 1, 150),
        (1590, 1, 100),
        (1640, 1, 50),
        (1826, -1, 100),
        (1868, -1, 50),
        (2054, 1, 50),
        (2422, 1, 100),
        (2477, 1, 50),
        (2886, 1, 50),
        (3356, -1, 150),
        (3401, -1, 100),
        (3452, -1, 50),
        (4058, -1, 150),
        (4104, -1, 100),
        (4156, -1, 50),
    ]:
        p = r.roadside(k, d, -0.135, 2.27)
        f = r.right[k]
        upright = f * 0.62 + s.left(f) * (0.786 * d)
        s.box(p, 0.544, 0.058, 1.45, s.white, upright)
        for j, ch in enumerate(str(num)):
            s.label(
                ch,
                p - s.left(upright) * 0.041 + Z * ((len(str(num)) - 1 - 2 * j) * 0.21),
                upright,
                0.471,
                s.black,
            )
    s.flush("Brake markers · mesh mounted")
