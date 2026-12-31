"""Blender 4.5 → intermediate triangle batches for the Godot baker.

Run in Blender with the native base loaded. Preserve the original transforms
and split by geographic cell so the engine can reject off-screen geometry.
"""

from pathlib import Path
from collections import defaultdict
import json
import struct
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "blender"))
import grid_paint
from road_normals import pavement_normals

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
    "Apron": 0.10,
    "Road marking": 0.55,
    "Runoff paint": 0.55,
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


def night_finish(name, material, floodlit):
    # On the desert course these two slots are free of video screens.
    # Keep granular beds separate from painted runoff and the service apron.
    if floodlit:
        if material == "Oasis jets":
            return 0.24  # A moving spray above the adjacent water, finish 2.
        if material.startswith(("Gridshell", "Sakhir LED")):
            return 0.8
        if material.startswith(("Washed gravel", "Desert · graded")):
            return 0.7
        if material.startswith(("Apron", "Enamel · ")):
            return 0.9
    if name == "Landform":
        return 1.0
    if name.startswith("Exosphere") and (
        material.startswith("Spectrum") or material == "Pearl"
    ):
        return 0.7
    if material == "Porcelain · lotus":
        return 0.8
    if name.startswith("Fountain pool") and material != "Water":
        return 0.8
    if name.startswith("Video walls") and material == "Indigo":
        return 0.9
    if material.startswith("Suite"):
        return 0.4
    if material.startswith(("Midnight glass", "Glazing")):
        return 0.3
    if material.startswith("Spectrum") or material in (
        "Champagne",
        "Magenta",
        "Ice",
        "Coral",
        "Indigo",
        "Pearl",
        "Sodium",
    ):
        return 0.5
    return {"Aggregate": 0.1, "Water": 0.2, "Fluorescent": 0.6}.get(material, 0)


