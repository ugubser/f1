"""Original modular Monza pit crew, in metres. Run in Blender 4.5 background mode.

Each exported node is a mesh prototype. The game poses the people against the
actual car hubs, so no armature, animation clips or external textures are needed.
Local X points forward, Y up and Z to the mechanic's right in Godot.
"""

import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

DEST = Path(__file__).resolve().parents[1] / "godot/art/monza/PitKit.glb"
RED, DARK, FIRE = "d30a20", "8f0b21", "ef1829"
CARBON, BLACK, GREY = "21252d", "090f17", "4a5262"
GOLD, WHITE, ITALY = "ffce1a", "fbf9ef", "008e57"
ALLOY, GLASS, BLUE = "b2bece", "102940", "539bc6"
bpy.ops.wm.read_factory_settings(use_empty=True)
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
    colors = data.color_attributes.new(name="Livery", type="BYTE_COLOR", domain="CORNER")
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
        rows.append((y + math.sin(a) * r[1], math.cos(a) * r[0], math.cos(a) * r[2], x, z))
    loft(rows, color, mat, count)


def box(center, size, color, mat=suit):
    x, y, z = center
    a, b, c = (v / 2 for v in size)
    start = len(vertices)
    for i in range(8):
        add((x + (a if i & 1 else -a), y + (b if i & 2 else -b), z + (c if i & 4 else -c)))
    for indices in [(0, 1, 3, 2), (2, 3, 7, 6), (6, 7, 5, 4), (4, 5, 1, 0), (0, 2, 6, 4), (1, 5, 7, 3)]:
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


