"""Blender 4.5 → intermediate triangle batches for the Godot baker.

Run in Blender with the Monaco master loaded. Preserve the original transforms
and split by geographic cell so the engine can reject off-screen geometry.
"""

from pathlib import Path
from collections import defaultdict
import json
import struct
import sys

import bpy
import numpy as np

dest = Path(sys.argv[-1])
scene = bpy.context.scene
scene.frame_set(1)
deps = bpy.context.evaluated_depsgraph_get()
# From Blender east/north/up to Godot east/up/south.
axes = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], dtype="<f4")


def convert(v):
    return (axes @ np.asarray(v)).round(5).tolist()


def field(items, key, width, dtype):
    data = np.empty(len(items) * width, dtype=dtype)
    items.foreach_get(key, data)
    return data.reshape(-1, width)


def pose(obj):
    m = obj.matrix_world
    return [convert(m.col[k][:3]) for k in range(4)]


def write_array(f, data):
    f.write(struct.pack("<I", data.nbytes))
    f.write(data.tobytes())


# Quantized finish IDs for the close-up material, separate from glass and lamps.
FINISH = {
    "Aggregate": 0.10,
    "Limewash": 0.20,
    "Limestone": 0.35,
    "Paving": 0.40,
    "Clay pavers": 0.45,
    "Washed gravel": 0.50,
    "Kerb · Vermilion": 0.55,
    "Kerb · Porcelain": 0.55,
    "Ivory limestone": 0.20,
    "Galvanised": 0.74,
    "Stainless steel": 0.74,
    "Lacquered iron": 0.74,
}


