"""Packed foliage and board artwork shared by the standalone Monaco and calendar scenes."""

import json
from pathlib import Path

import bpy
from mathutils import Vector

ART = Path(__file__).resolve().parents[1] / "godot" / "art"
Z = Vector((0, 0, 1))


def texture(path):
    image = bpy.data.images.load(str(ART / path), check_existing=True)
    if not image.packed_file:
        image.pack()
    return image


def textured(site, name, path, alpha=False):
    m = site.mat(name, "ffffff")
    n = m.node_tree
    image = n.nodes.new("ShaderNodeTexImage")
    image.image = texture(path)
    shader = n.nodes.get("Principled BSDF")
    n.links.new(image.outputs["Color"], shader.inputs["Base Color"])
    if alpha:
        n.links.new(image.outputs["Alpha"], shader.inputs["Alpha"])
    return m


def attribute(obj, values, kind, *, uv=False):
    """One entry per vertex. The baker reuses UV0 for animated geometry."""
    mesh = obj.data
    if len(values) != len(mesh.vertices):
        raise ValueError(f"{obj.name} has inconsistent coordinates")
    if uv:
        layer = mesh.uv_layers.new(name="UVMap")
        layer.data.foreach_set(
            "uv", [c for loop in mesh.loops for u, v in [values[loop.vertex_index]] for c in (u, 1 - v)]
        )
    obj["motion"] = kind
    field = mesh.attributes.new("motion", "FLOAT2", "POINT")
    field.data.foreach_set("vector", [v for pair in values for v in pair])


class Graphics:
    """Always face a panel toward the viewer. The first corner is lower left."""

    def __init__(self, site, directory="trackside"):
        self.site = site
        self.slots = json.loads((ART / directory / "boards.json").read_text())
        self.sheet = textured(site, "Enamel", directory + "/boards.png")
        self.points, self.uv = [], []

    def quad(self, corners, tile, start=0, end=1):
        x, y, w, h = self.slots[tile]
        self.points.extend(corners)
        self.uv.extend([(x + w * start, y + h), (x + w * end, y + h), (x + w * end, y), (x + w * start, y)])

    def panel(self, center, u, w, h, tile, repeat=1):
        dx = u * (w / repeat)
        a = center - u * w * 0.5 - Z * h * 0.5
        for i in range(repeat):
            b = a + dx
            self.quad([a, b, b + Z * h, a + Z * h], tile)
            a = b

    def flush(self, label="Track graphics"):
        if not self.points:
            return
        faces = [(i, i + 1, i + 2, i + 3) for i in range(0, len(self.points), 4)]
        obj = self.site.mesh(label, self.points, faces, [self.sheet], [0] * len(faces))
        attribute(obj, self.uv, "Boards", uv=True)
        self.points.clear()
        self.uv.clear()
        return obj


def canopy(s, index, leaf_image, clusters, thickness=0.9):
    """Three orthogonal sets of masked layers from the packed Fairmont canopy."""
    uv = [(0.0, 0.0)] * len(s.verts)
    for p, size, fwd in clusters:
        for axis in range(3):
            for layer in range(3):
                offset = 1.8 * (1 - layer)
                corners = []
                for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    x, y = 5.4 * (a - 0.5), 5.4 * (b - 0.5)
                    if axis < 2:
                        b = 0.25 + 0.75 * b
                        y = 5.4 * (b - 0.54)
                    dx, dy, dz = ((x, -offset, y), (offset, x, y), (x, y, offset))[axis]
                    corners.append(p + size * (fwd * dx + s.left(fwd) * dy + Z * dz * thickness))
                    uv.append(((0.003 + a * 0.994 + layer) / 3, 1 - (0.003 + b * 0.994 + axis) / 3))
                s.poly(corners, leaf_image)
    obj = s.flush(f"Gum_{index}")
    attribute(obj, uv, "Gum", uv=True)
    return obj
