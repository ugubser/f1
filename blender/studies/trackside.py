"""Reusable track construction. Stations follow the surveyed lap, in local metres."""

from bisect import bisect_right
import json

import bpy

import studio as s

Z = s.Z
ART = s.root.parents[1] / "godot" / "art"


def texture(path):
    image = bpy.data.images.load(str(ART / path), check_existing=True)
    if not image.packed_file:
        image.pack()
    return image


def textured(name, path, alpha=False):
    m = s.mat(name, "ffffff")
    n = m.node_tree
    image = n.nodes.new("ShaderNodeTexImage")
    image.image = texture(path)
    shader = n.nodes.get("Principled BSDF")
    n.links.new(image.outputs["Color"], shader.inputs["Base Color"])
    if alpha:
        n.links.new(image.outputs["Alpha"], shader.inputs["Alpha"])
    return m


def ground_material(name, color, path, scale, factor, existing=None):
    """Tile a packed surface in metres on the Blender side of the shared scene."""
    m = existing or s.mat(name, color, grain=10)
    tree = m.node_tree
    coord = tree.nodes.new("ShaderNodeTexCoord")
    image = tree.nodes.new("ShaderNodeTexImage")
    image.image = texture(path)
    image.projection = "BOX"
    image.projection_blend = 0.2
    size = tree.nodes.new("ShaderNodeVectorMath")
    size.operation = "SCALE"
    size.inputs["Scale"].default_value = scale
    mix = tree.nodes.new("ShaderNodeMixRGB")
    mix.inputs[0].default_value = factor
    mix.inputs[1].default_value = s.rgb(color)
    tree.links.new(coord.outputs["Object"], size.inputs[0])
    tree.links.new(size.outputs[0], image.inputs[0])
    tree.links.new(image.outputs["Color"], mix.inputs[2])
    tree.links.new(mix.outputs[0], tree.nodes.get("Principled BSDF").inputs["Base Color"])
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


def instance(data, position, direction, scale=1):
    ob = bpy.data.objects.new(data.name, data)
    s.coll.objects.link(ob)
    ob["instanced"] = True
    ob.location = position
    ob.rotation_euler.z = s.X.xy.angle_signed(direction.xy) * -1
    ob.scale = (scale,) * 3
    return ob


def footing(obj, category, points=None, layer="terrain", tolerance=(0.05, 0.5)):
    """Tag local contact points. Inspection reprojects them after the file is reopened."""
    obj["rest_on"] = layer
    obj["support_type"] = category
    obj["tolerance"] = tolerance
    if points is not None:
        obj.data["footings"] = [v for p in points for v in p]
    return obj


class Graphics:
    """Always face a panel toward the viewer. The first corner is lower left."""

    def __init__(self, directory="trackside"):
        self.slots = json.loads((ART / directory / "boards.json").read_text())
        self.sheet = textured("Enamel", directory + "/boards.png")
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
        obj = s.mesh(label, self.points, faces, [self.sheet], [0] * len(faces))
        attribute(obj, self.uv, "Boards", uv=True)
        self.points.clear()
        self.uv.clear()
        return obj


def interpolate(keys, n):
    """Continuous periodic profile, including across the start line."""
    xs = sorted(keys)
    ys = [keys[x] for x in xs]
    xs = [xs[-1] - n, *xs, xs[0] + n]
    ys = [ys[-1], *ys, ys[0]]
    result = []
    for i in range(n):
        k = bisect_right(xs, i)
        f = (i - xs[k - 1]) / (xs[k] - xs[k - 1])
        result.append(ys[k - 1] + (ys[k] - ys[k - 1]) * f)
    return result