def bake():
    venue = scene.get("venue", "monaco")
    night = venue in ("vegas", "singapore", "lusail", "abudhabi", "bahrain", "jeddah")
    contact = []
    aprons = []
    meshes = defaultdict(list)
    cameras = []
    for obj in scene.objects:
        if obj.get("companion"):  # Already delivered by the separate Fairmont batch
            continue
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
            # An instance in a replacement building must never get batched
            # into the shared geometry or into a previous season's district.
            meshes[(key, obj.get("era", ""))].append(obj)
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
    lengths = {"monaco": 3277, "vegas": 6155, "singapore": 4864, "baku": 5962}
    assert len(cams) == 6 and len(path) == lengths.get(venue, scene.get("samples"))
    landmarks = sorted(
        (m.frame - 145, m.name) for m in scene.timeline_markers if m.frame > 145
    )
    pit = np.array(scene["pit_line"]).reshape(-1, 3).round(4).tolist()
    metadata = {"cameras": cams, "path": path, "landmarks": landmarks, "pit": pit}
    if "banking" in scene:
        # One slope and one quadratic coefficient per track or pit station.
        bank = np.array(scene["banking"], dtype=float)
        if len(bank) != 2 * (len(path) + len(pit)) or not np.isfinite(bank).all():
            raise ValueError("Incomplete road banking")
        metadata["banking"] = bank.round(6).tolist()
    if "passing_width" in scene:
        metadata["passing_width"] = scene["passing_width"]
    if "passing_limits" in scene:
        # Maximum movement of the car centre to the left and right.
        limits = np.asarray(scene["passing_limits"], dtype=float)
        if len(limits) != 2 * len(path) or not np.isfinite(limits).all() or np.any(limits < 0):
            raise ValueError("Invalid street clearance profile")
        metadata["passing_limits"] = limits.round(3).tolist()
    if "lighting_pools" in scene:
        # Each pool represents a group of luminaires aimed at the same
        # patch of the track. Store position, linear RGB, power and reach.
        pools = np.asarray(scene["lighting_pools"], dtype=float).reshape(-1, 8)
        if not len(pools) or not np.isfinite(pools).all() or (pools[:, 3:] <= 0).any():
            raise ValueError("Invalid floodlight data")
        metadata["lighting_pools"] = pools.round(4).tolist()
    if "sakhir_tower" in scene:
        center = np.asarray(scene["sakhir_tower"], dtype=float)
        panels = [obj["ribbon_panels"] for obj in scene.objects if "ribbon_panels" in obj]
        if center.shape != (3,) or not np.isfinite(center).all() or panels != [84] * 7:
            raise ValueError("Check Sakhir Tower's seven display rings")
        metadata["sakhir_tower"] = center.round(4).tolist()
        metadata["pond_level"] = float(scene["pond_level"])
    if "wheel" in scene:
        frame = np.asarray(scene["wheel"], dtype=float).reshape(2, 3)
        if not np.isfinite(frame).all() or not np.isclose(np.linalg.norm(frame[1]), 1):
            raise ValueError("Invalid observation wheel")
        metadata["wheel"] = frame.round(6).tolist()
    if "garage_side" in scene:
        metadata["garage_side"] = scene["garage_side"]
    if "divider" in scene:
        metadata["divider"] = list(scene["divider"])
    if "service_bounds" in scene:
        metadata["service_bounds"] = list(scene["service_bounds"])
        metadata["service_offsets"] = list(scene["service_offsets"])
    if "box_distance" in scene:
        metadata["box_distance"] = float(scene["box_distance"])
    if "survey_variants" in scene:
        # Same static venue, independent timed surveys. A variant explicitly
        # supplies its own pit trace (possibly empty) and station indices.
        metadata["variants"] = json.loads(scene["survey_variants"])
        for alternate in metadata["variants"].values():
            assert len(alternate["landmarks"]) == len(landmarks)
            assert "pit" in alternate and len(alternate["path"]) > 100
    if venue != "monaco":
        metadata["offset"] = list(scene["offset"])
        metadata["fit"] = list(scene["fit"])
    (dest / (venue + ".json")).write_text(
        json.dumps(metadata, separators=(",", ":")) + "\n"
    )
    grid = {"sizes": [], "surfaces": {}}
    with (dest / (venue + ".bin")).open("wb") as f:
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
                kind = 0.43 if mat.name.startswith("Glazing") else 0.97 if mat.name == "Sodium" else 0
                if night and obj.get("motion") != "Yachts":
                    kind = night_finish(obj.name, mat.name, "lighting_pools" in scene)
                    if venue == "jeddah":
                        if obj.name.startswith("Distant districts") and mat.name.startswith("Stucco"):
                            kind = 0.8  # Low-rise apartments on the east bank.
                        if obj.name == "Landform" and mat.name == "Access road":
                            kind = 0.84  # Follow the mapped street faces.
                palette.append([*np.maximum(0, color) ** (1 / 2.2), kind])
            rgba = np.array(palette, dtype="<f4")[mid]
            pos = field(m.vertices, "co", 3, "<f4") @ axes.T
            repeated = (len(objects) > 1 or obj.get("instanced", False)) and obj.type == "MESH"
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
            water = obj.name in ("Méditerranée", "Open water")
            kind = obj.get("motion")
            if kind:
                motion = field(m.attributes["motion"].data, "vector", 2, "<f4")
                assert len(motion) == len(pos) and np.isfinite(motion).all()

            if water or repeated or obj.name.startswith("Wheel") or kind == "Fans" or obj.get("distant_crowd"):
                cells = np.zeros((len(points), 2), dtype=int)
            else:
                span = 580 if obj.name in ("Distant city lights", "Distant districts") else 110
                if scene.get("samples") and obj.name.startswith(("Distant districts", "Landform", "Access roads")):
                    span = 540
                cells = np.floor(centers[:, [0, 2]] / span).astype(int)
                if obj.type == "FONT":
                    cells += 1000
            # Store the rendered triangulation, including the separate pit apron.
            road = obj.name.startswith(
                ("Boulevard", "Pit lane", "Road   •", "Grid and tyre marks", "Grid   •")
            )
            # On grades, use a continuous road normal across the two halves
            # of every quad. No change to tyre contact, edges or markings.
            smooth_deck = None
            if obj.name in ("Road   •   Racing surface", "Pit lane") and "strip_lengths" in obj:
                smooth_deck = pavement_normals(pos, list(obj["strip_lengths"]))
            if road:
                ids = [i for i, m in enumerate(m.materials) if m.name == "Aggregate"]
                contact.extend(
                    points[np.isin(mid, ids)].astype(float).round(5).tolist()
                )
            if "contact_material" in obj:
                # Select only the paved faces. Grass, painted dividers and
                # gravel can share this mesh and must not lift the car.
                ids = [i for i, mat in enumerate(m.materials) if mat.name == obj["contact_material"]]
                aprons.extend(points[np.isin(mid, ids)].astype(float).round(5).tolist())
            fence = obj.name.startswith("Mesh fence")
            # Retain the same cell boundaries for all finishes.
            if not (
                night
                or water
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
                for i, mat in enumerate(m.materials):
                    if mat.name.startswith("Turf"):
                        finishes[i] = 0.85
                    elif mat.name.startswith("Render "):
                        finishes[i] = 0.20
                    elif obj.name.startswith("Kerb blocks") or (
                        road and mat.name == "Porcelain"
                    ):
                        finishes[i] = 0.55
                    elif mat.name.startswith("Reflective curtain wall"):
                        finishes[i] = 0.61
                    elif mat.name.startswith(("Glazing", "Midnight glass")):
                        finishes[i] = 0.65
                    elif venue == "miami":
                        if mat.name.startswith(("Kerb · pumpkin", "Runoff paint")):
                            finishes[i] = 0.55
                        elif mat.name.startswith(("Solar glazing", "Plexiglass")):
                            finishes[i] = 0.61
                        elif mat.name.startswith(("Paddock · brushed", "Stadium · aluminium", "Louvres")):
                            finishes[i] = 0.74
                        elif mat.name.startswith(("Dock · plank", "Planks")):
                            finishes[i] = 0.38
                        elif mat.name.startswith(("Vinyl water", "Canopy · PTFE")):
                            finishes[i] = 0.41
                        elif mat.name.startswith(("Florida · MSE", "Concrete girder", "Turnpike sill")):
                            finishes[i] = 0.20
                    elif venue == "baku" and mat.name.startswith(
                        ("Landing · tile", "Caspian promenade", "Promenade · tile", "Sandstone", "Old City ·")
                    ):
                        finishes[i] = 0.38
                    elif venue == "baku" and mat.name.startswith(
                        ("Absheron stone", "Cut travertine", "Limestone · reveal", "Dressed ashlar")
                    ):
                        # The dressed stone is finer than the individually
                        # modelled blocks in the fortifications (0.35).
                        finishes[i] = 0.31
                detail = finishes[mid] > 0
                rgba[detail, 3] = finishes[mid[detail]]
                cells[detail, 0] += 2000
                cells[finishes[mid] > 0.8, 0] += 2000
            if "tint_material" in obj:
                # Read the same continuous dune colours and normals as Cycles.
                tint = field(m.color_attributes["LandTint"].data, "color", 4, "<f4")[:, :3]
                tint = np.maximum(0, tint) ** (1 / 2.2)
                up = field(m.vertices, "normal", 3, "<f4") @ axes.T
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
            paint = grid_paint.grid_mask(obj.name, m)
            if paint is not None:
                if "center" in grid:
                    raise ValueError("Duplicate starting grid")
                paint, boxes, stripe = paint
                grid["center"] = centers[boxes][:, [0, 2]].mean(axis=0).astype(float).round(3).tolist()
                if stripe:
                    grid["start"] = stripe
            for ids in np.split(
                order, np.where(np.any(np.diff(cells[order], axis=0), axis=1))[0] + 1
            ):
                if not len(ids):
                    continue
                verts = index[ids][:, ::-1].flatten()
                normal = smooth_deck[verts] if smooth_deck is not None else normals[ids].repeat(3, 0)
                color = rgba[ids].repeat(3, 0)
                if "tint_material" in obj:
                    smooth = (mid[ids] == obj["tint_material"]).repeat(3)
                    color[smooth, :3] = tint[verts[smooth]]
                    normal[smooth] = up[verts[smooth]]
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
                    "Fence"
                    if fence
                    else obj.name.split(".")[0]
                    if obj.name.startswith(("WheelRim", "WheelPod"))
                    else "Boulevard"
                    if night and road
                    else "Crown"
                    if obj.name.startswith("Phoenix ·")
                    else "Sea"
                    if water
                    else obj.data.name
                    if repeated
                    else "Lettering"
                    if obj.type == "FONT"
                    else "Seats"
                    if obj.get("distant_crowd")
                    else "Turf"
                    if cells[ids[0], 0] > 3900
                    else "Surfaces"
                    if cells[ids[0], 0] > 1900
                    else kind or "City"
                )
                if paint is not None:
                    grid_paint.collect(grid, pos[verts[unique]], remap, paint[ids])
                # Parametric cross-section for road wear and woven fence fabric.
                uv = None
                if road or fence:
                    vertex = verts[unique]
                    section = vertex % 4
                    lateral = np.isin(section, [1, 2]).astype(float)
                    longitudinal = vertex // 4 + (section >= 2)
                    if obj.name.startswith("Road   •") and scene.get("road_bands", 1) > 1:
                        # A banked road stores one lap per transverse strip.
                        # The two rubber lines span the whole road only once.
                        bands = scene["road_bands"]
                        assert len(pos) == 4 * len(path) * bands
                        band = vertex // (4 * len(path))
                        lateral = (band + lateral) / bands
                        longitudinal -= band * len(path)
                    if fence:
                        longitudinal = vertex // 8 + (section >= 2)
                    uv = np.column_stack((lateral, longitudinal)).astype("<f4")
                limit = 0
                if obj.type == "FONT" and obj.data.size > 2.5:
                    # Roof signs remain legible from the aerial cameras.
                    limit = 950
                elif obj.name.startswith("Middle "):
                    limit = 250
                elif obj.name.startswith(("Rail fixings", "Post fittings")):
                    limit = 120
                meta = json.dumps(
                    [
                        label,
                        [pose(o) for o in objects] if repeated else [],
                        bool(kind) or uv is not None,
                        limit,
                        *([obj["era"]] if obj.get("era") else []),
                    ]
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
                elif uv is not None:
                    write_array(f, uv)
            evaluated.to_mesh_clear()
    if not grid["surfaces"]:
        raise ValueError(f"No starting paint found for {venue}")
    (dest / "grid.json").write_text(json.dumps(grid, indent=2) + "\n")
    assert len(contact) == 2 * (scene.get("road_bands", 1) * len(path) + len(pit) - 1), len(contact)
    contact.extend(aprons)
    (dest / "road.json").write_text(json.dumps(contact, separators=(",", ":")) + "\n")
    print("Wrote", dest)


if __name__ == "__main__":
    bake()
