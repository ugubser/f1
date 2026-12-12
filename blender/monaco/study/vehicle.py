"""Articulated SF-24 from the native atlas and mesh. Replay poses are immutable."""

import json
import struct
from math import atan, atan2
import bpy
import numpy as np
from mathutils import Matrix, Vector
from trim import detail

AXES = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))


def read(f, width, dtype="<f4"):
    (size,) = struct.unpack("<I", f.read(4))
    return np.frombuffer(f.read(size), dtype=dtype).reshape(-1, width)


def finish(name, image, roughness, metal=0, coat=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    sh = t.nodes.get("Principled BSDF")
    sh.inputs["Roughness"].default_value = roughness
    sh.inputs["Metallic"].default_value = metal
    sh.inputs["Coat Weight"].default_value = coat
    sh.inputs["Coat Roughness"].default_value = 0.15
    texture = t.nodes.new("ShaderNodeTexImage")
    texture.image = image
    color = t.nodes.new("ShaderNodeVertexColor")
    color.layer_name = "Paint"
    multiply = t.nodes.new("ShaderNodeMixRGB")
    multiply.blend_type = "MULTIPLY"
    multiply.inputs[0].default_value = 1
    t.links.new(color.outputs[0], multiply.inputs[1])
    t.links.new(texture.outputs[0], multiply.inputs[2])
    t.links.new(multiply.outputs[0], sh.inputs["Base Color"])
    if name in ("Slicks", "Carbon"):
        noise = t.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 155 if name == "Slicks" else 340
        t.links.new(
            t.nodes.new("ShaderNodeTexCoord").outputs["Object"], noise.inputs[0]
        )
        bump = t.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.29 if name == "Slicks" else 0.14
        bump.inputs["Distance"].default_value = 0.00087
        t.links.new(noise.outputs[0], bump.inputs["Height"])
        t.links.new(bump.outputs[0], sh.inputs["Normal"])
    return m


def build(scene, work, art):
    with (work / "16-55.bin").open("rb") as f:
        pos, norm, rgb, uv = [read(f, n) for n in [3, 3, 4, 2]]
        uv = uv.copy()
        uv[:, 1] = 1 - uv[:, 1]
        faces = read(f, 3, "<i4")[:, ::-1]
    atlas = bpy.data.images.load(str(art / "cars/16.png"))
    finishes = [
        finish("Rosso", atlas, 0.265, 0.11, 0.46),
        finish("Carbon", atlas, 0.312, 0.16, 0.19),
        finish("Slicks", atlas, 0.604),
        finish("Machined", atlas, 0.25, 0.74),
        finish("Helmet glass", atlas, 0.114, 0.69, 0.52),
    ]
    # Assign entire triangles. A suspension link ending at the hub stays on the car.
    x, y, z = pos.T
    r = np.hypot(x - np.where(x > 0, 1.74, -1.83), y - 0.36)
    rim = (np.abs(z) > 0.997) & (r < 0.24)
    tyre = (np.abs(z) > np.where(x > 0, 0.667, 0.585)) & (r < 0.362)
    visor = (x > -0.19) & (x < 0.10) & (y > 0.71) & (y < 0.849) & (abs(z) < 0.17)
    indices = np.select(
        [
            rim[faces].any(1),
            tyre[faces].all(1),
            visor[faces].all(1),
            rgb[:, :3].max(1)[faces].max(1) < 0.045,
        ],
        [3, 2, 4, 1],
        0,
    )
    group = bpy.data.collections.new("16   /   SF-24 · opening lap")
    scene.collection.children.link(group)

    def obj(name, data=None, parent=None):
        o = bpy.data.objects.new(name, data)
        group.objects.link(o)
        o.parent = parent
        if not data:
            o.empty_display_size = 0.09
        return o

    def part(name, mask, origin, parent):
        sel = faces[mask]
        ids, order = np.unique(sel.ravel(), return_inverse=True)
        g = bpy.data.meshes.new(name)
        g.from_pydata((pos[ids] - origin).tolist(), [], order.reshape(-1, 3).tolist())
        g.update()
        for m in finishes:
            g.materials.append(m)
        g.polygons.foreach_set("material_index", indices[mask].astype(np.int32))
        g.polygons.foreach_set("use_smooth", np.ones(len(sel), dtype=bool))
        g.normals_split_custom_set_from_vertices(norm[ids].tolist())
        g.color_attributes.new(
            name="Paint", type="FLOAT_COLOR", domain="POINT"
        ).data.foreach_set("color", rgb[ids].ravel())
        g.uv_layers.new().data.foreach_set("uv", uv[sel.ravel()].ravel())
        return obj(name, g, parent)

    root = obj("Leclerc · session 9523")
    root.rotation_mode = "QUATERNION"
    wheels = []
    body = np.ones(len(faces), dtype=bool)
    for fore, axle, off in [("Front", 1.74, 0.832), ("Rear", -1.83, 0.791)]:
        for side, s in [("L", -1), ("R", 1)]:
            key = f"{fore} {side}"
            pivot = obj(key + " · upright", parent=root)
            at = np.array([axle, 0.36, s * off])
            mask = ((x * axle > 0) & (z * s > 0) & tyre)[faces].all(1)
            body[mask] = False
            wheel = part(key + " · wheel", mask, at, pivot)
            # Deform only the contact patch, in the non-spinning upright's frame.
            lattice = bpy.data.lattices.new(key + " · contact")
            lattice.points_v = 24
            lattice.interpolation_type_v = "KEY_LINEAR"
            cage = obj(key + " · load", lattice, pivot)
            cage.scale = (0.76, 0.72 / (lattice.points_v - 1), 0.49)
            cage.hide_render = True
            cage.hide_set(True)
            for p in lattice.points:
                if p.co.y < -11:
                    p.co_deform.y += 0.012 / cage.scale.y
            wheel.modifiers.new("Contact patch", "LATTICE").object = cage
            if axle > 0:
                guide = (
                    (x > 1.36) & (x < 2.12) & (z * s > 0.61) & (y > 0.47) & (r < 0.404)
                )[faces].all(1) & body
                part(key + " · deflector", guide, at, pivot)
                body[guide] = False
            wheels.append((pivot, wheel, Vector(at)))
    part("SF-24 · chassis", body, np.zeros(3), root)
    detail(root, wheels)
    take = json.loads((work / "take.json").read_text())
    assert len(take) == 97
    centers = [AXES @ Vector(row[3]) for row in take]
    rotations = [AXES @ Matrix(row[:3]).transposed() for row in take]
    assert (centers[48] - Vector((190.1819, 98.20943, 18.47868))).length < 0.005
    # Use the rendered mesh's triangulation. Re-tessellating the sloping road
    # quads with FromPolygons can move a contact point by over 3 cm.
    road = [o for o in scene.objects if o.name.startswith("Boulevard")]
    assert road and all(o.matrix_world.is_identity for o in road)
    travel = np.cumsum([0] + [(b - a).length for a, b in zip(centers, centers[1:])])
    assert np.all(np.diff(travel) > 0) and np.max(np.diff(travel)) < 2.1
    previous = {}
    for i, (p, R) in enumerate(zip(centers, rotations)):
        frame = i + 1
        root.location = p
        q = R.to_quaternion()
        if i and q.dot(root.rotation_quaternion) < 0:
            q.negate()
        root.rotation_quaternion = q
        for prop in ["location", "rotation_quaternion"]:
            root.keyframe_insert(prop, frame=frame)
        a, b = max(i - 4, 0), min(i + 4, len(take) - 1)
        local = rotations[a].transposed() @ rotations[b].col[0]
        curvature = -atan2(local.z, local.x) / (travel[b] - travel[a])
        for pivot, wheel, hub in wheels:
            # Estimate Ackermann steering from local road curvature. Never steer the recorded root.
            steering = (
                atan(3.57 * curvature / (1 + curvature * hub.z)) if hub.x > 0 else 0
            )
            pivot.rotation_euler.y = steering
            pivot.keyframe_insert("rotation_euler", index=1, frame=frame)
            foot = p + R @ hub
            hits = [o.ray_cast(foot, -R.col[1], distance=0.62) for o in road]
            gap = min((foot - hit).length for ok, hit, *_ in hits if ok)
            pivot.location = hub + Vector((0, 0.348 - gap, 0))
            pivot.keyframe_insert("location", frame=frame)
            if i:
                wheel.rotation_euler.z -= (foot - previous[wheel]).length / 0.348
            wheel.keyframe_insert("rotation_euler", index=2, frame=frame)
            previous[wheel] = foot
    for o in group.objects:
        if o.animation_data:
            for curve in o.animation_data.action.fcurves:
                for key in curve.keyframe_points:
                    key.interpolation = "LINEAR"
    return root