class Road:
    """Continuous cross sections, independently profiled at either side of the road."""

    def __init__(self, verges, walls, graphics, floor):
        self.graphics = graphics
        self.floor = floor
        self.n = s.N
        self.edge = {side: interpolate(profile, s.N) for side, profile in verges.items()}
        self.wall = {side: interpolate(profile, s.N) for side, profile in walls.items()}
        self.right = [-s.left(s.heading(i, 6)) for i in range(s.N)]
        self.up = s.mat("Road marking", "f7f5e9")
        self.green = s.mat("Kerb · Green", "018752")
        self.gold = s.mat("Kerb · Gold", "fddb1d")
        self.apron = s.mat("Runoff paint", "268870", grain=9)
        self.sand = ground_material("Washed gravel", "e5cca3", "fairmont/gravelly_sand_Diffuse.jpg", 0.9, 0.46)
        self.grass = ground_material("Turf", "819744", "trackside/sparse_grass_diff_1k.jpg", 0.34, 0.42)
        self.pavement = ground_material("Apron", "69696b", "fairmont/asphalt_04_Diffuse.jpg", 0.4, 0.48)
        self.cloth = woven_wire()
        # The shared renderer bakes Aggregate triangles for wheel contact.
        # Retain that material name while adding path-traced pavement detail.
        road = ground_material("Aggregate", "27272b", "fairmont/asphalt_02_diff_1k.jpg", 0.32, 0.33, s.asphalt)
        tree = road.node_tree
        bsdf = tree.nodes.get("Principled BSDF")
        bsdf.inputs["Roughness"].default_value = 0.84
        coord = tree.nodes.new("ShaderNodeTexCoord")
        ledge = tree.nodes.new("ShaderNodeSeparateXYZ")
        tree.links.new(coord.outputs["UV"], ledge.inputs[0])
        strip = tree.nodes.new("ShaderNodeValToRGB")
        profile = strip.color_ramp
        profile.elements[0].color = profile.elements[1].color = (1, 1, 1, 1)
        for x in (0.43, 0.57):
            for offset, tone in [(-0.067, 1.0), (0, 0.67), (0.067, 1.0)]:
                profile.elements.new(x + offset).color = (tone, tone, tone, 1.0)
        tree.links.new(ledge.outputs[0], strip.inputs[0])
        wear = tree.nodes.new("ShaderNodeMixRGB")
        wear.blend_type = "MULTIPLY"
        wear.inputs[0].default_value = 1.0
        tree.links.new(bsdf.inputs["Base Color"].links[0].from_socket, wear.inputs[1])
        tree.links.new(strip.outputs[0], wear.inputs[2])
        tree.links.new(wear.outputs[0], bsdf.inputs["Base Color"])

    def at(self, i, r=0, h=0):
        j = i % self.n
        return s.line[j] + self.right[j] * r + Z * h

    def limit(self, i, side):
        return self.edge[side][i % self.n]

    def barrier(self, i, side):
        return self.wall[side][i % self.n]

    def roadside(self, i, side, shift=0, h=0):
        return self.at(i, side * (self.barrier(i, side) + shift), h)

    def outside(self, p, margin):
        """An offset from one straight can lie on the next one."""
        i, distance = s.nearest(p)
        side = 1 if (p - s.line[i]).dot(self.right[i]) > 0 else -1
        return distance >= self.barrier(i, side) + margin

    def asphalt(self, pit, width):
        for i in range(self.n):
            s.poly(
                [self.at(j, d * self.limit(j, d)) for j, d in ((i, -1), (i, 1), (i + 1, 1), (i + 1, -1))],
                s.asphalt,
            )
        main = s.flush("Road   •   Racing surface")
        main["strip_lengths"] = [-self.n]
        uv = main.data.uv_layers.new(name="UVMap")
        uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1] * self.n)
        # One continuous strip per route is shared by the renderer and tire contact.
        rights = [s.unit(pit[min(i + 2, len(pit) - 1)] - pit[max(0, i - 2)]).cross(Z) for i in range(len(pit))]

        def lane(i, d, h=0):
            return pit[i] + rights[i] * d + Z * h

        for i in range(len(pit) - 1):
            s.poly([lane(i, -width), lane(i, width), lane(i + 1, width), lane(i + 1, -width)], s.asphalt)
        s.flush("Pit lane")["strip_lengths"] = [len(pit) - 1]
        return lane

    def verge(self, choose):
        for i in range(self.n):
            for side in (-1, 1):
                for near, far, material in choose(i, side):

                    def point(j, d):
                        edge = self.limit(j, side)
                        width = self.barrier(j, side) + 0.25 - edge
                        if width <= 0:
                            raise ValueError(("Road outside its fence", j, side, width))
                        return self.at(j, side * (edge + width * d), -0.004 - 0.082 * d)

                    s.poly(
                        [point(i, near), point(i, far), point(i + 1, far), point(i + 1, near)][::side], material
                    )
        s.flush("Verge and traps")["contact_material"] = self.pavement.name

    def marking(self, start, stop, offset, width=0.14, color=None, period=1, paint=1, level=0.016):
        for i in range(start, stop):
            if (i - start) % period < paint:

                def end(j):
                    r = offset(j) if callable(offset) else offset
                    return [self.at(j, r + v * width * 0.5, level) for v in (-1, 1)]

                s.poly(end(i) + end(i + 1)[::-1], color or self.up)

    def across(self, i, left, right, width=0.15, color=None):
        s.box(
            self.at(i, (left + right) * 0.5, 0.023),
            right - left,
            width,
            0.012,
            color or self.up,
            self.right[i % self.n],
        )

    def kerbs(self, ranges, colors=None):
        lengths = []
        for start, stop, side, w in ranges:

            def cross(j):
                x = self.limit(j, side)
                t = min(1, (j - start + 1) * 0.23, (stop - j + 1) * 0.23)
                return [self.at(j, side * (x - 0.025), 0.017), self.at(j, side * (x + w * t), 0.062 * t)]

            for i in range(start, stop):
                paint = colors or (self.gold, self.green)
                s.poly(cross(i)[::side] + cross(i + 1)[::-side], paint[((i - start) // 2) % len(paint)])
            lengths.append(stop - start)
        s.flush("Kerb blocks")["strip_lengths"] = lengths
        for start, stop, side, w in ranges:
            for i in range(start, stop):

                def down(j):
                    t = min(1, (j - start + 1) * 0.23, (stop - j + 1) * 0.23)
                    r = side * (self.limit(j, side) + w * t)
                    return [self.at(j, r, 0.062 * t), self.at(j, r, -0.084)]

                s.poly(down(i) + down(i + 1)[::-1], s.concrete)
        s.flush("Kerb skirts")

    def walls(self, skip, sponsor, high, interval=5):
        """Precast plinth, curved advertising, chain link and steel post returns."""
        runs = []
        for side in (-1, 1):
            i = 0
            while i < self.n:
                if skip(i, side):
                    i += 1
                    continue
                start = i
                while i < self.n and not skip(i, side):
                    i += 1
                runs.append((start, i, side))
        at = self.roadside
        lengths = []
        for start, stop, d in runs:
            for i in range(start, stop):
                s.poly(
                    [at(i, d, 0, -0.62), at(i, d, 0, 1.04), at(i + 1, d, 0, 1.04), at(i + 1, d, 0, -0.62)],
                    s.concrete,
                )
                tile = sponsor(i, d)
                if tile:
                    # Four metres of lettering, read left to right on both sides.
                    x = i % 4
                    a, b = (i, i + 1) if d < 0 else (i + 1, i)
                    t = (x if d < 0 else 3 - x) / 4
                    self.graphics.quad(
                        [
                            at(a, d, -0.014, 0.026),
                            at(b, d, -0.014, 0.026),
                            at(b, d, -0.014, 1.015),
                            at(a, d, -0.014, 1.015),
                        ],
                        tile,
                        t,
                        t + 0.25,
                    )
            lengths.append(stop - start)
        barriers = s.flush("Precast barriers")
        barriers["strip_lengths"] = lengths
        barriers["barrier"] = True
        for start, stop, d in runs:
            for i in range(start, stop):
                s.poly(
                    [at(i, d, 0, 1.04), at(i, d, 0.4, 1.04), at(i + 1, d, 0.4, 1.04), at(i + 1, d, 0, 1.04)][::d],
                    s.steel,
                )
                s.panel(at(i, d, 0.4, -0.7), at(i + 1, d, 0.4, -0.7), 1.74, s.concrete)
                if not high(i, d):
                    continue
                if i % interval == 0:
                    s.box(at(i, d, -0.018, 0.52), 0.026, 0.012, 1.06, s.iron, s.heading(i))
        s.flush("Barrier returns")
        for start, stop, d in runs:
            for i in range(start, stop):
                if high(i, d):
                    for base, top, delta in [(1.04, 3.6, 0), (3.6, 4.28, -0.57)]:
                        s.poly(
                            [
                                at(i, d, 0.12, base),
                                at(i, d, 0.12 + delta, top),
                                at(i + 1, d, 0.12 + delta, top),
                                at(i + 1, d, 0.12, base),
                            ],
                            self.cloth,
                        )
        mesh = s.flush("Mesh fence")
        fence_uv(mesh)
        feet = []
        for start, stop, d in runs:
            for i in range(start, stop, interval):
                if not high(i, d):
                    continue
                base = at(i, d, 0.17)
                p = base.copy()
                p.z = self.floor(p) - 0.11
                feet.append(p)
                u = s.heading(i)
                mid = base + Z * 3.63
                tip = at(i, d, -0.42, 4.32)
                s.box((p + mid) * 0.5, 0.11, 0.14, mid.z - p.z, s.steel, u)
                s.rod(mid, tip, 0.067, s.steel, 5)
                if i + interval <= stop and high(i + interval - 1, d):
                    for x, h in ((0.15, 3.6), (-0.42, 4.29)):
                        s.rod(at(i, d, x, h), at(i + interval, d, x, h), 0.024, s.iron, 4)
        footing(s.flush("Fence posts"), "fence posts", feet)
        self.graphics.flush("Wall panels")


def woven_wire():
    """Model the diamond fabric as a cutout in Cycles and in the native shader."""
    mat = s.mat("Safety mesh", "71797e", 0.42, 0.48)
    nt = mat.node_tree

    def calc(op, a, b):
        node = nt.nodes.new("ShaderNodeMath")
        node.operation = op
        nt.links.new(a, node.inputs[0])
        if isinstance(b, (int, float)):
            node.inputs[1].default_value = b
        else:
            nt.links.new(b, node.inputs[1])
        return node.outputs[0]

    separate = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["UV"], separate.inputs[0])
    a, b = [calc("MULTIPLY", separate.outputs[i], 8) for i in range(2)]
    weave = calc("MINIMUM", *[calc("PINGPONG", calc(op, a, b), 0.5) for op in ("ADD", "SUBTRACT")])
    nt.links.new(calc("LESS_THAN", weave, 0.024), nt.nodes.get("Principled BSDF").inputs["Alpha"])
    return mat


def fence_uv(obj):
    uv = obj.data.uv_layers.new(name="UVMap")
    uv.data.foreach_set(
        "uv",
        [v for _ in range(len(obj.data.polygons) // 2) for h in (2.56, 0.89) for v in (0, 0, 0, h, 1, h, 1, 0)],
    )
