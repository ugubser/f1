"""Metre-scaled materials and continuous, road-relative rubber wear at Turn 6."""

import bpy
import math
from mathutils import Vector
from district import at


def material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m


def scan(m, folder, key, freq, wall=False, gain=1.0, wear=False):
    t = m.node_tree
    n = t.nodes.new
    link = t.links.new
    sh = t.nodes.get("Principled BSDF")
    scale = n("ShaderNodeVectorMath")
    scale.operation = "SCALE"
    scale.inputs["Scale"].default_value = freq
    link(n("ShaderNodeTexCoord").outputs["Object"], scale.inputs[0])

    def image(kind):
        tex = n("ShaderNodeTexImage")
        if folder.name == "fairmont":
            suffix = {"Diffuse": "diff", "Rough": "rough", "nor_gl": "nor_gl"}[kind]
            path = folder / f"{key}_{suffix}_1k.jpg"
        else:
            path = folder / f"{key}_{kind}.jpg"
        tex.image = bpy.data.images.load(str(path), check_existing=True)
        if kind != "Diffuse":
            tex.image.colorspace_settings.name = "Non-Color"
        if wall:
            tex.projection = "BOX"
            tex.projection_blend = 0.11
        link(scale.outputs[0], tex.inputs[0])
        return tex.outputs[0]

    tex = image("Diffuse")
    rough = image("Rough")
    if wear:
        # Two soft wheel paths and a narrow secondary line. The coordinates
        # follow the road arc, so the aggregate never swims with the camera.
        uv = n("ShaderNodeSeparateXYZ")
        link(n("ShaderNodeTexCoord").outputs["UV"], uv.inputs[0])
        paths = n("ShaderNodeValToRGB")
        ramp = paths.color_ramp
        ramp.interpolation = "EASE"
        for x, value in [
            (0.024, 0.45),
            (0.097, 0.04),
            (0.201, 0.48),
            (0.261, 0.11),
            (0.306, 0.41),
            (0.372, 0.045),
            (0.45, 0.29),
            (0.49, 0.51),
            (0.57, 0.19),
            (0.62, 0.03),
            (0.721, 0.44),
            (0.805, 0.16),
            (0.93, 0.43),
        ]:
            ramp.elements.new(x).color = (value, value, value, 1)
        ramp.elements[0].color = (0.3, 0.3, 0.3, 1)
        ramp.elements[-1].color = (0.3, 0.3, 0.3, 1)
        link(uv.outputs[0], paths.inputs[0])
        dust = n("ShaderNodeTexNoise")
        dust.inputs["Scale"].default_value = 2.3
        dust.inputs["Detail"].default_value = 7
        link(scale.outputs[0], dust.inputs[0])
        mask = n("ShaderNodeMath")
        mask.operation = "MULTIPLY"
        link(dust.outputs[0], mask.inputs[0])
        link(paths.outputs[0], mask.inputs[1])
        stain = n("ShaderNodeMixRGB")
        stain.blend_type = "MULTIPLY"
        link(mask.outputs[0], stain.inputs[0])
        link(tex, stain.inputs[1])
        stain.inputs[2].default_value = (0.07, 0.05, 0.035, 1)
        tex = stain.outputs[0]
        scuff = n("ShaderNodeMath")
        scuff.operation = "SUBTRACT"
        link(rough, scuff.inputs[0])
        link(mask.outputs[0], scuff.inputs[1])
        rough = scuff.outputs[0]
    mul = n("ShaderNodeVectorMath")
    mul.operation = "SCALE"
    mul.inputs["Scale"].default_value = gain
    link(tex, mul.inputs[0])
    link(mul.outputs[0], sh.inputs["Base Color"])
    link(rough, sh.inputs["Roughness"])
    normal = n("ShaderNodeNormalMap")
    normal.space = "OBJECT"
    normal.inputs["Strength"].default_value = 0.5
    link(image("nor_gl"), normal.inputs["Color"])
    if not wall:
        link(normal.outputs[0], sh.inputs["Normal"])
    else:
        bump = n("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.6
        bump.inputs["Distance"].default_value = 0.038
        link(tex, bump.inputs["Height"])
        link(bump.outputs[0], sh.inputs["Normal"])
    return m


def build(scene, work, art):
    scans = work / "scans"
    local = art / "fairmont"
    for name in ["Limewash", "Ivory limestone"]:
        scan(bpy.data.materials[name], local, "rough_plaster_03", 0.31, True, 1.65)
    scan(bpy.data.materials["Limestone"], scans, "sandstone_blocks_05", 0.28, True, 1.1)
    scan(bpy.data.materials["Paving"], scans, "concrete_wall_006", 0.33, True, 0.86)
    gravel = scan(material("Washed gravel"), scans, "gravelly_sand", 0.94, False, 1.2)
    brick = scan(material("Clay pavers"), scans, "brick_pavement_02", 0.66, True)
    surface = scan(
        material("Turn 6 · rubbered line"), scans, "asphalt_04", 0.32, False, 0.53, True
    )
    # Split road faces already cut per station by the master. Source vertices stay fixed.
    for ob in list(scene.objects):
        if ob.name.startswith("Boulevard"):
            g = ob.data
            uv = g.uv_layers.new(name="Line").data
            g.materials.append(surface)
            for f in g.polygons:
                if g.materials[f.material_index].name != "Aggregate":
                    continue
                c = f.center
                if not (140 < c.x < 220 and 85 < c.y < 162):
                    continue
                f.material_index = len(g.materials) - 1
                for li in f.loop_indices:
                    xyz = g.vertices[g.loops[li].vertex_index].co
                    i = min(
                        range(1120, 1309),
                        key=lambda j: (at(j, 0, 0) - xyz).length_squared,
                    )
                    side = (xyz - at(i, 0, 0)).dot(at(i, 1, 0) - at(i, 0, 0))
                    drift = -1.57 * math.exp(
                        -(((i - 1207) / 10) ** 2)
                    ) + 0.35 * math.sin(i * 0.25)
                    uv[li].uv = ((side - drift) / 10 + 0.5, i / 10)
        elif ob.name.startswith("Les Spélugues"):
            g = ob.data
            g.materials.append(gravel)
            g.materials.append(brick)
            for f in g.polygons:
                m = g.materials[f.material_index]
                if m.name.startswith("Foliage"):
                    f.material_index = len(g.materials) - 2
                if m.name == "Render 0" and f.center.z < 22:
                    f.material_index = len(g.materials) - 1
        elif ob.name.startswith("Spélugues"):
            for i, m in enumerate(ob.data.materials):
                if m.name in ["Render 0", "Render 1"]:
                    ob.data.materials[i] = brick
    # Break up the uniform reflections in the glazing with narrow drawn curtains.
    for i in range(6):
        m = bpy.data.materials.get("Glazing " + str(i))
        if not m:
            continue
        t = m.node_tree
        sh = t.nodes["Principled BSDF"]
        sh.inputs["Metallic"].default_value = 0.73
        sh.inputs["Roughness"].default_value = 0.092 + 0.018 * i
        wave = t.nodes.new("ShaderNodeTexWave")
        wave.inputs["Scale"].default_value = 3.8
        wave.inputs["Distortion"].default_value = 0.45
        t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["Object"], wave.inputs[0])
        tint = t.nodes.new("ShaderNodeMixRGB")
        tint.inputs[1].default_value = m.diffuse_color
        tint.inputs[2].default_value = tuple(
            c * (0.42 if i % 2 else 1.62) for c in m.diffuse_color[:3]
        ) + (1,)
        t.links.new(wave.outputs[0], tint.inputs[0])
        t.links.new(tint.outputs[0], sh.inputs["Base Color"])
    # Reflected sunlit architecture outside the field of view. Direct light and
    # the camera-visible sky come from the Monaco master.
    t = scene.world.node_tree
    out = t.nodes.get("World Output")
    original = out.inputs["Surface"].links[0].from_socket
    hdr = t.nodes.new("ShaderNodeTexEnvironment")
    hdr.image = bpy.data.images.load(str(local / "piazza_bologni_2k.hdr"))
    bg = t.nodes.new("ShaderNodeBackground")
    bg.inputs[1].default_value = 0.67
    t.links.new(hdr.outputs[0], bg.inputs[0])
    mix = t.nodes.new("ShaderNodeMixShader")
    t.links.new(
        t.nodes.new("ShaderNodeLightPath").outputs["Is Glossy Ray"], mix.inputs[0]
    )
    t.links.new(original, mix.inputs[1])
    t.links.new(bg.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs["Surface"])
    for ob in scene.objects:
        if ob.type == "LIGHT":
            ob.data.angle = 0.027


