"""Reusable parkland assets, in the same local metres as the road survey."""

from math import pi, sin
from collections import defaultdict

import bpy
import studio as s
from clearance import on_runoff
from artwork import canopy
from trackside import Z, attribute, footing, instance, textured


def prototype(obj):
    data = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    return data


def library(names):
    """Reuse the CC0 Fairmont study. Split UV seams before sharing a mesh."""
    path = s.root.parent / "monaco/study/Fairmont.blend"
    with bpy.data.libraries.load(str(path)) as (src, dst):
        dst.objects = list(names)
    result = {}
    for name, ob in zip(names, dst.objects):
        if not ob:
            raise ValueError("Missing Fairmont asset " + name)
        plant = name.startswith(("shrub", "flower", "periwinkle"))
        s.coll.objects.link(ob)
        tag = ("Leaf_" if plant else "Guest_") + name
        shader = textured(tag, "fairmont/" + name + (".png" if plant else ".jpg"), plant)
        simplify = ob.modifiers.new("Trackside detail", "DECIMATE")
        simplify.ratio = min(1.0, (640 if plant else 2800) / len(ob.data.polygons))
        graph = bpy.context.evaluated_depsgraph_get()
        geo = ob.evaluated_get(graph).data
        geo.calc_loop_triangles()
        uvs = geo.uv_layers.active.data
        coords = []
        for tri in geo.loop_triangles:
            s.poly([geo.vertices[i].co for i in tri.vertices], shader)
            coords.extend((uvs[j].uv.x, 1 - uvs[j].uv.y) for j in tri.loops)
        new = s.flush(tag)
        attribute(new, coords, tag, uv=True)
        result[name] = prototype(new)
        bpy.data.objects.remove(ob, do_unlink=True)
    return result


def reuse(mesh, point, u, scale, layer="terrain"):
    ob = instance(mesh, point, u, scale)
    ob["motion"] = mesh.name
    if layer:
        footing(ob, "plantings" if mesh.name.startswith("Leaf") else "people", layer=layer)
    return ob


def date_palm():
    """High bare trunk, ring scars and a double collar of drooping leaflets."""
    trunk = s.mat("Date bark", "746153")
    ribs = s.mat("Leaf bases", "998571")
    a = s.V((0, 0, -0.21))
    for j in range(25):
        t = (j + 1) / 25
        b = s.V((t * t * 0.32, 0.09 * sin(pi * t), 11.5 * t))
        r = 0.257 + 0.096 * (1 - t) ** 4 + 0.138 * t**7
        s.rod(a, b, r, trunk, 10, r * 0.97)
        s.rod(b - Z * 0.063, b, r + 0.022, ribs, 10, r)
        a = b
    c = a
    for i in range(60):
        u = s.az(i * 2.4)
        m = s.choice([s.bark, ribs, trunk])
        s.rod(c + u * 0.24 + Z * (i * 0.025 - 0.88), c + u * 0.61 + Z * (i * 0.025 - 0.56), 0.16, m, 5, 0.092)
    for j in range(39):
        u = s.az(j * 2.4)
        v = s.left(u)
        origin = c + Z * j * 0.021
        length = s.uniform(3.55, 4.58) * (1 - 0.53 * (j / 39) ** 4)
        slope = -0.04 + j * 0.044
        color = s.choice([s.leaf[0], s.leaf[1], s.leaf[3], s.leaf[5]]) if j > 4 else s.bark

        def frond(t):
            return origin + u * (length * t) + Z * (length * (slope * t - 0.84 * t * t))

        for k in range(13):
            a = frond(k / 13)
            b = frond((k + 1) / 13)
            s.rod(a, b, 0.037 - 0.0018 * k, color, 4)
            for d in (-1, 1):
                for part in range(3):
                    t = (k + part / 3) / 13
                    p = frond(t)
                    spread = (0.106 + 0.48 * sin(pi * t) ** 0.7) * s.uniform(0.77, 1.15)
                    q = p + v * d * spread + u * (0.2 + 0.27 * t) - Z * spread * 0.68
                    mid = p.lerp(q, 0.41) + Z * 0.092
                    s.poly([p, mid, q, mid + u * 0.097, p + u * 0.108], color)


