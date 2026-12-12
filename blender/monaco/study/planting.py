"""Original pinnate palm, agaves, retaining beds and sun-weathered track edge."""

from random import Random
from math import pi, sin, cos
import bpy
from mathutils import Vector as V
from district import at, group

Z = V((0, 0, 1))


def ray(a):
    return V((cos(a), sin(a), 0))


def plant(scene):
    rng = Random(761)
    verts, faces, slots = [], [], []
    coll = group(scene, "Jardin   /   Phoenix and agaves")
    palette = []
    for name, c in [
        ("Old frond", (0.125, 0.056, 0.014)),
        ("Husk", (0.235, 0.133, 0.057)),
        ("Leaf shadow", (0.021, 0.052, 0.008)),
        ("Olive", (0.066, 0.12, 0.012)),
        ("New leaf", (0.158, 0.225, 0.034)),
        ("Agave", (0.074, 0.179, 0.134)),
        ("Spine", (0.33, 0.395, 0.18)),
    ]:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        sh = m.node_tree.nodes.get("Principled BSDF")
        sh.inputs["Base Color"].default_value = (*c, 1)
        sh.inputs["Roughness"].default_value = 0.68
        sh.inputs["Subsurface Weight"].default_value = 0.033
        m.diffuse_color = (*c, 1)
        palette.append(m)

    def face(points, material):
        i = len(verts)
        verts.extend(points)
        faces.append(tuple(range(i, i + len(points))))
        slots.append(material)

    def flush(name):
        g = bpy.data.meshes.new(name)
        g.from_pydata(verts, [], faces)
        for m in palette:
            g.materials.append(m)
        g.polygons.foreach_set("material_index", slots)
        g.update()
        coll.objects.link(bpy.data.objects.new(name, g))
        verts.clear()
        faces.clear()
        slots.clear()

    palm = next(
        o
        for o in scene.objects
        if o.name.startswith("palm") and abs(o.location.x - 191) < 0.1
    )
    bpy.data.objects.remove(palm, do_unlink=True)
    base = V((191, 108, 19.16))

    # Successive diamond scars around the curved trunk.
    def trunk(t):
        return base + V((0.145 * t * t, 0.09 * sin(t * pi), t * 7.74))

    for i in range(64):
        t = i / 64
        radial = 0.196 + 0.075 * (1 - t) ** 5 + 0.092 * t**9
        for j in range(13):
            a = (j + i * 0.53) * 2 * pi / 13
            v = ray(a)
            b = trunk(t) + v * radial
            e = trunk(t + 1 / 64) + ray(a + 0.256) * radial
            c = trunk(t) + ray(a + 0.486) * radial
            d = trunk(t + 1 / 64) + ray(a + 0.742) * radial
            face([b, c, d, e], 0)
            tip = (e + c) * 0.5 + v * rng.uniform(0.019, 0.057) + Z * 0.045
            for s, q in enumerate((b, c, d, e)):
                face([q, [c, d, e, b][s], tip], rng.choice([0, 1, 1]))
    for j in range(48):
        a = j * 2.39996 + rng.uniform(-0.16, 0.16)
        v = ray(a)
        u = ray(a + pi / 2)
        length = rng.uniform(2.84, 3.77)
        pitch = 0.17 + j / 47 * 1.46
        start = trunk(1) + v * 0.09 + Z * (j / 48 - 0.64)

        def center(t):
            return start + length * (
                v * (cos(pitch) * t + 0.39 * t * t)
                + Z * (sin(pitch) * t - 0.68 * t * t)
            )

        for i in range(48):
            t = i / 48
            p, q = center(t), center(t + 1 / 48)
            width = 0.041 * (1.07 - t)
            face(
                [p - u * width, p + u * width, q + u * width, q - u * width],
                1 if i < 8 else 3,
            )
            if i < 6:
                continue
            for side in [-1, 1]:
                w = u * side
                scale = rng.uniform(0.42, 0.69) * sin(pi * t) ** 0.49
                edge = w * scale + v * (0.14 + 0.11 * t)
                knee = p + edge * 0.46 + Z * rng.uniform(-0.074, 0.06)
                tip = p + edge - Z * (scale * (0.23 + 0.45 * t))
                ridge = knee + Z * 0.018
                col = rng.choice([2, 3, 3, 4] if j < 31 else [3, 4, 4])
                for k in [-1, 1]:
                    edgepoint = knee + v * k * 0.032
                    face([p, edgepoint, ridge], col)
                    face([ridge, edgepoint, tip], col)
    flush("Phoenix · pinnate crown")
    for i in range(32):
        a = i * 2.39996
        scale = rng.uniform(0.48, 1.18)
        foot = base + ray(a) * rng.uniform(0.75, 3.72)
        for j in range(34):
            v = ray(j * 2.4)
            u = Z.cross(v)
            r = 0.17 + 0.018 * j
            h = 1.16 - 0.029 * j
            mid = foot + (v * r * 0.52 + Z * (h * 0.65 + 0.143)) * scale
            tip = foot + (v * r + Z * h) * scale
            for sign in [-1, 1]:
                end = mid + u * sign * 0.089 * scale
                face([foot, end, tip, mid + Z * 0.06], rng.choice([2, 3, 5, 5]))
                face([end, tip, end + Z * 0.008], 6)
    flush("Jardin · rosettes")
    # Form a continuous bed underneath the two mismatched road levels.
    palette.extend(
        [
            bpy.data.materials["Washed gravel"],
            bpy.data.materials["Clay pavers"],
            bpy.data.materials["Limestone"],
            bpy.data.materials["Carbon"],
        ]
    )
    for i in range(1166, 1244):

        def spine(j):
            t = max(0, min(1, (j - 1166) / 31 if j < 1205 else (1244 - j) / 30))
            return V((175 + 16 * t, 135 - 27 * t, 20.25 - 1.1 * t))

        inner = at(i, -5.7, 0.817)
        other = at(i + 1, -5.7, 0.817)
        face([inner, other, spine(i + 1), spine(i)], 7)
        a, b = at(i, -5.10, 0.04), at(i + 1, -5.10, 0.04)
        face([a, b, b + Z * 0.656, a + Z * 0.656], 10)
        face([a + Z * 0.656, b + Z * 0.656, other, inner], 9)
    # A warmer footpath between the planted beds.
    v = V((16, -27, 0)).normalized()
    u = Z.cross(v)
    for i in range(37):
        p = V((175, 135, 20.52)) + v * (i * 0.72) - Z * (0.026 * i)
        q = p + v * 0.72 - Z * 0.026
        face([p - u * 0.8, p + u * 0.8, q + u * 0.8, q - u * 0.8], 8)
        for side in [-1, 1]:
            a, b = p + u * 0.8 * side, q + u * 0.8 * side
            face([a, b, b - Z * 1.4, a - Z * 1.4], 9)
    flush("Fairmont · terraced walkway")
