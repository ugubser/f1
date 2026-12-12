"""Render the Monaco 2024 +42s portrait from the same offline car and city meshes.

Use Blender 4.5 with MonteCarlo.blend open. The final two arguments are the
16-55.bin produced by cars.mjs and the output image. Never save over the master.
"""

from pathlib import Path
import sys
import struct
from math import radians
import bpy
import numpy as np
from mathutils import Matrix, Vector

source, output = map(Path, sys.argv[-2:])
art = Path(__file__).resolve().parents[1] / "art"
scene = bpy.context.scene
scene.frame_set(1)


def array(file, dtype, width):
    (size,) = struct.unpack("<I", file.read(4))
    return np.frombuffer(file.read(size), dtype=dtype).reshape(-1, width)


with source.open("rb") as f:
    positions = array(f, "<f4", 3)
    normals = array(f, "<f4", 3)
    colors = array(f, "<f4", 4)
    uv = array(f, "<f4", 2).copy()
    faces = array(f, "<i4", 3)[:, ::-1]
    assert not f.read()
uv[:, 1] = 1 - uv[:, 1]
# Use the same recorded pose as the Godot portrait. Positive Z there points south.
axes = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
pose = Matrix(
    (
        (0.966088, -0.055012, 0.252285),
        (0.053228, 0.998486, 0.0139),
        (-0.252668, 0, 0.967553),
    )
).transposed()
geo = bpy.data.meshes.new("SF-24")
geo.from_pydata(positions.tolist(), [], faces.tolist())
geo.update()
geo.polygons.foreach_set("use_smooth", np.ones(len(faces), dtype=bool))
geo.normals_split_custom_set_from_vertices(normals.tolist())
paint = geo.color_attributes.new(name="Paint", type="FLOAT_COLOR", domain="POINT")
paint.data.foreach_set("color", colors.ravel())
geo.uv_layers.new().data.foreach_set("uv", uv[faces.ravel()].ravel())
car = bpy.data.objects.new("Monaco 2024 / 16", geo)
scene.collection.objects.link(car)
car.matrix_world = (axes @ pose).to_4x4()
car.location = axes @ Vector((190.1819, 18.47868, -98.20943))
material = bpy.data.materials.new("SF-24 • 16")
geo.materials.append(material)
material.use_nodes = True
tree = material.node_tree
shader = tree.nodes.get("Principled BSDF")
shader.inputs["Roughness"].default_value = 0.32
shader.inputs["Coat Weight"].default_value = 0.25
decal = tree.nodes.new("ShaderNodeTexImage")
decal.image = bpy.data.images.load(str(art / "cars/16.png"))
vertex = tree.nodes.new("ShaderNodeVertexColor")
vertex.layer_name = "Paint"
mix = tree.nodes.new("ShaderNodeMixRGB")
mix.blend_type = "MULTIPLY"
mix.inputs[0].default_value = 1
tree.links.new(vertex.outputs[0], mix.inputs[1])
tree.links.new(decal.outputs[0], mix.inputs[2])
tree.links.new(mix.outputs[0], shader.inputs["Base Color"])

tree = bpy.data.materials["Aggregate"].node_tree
shader = tree.nodes.get("Principled BSDF")
coords = tree.nodes.new("ShaderNodeTexCoord")
size = tree.nodes.new("ShaderNodeVectorMath")
size.operation = "SCALE"
size.inputs["Scale"].default_value = 0.31
tree.links.new(coords.outputs["Object"], size.inputs[0])
for kind, slot in [
    ("diff", "Base Color"),
    ("rough", "Roughness"),
    ("nor_gl", "Normal"),
]:
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(art / f"fairmont/asphalt_02_{kind}_1k.jpg"))
    if kind != "diff":
        tex.image.colorspace_settings.name = "Non-Color"
    tree.links.new(size.outputs[0], tex.inputs[0])
    result = tex.outputs[0]
    if slot == "Normal":
        bump = tree.nodes.new("ShaderNodeNormalMap")
        bump.space = "OBJECT"
        bump.inputs["Strength"].default_value = 0.43
        tree.links.new(result, bump.inputs["Color"])
        result = bump.outputs[0]
    tree.links.new(result, shader.inputs[slot])

camera = scene.camera
camera.location = axes @ Vector((197.847, 19.608, -100.756))
aim = axes @ Vector((190.206, 18.928, -98.203))
camera.rotation_quaternion = (aim - camera.location).to_track_quat("-Z", "Y")
camera.data.angle = radians(47)
camera.data.dof.use_dof = True
camera.data.dof.focus_distance = (aim - camera.location).length
camera.data.dof.aperture_fstop = 3.5
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.render.resolution_x = 1280
scene.render.resolution_y = 800
scene.render.filepath = str(output.resolve())
bpy.ops.render.render(write_still=True)