def gum_tree(index, leaf_image, trunks):
    """Forking ghost gum. Nine cropped canopy slices form each branch's crown."""
    pale = trunks[index % len(trunks)]
    a = -Z * 0.19
    h = s.uniform(4.65, 7.2)
    j1 = s.az(s.uniform(0, pi * 2)) * s.uniform(0.15, 0.81) + Z * h * 0.35
    j2 = j1 + s.az(s.uniform(0, pi * 2)) * 0.85 + Z * h * 0.4
    j3 = j2 + Z * h * 0.25 + s.az(index * 2.2) * 0.7
    for p, q, r, t in [(a, j1, 0.49, 0.33), (j1, j2, 0.35, 0.29), (j2, j3, 0.29, 0.235)]:
        s.rod(p, q, r, pale, 9, t)
    clusters = []
    n = 6 + index % 3
    for j in range(n):
        f = j / (n - 1)
        u = s.az(j * 2.399 + index)
        root = j1.lerp(j3, 0.44 + 0.56 * f)
        elbow = root + u * s.uniform(0.94, 2.18) + Z * s.uniform(0.91, 1.9)
        end = elbow + u * (3.56 - 2.89 * f) + Z * (1.86 + f * 3.57) + s.left(u) * s.uniform(-1.45, 1.45)
        s.rod(root, elbow, 0.209, pale, 6, 0.144)
        s.rod(elbow, end, 0.16, pale, 6, 0.065)
        for side in (-1, 1):
            twig = elbow.lerp(end, 0.71) + s.left(u) * side * 1.65 + Z * 1.21
            s.rod(elbow.lerp(end, 0.26), twig, 0.097, pale, 5, 0.031)
        clusters.append((end, s.uniform(0.96, 1.3), u))
    return foliage(index, leaf_image, clusters)


def broadleaf(index, leaf_image, trunks):
    """Upright poplars and spreading deciduous crowns for managed avenues."""
    bark = trunks[index % len(trunks)]
    narrow = index % 3 != 1
    # Each fork carries several soft crown clusters. Use the existing
    # canopy texture and wind rig to keep the foliage reusable across venues.
    top = 12.6 if narrow else 10.35
    elbow = s.az(index * 1.7) * 0.26 + Z * 4.08
    s.rod(-Z * 0.19, elbow, 0.292, bark, 8, 0.181)
    s.rod(elbow, Z * top, 0.201, bark, 7, 0.065)
    clusters = []
    for j in range(9):
        t = j / 8
        u = s.az(j * 2.399 + index)
        limb = elbow.lerp(Z * top, 0.77 * t)
        spread = (1.42 if narrow else 3.46) * (1.1 - 0.81 * t**3)
        crown = limb + u * spread * s.uniform(0.82, 1.11) + Z * (1.72 + t * 1.16)
        s.rod(limb, crown, 0.108, bark, 6, 0.043)
        branch = limb.lerp(crown, 0.5) + s.left(u) * (0.9 if j % 2 else -0.96) + Z * 1.14
        s.rod(limb.lerp(crown, 0.21), branch, 0.071, bark, 5, 0.024)
        clusters.append((crown, s.uniform(0.55, 0.75) if narrow else s.uniform(0.8, 1.04), u))
    return foliage(index, leaf_image, clusters)


def foliage(index, leaf_image, clusters):
    obj = canopy(s, str(index), leaf_image, clusters)
    return prototype(obj)