def edge(scene):
    """Replace the faceted turn-six paint with a worn, jointed kerb cap."""
    red, white = [bpy.data.materials[t].copy() for t in ("Vermilion", "Porcelain")]
    for m in (red, white):
        m.name = "Kerb · " + m.name
        t = m.node_tree
        sh = t.nodes.get("Principled BSDF")
        noise = t.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 8.7
        noise.inputs["Detail"].default_value = 7
        t.links.new(
            t.nodes.new("ShaderNodeTexCoord").outputs["Object"], noise.inputs[0]
        )
        ramp = t.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.21
        ramp.color_ramp.elements[0].color = (0.026, 0.023, 0.03, 1)
        ramp.color_ramp.elements[1].position = 0.54
        ramp.color_ramp.elements[1].color = m.diffuse_color
        t.links.new(noise.outputs[0], ramp.inputs[0])
        t.links.new(ramp.outputs[0], sh.inputs["Base Color"])
        bump = t.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.37
        bump.inputs["Distance"].default_value = 0.018
        t.links.new(noise.outputs[0], bump.inputs["Height"])
        t.links.new(bump.outputs[0], sh.inputs["Normal"])
    verts, faces, colors = [], [], []

    def quad(a, b, c, d, m):
        k = len(verts)
        verts.extend([a, b, c, d])
        faces.append((k, k + 1, k + 2, k + 3))
        colors.append(m)

    for i in range(1184, 1238):

        def p(j, x, h):
            return at(j, -x, h)

        color = int(i % 4 >= 2)
        for u, v, low, high in [
            (3.82, 3.91, 0.028, 0.053),
            (3.91, 4.43, 0.053, 0.083),
            (4.43, 5.145, 0.083, 0.151),
        ]:
            a, b = p(i, u, low), p(i, v, high)
            c, d = p(i + 1, v, high), p(i + 1, u, low)
            quad(a, b, c, d, color)
            if i % 2 == 0:
                lift = Vector((0, 0, 0.002))
                quad(
                    a + lift,
                    b + lift,
                    b.lerp(c, 0.012) + lift,
                    a.lerp(d, 0.012) + lift,
                    2,
                )
        if i % 3 == 0:
            # Flush mounting plates.
            a, b = p(i, 4.5, 0.095), p(i, 4.91, 0.137)
            c, d = p(i + 1, 4.91, 0.137), p(i + 1, 4.5, 0.095)
            quad(a.lerp(d, 0.16), b.lerp(c, 0.16), b.lerp(c, 0.42), a.lerp(d, 0.42), 3)
    mesh = bpy.data.meshes.new("Kerb · repair joints")
    mesh.from_pydata(verts, [], faces)
    for m in [
        red,
        white,
        bpy.data.materials["Lacquered iron"],
        bpy.data.materials["Galvanised"],
    ]:
        mesh.materials.append(m)
    mesh.polygons.foreach_set("material_index", colors)
    scene.collection.objects.link(bpy.data.objects.new("Fairmont · painted kerb", mesh))
