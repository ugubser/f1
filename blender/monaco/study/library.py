"""Prepare linked, self-contained props in an empty file before building the district."""

import sys
from pathlib import Path
import bpy
from mathutils import Matrix

work = Path(sys.argv[-1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
for path in sorted((work / "assets").glob("*/*.gltf")) + sorted(
    (work / "assets/people").glob("*.glb")
):
    name = path.stem
    bpy.ops.import_scene.gltf(filepath=str(path))
    objects = sorted(bpy.context.selected_objects, key=lambda o: o.name)
    for i, ob in enumerate(objects):
        if ob.type != "MESH":
            raise ValueError(name)
        ob.data.transform(ob.matrix_world.to_3x3().to_4x4())
        ob.matrix_world = Matrix.Identity(4)
        ob.name = name + " / " + str(i)
        if path.suffix == ".glb":
            ob.data.transform(
                Matrix.Translation((0, 0, -min(v.co.z for v in ob.data.vertices)))
            )
        if name == "island_tree_01":
            bpy.context.view_layer.objects.active = ob
            mod = ob.modifiers.new("Canopy reduction", "DECIMATE")
            mod.ratio = 0.105
            bpy.ops.object.modifier_apply(modifier=mod.name)
    if path.suffix == ".gltf":
        # These glTF downloads use RGB JPEGs. Bind the separate CC0 masks explicitly.
        mat = objects[0].data.materials[1 if name == "island_tree_01" else 0]
        t = mat.node_tree
        shader = t.nodes.get("Principled BSDF")
        alpha = t.nodes.new("ShaderNodeTexImage")
        alpha.image = bpy.data.images.load(str(path.with_name("Alpha.jpg")))
        alpha.image.colorspace_settings.name = "Non-Color"
        t.links.new(alpha.outputs[0], shader.inputs["Alpha"])
        shader.inputs["Subsurface Weight"].default_value = 0
        shader.inputs["Specular IOR Level"].default_value = 0.21
        trans = t.nodes.new("ShaderNodeBsdfTranslucent")
        color = shader.inputs["Base Color"].links[0].from_socket
        t.links.new(color, trans.inputs[0])
        mix = t.nodes.new("ShaderNodeMixShader")
        mask = t.nodes.new("ShaderNodeMath")
        mask.operation = "MULTIPLY"
        mask.inputs[1].default_value = 0.18
        t.links.new(alpha.outputs[0], mask.inputs[0])
        t.links.new(mask.outputs[0], mix.inputs[0])
        t.links.new(shader.outputs[0], mix.inputs[1])
        t.links.new(trans.outputs[0], mix.inputs[2])
        t.links.new(mix.outputs[0], t.nodes.get("Material Output").inputs[0])
    print("Prepared", name, len(objects), flush=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(work / "library.blend"), compress=True)
