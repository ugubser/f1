"""Extract G5.6 assets from the packed Cycles scene, without baking replay keys."""

from collections import defaultdict
from pathlib import Path
import json
import sys
import struct
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from extract import axes, pose, field, write_array, dest, scene

art = Path(__file__).resolve().parents[1] / "art"
folder = art / "fairmont"


def batch(f, label, objects, geometry):
    meta = json.dumps([label, [pose(o) for o in objects], True]).encode()
    f.write(struct.pack("<I", len(meta)))
    f.write(meta)
    # One indexed surface per rigid part, even where Blender used several materials.
    corners = np.vstack(geometry).astype("<f4")
    unique, remap = np.unique(corners, axis=0, return_inverse=True)
    for data in (
        unique[:, :3],
        unique[:, 3:6],
        unique[:, 6:10],
        remap.astype("<i4"),
        unique[:, 10:],
    ):
        write_array(f, data)


def corners(mesh, car=False):
    mesh.calc_loop_triangles()
    loops = field(mesh.loop_triangles, "loops", 3, "<i4")[:, ::-1].ravel()
    idx = field(mesh.loops, "vertex_index", 1, "<i4").ravel()[loops]
    points = field(mesh.vertices, "co", 3, "<f4")[idx]
    normals = field(mesh.corner_normals, "vector", 3, "<f4")[loops]
    uv = np.zeros((len(idx), 2))
    if mesh.uv_layers:
        uv = field(mesh.uv_layers.active.data, "uv", 2, "<f4")[loops]
        uv[:, 1] = 1 - uv[:, 1]
    colors = np.ones((len(idx), 4))
    if not car:
        points = points @ axes.T
        normals = normals @ axes.T
    elif "Paint" in mesh.color_attributes:
        colors = field(mesh.color_attributes["Paint"].data, "color", 4, "<f4")[idx]
    else:
        mat = mesh.materials[0]
        colors[:, :3] = mat.diffuse_color[:3]
        # Alpha selects solid trim, compound band or the driver-specific atlas.
        colors[:, 3] = 0.5 if mat.name.startswith("Hard ·") else 0
    return np.column_stack((points, normals, colors, uv))


def ferrari(f):
    parts = defaultdict(list)
    for obj in next(
        c for c in scene.collection.children if c.name.startswith("16   /")
    ).objects:
        if obj.type != "MESH":
            continue
        name = obj.parent.name if obj.name.startswith("Sidewall") else obj.name
        key = "Chassis"
        if name.startswith(("Front ", "Rear ")):
            key = name.split(" ·")[0].replace(" ", "") + (
                "Guard" if "deflector" in name else ""
            )
        # Mesh coordinates are already in car space. Skip the Cycles contact lattice.
        parts[key].append(corners(obj.data, True))
    assert len(parts) == 7
    for key, geometry in parts.items():
        batch(f, "SF24" + key, [], geometry)


def canopy():
    # Match the orientation of the three orthographic cameras in canopy.py.
    rows = []
    for axis in range(3):
        for layer in range(3):
            d = 1.8 * (1 - layer)
            for u, v in ((0, 0), (1, 1), (1, 0), (0, 0), (0, 1), (1, 1)):
                a, b = 5.4 * (u - 0.5), 5.4 * (v - 0.5)
                p = np.array(
                    [(a, 2.5 + b, d), (d, 2.5 + b, -a), (a, 2.5 + d, -b)][axis]
                )
                n = p - (0, 1.35, 0)
                rows.append(
                    [
                        *p,
                        *(n / np.linalg.norm(n)),
                        1,
                        1,
                        1,
                        1,
                        (u + layer) / 3,
                        1 - (v + axis) / 3,
                    ]
                )
    return np.array(rows)


def texture(obj, name, plant):
    nodes = obj.data.materials[0].node_tree.nodes
    src = nodes["Image Texture"].image
    if plant:
        mask = nodes["Image Texture.003"].image
        rgba = np.empty(len(src.pixels), dtype=np.float32)
        alpha = np.empty_like(rgba)
        src.pixels.foreach_get(rgba)
        mask.pixels.foreach_get(alpha)
        rgba[3::4] = alpha[::4]
        image = bpy.data.images.new(
            name, width=src.size[0], height=src.size[1], alpha=True
        )
        image.pixels.foreach_set(rgba)
    else:
        image = src.copy()
    if not plant and name not in ["oil-rig-worker", "engineer-in-hard-hat"]:
        image.scale(512, 512)
    else:
        image.scale(1024, 1024)
    image.filepath_raw = str(folder / (name + (".png" if plant else ".jpg")))
    image.file_format = "PNG" if plant else "JPEG"
    image.save()


def district(f):
    for collection in scene.collection.children:
        plant = collection.name.startswith("Jardin   /   Spélugues")
        if not plant and not collection.name.startswith("Fairmont   /"):
            continue
        groups = defaultdict(list)
        for obj in collection.objects:
            groups[obj.name.split(".")[0]].append(obj)
        for name, objects in groups.items():
            if name == "island_tree_01":
                batch(f, "Leaf_canopy", objects, [canopy()])
                continue
            # Keep one representative per species. Share its mesh and UVs.
            ordered = sorted(objects, key=lambda o: len(o.data.polygons))
            obj = ordered[len(ordered) // 2]
            texture(obj, name, plant)
            limit = 460 if plant else 5900 if len(objects) < 10 else 1600
            mod = obj.modifiers.new("Local detail", "DECIMATE")
            mod.ratio = min(1, limit / len(obj.data.polygons))
            evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
            batch(
                f,
                ("Leaf_" if plant else "Guest_") + name,
                objects,
                [corners(evaluated.data)],
            )


def contact():
    triangles = []
    for obj in scene.objects:
        if not obj.name.startswith("Boulevard"):
            continue
        mesh = obj.data
        mesh.calc_loop_triangles()
        for face in mesh.loop_triangles:
            if mesh.materials[face.material_index].name.startswith("Turn 6"):
                triangles.append(
                    [
                        (axes @ mesh.vertices[i].co).round(5).tolist()
                        for i in face.vertices
                    ]
                )
    assert triangles
    (art / "fairmont.json").write_text(
        json.dumps(triangles, separators=(",", ":")) + "\n"
    )


for image in bpy.data.images:
    if image.name.startswith(
        (
            "asphalt_04_",
            "gravelly_sand_Diffuse",
            "brick_pavement_02_Diffuse",
            "sandstone_blocks_05_Diffuse",
            "concrete_wall_006_Diffuse",
        )
    ):
        (folder / image.name).write_bytes(image.packed_file.data)
contact()
with (dest / "study.bin").open("wb") as stream:
    ferrari(stream)
    district(stream)
