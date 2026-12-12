"""Keep the visible district and its lights. Work on an in-memory copy of the build."""

import json
import bpy
import numpy as np
from mathutils import Vector


def crop(scene, visitors, dest):
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "visitors.json").write_text(json.dumps(visitors))
    scene.timeline_markers.clear()
    center = Vector((191, 108, 19))
    remove = []
    for ob in list(scene.objects):
        if ob.type == "LIGHT":
            if ob.data.type != "SUN":
                remove.append(ob)
            continue
        if ob.type == "CAMERA" or ob.hide_render:
            remove.append(ob)
            continue
        if ob.type == "FONT" or ob.data.users > 1 or ob.location.length > 0.01:
            if (ob.location - center).length > 120:
                remove.append(ob)
            continue
        if ob.type != "MESH":
            continue
        g = ob.data
        # Batches span the circuit. Keep complete polygons touching the study.
        xyz = np.empty((len(g.vertices), 3), dtype=np.float32)
        g.vertices.foreach_get("co", xyz.ravel())
        near = np.linalg.norm(xyz - [191, 108, 19], axis=1) < 124
        if near.all():
            continue
        if not near.any():
            remove.append(ob)
            continue
        corners = np.empty(len(g.loops), dtype=np.int32)
        g.loops.foreach_get("vertex_index", corners)
        starts = np.empty(len(g.polygons), dtype=np.int32)
        g.polygons.foreach_get("loop_start", starts)
        use = np.where(np.logical_or.reduceat(near[corners], starts))[0]
        polys = [g.polygons[int(i)] for i in use]
        indices = [list(f.vertices) for f in polys]
        vertices, remap = np.unique(
            [i for f in indices for i in f], return_inverse=True
        )
        faces = np.split(remap, np.cumsum([len(f) for f in indices])[:-1])
        mesh = bpy.data.meshes.new(g.name + " · section")
        mesh.from_pydata(xyz[vertices].tolist(), [], [list(f) for f in faces])
        for m in g.materials:
            mesh.materials.append(m)
        mesh.polygons.foreach_set(
            "material_index",
            np.array([p.material_index for p in polys], dtype=np.int32),
        )
        ob.data = mesh
    bpy.data.batch_remove(remove)
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest / "base.blend"), compress=True)
