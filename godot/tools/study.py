"""Extract G5.6 assets from the packed Cycles scene, without baking replay keys."""

from collections import defaultdict
from pathlib import Path
import json
import sys
import struct
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "blender"))
from circuit import corridor, floor_at, ground_index
from foliage import occupied_rectangles

sys.path.insert(0, str(Path(__file__).parent))
from extract import axes, pose, field, write_array, dest, scene

art = Path(__file__).resolve().parents[1] / "art"
folder = art / "fairmont"


placements = json.loads((dest / "placements.json").read_text())


def ground_trees(instances, extent):
    """Seat the merged tree rows on the native terrain, including raised beds."""
    survey = json.loads((dest / "monaco.json").read_text())

    def index(points):
        return corridor([(x, -south, y) for x, y, south in points])

    road, pit = index(survey["path"]), index(survey["pit"])
    # The small Fairmont trees share a mesh with the hillside trees. Project
    # onto their retaining beds too, but never onto a roof, road or barrier.
    supports = (
        "Relief   •",
        "Les Spélugues   •",
        "Jardins de la Petite Afrique",
        "Fairmont · terraced walkway",
    )
    with bpy.data.libraries.load(str(dest / "native.blend")) as (src, dst):
        dst.objects = [name for name in src.objects if name.startswith(supports)]
    surfaces = ground_index(dst.objects)
    assert any(o.name.startswith("Relief") for o in dst.objects)
    planted = []
    for transform in instances:
        x, height, south = transform[3]
        scale = transform[2][1]
        point = (x, -south, 0)
        # Ignore vertical separation when testing the footprint. The original
        # hairpin study extends over the downhill road past the camera crop.
        radius = 0.69 * scale
        racing, service = road.find(point)[2], pit.find(point)[2]
        if racing < 5.4 + radius or service < 3.2 + radius:
            continue
        floor = floor_at(surfaces, x, -south)
        # Do not plant in the water below the new harbour survey.
        if floor <= -0.89:
            continue
        # The full crown (including the transparent filtering guard) must
        # clear the passing line at Mirabeau Bas and beside the port. Prune
        # its two horizontal axes while keeping the height and trunk base.
        available = min(racing - survey["passing_width"], service - 1.1) - 0.18
        factor = min(1.0, available / (scale * extent))
        for axis in (0, 1):
            transform[axis] = [component * factor for component in transform[axis]]
        # Keep already embedded roots. Sink the flared base into sloping soil.
        transform[3][1] = min(height, floor - 0.12 * scale)
        planted.append(transform)
    print(
        f"Planted {len(planted)} of {len(instances)} trees outside the road and pit lane"
    )
    return planted


def batch(f, label, objects, geometry):
    key = "island_tree_01" if label == "Leaf_canopy" else label.partition("_")[2]
    instances = [pose(o) for o in objects] + placements.pop(key, [])
    if label == "Leaf_canopy":
        extent = np.linalg.norm(geometry[0][:, (0, 2)], axis=1).max()
        instances = ground_trees(instances, float(extent))
    meta = json.dumps([label, instances, True]).encode()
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
    # Skip fully transparent cells. The full quads cut across the apex
    # even where only air is visible and waste fill rate in close views.
    image = bpy.data.images.load(str(folder / "canopy.png"))
    size = image.size[0] // 3
    buffer = np.empty(4 * size * size * 9, dtype="<f4")
    image.pixels.foreach_get(buffer)
    alpha = buffer.reshape(3 * size, 3 * size, 4)[:, :, 3]
    bpy.data.images.remove(image)
    rows = []
    for axis in range(3):
        for layer in range(3):
            d = 1.8 * (1 - layer)
            mask = alpha[
                axis * size : (axis + 1) * size, layer * size : (layer + 1) * size
            ]
            for x, y, X, Y in occupied_rectangles(mask):
                for u, v in ((x, y), (X, Y), (X, y), (x, y), (x, Y), (X, Y)):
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
with (dest / "study.bin").open("wb") as stream:
    ferrari(stream)
    district(stream)
    assert not placements, list(placements)
