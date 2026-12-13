"""Reunite the separate Fairmont bake with the city for standalone review.

Run on the native scene *after* extracting study.bin. Read the exact selected
meshes, poses and UVs of the render batches, including the grounded trees.
The runtime keeps the two streams separate to avoid duplicating their assets.
"""

import json
import struct
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from artwork import texture


def read(stream):
    data = stream.read(4)
    if not data:
        return None
    length = struct.unpack("<I", data)[0]
    value = stream.read(length)
    if len(value) != length:
        raise ValueError("Incomplete Fairmont geometry")
    return value


def xyz(values):
    """Inverse of extract.convert, for both positions and basis columns."""
    x, y, z = values
    return x, -z, y


def material(tag):
    kind, name = tag.split("_", 1)
    leaves = kind == "Leaf"
    mat = bpy.data.materials.new(tag)
    mat.use_nodes = True
    graph = mat.node_tree
    image = graph.nodes.new("ShaderNodeTexImage")
    image.image = texture(f"fairmont/{name}" + (".png" if leaves else ".jpg"))
    shader = graph.nodes["Principled BSDF"]
    graph.links.new(image.outputs["Color"], shader.inputs["Base Color"])
    if leaves:
        graph.links.new(image.outputs["Alpha"], shader.inputs["Alpha"])
        mat.use_transparency_overlap = False
    return mat


def populate(stream, collection):
    counts = {}
    while meta := read(stream):
        tag, instances, mapped = json.loads(meta)
        vertices, _, _, indices = [read(stream) for _ in range(4)]
        uv = read(stream) if mapped else b""
        if not tag.startswith(("Leaf_", "Guest_")):
            continue
        points = np.frombuffer(vertices, "<f4").reshape(-1, 3)
        faces = np.frombuffer(indices, "<i4").reshape(-1, 3)[:, ::-1]
        coords = np.frombuffer(uv, "<f4").reshape(-1, 2).copy()
        coords[:, 1] = 1 - coords[:, 1]
        if len(points) != len(coords) or not instances or tag in counts:
            raise ValueError(f"Invalid companion batch {tag}")
        mesh = bpy.data.meshes.new(tag)
        mesh.from_pydata([xyz(p) for p in points], [], faces.tolist())
        mesh.update()
        layer = mesh.uv_layers.new()
        layer.data.foreach_set("uv", coords[faces].ravel())
        mesh.materials.append(material(tag))
        for pose in instances:
            # Each pose already contains the Blender basis in column order,
            # with only the world axes changed. Share one mesh per batch.
            obj = bpy.data.objects.new(tag, mesh)
            collection.objects.link(obj)
            basis = Matrix([xyz(v) for v in pose[:3]]).transposed()
            if not np.isfinite(pose).all() or abs(basis.determinant()) < 0.000001:
                raise ValueError(f"Invalid transform for {tag}")
            obj.matrix_world = Matrix.Translation(xyz(pose[3])) @ basis.to_4x4()
            obj["companion"] = True
        counts[tag] = len(instances)
    if "Leaf_canopy" not in counts or "Guest_engineer-in-hard-hat" not in counts:
        raise ValueError("Missing Fairmont planting or crew")
    return counts


if __name__ == "__main__":
    work = Path(sys.argv[-1]).resolve()
    scene = bpy.context.scene
    cast = bpy.data.collections.new("26   /   Fairmont · plants and visitors")
    scene.collection.children.link(cast)
    with (work / "study.bin").open("rb") as stream:
        counts = populate(stream, cast)
    print("Companion instances", sum(counts.values()), counts, flush=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(work / "MonteCarlo.blend"), compress=True)
