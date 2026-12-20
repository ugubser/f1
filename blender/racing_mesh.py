"""Shared Blender mesh primitives for the original Drive assets.

Use metres, X forward, Y up and Z right. Build each low-poly part in memory
and batch its vertex colours and materials on export to glTF.
"""

import math
import bmesh
import bpy
from mathutils import Vector

vertices, polygons, finishes = [], [], []


def material(name, roughness, metallic):
    value = bpy.data.materials.new(name)
    value.use_nodes = True
    graph = value.node_tree
    color = graph.nodes.new("ShaderNodeVertexColor")
    color.layer_name = "Livery"
    shader = graph.nodes.get("Principled BSDF")
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    graph.links.new(color.outputs[0], shader.inputs["Base Color"])
    return value


suit = material("Race suit", 0.64, 0.04)
shell = material("Lacquer", 0.24, 0.27)
steel = material("Anodised", 0.31, 0.68)
visor = material("Visor", 0.12, 0.72)


def add(p):
    vertices.append((p[0], -p[2], p[1]))
    return len(vertices) - 1


def face(indices, color, finish, smooth=True):
    polygons.append(indices)
    finishes.append((color, finish, smooth))


def mesh(name):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], polygons)
    data.update()
    colors = data.color_attributes.new(
        name="Livery", type="BYTE_COLOR", domain="CORNER"
    )
    mats = list(dict.fromkeys(m for _, m, _ in finishes))
    for m in mats:
        data.materials.append(m)
    for poly, (rgb, mat, smooth) in zip(data.polygons, finishes):
        poly.material_index = mats.index(mat)
        poly.use_smooth = smooth
        value = [int(rgb[j : j + 2], 16) / 255 for j in (0, 2, 4)] + [1.0]
        for i in poly.loop_indices:
            colors.data[i].color_srgb = value
    edit = bmesh.new()
    edit.from_mesh(data)
    bmesh.ops.recalc_face_normals(edit, faces=list(edit.faces))
    edit.to_mesh(data)
    edit.free()
    bpy.context.collection.objects.link(bpy.data.objects.new(name, data))
    vertices.clear()
    polygons.clear()
    finishes.clear()


def loft(rows, paint, mat=suit, count=16):
    """Soft suit panels. Each cross section gives height, depth, width and lean."""
    rings = []
    for row in rows:
        y, x_radius, z_radius, *extra = row
        x, z = (extra + [0, 0])[:2]
        rings.append(
            [
                add((x + x_radius * math.cos(a), y, z + z_radius * math.sin(a)))
                for a in (i * math.tau / count for i in range(count))
            ]
        )
    for n, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(count):
            color = paint(n, i, count) if callable(paint) else paint
            face((a[i - 1], a[i], b[i], b[i - 1]), color, mat)
    for idx in (0, -1):
        ring = rings[idx]
        face(ring, paint(idx, 0, count) if callable(paint) else paint, mat, False)


def oval(p, r, color, mat=suit, count=12):
    x, y, z = p
    rows = []
    for degrees in (-85, -56, -26, 0, 26, 56, 85):
        a = math.radians(degrees)
        rows.append(
            (y + math.sin(a) * r[1], math.cos(a) * r[0], math.cos(a) * r[2], x, z)
        )
    loft(rows, color, mat, count)


def box(center, size, color, mat=suit):
    x, y, z = center
    a, b, c = (v / 2 for v in size)
    start = len(vertices)
    for i in range(8):
        add(
            (
                x + (a if i & 1 else -a),
                y + (b if i & 2 else -b),
                z + (c if i & 4 else -c),
            )
        )
    for indices in [
        (0, 1, 3, 2),
        (2, 3, 7, 6),
        (6, 7, 5, 4),
        (4, 5, 1, 0),
        (0, 2, 6, 4),
        (1, 5, 7, 3),
    ]:
        face(tuple(start + i for i in indices), color, mat, False)


def tube(a, b, r, color, mat=steel, n=10):
    axis = (Vector(b) - Vector(a)).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    rings = []
    for p in (a, b):
        rings.append(
            [
                add(Vector(p) + r * (u * math.cos(t) + v * math.sin(t)))
                for t in (i * math.tau / n for i in range(n))
            ]
        )
    a, b = rings
    for i in range(n):
        face((a[i - 1], a[i], b[i], b[i - 1]), color, mat)
    face(a, color, mat, False)
    face(b, color, mat, False)


def export(path):
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLB",
        export_vertex_color="MATERIAL",
        export_texcoords=False,
        export_animations=False,
        export_yup=True,
    )
    print("Exported", path, len(bpy.context.scene.objects), "original mesh prototypes.")
