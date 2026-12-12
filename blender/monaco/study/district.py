"""Trackside landscaping, hotel occupancy and race marshals."""

from collections import defaultdict
from math import atan2, cos, sin
import json
from random import Random
import bpy
import bmesh
from mathutils import Vector as V


def group(scene, name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c


def build(scene, work):
    trees = group(scene, "Jardin   /   Spélugues")
    spectators = group(scene, "Fairmont   /   loggias & trackside")
    rng = Random(56)
    plants = defaultdict(list)
    with bpy.data.libraries.load(str(work / "library.blend"), link=False) as (src, dst):
        dst.objects = sorted(src.objects)
    for o in dst.objects:
        name = o.name.split(" /")[0]
        plants[name].append(o.data)
        o.data.name = name

    def place(key, p, scale, angle, collection=trees):
        o = bpy.data.objects.new(key, rng.choice(plants[key]))
        collection.objects.link(o)
        o.location = p
        o.rotation_euler.z = angle
        o.scale = (scale, scale, scale)
        return o

    # Retain tree positions from the master. Instance one textured decimated tree.
    for o in list(scene.objects):
        if o.type != "MESH":
            continue
        x, y, z = o.location
        if o.name.startswith("pine") and 120 < x < 244 and 64 < y < 192:
            place("island_tree_01", o.location, o.scale.z * 1.76, o.rotation_euler.z)
            bpy.data.objects.remove(o, do_unlink=True)
        elif o.name.startswith("shrub") and 118 < x < 250 and 68 < y < 175:
            distance = (V((x, y)) - V((191, 108))).length
            if distance > 4.5:
                place("shrub_02", o.location, 1.39 * o.scale.z, o.rotation_euler.z)
            bpy.data.objects.remove(o, do_unlink=True)
    # Use small perennials in drifts rather than a continuous green wall.
    for i in range(66):
        a = i * 2.399
        r = 3.61 * rng.random() ** 0.5
        p = V((191 + r * cos(a), 108 + r * sin(a), 19.15))
        for j in range(rng.randrange(2, 6)):
            offset = V((rng.uniform(-0.21, 0.21), rng.uniform(-0.21, 0.21), 0.0))
            place(
                rng.choice(["periwinkle_plant", "shrub_03"]),
                p + offset,
                rng.uniform(1, 2.34),
                j * 2.4,
            )
            place(
                "flower_gazania",
                p + offset + V((0, 0, 0.22)),
                rng.uniform(0.82, 1.38),
                j * 2.4,
            )
    for i in range(1180, 1235):
        for k in range(4):
            p = at(i, rng.uniform(-6.43, -5.73), 0.76).lerp(
                at(i + 1, -5.98, 0.77), k / 4
            )
            place("shrub_03", p, rng.uniform(0.85, 1.65), i * 2.4 + k)
            place("periwinkle_plant", p, rng.uniform(1, 1.8), k * 2.4)
            place("flower_gazania", p + V((0, 0, 0.31)), rng.uniform(0.84, 1.6), i + k)
    # Massed foliage along the retaining bank and in the medians.
    for k in range(22):
        p = V((166.9 + rng.uniform(-0.5, 0.6), 84 + k * 0.77, 19.55))
        place("island_tree_01", p, rng.uniform(0.48, 0.83), k * 2.4)
    for k in range(12):
        p = V((176 + k * 0.93, 135 - k * 1.39, 19.45 - k * 0.04))
        place("island_tree_01", p, rng.uniform(0.42, 0.57), k * 2.4)
    for k in range(14):
        p = V((180 + rng.uniform(-1, 1), 152 + k * 1.95, 13.0))
        place("island_tree_01", p, rng.uniform(1.92, 2.65), k * 2.4)
    for k in range(26):
        # Slope up from the split towards Mirabeau, behind the fence.
        p = V((163.5 + k * 0.023, 151 + k * 1.25, 17.85 + k * 0.053))
        place("island_tree_01", p, rng.uniform(1.45, 2.1), k * 2.4)
    for k in range(15):
        p = V((176 + k * 0.68, 131 - k * 1.17, 20.19 - 0.06 * k))
        place("island_tree_01", p, rng.uniform(0.42, 0.64), k * 2.4)
    for k in range(90):
        i = 1170 + k % 69
        p = at(i, -6.45, 0.85)
        place("island_tree_01", p, rng.uniform(0.13, 0.27), k * 2.4)
    for k in range(24):
        p = V((168.8 + rng.uniform(-1, 1), 148 + k * 1.54, 14.45))
        if min((p - q).length for q in line) > 7.5:
            place("island_tree_01", p, rng.uniform(1.2, 1.82), k * 2.4)
    for k in range(32):
        i = 1169 + k
        p = at(i, -7.03, 0.85)
        place("island_tree_01", p, rng.uniform(0.22, 0.45), k * 1.25)
    # A second row of guests along the hotel rail. Each variant shares geometry.
    visitors = json.loads((work / "visitors.json").read_text())
    public = [
        "tourist-with-camera",
        "man-in-casual-clothes",
        "woman-in-casual-clothes",
        "middle-aged-man",
        "realistic-young-woman",
    ]
    # Remove the wrench head and cover the hand-held shaft with a rolled caution flag.
    worker = plants["oil-rig-worker"][0]
    bm = bmesh.new()
    bm.from_mesh(worker)
    bmesh.ops.delete(
        bm,
        geom=[
            v
            for v in bm.verts
            if v.co.x > 0.306 and v.co.y < -0.085 and 1.14 < v.co.z < 1.5
        ],
        context="VERTS",
    )
    bm.to_mesh(worker)
    bm.free()
    flag = bpy.data.materials.new("Rolled marshal flag")
    flag.diffuse_color = (1, 0.49, 0.003, 1)
    flag.use_nodes = True
    flag.node_tree.nodes.get("Principled BSDF").inputs[
        "Base Color"
    ].default_value = flag.diffuse_color
    for i, (p, n, marshal) in enumerate(visitors):
        kind = (
            rng.choice(public)
            if not marshal
            else ("oil-rig-worker" if i % 2 else "engineer-in-hard-hat")
        )
        angle = atan2(n[0], -n[1]) + rng.uniform(-0.51, 0.51)
        guest = place(kind, p, rng.uniform(0.865, 0.991), angle, spectators)
        if kind == "oil-rig-worker":
            # Model-local coordinates in the imported 1.90 m figure.
            a, b = V((-0.355, -0.149, 0.861)), V((0.392, -0.159, 1.369))
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=20, radius=0.058, depth=(b - a).length
            )
            cloth = bpy.context.object
            cloth.name = "Yellow flag · furled"
            cloth.data.materials.append(flag)
            cloth.parent = guest
            cloth.location = (a + b) * 0.5
            cloth.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        if i % 3 == 0 and not marshal and p[2] > 25:
            place(rng.choice(public), V(p) - V(n) * 0.69, 0.93, angle + 0.2, spectators)
    for ob in dst.objects:
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.orphans_purge(do_recursive=True)


def at(i, offset, h):
    tangent = line[i + 2] - line[i - 2]
    tangent.z = 0
    tangent.normalize()
    return line[i] + V((tangent.y * offset, -tangent.x * offset, h))


def load_road(root):
    global line
    line = [
        V((x, -s, h))
        for x, s, h in json.loads((root / "output/land.json").read_text())["line"]
    ]