class Park:
    def __init__(self, venue, tree=gum_tree):
        self.venue = venue
        self.road = venue.road
        self.used = defaultdict(list)
        self.bush = library(["shrub_02", "shrub_03", "periwinkle_plant", "flower_gazania"])
        self.palm = s.prototype(date_palm)
        leaf = textured("Canopy layers", "fairmont/canopy.png", True)
        bark = [s.mat("Gum bark " + str(j), c) for j, c in enumerate(("afa99c", "817a68", "9e9588", "6f675b"))]
        self.gums = [tree(i, leaf, bark) for i in range(8)]
        self.reach = {mesh: max(v.co.xy.length for v in mesh.vertices) for mesh in self.gums}

    def plant(self, p, height, palm=False, minimum=4.5, *, setback=None):
        k, d = s.nearest(p)
        side = 1 if (p - s.line[k]).dot(self.road.right[k]) > 0 else -1
        # Exclude the whole installed fence profile, not just the racing line.
        reserve = self.road.barrier(k, side)
        if s.key == "Melbourne" and (k > 4630 or k < 200) and side > 0:
            reserve = max(reserve, 24.0)
        gap = (2.1 if palm else 4.1) if setback is None else setback
        if d < reserve + gap or on_runoff(self.road.runoff, p, gap) or self.venue.occupied(p, 1.68):
            return
        key = (int(p.x // 10), int(p.y // 10))
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                if any((q - p).xy.length < minimum for q in self.used.get((key[0] + x, key[1] + y), [])):
                    return
        h = self.venue.floor(p)
        if h < -0.48 and not s.inland:
            return
        point = s.V((p.x, p.y, h - 0.046))
        plant = self.palm if palm else s.choice(self.gums)
        u = s.az(s.uniform(0, 2 * pi))
        scale = height / (12 if palm else 14)
        # Check the crown as well as the trunk. Reorient wide, low branches
        # that would sweep across a passing lane, allowing for wind motion.
        clearance = max(6.1, self.road.limit(k, side) + 0.4)
        if not palm and d < clearance + self.reach[plant] * scale:
            height_limit = (s.line[k].z + 6.4 - point.z) / scale
            low = [v.co for v in plant.vertices if v.co.z < height_limit]
            towards = -side * self.road.right[k]
            for _ in range(4):
                a, b = towards.dot(u), towards.dot(s.left(u))
                if all((q.x * a + q.y * b) * scale < d - clearance for q in low):
                    break
                u = s.left(u)
            else:
                return
        self.used[key].append(p)
        obj = instance(plant, point, u, scale)
        if not palm:
            obj["motion"] = "Gum"
        footing(obj, "plantings")
        return obj

    def avenue(self, a, b, d, offset, gap, height, palm=False):
        for i in range(a, b, gap):
            r = self.road.barrier(i, d) + offset + s.uniform(-0.45, 0.45) * (1 if palm else 4.8)
            self.plant(self.road.at(i, d * r), height * s.uniform(0.89, 1.15), palm)

    def undergrowth(self, a, b, d, offset, spacing):
        for i in range(a, b, spacing):
            p = self.road.roadside(i, d, offset + s.uniform(-0.8, 0.8))
            p.z = self.venue.floor(p) - 0.035
            if p.z < -0.46 or not self.road.outside(p, 1.1) or self.venue.occupied(p, 0.44):
                continue
            name = s.choice(list(self.bush))
            reuse(self.bush[name], p, s.az(s.uniform(0, 2 * pi)), s.uniform(0.72, 1.61))


def conifers(*, broadleaves=(1, 6)):
    """Share the existing animated trunk and UV layout with a spruce needle atlas."""
    from math import cos

    needles = textured("Norway spruce · sprays", "trackside/spruce.png", True)
    interior = [s.mat("Conifer core", x) for x in ("244430", "203f2a", "375734")]

    def tree(index, leaves, trunks):
        if index in broadleaves:
            return broadleaf(index, leaves, trunks)
        # A real stem and an irregular inner crown hold the silhouette
        # when the small outer needles disappear into distant mip levels.
        height = 13.5 + 0.43 * (index % 4)
        base = 1.45 + (index % 3) * 0.68
        lean = s.az(index * 1.72) * (0.39 + 0.14 * (index % 4))

        def axis(t):
            return Z * (base + (height - base) * t) + lean * t**2

        s.rod(-Z * 0.24, axis(0), 0.29, trunks[3], 7, 0.185)
        s.rod(axis(0), axis(1), 0.19, trunks[1], 7, 0.041)
        sprays = []
        for j in range(11):
            t = j / 11
            count = 6 - (j // 6)
            size = (2.52 + index * 0.062) * (1.0 - t**1.47)
            skirt = []
            for k in range(count):
                # Lower whorls droop. Young sprays at the crown turn up.
                u = s.az(k * 2 * pi / count + j * 1.31 + index)
                p = axis(t) + Z * (0.18 * cos(4 * j + k))
                b = size * s.uniform(0.82, 1.19)
                tip = p + u * b + Z * (1.5 * t - 0.86)
                skirt.append(p.lerp(tip, 0.58) - Z * 0.33)
                sprays.append((p, tip, s.left(u) * b * 0.42, (2, 2) if k % 3 == 0 else (1, 0)))
                sprays.append(
                    (p, tip, Z * (0.49 + b * 0.24) + s.left(u) * (0.31 * b), (0, 1) if k % 2 else (1, 2))
                )
            for a, b in s.ring(skirt):
                s.poly([a, b, axis(min(1, t + 0.22))], interior[j % 3])
        for a in (0, pi * 0.5):
            sprays.append((axis(0.89), axis(1) + Z * 0.7, s.az(a) * 0.7, (2, 0)))
        uv = [(0, 0)] * len(s.verts)
        for p, q, u, (x, y) in sprays:
            s.poly([p - u, p + u, q + u, q - u], needles)
            uv.extend(
                [
                    ((x + a) / 3, (y + b) / 3)
                    for a, b in ((0.008, 0.991), (0.991, 0.991), (0.991, 0.008), (0.008, 0.008))
                ]
            )
        ob = s.flush(f"Gum_Spruce_{index}")
        attribute(ob, uv, "Gum", uv=True)
        return prototype(ob)

    return tree