def torso():
    def panel(i, j, n):
        side = j % (n // 2)
        if i in (1, 2, 8):
            return BLACK if i == 2 else CARBON
        if i in (3, 6):
            return WHITE if i == 3 else GOLD
        if i < 6 and side in (5, 6, 7):
            return DARK if side == 7 else BLACK
        return FIRE if i >= 7 else RED

    loft(
        [
            (-0.1, 0.1, 0.146),
            (-0.04, 0.14, 0.176),
            (0.038, 0.15, 0.185),
            (0.084, 0.148, 0.182),
            (0.098, 0.145, 0.18),
            (0.27, 0.153, 0.187, 0.01),
            (0.38, 0.15, 0.211, 0.02),
            (0.39, 0.15, 0.212, 0.02),
            (0.486, 0.124, 0.223, 0.012),
            (0.54, 0.096, 0.117),
        ],
        panel,
        count=24,
    )
    loft([(0.5, 0.115, 0.12), (0.557, 0.105, 0.102), (0.578, 0.101, 0.1)], BLACK)
    box((0.148, 0.06, 0), (0.015, 0.039, 0.08), GREY)
    box((0.162, 0.247, 0), (0.009, 0.27, 0.01), BLACK)
    for side in (-1, 1):
        oval((0.02, 0.437, side * 0.201), (0.113, 0.09, 0.069), FIRE)
        box((0.153, 0.332, side * 0.083), (0.021, 0.052, 0.052), GOLD if side < 0 else WHITE)
        box((0.155, 0.287, side * 0.071), (0.012, 0.014, 0.07), WHITE)
        box((0.116, 0.453, side * 0.106), (0.023, 0.022, 0.103), WHITE)
    # Race number and the tricolour patch on the back.
    for i, color in enumerate((ITALY, WHITE, RED)):
        box((-0.126, 0.422, (i - 1) * 0.061), (0.029, 0.032, 0.061), color)
    for x, rows in enumerate((("010", "110", "010", "010", "111"), ("111", "100", "111", "101", "111"))):
        for y, row in enumerate(rows):
            for z, filled in enumerate(row):
                if filled == "1":
                    box(
                        (-0.143, 0.339 - y * 0.033, (z + 4 * x - 3.5) * 0.032),
                        (0.024, 0.033, 0.032),
                        WHITE,
                    )
    box((-0.13, 0.08, -0.136), (0.076, 0.143, 0.064), CARBON)
    tube((-0.14, 0.14, -0.137), (-0.16, 0.26, -0.137), 0.007, BLACK)
    mesh("Suit")


def helmet():
    def paint(i, j, n):
        if i <= 0:
            return BLACK
        if i == 2:
            return WHITE
        if i == 5:
            return GOLD
        if i > 5 and (j % (n // 2)) in (0, 1, n // 2 - 1):
            return (WHITE, ITALY, DARK)[(j % (n // 2)) if j % (n // 2) < 2 else 2]
        return RED if i < 6 else FIRE

    loft(
        [
            (-0.152, 0.119, 0.118),
            (-0.13, 0.16, 0.142, 0.022),
            (-0.087, 0.17, 0.154, 0.019),
            (-0.073, 0.17, 0.155, 0.018),
            (-0.03, 0.164, 0.157, 0.005),
            (0.053, 0.156, 0.153),
            (0.072, 0.15, 0.148),
            (0.121, 0.119, 0.124),
            (0.15, 0.073, 0.075),
            (0.164, 0.025, 0.029),
        ],
        paint,
        shell,
        32,
    )
    oval((0.076, 0.014, 0), (0.109, 0.078, 0.156), BLACK, shell, 24)
    oval((0.088, 0.016, 0), (0.104, 0.059, 0.152), GLASS, visor, 24)
    oval((0.158, 0.042, 0), (0.026, 0.006, 0.094), BLUE, visor)
    for side in (-1, 1):
        tube((0, 0, side * 0.147), (0, 0, side * 0.165), 0.06, BLACK, shell, 16)
        tube((0, 0, side * 0.164), (0, 0, side * 0.172), 0.043, GOLD, shell, 16)
        box((0.165, -0.079, 0.042 * side), (0.038, 0.016, 0.033), BLACK)
    mesh("Helmet")


def limbs():
    for name, length, radius in [
        ("Thigh", 0.44, 0.113),
        ("Calf", 0.445, 0.082),
        ("Upper", 0.31, 0.083),
        ("Sleeve", 0.29, 0.069),
    ]:

        def panel(i, j, n):
            if i in (0, 7):
                return CARBON if i == 7 else DARK
            if i == 5:
                return GOLD if name in ("Sleeve", "Thigh") else WHITE
            if j % (n // 2) in (3, 4):
                return BLACK if i < 5 else DARK
            return RED if i in (2, 4) else FIRE

        profile = [
            (-0.12, 0.59),
            (-0.03, 0.9),
            (0.08, 1.0),
            (0.33, 0.94),
            (0.52, 1.01),
            (0.65, 0.88),
            (0.73, 0.86),
            (0.89, 0.8),
            (1.0, 0.74),
            (1.09, 0.5),
        ]
        loft([(length * y, radius * r, radius * r) for y, r in profile], panel, count=16)
        mesh(name)
    oval((0, 0, 0), (0.096, 0.095, 0.091), BLACK)
    oval((0.022, 0.01, 0), (0.089, 0.089, 0.092), CARBON)
    mesh("Pad")
    oval((0.014, -0.002, 0), (0.06, 0.055, 0.057), BLACK)
    for i in range(4):
        oval((0.033, 0.018, (i - 1.5) * 0.023), (0.053, 0.025, 0.015), CARBON, count=8)
    oval((0, 0.038, 0.003), (0.046, 0.016, 0.047), GOLD, count=8)
    mesh("Glove")
    loft(
        [
            (0, 0.136, 0.059, 0.047),
            (0.018, 0.143, 0.064, 0.045),
            (0.052, 0.14, 0.062, 0.043),
            (0.094, 0.104, 0.063, 0.009),
            (0.153, 0.066, 0.061, -0.01),
        ],
        lambda i, j, n: [BLACK, GREY, CARBON, BLACK][i],
    )
    box((0.023, 0.033, 0), (0.166, 0.012, 0.13), RED)
    mesh("Boot")


def equipment():
    # The socket is the origin. The gun points back along its local X.
    for a, b, r, c in [
        (0, 0.09, 0.029, ALLOY),
        (0.086, 0.14, 0.048, BLACK),
        (0.14, 0.25, 0.071, ALLOY),
        (0.246, 0.307, 0.073, GOLD),
        (0.3, 0.35, 0.062, CARBON),
    ]:
        tube((a, 0, 0), (b, 0, 0), r, c)
    for z in (-0.059, 0.059):
        tube((0.15, 0.001, z), (0.26, 0.01, z), 0.013, BLACK)
    tube((0.271, 0, 0), (0.326, -0.151, 0), 0.032, CARBON)
    tube((0.123, 0.042, 0), (0.16, 0.111, 0), 0.025, BLACK)
    mesh("Gun")
    for side in (-1, 1):
        tube((0.052, 0.045, 0.067 * side), (0.65, 0.057, 0.152 * side), 0.036, ALLOY)
        tube((0.5, 0.046, 0.124 * side), (0.5, 0.046, 0.188 * side), 0.057, CARBON)
        tube((0.31, 0.057, 0), (0.77, 0.91, 0.245 * side), 0.024, CARBON)
        tube((0.71, 0.8, 0.21 * side), (0.82, 0.986, 0.27 * side), 0.029, RED)
    tube((0.82, 0.986, -0.27), (0.82, 0.986, 0.27), 0.028, BLACK)
    box((0.31, 0.071, 0), (0.44, 0.074, 0.19), CARBON)
    box((0.042, 0.06, 0), (0.19, 0.078, 0.33), GOLD)
    mesh("Jack")


torso()
helmet()
limbs()
equipment()
bpy.ops.export_scene.gltf(
    filepath=str(DEST),
    export_format="GLB",
    export_vertex_color="MATERIAL",
    export_texcoords=False,
    export_animations=False,
    export_yup=True,
)
print("Exported", DEST, len(bpy.context.scene.objects), "original mesh prototypes.")
