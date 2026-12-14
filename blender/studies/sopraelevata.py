"""The old concrete speed bowl, its rib trestles and the Serraglio crossing."""

import studio as s
from monza_ring import SLABS, profile, ramp
from trackside import footing

Z = s.Z


def build(v):
    s.group("03   /   Anello di alta velocità")
    oval = s.data["oval"]
    points = [s.pt(*xy) for xy in oval["points"]]
    crossing = oval["bridge"]
    below = oval["underpass"]
    if (crossing, below) != (485, 3538):
        raise ValueError("Check the location of the Serraglio bridge")
    concrete = [
        s.mat("Aggregate · aged slab", shade, grain=4) for shade in ("86827a", "8f8a80", "989488", "848078")
    ]
    soot = s.mat("Stained arris", "59574e", grain=6)
    seam = s.mat("Old expansion joint", "46423a", grain=11)
    rust = s.mat("Patina · guardrail", "685646", 0.6, 0.2)
    tufa = s.mat("Mossy rib", "69695b", grain=3)
    bases = [v.floor(p) for p in points]
    sections = []
    feet = []
    # The lead-in and return at T1 and Parabolica are flush with the
    # event surface. The terrain atlas carries them under the temporary
    # stands, between the two exposed ends of the concrete structure.
    for i in range(216, 1651):
        p = points[i]
        u = s.unit(points[i + 2] - points[i - 2])
        t = profile(i)
        p.z = sum(bases[i - 11 : i + 12]) / 23 + 0.14 + 0.18 * t
        weight = ramp((35 - abs(i - crossing)) / 21)
        p.z += (s.line[below].z + 6.77 - p.z) * weight
        vdir = s.left(u)
        slabs = [p + vdir * (x - 6) + Z * (h * t) for x, h in SLABS]
        sections.append(slabs)
        if i % 3 == 0 and t > 0.03 and abs(i - crossing) >= 7:
            # Splayed concrete transoms meet the soffit of each slab.
            for a, b in zip(slabs[1:], slabs[2:]):
                s.solid(
                    [a - u * 0.17, b - u * 0.17, b + u * 0.17, a + u * 0.17],
                    [
                        a - u * 0.17 - Z * 0.69,
                        b - u * 0.17 - Z * 0.69,
                        b + u * 0.17 - Z * 0.69,
                        a + u * 0.17 - Z * 0.69,
                    ],
                    tufa,
                )
            for j in (3, 5):
                head = slabs[j] - Z * 0.52
                foot = head - vdir * 0.41
                foot.z = v.floor(foot) - 0.13
                if head.z > foot.z + 0.12:
                    feet.append(foot)
                    s.rod(foot, head, 0.35, tufa, 4, 0.47)
                    s.box(foot + Z * 0.13, 0.92, 1.22, 0.47, soot, u)
        if i % 2 == 0:
            top = slabs[-1] - vdir * 0.26
            s.rod(top, top + Z * 1.04, 0.066, rust, 5)
        if i == 216:
            continue
        prev = sections[-2]
        if crossing - 7 < i <= crossing + 7:
            # The abutment follows the same curved, sloped panels as the
            # road above it. A flat transom would cut through the low lane.
            for a, b, c, d in zip(prev, slabs, slabs[1:], prev[1:]):
                corners = [a, b, c, d]
                base = [s.V((q.x, q.y, s.line[below].z + 6.13)) for q in corners]
                s.solid(base, [q - Z * 0.19 for q in corners], soot)
        for j, (a, b, c, d) in enumerate(zip(prev, slabs, slabs[1:], prev[1:])):
            m = concrete[((i // 5) * 19 + j * 3 + i // 43) % 4]
            s.poly([a, b, c, d], m)
            s.poly([p - Z * 0.27 for p in (a, d, c, b)], soot)
            if j:
                s.poly(
                    [
                        a + Z * 0.007,
                        b + Z * 0.007,
                        b + vdir * 0.026 + Z * 0.033,
                        a + vdir * 0.026 + Z * 0.033,
                    ],
                    seam,
                )
            if i % 5 == 0:
                s.poly(
                    [b + Z * 0.013, c + Z * 0.013, c - u * 0.044 + Z * 0.013, b - u * 0.044 + Z * 0.013], seam
                )
        a, b = prev[-1], slabs[-1]
        s.panel(a - Z * 0.32, b - Z * 0.32, 0.32, soot)
        for dz in (0.43, 0.84):
            offset = Z * dz - vdir * 0.17
            s.panel(a + offset, b + offset, 0.145, rust)
        # A narrow bank of earth supports both sides of the flat back
        # straight, only the low edge in the ribbed sections.
        for j in [0] if t > 0.1 else [0, -1]:
            if abs(i - crossing) < 8:
                continue
            a, b = prev[j], slabs[j]
            x, y = a.copy(), b.copy()
            x.z = v.floor(x) - 0.25
            y.z = v.floor(y) - 0.25
            s.poly([a, b, y, x], tufa)
    deck = s.flush("Sopraelevate · five concrete slabs, pedestal ribs and old rail")
    footing(deck, "oval piers", feet)
    # Check the disused roadway as well as the GP road underneath it.
    deck.data["clear_above"] = [
        axis
        for row in sections[crossing - 216 - 24 : crossing - 216 + 25]
        for a, b in zip(row[:5], row[1:6])
        for fraction in (0.2, 0.5, 0.8)
        for axis in a.lerp(b, fraction)
    ]
    passage(v, below)


def passage(v, k):
    """A level rectangular box below the high bank. The lower road and
    marshal path remain unobstructed across the full length of the deck.
    """
    u = s.heading(k, 12)
    side = -s.left(u)
    c = s.line[k]

    def at(x, y, h):
        return c + u * x + side * y + Z * h

    m = s.mat("Concrete · old underpass", "9d9b8f", grain=3)
    stain = s.mat("Dark spillway", "656256", grain=6)
    shadow = s.mat("Retaining concrete", "575855", grain=5)
    s.box(at(0, 0, 5.98), 19.1, 34.1, 1.48, m, u)
    for d in (-1, 1):
        s.box(at(0, d * 10.66, 2.19), 19.05, 1.62, 6.96, m, u)
        s.box(at(0, d * 16.61, 2.19), 19.05, 0.84, 6.96, shadow, u)
        s.box(at(0, d * 12.97, -0.071), 19.24, 5.12, 0.32, stain, u)
        for j in range(-9, 10, 3):
            s.box(at(j, d * 9.84, 2.65), 0.039, 0.043, 5.24, stain, u)
        for end in (-1, 1):
            p = at(end * 9.54, d * 10.68, -0.67)
            q = at(end * 19.54, d * 13.47, -0.68)
            s.poly([p, q, q + Z * 2.37, p + Z * 6.83], m)
            s.rod(p + Z * 6.79, q + Z * 2.33, 0.143, stain, 5)
    for y in (-16.8, -10.6, 10.6, 16.8):
        s.box(at(0, y, 5.92), 19.04, 0.58, 1.29, stain, u)
    for x in (-9.53, -7.5, -4, -0.5, 3, 6.5, 9.53):
        s.box(at(x, 0, 5.22), 0.29, 34, 0.36, shadow, u)
    for sign in (-1, 1):
        s.box(at(sign * 9.65, 0, 6.63), 0.25, 34.31, 2.84, s.iron, u)
        v.graphics.panel(at(sign * 9.8, 0, 6.65), -sign * side, 34.32, 2.76, "phone", 3)
        for h in (8.14, 8.97):
            s.rod(at(sign * 9.6, -17, h), at(sign * 9.6, 17, h), 0.043, s.steel, 5)
        for j in range(-17, 18, 2):
            s.box(at(sign * 9.6, j, 8.49), 0.08, 0.08, 1.04, s.steel, u)
    s.flush("Serraglio · underpass and service galleries")
    v.exclude(c, u, 27, 37)