def bake():
    meshes = defaultdict(list)
    cameras = []
    for obj in scene.objects:
        if obj.hide_render and not obj.get("distant_crowd"):
            continue
        if obj.type == "CAMERA" and obj.name[:2] != "07":
            cameras.append([obj.name, pose(obj), np.degrees(obj.data.angle).item()])
        elif obj.type in ("MESH", "FONT"):
            # Fonts use separate sizes and extrusions. Reuse equivalent outlines.
            key = (
                (obj.data.body, obj.data.size, obj.data.materials[0].name)
                if obj.type == "FONT"
                else obj.data.name
            )
            meshes[key].append(obj)
    cams = sorted(cameras)
    tour = next(
        o for o in scene.objects if o.type == "CAMERA" and o.name.startswith("07")
    )
    curves = sorted(
        (c for c in tour.animation_data.action.fcurves if c.data_path == "location"),
        key=lambda c: c.array_index,
    )
    path = [
        convert([c.evaluate(i) for c in curves])
        for i in range(145, scene.frame_end + 1)
    ]
    assert len(cams) == 6 and len(path) == 3277
    landmarks = sorted(
        (m.frame - 145, m.name) for m in scene.timeline_markers if m.frame > 145
    )
    pit = np.array(scene["pit_line"]).reshape(-1, 3).round(4).tolist()
    metadata = {"cameras": cams, "path": path, "landmarks": landmarks, "pit": pit}
    (dest / "monaco.json").write_text(
        json.dumps(metadata, separators=(",", ":")) + "\n"
    )
    with (dest / "monaco.bin").open("wb") as f:
        for key, objects in meshes.items():
            obj = objects[0]
            evaluated = obj.evaluated_get(deps)
            m = evaluated.to_mesh()
            m.calc_loop_triangles()
            if not len(m.loop_triangles):
                continue
            index = field(m.loop_triangles, "vertices", 3, "<i4")
            mid = field(m.loop_triangles, "material_index", 1, "<i4").ravel()
            # Normalise non-physical Blender shader graphs to a small PBR palette.
            palette = []
            for mat in m.materials:
                color = np.array(mat.diffuse_color[:3])
                kind = (
                    0.43
                    if mat.name.startswith("Glazing")
                    else 0.97
                    if mat.name == "Sodium"
                    else 0
                )
                palette.append([*np.maximum(0, color) ** (1 / 2.2), kind])
            rgba = np.array(palette, dtype="<f4")[mid]
            pos = field(m.vertices, "co", 3, "<f4") @ axes.T
            repeated = len(objects) > 1 and obj.type == "MESH"
            if not repeated:
                # Bake lettering into the same spatial batches as architecture.
                transforms = np.asarray([pose(o) for o in objects], dtype="<f4")
                if obj.type == "FONT":
                    vertices = field(m.vertices, "co", 3, "<f4")
                    pos = (
                        vertices @ transforms[:, :3, :] + transforms[:, 3:4, :]
                    ).reshape(-1, 3)
                    index = (
                        index[None, :, :]
                        + np.arange(len(objects))[:, None, None] * len(vertices)
                    ).reshape(-1, 3)
                    rgba = np.tile(rgba, (len(objects), 1))
                else:
                    assert np.allclose(obj.matrix_world, np.eye(4)), obj.name
            points = pos[index]
            raw = np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
            areas = np.linalg.norm(raw, axis=1)
            normals = raw / np.maximum(areas[:, None], 1e-9)
            centers = points.mean(axis=1)
            water = obj.name == "Méditerranée"
            kind = obj.get("motion")
            if kind:
                motion = field(m.attributes["motion"].data, "vector", 2, "<f4")
                assert len(motion) == len(pos) and np.isfinite(motion).all()

            if water or repeated or kind == "Fans" or obj.get("distant_crowd"):
                cells = np.zeros((len(points), 2), dtype=int)
            else:
                cells = np.floor(centers[:, [0, 2]] / 110).astype(int)
                if obj.type == "FONT":
                    cells += 1000
            # Limit the six-map shader to nearby surfaces. Keep one vertex layout
            # and the existing spatial culling bins for both sets of triangles.
            if not (
                water
                or repeated
                or kind
                or obj.get("distant_crowd")
                or obj.type == "FONT"
            ):
                finishes = np.array(
                    [FINISH.get(mtl.name.split(".")[0], 0) for mtl in m.materials]
                )
                if obj.name.startswith("Les Spélugues"):
                    for i, mtl in enumerate(m.materials):
                        if mtl.name.startswith("Foliage"):
                            finishes[i] = 0.50
                nearby = np.linalg.norm(centers[:, [0, 2]] - [191, -108], axis=1) < 68
                detail = nearby & (finishes[mid] > 0)
                rgba[detail, 3] = finishes[mid[detail]]
                cells[detail, 0] += 2000
            # Drop tiny hidden components. Preserve road lines and lettering.
            keep = areas > (1e-6 if obj.type == "FONT" else 0.00015)
            if obj.type == "FONT":
                front = field(m.loop_triangles, "normal", 3, "<f4")[:, 2] > 0.9
                keep &= np.tile(front, len(objects))
            if obj.name.startswith("Relief"):
                cells[:] = 0
            # Use the original vertex indices for positions, split at hard normals.
            order = np.lexsort((cells[:, 1], cells[:, 0]))
            order = order[keep[order]]
            for ids in np.split(
                order, np.where(np.any(np.diff(cells[order], axis=0), axis=1))[0] + 1
            ):
                if not len(ids):
                    continue
                verts = index[ids][:, ::-1].flatten()
                normal = normals[ids].repeat(3, 0)
                color = rgba[ids].repeat(3, 0)
                keys = np.column_stack(
                    (
                        verts,
                        (normal * 500).round().astype("<i4"),
                        (color * 255).round().astype("<i4"),
                    )
                ).astype("<i4")
                _, unique, remap = np.unique(
                    keys.view("V32").ravel(), return_index=True, return_inverse=True
                )
                label = (
                    "Crown"
                    if obj.name.startswith("Phoenix ·")
                    else "Sea"
                    if water
                    else obj.data.name
                    if repeated
                    else "Lettering"
                    if obj.type == "FONT"
                    else "Seats"
                    if obj.get("distant_crowd")
                    else "Fairmont"
                    if cells[ids[0], 0] > 1900
                    else kind or "City"
                )
                meta = json.dumps(
                    [label, [pose(o) for o in objects] if repeated else [], bool(kind)]
                ).encode()
                f.write(struct.pack("<I", len(meta)))
                f.write(meta)
                for a in (
                    pos[verts[unique]],
                    normal[unique],
                    color[unique],
                    remap.astype("<i4"),
                ):
                    write_array(f, a)
                if kind:
                    write_array(f, motion[verts[unique]])
            evaluated.to_mesh_clear()
    print("Wrote", dest)


if __name__ == "__main__":
    bake()
