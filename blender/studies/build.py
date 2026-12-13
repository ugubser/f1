"""Build one standalone 2024 city tour using the Monaco study’s procedural modelling tools."""

from pathlib import Path
from math import sin, cos, pi, radians
from random import Random
import json
import sys
from mathutils.kdtree import KDTree
import bpy
from mathutils import Vector as V, Matrix

root = Path(__file__).resolve().parent
key = sys.argv[-1]
assert key in ("Singapore", "LasVegas", "Miami", "Baku")
night = key in ("Singapore", "LasVegas")
out = root / "output" / key
data = json.loads((out / "land.json").read_text())
rng = Random(1929)
uniform, choice = rng.uniform, rng.choice
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = key + "    •    Grand Prix 2024"
Z = V((0, 0, 1))
X = V((1, 0, 0))
Y = V((0, 1, 0))


def pt(x, s, h=0):
    return V((x, -s, h))


def left(u):
    return V((-u.y, u.x, 0))


def unit(u):
    return V((u.x, u.y, 0)).normalized()


def az(a):
    return X * cos(a) + Y * sin(a)


def ring(p):
    return zip(p, p[1:] + p[:1])


def rgb(h):
    return tuple((n / 255) ** 2.2 for n in bytes.fromhex(h)) + (1,)


def mat(name, h, rough=0.72, metal=0, glow=0, grain=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = rgb(h)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    sh = nodes.get("Principled BSDF")
    for key, val in [
        ("Base Color", rgb(h)),
        ("Roughness", rough),
        ("Metallic", metal),
        ("Emission Color", rgb(h)),
        ("Emission Strength", glow),
    ]:
        sh.inputs[key].default_value = val
    if grain:
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = grain
        noise.inputs["Detail"].default_value = 4
        link(nodes.new("ShaderNodeTexCoord").outputs["Object"], noise.inputs["Vector"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.28 if grain > 1 else 0.5
        bump.inputs["Distance"].default_value = 0.025 if grain > 1 else 0.18
        link(noise.outputs["Fac"], bump.inputs["Height"])
        link(bump.outputs[0], sh.inputs["Normal"])
        ramp = nodes.new("ShaderNodeValToRGB")
        for e, x in zip(ramp.color_ramp.elements, [0.58, 1.33]):
            e.color = tuple(c * x for c in rgb(h)[:3]) + (1,)
        link(noise.outputs["Fac"], ramp.inputs[0])
        link(ramp.outputs[0], sh.inputs["Base Color"])
    return m


white = mat("Porcelain", "faf7ed")
ivory = mat("Ivory limestone", "e3cfb1", grain=3)
plaster = mat("Limewash", "f4e6ce")
stone = mat("Limestone", "bba990", grain=6)
rock = mat("Karst", "827c68", grain=0.42)
ground = mat("Paving", "87847d", grain=3)
cliff = mat("Hillside", "636d43", grain=0.34)
sea = mat("Water", "125671", 0.18, 0.32, grain=0.86)
aqua = mat("Pool", "37c8ce", 0.16, 0.25)
asphalt = mat("Aggregate", "424553", 0.61, grain=27)
rubber = mat("Rubber", "424247", 0.89, grain=27)
red = mat("Vermilion", "dd222d")
blue = mat("Marine", "11243c")
black = mat("Carbon", "17191e")
steel = mat("Galvanised", "a8b2b5", 0.36, 0.55)
chrome = mat("Stainless steel", "e6f1f3", 0.19, 0.82)
bronze = mat("Brass", "ad8652", 0.31, 0.65)
iron = mat("Lacquered iron", "29333a", 0.3, 0.48)
slate = mat("Mansard zinc", "3e4858", 0.52, 0.18)
teal = mat("Verdigris", "518578", 0.4, 0.28)
cedar = mat("Teak", "bc8554")
bark = mat("Pine bark", "674937", grain=4)
lamp = mat("Sodium", "ffe2ac", 0.32, 0, 18)
glasses = [
    mat("Glazing " + str(k), c, 0.17, 0.52)
    for k, c in enumerate(["304250", "526574", "25323d", "648894", "3c4b55", "213449"])
]
glass = glasses[2]
stucco = [
    mat("Render " + str(k), c)
    for k, c in enumerate(["e5ad8b", "dbbd9b", "d7cfc0", "e9c38d", "eccebb", "f1e3d1", "edd6b2", "d99670"])
]
leaf = [
    mat("Foliage " + str(k), c)
    for k, c in enumerate(["294128", "576f31", "7c902a", "39562d", "283e23", "6d8333", "879443"])
]
yellow = mat("Sunflower", "ffbc18")
green = mat("Racing green", "014c40")
azure = mat("Azure", "1377ad")
terracotta = mat("Pantiles", "ac5e43", grain=5)


def group(name):
    global coll
    coll = bpy.data.collections.get(name)
    if not coll:
        coll = bpy.data.collections.new(name)
        scene.collection.children.link(coll)
    print(name, flush=True)


verts = []
faces = []
ids = []
slots = {}


def poly(points, m):
    i = len(verts)
    verts.extend(map(tuple, points))
    faces.append(tuple(range(i, len(verts))))
    ids.append(slots.setdefault(m, len(slots)))


def solid(bottom, top, m, cap=None):
    poly(bottom[::-1], m)
    poly(top, cap or m)
    for (a, b), (c, d) in zip(ring(bottom), ring(top)):
        poly([a, b, d, c], m)


def box(c, w, d, h, m, u=X):
    a = u * (w / 2)
    b = left(u) * (d / 2)
    z = Z * (h / 2)
    r = [c - a - b, c + a - b, c + a + b, c - a + b]
    solid([p - z for p in r], [p + z for p in r], m)


def span(a, b, w, h, m):
    box((a + b) * 0.5, (b - a).length, w, h, m, unit(b - a))


def rod(a, b, r, m, n=7, end=None):
    axis = (b - a).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    ray = [u * cos(i * 2 * pi / n) + v * sin(i * 2 * pi / n) for i in range(n)]
    solid([a + x * r for x in ray], [b + x * (r if end is None else end) for x in ray], m)


def mesh(name, vs, fs, materials, mi):
    geo = bpy.data.meshes.new(name)
    geo.from_pydata(vs, [], fs)
    for m in materials:
        geo.materials.append(m)
    geo.polygons.foreach_set("material_index", mi)
    geo.update()
    ob = bpy.data.objects.new(name, geo)
    coll.objects.link(ob)
    return ob


def flush(name):
    if not verts:
        return
    ob = mesh(name, verts, faces, slots, ids)
    for buffer in (verts, faces, ids, slots):
        buffer.clear()
    return ob


def label(s, p, u, h, m=white):
    f = bpy.data.curves.new(s, "FONT")
    f.body = s
    f.align_x = "CENTER"
    f.align_y = "CENTER"
    f.size = h
    f.extrude = 0.008
    f.resolution_u = 4
    f.materials.append(m)
    ob = bpy.data.objects.new(s, f)
    coll.objects.link(ob)
    ob.location = p
    ob.rotation_euler = Matrix([u, Z, -left(u)]).transposed().to_euler()


def light(name, pos, power, size, col, kind="AREA"):
    lamp_data = bpy.data.lights.new(name, kind)
    lamp_data.energy = power
    lamp_data.color = col
    if kind == "AREA":
        lamp_data.size = size
    if kind == "SUN":
        lamp_data.angle = size
    ob = bpy.data.objects.new(name, lamp_data)
    coll.objects.link(ob)
    ob.location = pos
    return ob


line = [pt(*p) for p in data["line"]]
N = len(line)


def at(i, r=0, h=0):
    k = int(i) % N
    u = unit(line[(k + 2) % N] - line[k - 2])
    return line[k] - left(u) * r + Z * h


def heading(i, s=3):
    return unit(at(i + s) - at(i - s))


def strip(i, j, r, s, h, k, m):
    poly([at(i, r, h), at(i, s, k), at(j, s, k), at(j, r, h)], m)


def facade(a, b, floors, wall, step=3.12, luxury=False, balcony=True):
    u = unit(b - a)
    front = -left(u)
    L = (b - a).length
    count = max(1, round(L / (4.25 if luxury else 3.65)))
    w = L / count
    for f in range(floors):
        p = a + Z * (f * step) + front * 0.08
        span(p + Z * 0.12, p + u * L + Z * 0.12, 1.9 if balcony else 0.43, 0.24, plaster)
        if balcony:
            for z in [0.4, 0.92, 1.07]:
                span(
                    p + front * 0.89 + Z * z,
                    p + u * L + front * 0.89 + Z * z,
                    0.044,
                    0.055,
                    iron if luxury else steel,
                )
        for j in range(count):
            c = p + u * (j + 0.5) * w
            box(c + Z * step * 0.47, w * 0.78, 0.11, step * 0.76, choice(glasses), u)
            box(c + front * 0.09 + Z * step * 0.47, 0.065, 0.09, step * 0.76, plaster, u)
            if balcony:
                box(c + front * 0.43 + u * (w * 0.5) + Z * (step * 0.5), 0.18, 1, step, wall, u)
                for k in range(1, 6 if luxury else 3):
                    box(
                        c + front * 0.89 + u * w * (k / (6 if luxury else 3) - 0.5) + Z * 0.67,
                        0.037,
                        0.045,
                        0.83,
                        iron,
                        u,
                    )
            if luxury:
                for side in (-1, 1):
                    box(
                        c + u * (side * w * 0.41) + Z * step * 0.5 + front * 0.08,
                        0.17,
                        0.27,
                        step * 0.86,
                        plaster,
                        u,
                    )
                box(c + Z * step * 0.88 + front * 0.13, w * 0.91, 0.48, 0.19, plaster, u)
                if rng.random() < 0.3:
                    box(
                        c + Z * step * 0.77 + front * 0.44,
                        w * 0.73,
                        0.88,
                        0.17,
                        choice([white, azure, terracotta]),
                        u,
                    )
                if rng.random() < 0.32:
                    box(c + front * 0.93 + Z * 0.73, w * 0.44, 0.26, 0.22, terracotta, u)
                    box(c + front * 0.93 + Z * 0.9, w * 0.48, 0.3, 0.2, choice(leaf), u)


def block(a, b, depth, floors, wall, step=3.12, luxury=False, foundation=12):
    u = unit(b - a)
    inward = left(u) * depth
    p = [a, b, b + inward, a + inward]
    H = floors * step
    solid([q - Z * foundation for q in p], [q + Z * H for q in p], wall, stone)
    facade(a, b, floors, wall, step, luxury)
    for x, y in [(p[1], p[2]), (p[3], p[0])]:
        facade(x, y, floors, wall, step, False, False)
    for v, w in ring(p):
        span(v + Z * H, w + Z * H, 0.45, 0.87, plaster)
    return p


def cupola(c, r, m):
    prev = None
    for h, x in [(0, 1.1), (0.14, 1.12), (0.22, 1), (0.65, 0.88), (1, 0.62), (1.24, 0.24), (1.45, 0.18)]:
        row = [c + az(i * pi / 12) * r * x + Z * h * r for i in range(24)]
        if prev:
            for k, ((a, b), (e, f)) in enumerate(zip(ring(prev), ring(row))):
                poly([a, b, f, e], m)
                if k % 3 == 0:
                    rod(a, e, 0.049, bronze, 5)
        prev = row
    rod(c + Z * r * 1.4, c + Z * r * 2.15, r * 0.16, bronze, 10, 0.03)


def yacht(x, y, u, L):
    stern = pt(x, y, -0.84)
    v = left(u)
    W = L * uniform(0.177, 0.235)
    hull = choice([white, white, white, blue, slate])

    def q(a, b, z):
        return stern + u * (a * L) + v * (b * W) + Z * z * L / 40

    def outline(a, b, w, h):
        return [
            q(a, -w * 0.43, h),
            q(a + 0.03, -w * 0.5, h),
            q(b - 0.19, -w * 0.5, h),
            q(b - 0.08, -w * 0.33, h),
            q(b, 0, h),
            q(b - 0.08, w * 0.33, h),
            q(b - 0.19, w * 0.5, h),
            q(a + 0.03, w * 0.5, h),
            q(a, w * 0.43, h),
        ]

    rim = outline(0.022, 1, 1, 3.4)
    solid(outline(0.047, 0.94, 0.81, -1.2), rim, hull, cedar)
    for a, b in ring(rim):
        rod(a + Z * 0.57, b + Z * 0.57, 0.037, chrome, 5)
        rod(a, a + Z * 0.57, 0.042, chrome, 4)
    for side in [-1, 1]:
        for j in range(8):
            box(q(0.13 + j * 0.078, 0.477 * side, 2), L * 0.046, 0.18, 0.44, glass, u)
    box(q(0.036, 0, 0.78), 0.115 * L, 0.87 * W, 0.28, cedar, u)
    for j in range(6):
        box(q(0.05 + j * 0.019, 0, 1 + j * 0.42), 0.022 * L, 0.6 * W, 0.33, white, u)
    levels = 3 if L >= 36 else 2
    for j in range(levels):
        h = 3.4 + j * 2.38
        a = 0.19 + j * 0.042
        b = 0.84 - j * 0.092
        w = 0.9 - j * 0.09
        solid(outline(a, b, w, h), outline(a, b, w, h + 0.68), white)
        solid(outline(a, b, w, h + 0.68), outline(a + 0.014, b - 0.028, w * 0.97, h + 2.13), glass)
        solid(outline(a - 0.12, b, w + 0.08, h + 2.13), outline(a - 0.12, b, w + 0.08, h + 2.42), white)
        for side in [-1, 1]:
            for k in range(3):
                rod(
                    q(a + 0.14 * k, w * 0.49 * side, h),
                    q(a + 0.14 * k + 0.043, w * 0.49 * side, h + 2.23),
                    0.108,
                    white,
                    5,
                )
            rod(q(a - 0.09, w * 0.43 * side, h), q(a - 0.09, w * 0.43 * side, h + 2.27), 0.086, chrome, 5)
    z = 3.4 + levels * 2.38
    rod(q(0.43, 0, z), q(0.49, 0, z + 4), 0.28, white, 8, 0.09)
    box(q(0.47, 0, z + 2.5), 1.8, W * 0.54, 0.21, white, u)
    for side in [-1, 1]:
        rod(q(0.49, side * 0.19, z + 2.55), q(0.49, side * 0.19, z + 3.51), 0.55, white, 10, 0.38)
    rod(q(0.49, 0, z + 3), q(0.49, 0, z + 5.3), 0.038, iron)
    rod(q(0.084, 0, 3.39), q(0.04, 0, 6.51), 0.048, chrome)
    poly([q(0.04, 0, 6.5), q(-0.002, 0.051, 6.07), q(0, 0.051, 5.26), q(0.05, 0, 5.61)], choice([red, blue]))


def stands(i, side, rows, length, setback=12):
    u = heading(i)
    v = -left(u) * side
    start = at(i, side * setback)
    for j in range(rows):
        p = start + v * (j * 0.86) + Z * (1.5 + j * 0.49)
        box(p, length, 0.86, 0.58, steel, u)
        box(p + Z * 0.38, length, 0.49, 0.28, azure, u)
        for k in range(int(length / 0.61)):
            if k % 24 < 3 or rng.random() < 0.14:
                continue
            q = p + u * (k * 0.61 - length * 0.5) + Z * 0.8
            box(q, 0.4, 0.36, 0.56, choice([red, black, white, blue, white, azure, stucco[0], ivory]), u)
            box(q + Z * 0.44, 0.22, 0.22, 0.26, choice([cedar, stone, ivory, black]), u)
    for k in range(0, length, 4):
        a = start + u * (k - length * 0.5)
        rod(a - Z, p + u * (k - length * 0.5), 0.18, steel)
        rod(a + v * (rows - 1) * 0.86 - Z * 4, p + u * (k - length * 0.5), 0.14, steel)
    flush("Tribune   •   " + str(i))


def frond(c, u, L, slope):
    v = left(u)

    def point(t):
        return c + u * t * L + Z * L * (slope * t - 0.67 * t * t)

    for i in range(10):
        a = point(i * 0.1)
        b = point(i * 0.1 + 0.1)
        rod(a, b, 0.03, leaf[1], 4)
        for j in (-1, 1):
            for k in range(2):
                p = a.lerp(b, k * 0.5)
                q = p + v * j * (0.09 + 0.53 * sin(pi * (i + 0.5) / 10)) + u * 0.33 - Z * 0.27
                poly([p, p + u * 0.19, q + u * 0.067, q], choice(leaf[1:]))


def palm():
    rod(-Z * 2, Z * 6, 0.29, bark, 9, 0.18)
    for j in range(15):
        rod(Z * (5 + j * 0.11), Z * (5.14 + j * 0.11), 0.24, bark, 8, 0.21)
    for j in range(23):
        frond(Z * (6 + j * 0.021), az(2.4 * j), uniform(2.65, 3.8), 0.16 + j * 0.049)


def tuft(c, r, m):
    low = [c + az(i * pi / 4) * r * uniform(0.68, 1.1) - Z * r * 0.23 for i in range(8)]
    high = [p + Z * r * uniform(0.35, 0.66) for p in low]
    solid(low, high, m)
    for i in range(55):
        u = az(uniform(0, 6.29))
        z = uniform(-0.36, 0.61)
        p = c + u * r * uniform(0.45, 1.2) + Z * r * z
        poly(
            [
                p,
                p + left(u) * r * 0.31 + Z * r * 0.23,
                p + u * r * 0.32 + Z * r * 0.19,
                p - left(u) * r * 0.32,
            ],
            choice([m, m, choice(leaf)]),
        )


def pine():
    rod(-Z * 3, Z * 6, 0.34, bark, 9, 0.16)
    for j in range(12):
        u = az(j * 2.4)
        p = u * uniform(0.5, 3.4) + Z * uniform(6.7, 8.2)
        rod(Z * uniform(2.8, 5.75), p, 0.15, bark, 6, 0.05)
        for k in range(3):
            tuft(p + az(k * 2.1) * 0.83, uniform(1.21, 1.93), choice(leaf[:5]))


def shrub():
    for k in range(6):
        tuft(az(k) * 0.46 + Z * uniform(0.12, 0.78), 0.76, choice(leaf))


def plant(kind, p, scale):
    ob = bpy.data.objects.new(kind.name, kind)
    coll.objects.link(ob)
    ob.location = p
    ob.rotation_euler.z = uniform(0, 6.29)
    ob.scale = (scale, scale, scale * uniform(0.91, 1.23))


def prototype(fn):
    fn()
    ob = flush(fn.__name__)
    geo = ob.data
    bpy.data.objects.remove(ob, do_unlink=True)
    return geo


def aim(ob, p, t):
    ob.location = p
    ob.rotation_quaternion = (t - p).to_track_quat("-Z", "Y")


def camera(frame, name, p, t, lens):
    c = bpy.data.cameras.new(name)
    c.lens = lens
    c.clip_end = 9000
    c.clip_start = 0.08
    c.passepartout_alpha = 1
    ob = bpy.data.objects.new(name, c)
    coll.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    aim(ob, p, t)
    scene.timeline_markers.new(name, frame=frame).camera = ob
    return ob


# Map axes, lighting palette and modular details shared by the four surveys.
sg, lv, mi, ba = [key == v for v in ("Singapore", "LasVegas", "Miami", "Baku")]
tree = KDTree(N)
for i, p in enumerate(line):
    tree.insert((p.x, p.y, 0), i)
tree.balance()


def nearest(p):
    return tree.find((p.x, p.y, 0))[1:]


def neon(name, col, power=2.4):
    return mat(name, col, 0.32, 0.1, power if night else 0.08)


pearl = neon("Pearl", "fbf5df")
gold = neon("Champagne", "ffae53", 3.1)
pink = neon("Magenta", "ff1377", 3.3)
ice = neon("Ice", "7bdcff", 3.6)
indigo = neon("Indigo", "615dff", 3.5)
hot = neon("Coral", "ff3725", 3.8)
tube = neon("Fluorescent", "d8eaff", 10)
rooms = [
    neon("Suite " + str(i), c, f)
    for i, (c, f) in enumerate(
        [("ffe4b7", 0.59), ("ffd088", 0.88), ("d4f0ff", 0.71), ("9ac1e2", 0.37), ("eff6ff", 1.36)]
    )
]
nightglass = mat("Midnight glass", "15243c", 0.22, 0.48)
sage = mat("Lawn", "678342", grain=0.5)
mint = mat("Aqua blue", "16c3c6")
coral = mat("Coral paint", "e84662")
sand = mat("Beach", "e5cea4", grain=9)
skyblue = mat("Pool blue", "2087d3")
navy = mat("Midnight blue", "172041")
meshblack = mat("Anthracite", "373944", 0.43, 0.54)
violet = mat("Orchid", "8020ab")


def panel(a, b, h, m):
    poly([a, b, b + Z * h, a + Z * h], m)


def arch(a, b, height, r, m):
    c = (a + b) * 0.5
    path = [c + (a - c) * cos(pi * j / 20) + Z * height * sin(pi * j / 20) for j in range(21)]
    for x, y in zip(path, path[1:]):
        rod(x, y, r, m)


def ellipse(c, rx, ry, m, n=72, u=X):
    poly([c + u * rx * cos(i * pi * 2 / n) + left(u) * ry * sin(i * pi * 2 / n) for i in range(n)], m)


def screen(c, u, w, h, s, m, face=black, size=None):
    box(c, w, 0.8, h, face, u)
    label(s, c - left(u) * 0.44, u, size or min(h * 0.91, w / (len(s) * 0.82)), m)
    for j in (-1, 1):
        box(c + Z * j * (h * 0.5), w, 0.93, 0.14, m, u)


def bridge(a, b, w, h):
    u = unit(b - a)
    v = left(u)
    a += Z * h
    b += Z * h
    span(a, b, w, 2.2, ground)
    for s in [-1, 1]:
        c = a + v * (s * w / 2)
        d = b + v * (s * w / 2)
        span(c, d, 1.2, 3.55, stone)
        span(c + Z * 1.8, d + Z * 1.8, 0.2, 0.19, gold if night else white)
        span(c - Z * 1.85, d - Z * 1.85, 1, 1.25, concrete)
    for k in range(0, int((a - b).length), 43):
        p = a + u * k
        if nearest(p)[1] > 17:
            rod(p - Z * (h + 4), p - Z, 1.49, concrete, 12)
            for s in [-1, 1]:
                rod(p - Z * 8, p + v * (s * w * 0.38) - Z, 1.03, stone)
        q = p + v * w * 0.45 + Z
        rod(q, q + Z * 6, 0.112, steel)
        span(q + Z * 6, q + Z * 6 - v * 3, 0.23, 0.21, pearl)


def wheel(c, r, u, n, rim):
    v = left(u)

    def q(a, d=0, f=1):
        return c + u * (cos(a) * r * f) + Z * (sin(a) * r * f) + v * d

    for j in [-1, 1]:
        for k in [-1, 1]:
            rod(c + v * j * 3, c + v * j * 17 + u * k * 22 - Z * (c.z + 1), 1.25, plaster, 10, 2.42)
    rod(c - v * 10, c + v * 10, r * 0.064, steel, 24)
    if native:
        flush("Observation wheel base")
    for k in range(n * 3):
        a = k * 2 * pi / (n * 3)
        b = (k + 1) * 2 * pi / (n * 3)
        for j in [-1, 1]:
            rod(q(a, j * 2), q(b, j * 2), 0.51, rim)
            rod(q(a, j * 2), q(b, 0, 0.957), 0.28, white)
            if k % 2 == 0:
                rod(c + v * j * 6.5, q(a, j * 2), 0.069, steel, 4)
        rod(q(a, 0, 0.957), q(b, 0, 0.957), 0.31, steel)
        if k % 3 == 0:
            if native:
                flush("WheelRim")
            p = q(a)
            rod(p - v * 5, p + v * 5, 2.13, glass, 12)
            for j in (-4.8, -2.5, 0, 2.5, 4.8):
                rod(p + v * j, p + v * (j + 0.25), 2.23, rim if abs(j) > 4 else white, 12)
            box(p - Z * 1.58, 3.24, 10, 0.38, pearl, u)
            if native:
                flush("WheelPod")
    if native:
        flush("WheelRim")


def windows(a, b, H, floor=3.6, stripe=None):
    u = unit(b - a)
    v = -left(u)
    L = (a - b).length
    if L < 3:
        return
    floors = max(1, round(H / floor))
    count = max(1, round(L / 4.4))
    for k in range(floors):
        start = a + v * 0.13 + Z * ((k + 0.22) * H / floors)
        if night:
            panel(start, start + u * L, H / floors * 0.64, nightglass)
            for j in range(count):
                if rng.random() > 0.34:
                    continue
                p = start + u * ((j + 0.08) * L / count) + v * 0.04
                panel(p, p + u * (0.74 * L / count), H / floors * 0.55, choice(rooms))
        else:
            panel(start, start + u * L, H / floors * 0.64, choice(glasses))
        if stripe and k % 5 == 0:
            span(start - Z * 0.5, start + u * L - Z * 0.5, 0.19, 0.22, stripe)
    if not night or stripe:
        for j in range(count):
            p = a + u * (j * L / count) + v * 0.19
            box(p + Z * H / 2, 0.23, 0.17, H, plaster if not night else steel, u)


def tower(c, w, d, h, wall, u=X, trim=None):
    corners = [c + u * (s * w / 2) + left(u) * (t * d / 2) for s, t in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    box(c + Z * (h * 0.5 - 2.5), w, d, h + 5, wall, u)
    for a, b in ring(corners):
        windows(a, b, h, stripe=trim)
        if trim:
            rod(a, a + Z * h, 0.39, trim, 5)
    box(c + Z * h, w + 0.9, d + 0.9, 1.3, trim or plaster, u)
    box(c + Z * (h + 2), w * 0.72, d * 0.68, 3.4, wall, u)


native_dir = Path(sys.argv[-2]) if sys.argv[-3:-2] == ["--native-base"] else None
native = native_dir is not None
if native:
    sys.path[:0] = [str(root), str(root.parent)]
    import vegas, circuit, native as infrastructure
    site = sys.modules[__name__]
    pit, pit_tree = vegas.lane(site) if lv else infrastructure.service_lane(site, infrastructure.CONTROLS[key])
    if ba:
        infrastructure.highland(data["ground"])
    scene["venue"] = "vegas" if lv else key.lower()
    survey = json.loads((out / "survey.json").read_text())
    scene["offset"] = survey["offset"]
    scene["fit"] = survey["fit"]


def pit_open(i, side):
    if not native:
        return False
    if lv:
        return side < 0 and (5920 < i < 5985 or 247 < i < 390)
    p = at(i, side * (width(i) + 0.34))
    return pit_tree.find((p.x, p.y, 0))[2] < (3.5 if ba else 5.5)


group("01   /   Terrain and streets")
concrete = mat("Precast concrete", "a4a098", grain=3)
paving = mat("Tarmac", "686974", grain=8)
mesh(
    "Landform",
    [(x, -y, h) for x, y, h in data["ground"]],
    data["faces"],
    [ground if not mi else sage, paving if lv else sage, ground if lv else cliff],
    data["field"],
)
if not lv:
    box(pt(0, 0, -1.04), 14500, 14500, 0.2, sea)
    if native:
        flush("Open water")
for width, points in data["roads"]:
    for a, b in zip(points, points[1:]):
        if min(a[3], b[3]) < 14 or min(a[2], b[2]) < -1:
            continue
        p, q = pt(*a[:3]) + Z * 0.08, pt(*b[:3]) + Z * 0.08
        v = left(unit(q - p)) * width / 2
        poly([p - v, q - v, q + v, p + v], paving)
flush("Neighbourhood streets")
group("02   /   Circuit")


# Reduce the width in the medieval section and on the two adjacent straights in Baku.
def width(i):
    if ba:
        return 4.04 + 2.25 * max(
            0, min(1, (min(abs(i - 2765) - 85, abs(i - 2280) - 192, abs(i - 4828) - 196)) / 46)
        )
    if sg:
        return 6.24
    return 7.36 if lv else 7.08


turns = {
    "Singapore": [375, 438, 516, 906, 1737, 1941, 2135, 2562, 2617, 2702, 2787, 2972, 3505, 4235, 4317, 4597],
    "LasVegas": [240, 481, 587, 1518, 1981, 2039, 2172, 3149, 5109, 5215],
    "Miami": [350, 449, 544, 1129, 1244, 1357, 1527, 1593, 3065, 3165, 3298, 3369, 3487, 4816, 4962],
    "Baku": [275, 605, 1476, 1700, 2037, 2092, 2485, 2689, 2843, 3245, 3692, 4050, 4633],
}[key]
colors = (
    [blue, green, navy, red, yellow]
    if sg
    else [black, violet, blue, black, navy]
    if lv
    else [navy, mint, green, blue, coral]
    if mi
    else [navy, red, blue, green, black]
)


def markings(i, j, side, offset, span_width, level, m):
    r, s = (width(x) * side + offset for x in (i, j))
    poly([at(i, r, level), at(i, r + span_width, level), at(j, s + span_width, level), at(j, s, level)], m)


for i in range(N):
    j = i + 1
    w = width(i)
    strip(i, j, -w - 0.12, w + 0.12, 0, 0, asphalt)
    corner = min(turns, key=lambda a: abs(i - a))
    turn = 1 if heading(corner - 18).cross(heading(corner + 18)).z < 0 else -1
    for side in (-1, 1):
        markings(i, j, side, -side * 0.73, side * 0.15, 0.018, white)
        if abs(i - corner) < 25 and side == turn:
            markings(
                i, j, side, -side * 1.48, side * 1.44, 0.044, white if i % 4 < 2 else (coral if mi else red)
            )
        elif mi or (lv and 1600 < i < 2470):
            markings(i, j, side, -side * 0.52, side * 0.52, 0.022, mint if mi else pink)
        if mi and (330 < i < 1640 or 3000 < i < 3500 or 4700 < i < 5050):
            for band, m in enumerate([skyblue, mint, coral]):
                strip(i, j, side * (w + 3 * band), side * (w + 3 * band + 3), -0.03, -0.03, m)
        strip(i, j, side * w, side * w, 0, -5, concrete)
    if not mi:
        if i % 10 < 5:
            strip(i, j, -0.06, 0.06, 0.018, 0.018, white)
        if lv or (sg and 3600 < i < 4300):
            for r in [-3.51, 3.51]:
                if i % 10 < 4:
                    strip(i, j, r, r + 0.12, 0.021, 0.021, white)
        if lv and 1400 < i < 1900:
            for r in [-0.19, 0.19]:
                strip(i, j, r, r + 0.12, 0.026, 0.026, yellow)
    if i % 600 == 599:
        flush("Road   •   " + str(j))
for t in turns:
    for k in range(9):
        offset = uniform(-1.9, 1.9)
        for i in range(t - 43, t + 16):
            r = offset + 0.68 * sin((i - t) * 0.046)
            strip(i, i + 1, r, r + 0.085, 0.004 + 0.001 * k, 0.004 + 0.001 * k, rubber)
for i in range(20):
    r = (-1) ** i * 2.7
    s = -11 - i * 9
    strip(s, s + 1, r - 1.23, r + 1.23, 0.03, 0.03, white)
    for j in (-1, 1):
        strip(s - 2, s, r + j * 1.19, r + j * 1.29, 0.033, 0.033, white)
for r in range(-12, 12):
    for i in [0, 1]:
        box(
            at(0, r * 0.5 + 0.25, 0.035) + heading(0) * (0.5 * i),
            0.5,
            0.5,
            0.015,
            white if (i + r) % 2 else black,
            heading(0),
        )
flush("Grid and tyre marks")
group("03   /   Race barriers and fencing")
caption = {
    "Singapore": "S I N G A P O R E",
    "LasVegas": "L A S   V E G A S",
    "Miami": "M I A M I",
    "Baku": "B A K U",
}[key]


def barrier(i):
    if lv and 1690 < i < 2250:
        return coral if i < 2020 else skyblue
    if ba and 2610 < i < 2870:
        return red
    return colors[(i // 127) % len(colors)]


for i in range(0, N, 2):
    j = i + 2
    for side in [-1, 1]:
        if pit_open(i, side):
            continue
        a = at(i, side * width(i))
        b = at(j, side * width(j))
        u = unit(b - a)
        c = at(i, side * (width(i) + 0.34))
        panel(a - Z * 0.34, b - Z * 0.34, 1.53, barrier(i))
        span(a + Z * 1.2, b + Z * 1.2, 0.34, 0.085, steel)
        rod(c, c + Z * 3.85, 0.061, steel, 5)
        rod(c + Z * 3.85, c + Z * 4.41 + left(u) * side * 0.58, 0.053, steel, 5)
        if i % 4 == 0:
            q = at(i + 4, side * (width(i + 4) + 0.34))
            for z in [1.52, 2.47, 3.8, 4.4]:
                k = Z * z + (left(u) * side * 0.58 if z > 4 else V())
                rod(c + k, q + k, 0.022, steel, 4)
            for k in range(1, 1 if native else 12):
                p = c.lerp(q, k / 12)
                panel(p + Z * 1.18, p + u * 0.015 + Z * 1.18, 2.65, iron)
        if i % 16 == 0 and (at(i + 3) + at(i - 3) - 2 * at(i)).length < 0.24:
            label(
                caption,
                at(i, side * (width(i) - 0.21), 0.61),
                heading(i) * -side,
                0.55,
                white if barrier(i) != yellow else red,
            )
    if i % 480 == 478:
        flush("Wall and mesh   •   " + str(i))
flush("Wall and mesh")
if native:
    circuit.catch_fence(site, lambda i: width(i) + 0.34, pit_open, (1.18, 3.85, 4.41, 0.58))
for i in [44] + [t - 86 for t in turns if t > 320 and t % 3 != 2]:
    u = heading(i)
    for s in [-1, 1]:
        if native and not lv and pit_open(i, s):
            continue
        box(at(i, s * (width(i) + 1.12), 3.17), 0.85, 0.76, 6.84, steel, u)
    screen(at(i, 0, 6.85), -left(u), width(i) * 2 + 3.6, 1.82, caption, pearl, barrier(i), 1.02)
flush("Gantry signage")
group("04   /   Lighting")
if night:
    for i in range(0, N, 24):
        u = heading(i)
        for s in [-1, 1]:
            if pit_open(i, s):
                continue
            p = at(i, s * (width(i) + 0.92), -0.34)
            rod(p, p + Z * 10, 0.148, steel, 7, 0.083)
            q = at(i, s * (width(i) - 1.5), 9.43)
            rod(p + Z * 9.93, q, 0.108, iron, 6)
            box(q, 3.8, 1.25, 0.29, steel, u)
            for k in [-0.38, 0, 0.38]:
                box(q - Z * 0.17 + left(u) * k, 3.64, 0.2, 0.085, tube, u)
        if i % 48 == 0:
            a, b = at(i, -8.8, 9.87), at(i, 8.8, 9.87)
            for z in [0, 0.67]:
                rod(a + Z * z, b + Z * z, 0.055, steel, 5)
            for j in range(20):
                rod(
                    a.lerp(b, j / 20) + Z * (j % 2) * 0.67,
                    a.lerp(b, (j + 1) / 20) + Z * ((j + 1) % 2) * 0.67,
                    0.044,
                    steel,
                    4,
                )
        light("Circuit luminaire", at(i, 0, 8.95), 3300, 11, (0.83, 0.89, 1))
    flush("Twin floodlights and steel trusses")
else:
    for i in range(0, N, 34):
        s = 1 if i % 68 == 0 else -1
        if pit_open(i, s):
            continue
        p = at(i, s * (width(i) + 1.76), -0.65)
        rod(p, p + Z * 7, 0.103, iron, 7, 0.06)
        q = p + Z * 7 + left(heading(i)) * s * 2.2
        rod(p + Z * 6.79, q, 0.06, steel)
        box(q, 0.52, 1.24, 0.18, iron, heading(i))
    flush("Street lighting")

group("05   /   City blocks")
for idx, base, H, d, points in data["houses"]:
    p = [pt(x, y, base) for x, y in points]
    c = sum(p, V()) / len(p)
    if sg and (idx in [6, 14, 19, 23, 37, 52, 68, 82, 85, 185] or (c - pt(-1238, 614)).length < 65):
        continue
    if ba and (
        (-1510 < c.x < -1310 and 380 < -c.y < 507) or idx in [144, 173] or (c - pt(50, -161)).length < 64
    ):
        continue
    if lv and (idx in [24, 69] or (c - pt(-626, -856)).length < 74):
        continue
    if mi and (c - pt(-145, 119)).length < 182:
        continue
    wall = choice(stucco) if not night else choice([stone, slate, glass, ground, plaster])
    if ba:
        H = max(H, choice([9, 11, 14, 17]))
    H = max(H, 4)
    solid([v - Z * 9 for v in p], [v + Z * H for v in p], wall, choice([ground, concrete, stone, slate]))
    box(c + Z * (H + 0.72), 5, 4, 1.52, concrete)
    for a, b in ring(p):
        L = (b - a).length
        if L < 4:
            continue
        u = unit(b - a)
        if d < 140 or H > 54:
            span(
                a + Z * H,
                b + Z * H,
                0.52,
                0.72,
                choice([gold, pearl, steel]) if night and H > 40 else plaster,
            )
        if ba and d < 39 and L > 7 and (at(nearest(a)[0]) - a).dot(-left(u)) > 0:
            facade(a, b, max(2, round(H / 3.55)), wall, H / max(2, round(H / 3.55)), False, H > 11)
        elif d < 110 or H > 22:
            windows(a, b, H, 4.1 if night else 3.6)
        elif L > 8:
            panel(a - left(u) * 0.1 + Z * (H * 0.38), b - left(u) * 0.1 + Z * (H * 0.38), 1.43, glass)
    if len(verts) > 125000:
        flush("District   •   " + str(idx))
flush("Districts")
group("06   /   Planted streets")
Palm, Pine, Shrub = map(prototype, [palm, pine, shrub])
for x, y, h in data["trees"]:
    plant(Pine if ba or sg else Palm, pt(x, y, h), uniform(0.68, 1.52))


def avenues(intervals):
    for i, j, side, step, species in intervals:
        for d in range(i, j, step):
            p = at(d, side, -0.23)
            if nearest(p)[1] < 11:
                continue
            plant(species, p, uniform(0.83, 1.44))
            plant(Shrub, p, uniform(0.62, 1.45))


group("07   /   Paddock and spectators")
side = infrastructure.GARAGES[key][0] if native else (-1 if sg else 1)
for t in [] if native else [-108, -65, -22, 21, 64, 107]:
    a, b = at(t + 21, side * 19), at(t - 21, side * 19)
    if side < 0:
        a, b = b, a
    a.z = b.z = min(a.z, b.z) - 0.22
    block(a, b, 12, 3 if lv else 2, white, 4.23)
    box(at(t, side * 22, 13.25 if lv else 8.8), 43, 20, 0.72, plaster, heading(t))
    for j in range(-18, 21, 6):
        box(at(t + j, side * 18.83, 1.85), 5.55, 0.36, 3.68, choice([blue, black, red, glass]), heading(t))
    if night:
        box(at(t, side * 17.17, 12.88 if lv else 8.44), 43, 0.39, 0.37, pink if lv else ice, heading(t))
flush("Pit garages")
for i in [-94, -46, 2, 50, 98]:
    stands(i, -side, 12, 46)

if ba:
    group("08   /   İçərişəhər")
    masonry = [
        mat("Absheron limestone " + str(i), c, grain=4)
        for i, c in enumerate(["c2a57e", "b9a080", "c4ae91", "d5bc99", "c7b394", "b49a77"])
    ]

    def bastion(c, r, h):
        rod(c - Z * 6, c + Z * h, r, stone, 36)
        for k in range(int(h / 0.52)):
            for j in range(30):
                a = (j + 0.5 * (k % 2)) * pi / 15
                b = a + pi / 15 - 0.005
                panel(
                    c + az(a) * (r + 0.086) + Z * (k * 0.52),
                    c + az(b) * (r + 0.086) + Z * (k * 0.52),
                    0.49,
                    choice(masonry),
                )
        for j in range(24):
            u = az(j * pi / 12)
            box(c + u * r + Z * (h - 0.45), 0.46, 0.77, 1.01, ivory, left(u))
            if j % 2 == 0:
                box(c + u * r + Z * (h + 1.06), r * 0.24, 1.02, 1.73, choice(masonry), left(u))
            if j % 3 == 1:
                box(c + u * (r + 0.13) + Z * (h - 3.2), 0.26, 0.17, 1.34, black, left(u))
        rod(c + Z * h, c + Z * (h + 0.38), r + 0.54, ivory, 36)

    def curtain(a, b, h):
        u = unit(b - a)
        length = (a - b).length
        box((a + b) * 0.5 + Z * (h / 2 - 2), length + 1, 2.8, h + 4, stone, u)
        for k in range(int(h / 0.57)):
            for j in range(int(length / 1.46)):
                p = a + u * (j + 0.5 + 0.48 * (k % 2)) * 1.46 + Z * (k + 0.5) * 0.57
                box(p, 1.425, 2.9, 0.533, choice(masonry), u)
        for j in range(int(length / 2.49)):
            box(a + u * (j + 0.5) * 2.49 + Z * (h + 0.67), 1.21, 2.35, 1.47, choice(masonry), u)

    for i, j in [
        (2600, 2652),
        (2652, 2677),
        (2698, 2720),
        (2720, 2757),
        (2757, 2787),
        (2787, 2808),
        (2808, 2834),
        (2860, 2920),
    ]:
        a, b = at(i, -8.3), at(j, -8.3)
        a.z = b.z = min(a.z, b.z) - 1
        curtain(a, b, 12.6)
    for i in [2622, 2706, 2741, 2783, 2821, 2884]:
        bastion(at(i, -12, -1), 6.56, 16 if i != 2706 else 20.3)
    for i, j in [(2610, 2657), (2708, 2742), (2743, 2779), (2865, 2900)]:
        a, b = at(j, 8.65), at(i, 8.65)
        a.z = b.z = min(a.z, b.z)
        block(a, b, 12, 4, choice([ivory, plaster, stucco[2]]), 3.75, True)
    for i in range(2708, 2791, 9):
        a = at(i, 6.38, 3.91)
        rod(a, a + Z * 2.69, 0.058, iron)
        rod(a + Z * 2.69, a + Z * 3.23, 0.18, ivory, 6, 0.28)
        rod(a + Z * 3.23, a + Z * 3.54, 0.32, iron, 6, 0.035)
    flush("Fortress climb   •   towers, battlements and balconies")
    # Maiden Tower. The projecting buttress faces the seafront.
    c = pt(-1359, 727, 0)
    rod(c - Z * 5, c + Z * 29, 9.44, stone, 44, 8.38)
    for k in range(29):
        z = 14 + k * 0.51
        rod(c + Z * z, c + Z * (z + 0.3), 9.29 - k * 0.025, ivory, 44)
    for z in (5, 10, 15, 20, 25):
        box(c + X * (9.58 - z * 0.034) + Z * z, 0.56, 1.16, 2.19, iron)
    box(c + pt(7, 7, 13), 17, 5.4, 29, stone, az(-0.8))
    rod(c + Z * 29, c + Z * 30, 8.47, ivory, 36)
    flush("Qız Qalası")
    group("09   /   Baku waterfront")
    # Palace arcade facing the boulevard.
    c = pt(5 if native else 19, -173, 1)
    u = az(0.41)
    for t in [-64, 0, 64]:
        p = c + u * t
        block(p - u * 31, p + u * 31, 39, 7, ivory, 4.68, True)
        for k in range(-3, 4):
            q = p + u * (k * 8.8) - left(u) * 1.89
            arch(q - u * 4 + Z * 8, q + u * 4 + Z * 8, 5, 0.47, plaster)
            box(q - u * 4 + Z * 3.65, 1.12, 1.4, 9, plaster, u)
        for s in [-1, 1]:
            q = p + u * s * 26
            box(q + Z * 35, 9, 9, 6, plaster, u)
            rod(q + Z * 38, q + Z * 44, 2.8, ivory, 8, 0.3)
    flush("Government House   •   arched frontage")
    # Three curved, tapering glass towers on the ridge.
    for j, (x, y, h, theta) in enumerate(
        [(-2302, 1320, 182, 0.64), (-2250, 1405, 165, 2.9), (-2358, 1427, 151, 4.6)]
    ):
        u = az(theta)
        v = left(u)

        def arc_ring(t):
            q = pt(x, y, 45 + h * t) + u * (50 * t**3)
            return [
                q + (u * 42 * cos(k * pi / 14) + v * 22 * sin(k * pi / 14)) * max(0.045, (1 - t**3) ** 0.55)
                for k in range(28)
            ]

        for k in range(44):
            a, b = arc_ring(k / 44), arc_ring((k + 1) / 44)
            for m in range(28):
                poly([a[m - 1], a[m], b[m], b[m - 1]], glasses[3])
                rod(a[m - 1], a[m], 0.16, chrome, 4)
                if m % 2 == 0:
                    rod(a[m], b[m], 0.14, steel, 4)
        rod(pt(x, y, -5), pt(x, y, 45), 23, glass, 20)
    flush("Flame Towers")
    for i in [800, 975, 1160, 1515, 1780, 2150, 3560, 3820, 4100, 4350]:
        a, b = at(i - 24, -19), at(i + 24, -19)
        if min(nearest(a)[1], nearest(b)[1]) < 15:
            continue
        a.z = b.z = min(a.z, b.z)
        block(a, b, 11, choice([4, 5, 6]), ivory, 3.84, True)
        if i in [3820, 4100]:
            cupola(a + Z * 23, 5.7, teal)
    flush("Boulevard façades")
    avenues(
        [
            (450, 1450, 12, 23, Pine),
            (1600, 2390, -12, 20, Pine),
            (2970, 3790, 13, 13, Pine),
            (3930, 5780, 13, 11, Pine),
            (4660, 5670, -15, 21, Pine),
        ]
    )
    for i in [152, 202, 4980, 5040, 5520]:
        stands(i, 1, 9, 42)
    views = [
        ("Castle climb", at(2698, 1, 6.3), at(2737, -1, 6.37), 25),
        ("Fortress at street level", at(2712, 0.53, 1.5), at(2734, 0, 2.24), 19),
        ("Maiden Tower", pt(-1268, 785, 41), pt(-1356, 726, 13), 36),
        ("Seafront", pt(180, 87, 84), pt(-6, -136, 13), 31),
        ("Old Town", pt(-1100, 335, 194), pt(-1500, 555, 20), 33),
        ("Caspian shore", pt(121, 1890, 1465), pt(-890, 341, 0), 29),
    ]
    markers = [
        (275, "Government House"),
        (2485, "Old Town"),
        (2689, "Castle climb"),
        (3245, "Crest"),
        (4050, "Turn 16"),
        (4520, "Maiden Tower"),
        (5200, "Boulevard"),
    ]
    group("10   /   Promenade and plazas")
    c = pt(-1359, 727, 0.23)
    ellipse(c, 48, 39, stone)
    for j in range(9):
        a = az(j * 0.698)
        p = c + a * 30
        if nearest(p)[1] > 15:
            plant(Pine, p, uniform(0.92, 1.3))
            rod(p - Z * 4, p + Z * 0.51, 3, ivory, 24)
            plant(Shrub, p + Z * 0.47, 2.1)
    for i in range(4200, 5940, 11):
        for side in [26, 42, 61]:
            p = at(i, side, 0)
            if nearest(p)[1] > 19:
                plant(Pine, p, uniform(0.87, 1.58))
    for j in range(16):
        p = pt(-47 + j * 9, -91 - 3.9 * j, 0.27)
        plant(Pine, p, uniform(0.83, 1.12))
    for i in range(2100, 2473, 3):
        if i % 15 == 0:
            box(at(i, 0, 0.028), 0.45, 3, 0.019, white, heading(i))
    for i in range(2600, 3300, 27):
        p = at(i, -42, -1)
        if nearest(p)[1] > 31:
            plant(Pine, p, 1.3)
    flush("Tower square")

if mi:
    group("08   /   Miami Gardens stadium")
    c = pt(-147, 131, 0)
    u = unit(pt(249, 153))
    v = left(u)

    def stadium(x, y, z=0, origin=c, east=u, north=v):
        return origin + east * x + north * y + Z * z

    def shape(w, d, z):
        return [
            stadium(x * w, y * d, z)
            for x, y in [
                (-0.78, -1),
                (0.78, -1),
                (1, -0.74),
                (1, 0.74),
                (0.78, 1),
                (-0.78, 1),
                (-1, 0.74),
                (-1, -0.74),
            ]
        ]

    box(c, 141, 79, 1.15, sage, u)
    for i in range(-5, 6):
        box(stadium(i * 10, 0, 0.6), 0.26, 64, 0.05, white, u)
    for i in range(35):
        a = shape(68 + i * 1.23, 38 + i * 1.76, i * 1.15 + 1)
        b = shape(69.24 + i * 1.23, 39.77 + i * 1.76, i * 1.15 + 1.06)
        for (x, y), (p, q) in zip(ring(a), ring(b)):
            poly([x, y, q, p], choice([teal, mint, azure]) if i % 12 else white)
            panel(p, q, 1.1, teal)
    for a, b in ring(shape(114, 104, 0)):
        length = (a - b).length
        t = unit(b - a)
        for z in [4, 11, 19, 27, 35, 42]:
            span(a + Z * z, b + Z * z, 5, 1, white)
            span(a + Z * (z + 2), b + Z * (z + 2), 2.5, 3, glass)
        for j in range(int(length / 6)):
            p = a + t * j * 6
            box(p + Z * 21, 1.38, 6, 44, plaster, t)
    for s in [-1, 1]:
        box(stadium(0, s * 91, 57), 265, 51, 1.8, white, u)
        box(stadium(s * 110, 0, 57), 45, 131, 1.8, white, u)
        screen(stadium(0, s * 109, 36), u * (-s), 56, 7, "M I A M I    G A R D E N S", white, teal)
        for j in range(-11, 12):
            span(stadium(11 * j, 65 * s, 56), stadium(11 * j, 116 * s, 56), 0.51, 2, steel)
        for t in [-1, 1]:
            p = stadium(t * 104, s * 94)
            rod(p, p + Z * 99, 2.12, white, 12, 0.83)
            for k in range(8):
                a = k * pi / 4
                q = p + Z * 58 + u * (32 * cos(a)) + v * (26 * sin(a))
                rod(p + Z * 95, q, 0.17, chrome, 5)
            box(p + Z * 24, 6.4, 6.4, 48, concrete, u)
    for k in range(14):
        j = k * 2 * pi / 14
        p = stadium(95 * cos(j), 80 * sin(j), 57)
        rod(p, p + Z * 0.72, 0.82, white)
    flush("Hard Rock Stadium   •   canopy, masts and seating bowl")
    group("09   /   Yacht club")
    # Painted water surrounds the dry-docked boats at the western loop.
    c = pt(-631, 266, 0.53)
    ellipse(c, 81, 51, mint, 96)
    for k in range(12):
        a = (k - 5.5) * 0.26
        yacht(-627 - 48 * cos(a), 266 + 23 * sin(a), az(pi + a), uniform(23, 31))
    box(pt(-604, 266, 0.49), 82, 34, 0.75, sand)
    for i in range(6):
        for j in range(3):
            p = pt(-635 + i * 11, 254 + j * 12, 1)
            rod(p, p + Z * 3, 0.083, steel)
            rod(p + Z * 3, p + Z * 4.25, 3.7, white if i % 2 else mint, 10, 0.01)
            box(p - X * 2, 0.8, 2.51, 0.35, plaster)
            box(p + X * 2, 0.8, 2.51, 0.35, plaster)
    flush("Marina   •   dry dock and cabanas")
    group("10   /   Beach Club and freeway")

    # Original dark palm silhouettes painted on the large aqua runoffs.
    def palm_paint(p, r):
        for i in range(10):
            d = az(i * pi / 5)
            lateral = left(d)
            for j in range(12):
                q = p + d * (r * j / 12) + lateral * (r * 0.21 * (j / 12) ** 2) + Z * 0.017
                for k in [-1, 1]:
                    poly(
                        [
                            q,
                            q + d * (0.095 * r),
                            q + d * (0.19 * r) + lateral * k * 0.11 * r * sin(pi * j / 12),
                        ],
                        teal,
                    )

    for j in [1100, 1190, 1340, 1480, 1550, 1650]:
        s = 1 if j < 1200 else -1
        p = at(j, s * 30, -0.17)
        ellipse(p, 24, 21, mint)
        palm_paint(p, 18)
    for i in [1100, 1160, 1210, 1390, 1440, 1520, 1580, 1640, 3110, 3450, 4840]:
        stands(i, 1 if i not in [1100, 1160, 1210] else -1, 12, 39)
    for a, b in [((568, -420), (635, -77)), ((635, -77), (768, 170)), ((768, 170), (895, 414))]:
        bridge(pt(*a), pt(*b), 31, 12.4)
    bridge(pt(805, -123), pt(562, 194), 14, 16.7)
    for i in [647, 911, 1300, 2425, 2934, 4390, 5020]:
        for k in range(7):
            p = at(i + 10 * k, -23 if i != 2425 else 24, -0.25)
            if nearest(p)[1] < 17:
                continue
            box(p, 9.5, 9.5, 6.1, plaster, heading(i))
            rod(p + Z * 3, p + Z * 6.65, 7.18, white, 4, 0.42)
    avenues(
        [
            (740, 1190, 18, 15, Palm),
            (1360, 1780, -18, 13, Palm),
            (1820, 2530, 20, 12, Palm),
            (2510, 3080, -17, 14, Palm),
            (3690, 4730, -16, 11, Pine),
            (4930, 5220, 19, 14, Palm),
        ]
    )
    flush("Flyovers and hospitality villages")
    views = [
        ("Stadium", pt(-530, 367, 222), pt(-134, 133, 26), 37),
        ("Yacht Club", pt(-806, 303, 76), pt(-640, 264, 9), 30),
        ("Miami Gardens", pt(207, -76, 117), pt(-137, 131, 18), 33),
        ("Underpasses", at(3300, 0.2, 2.1), at(3329, 0, 3.7), 20),
        ("Marina bend", at(1490, 0, 3.2), at(1523, -2, 3.5), 23),
        ("Autodrome", pt(140, 1340, 975), pt(-14, 116, 1), 29),
    ]
    markers = [
        (350, "Turn 1"),
        (1200, "Esses"),
        (1527, "Marina"),
        (3065, "Beach"),
        (3369, "Chicane"),
        (4816, "Hairpin"),
        (5150, "Stadium"),
    ]
    # Concourse, hospitality suites, car parks and access lanes around the bowl.
    c = pt(-147, 131, 0)
    box(stadium(0, 0, -0.52), 303, 261, 1.28, paving, u)
    for s in [-1, 1]:
        for j in range(-5, 6):
            p = stadium(22 * j, 121 * s, 0.16)
            if nearest(p)[1] < 20:
                continue
            plant(Palm, p, 1.4)
            box(p + v * (4 * s), 19, 5, 0.2, sage, u)
            for k in [-1, 1]:
                q = p + u * k * 7 + v * (4 * s)
                rod(q, q + Z * 6, 0.09, iron)
                box(q + Z * 6, 1.1, 0.54, 0.13, white)
        for j in [-1, 1]:
            p = stadium(111 * j, 87 * s, 0)
            rod(p, p + Z * 41, 13, concrete, 24)
            for z in range(5, 42, 5):
                rod(p + Z * z, p + Z * (z + 0.82), 16, white, 36)
                rod(p + Z * (z + 0.82), p + Z * (z + 2.01), 15.61, teal, 36)
    for k in range(14):
        p = stadium(-95 + 15 * k, -122, 0.3)
        if nearest(p)[1] < 17:
            continue
        box(p + Z * 4, 14, 12, 8, white, u)
        box(p + Z * 5, 14.2, 12.3, 3.1, glass, u)
        box(p + Z * 8.3, 15, 14, 0.65, white, u)
    screen(stadium(0, -123, 18), u, 40, 15, "M I A M I", white, coral)
    for i in [620, 800, 1030, 1310, 1690, 1930, 2350, 2510, 2860, 3690, 3980, 4470, 4670]:
        for j in range(8):
            p = at(i + j * 13, 30, -0.46)
            if nearest(p)[1] < 21:
                continue
            box(p, 12, 17, 9, plaster, heading(i))
            box(p + Z * 3.5, 12.3, 17.5, 2.9, glass, heading(i))
            box(p + Z * 5.6, 13, 18, 0.54, white, heading(i))
            plant(Palm, p + left(heading(i)) * 10, 1.35)
    flush("Stadium concourses and suites")
    for k, (x, y, angle, n, m) in enumerate(
        [
            (335, 135, 0.04, 33, 16),
            (476, 64, 0.1, 17, 16),
            (-483, 33, 0.15, 25, 16),
            (-643, 12, 0.23, 27, 15),
            (300, 576, 0.19, 43, 14),
            (-490, 559, 0.12, 44, 12),
            (-127, -349, 0.09, 45, 12),
            (390, -318, 0.04, 28, 10),
        ]
    ):
        a = az(angle)
        b = left(a)
        center = pt(x, y, 0.27)
        box(center - Z * 0.47, n * 3.45 + 14, m * 8 + 8, 1.11, paving, a)
        for i in range(n):
            for j in range(m):
                p = center + a * (i - n * 0.5) * 3.45 + b * ((j - m * 0.5) * 8 + (-1) ** j * 1.38)
                if nearest(p)[1] < 16:
                    continue
                box(p + a * 1.7 + Z * 0.1, 0.12, 5.21, 0.036, white, a)
                if rng.random() < 0.19:
                    continue
                col = choice([white, white, glass, red, black, steel, iron, blue])
                box(p + Z * 0.66, 1.9, 4.5, 1.07, col, a)
                box(p + Z * 1.28, 1.75, 2.44, 0.58, glass, a)
                box(p + Z * 1.61, 1.71, 2.31, 0.096, col, a)
        for i in range(n // 4):
            plant(Palm, center + a * (i * 13 - n * 1.5) + b * (m * 4), 1.5)
        flush("Parking   •   " + str(k))
    views[3] = ("Freeway chicane", at(3375, 0, 2.3), at(3396, 0, 3.5), 19)

if sg:
    group("08   /   Anderson Bridge and Fullerton")
    d = nearest(pt(-1240, 492))[0]
    for j in range(9):
        i = d - 36 + j * 9

        def hoop(k, r=0):
            a = pi * k / 24
            return at(i, cos(a) * (8.6 + r), 3.64 + (6.62 + r) * sin(a))

        for k in range(24):
            for layer in (0, 0.69):
                rod(hoop(k, layer), hoop(k + 1, layer), 0.117, plaster)
            rod(hoop(k), hoop(k + 1, 0.69), 0.081, white)
            rod(hoop(k, 0.69), hoop(k + 1), 0.063, white)
        for side in [-1, 1]:
            rod(at(i, side * 8.62, -4), at(i, side * 8.62, 4), 0.33, white)
            if j == 8:
                continue
            for z in (1, 4, 5.3):
                rod(at(i, side * 8.44, z), at(i + 9, side * 8.44, z), 0.14, plaster)
            for k in range(5):
                for s in (-1, 1):
                    rod(
                        at(i + k * 1.8, side * 8.44, 3 + s * 2.2),
                        at(i + (k + 1) * 1.8, side * 8.44, 3 - s * 2.2),
                        0.092,
                        white,
                    )
        if j < 8:
            rod(hoop(12), at(i + 9, 0, 10.26), 0.09, white)
    for i in (d - 39, d + 39):
        for s in [-1, 1]:
            p = at(i, s * 8.87)
            box(p + Z * 5, 2.35, 2.35, 14, plaster, heading(i))
            for z in [3.5, 10.9, 12.15]:
                box(p + Z * z, 3, 3, 0.45, pearl, heading(i))
            rod(p + Z * 12, p + Z * 14.2, 0.82, gold, 10, 0.26)
    flush("Nine portals and cross bracing")
    a, b = pt(-1179, 610, 0.6), pt(-1269, 559, 0.6)
    u = unit(b - a)
    v = -left(u)
    block(a, b, 56, 6, ivory, 5)
    for j in range(24):
        p = a + u * (2 + j * 4.3) + v * 2
        rod(p + Z * 4, p + Z * 26, 0.78, plaster, 12)
        for z in (4, 5, 25, 26):
            box(p + Z * z, 2.16, 2.14, 0.48, ivory, u)
        if j % 3 == 0:
            source = light("Façade wash", p + v * 5 + Z * 17, 1250, 6, (1, 0.63, 0.33))
            source.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
    for z in (5, 26, 30):
        span(a + Z * z + v * 2, b + Z * z + v * 2, 2, 0.51, gold)
    screen((a + b) * 0.5 + v * 3 + Z * 28, u, 42, 3.2, "T H E   F U L L E R T O N", pearl, stone, 2.04)
    flush("Fullerton   •   river colonnade")
    group("09   /   Marina Bay")
    # Hotel slabs curl out at the base. The deck overhangs the northern tower.
    c = pt(-400, 926)
    u = unit(pt(0.427, -0.904))
    v = left(u)

    def hotel(x, y, z, origin=c, east=u, north=v):
        return origin + east * x + north * y + Z * z

    for x in [-106, 0, 106]:

        def edge(f, s, b):
            t = f / 55
            return hotel(x + s * 36, b * 18 + 28 * (1 - t) ** 2, t * 193)

        for f in range(55):
            for side in (-1, 1):
                a, b = edge(f, -1, side), edge(f, 1, side)
                poly([a, b, edge(f + 1, 1, side), edge(f + 1, -1, side)], nightglass)
                span(a, b, 0.53, 0.46, bronze)
                for j in range(20):
                    p = a + u * (j * 3.6 + 0.19) + v * side * 0.21
                    panel(p, p + u * 3.12, 2.14, choice([*rooms, glass, glass, glass, glass, glass, glass]))
                for sign in [-1, 1]:
                    rod(edge(f, sign, side), edge(f + 1, sign, side), 0.42, gold)
                poly(
                    [edge(f, side, -1), edge(f, side, 1), edge(f + 1, side, 1), edge(f + 1, side, -1)], ivory
                )
        flush("Marina Bay Sands   •   " + str(x))

    def deck(z, length, w):
        return [hotel(18 + length * cos(k * pi / 48), w * sin(k * pi / 48), z) for k in range(96)]

    solid(deck(191, 156, 21), deck(199, 179, 28), bronze, sage)
    for z in (195, 197, 199):
        for a, b in ring(deck(z, 167 + (z - 195) * 3, 25 + (z - 195) * 0.8)):
            rod(a, b, 0.58, gold)
    ellipse(hotel(6, 6, 199.28), 83, 11, ice, 64, u)
    for j in range(-13, 15):
        plant(Palm, hotel(j * 10, -9, 199), 0.84)
    flush("SkyPark   •   infinity pool")
    for x, y, w, h in [
        (-1330, 754, 62, 245),
        (-1421, 766, 66, 214),
        (-1350, 840, 59, 185),
        (-1210, 940, 54, 255),
        (-1282, 856, 45, 224),
        (-1150, 1140, 54, 209),
        (-972, 1242, 93, 230),
        (-880, 1186, 70, 187),
        (-1104, 1171, 72, 254),
    ]:
        tower(pt(x, y), w, 55, h, nightglass, az(0.51), choice([ice, pearl, gold]))
    flush("Financial district")
    wheel(pt(-105, 258, 87), 75, az(0.61), 28, indigo)
    ellipse(pt(-105, 258, 1), 52, 41, ground)
    flush("Singapore Flyer   •   28 capsules")
    group("10   /   Sheares and Esplanade")
    for x, y, a, b in [
        (-292, 510, -279, 122),
        (-279, 122, -268, -4),
        (-268, -4, -222, -109),
        (-222, -109, -83, -218),
        (-83, -218, 151, -264),
    ]:
        bridge(pt(x, y), pt(a, b), 24, 23)
    bridge(pt(-299, 422), pt(-318, -40), 13, 14)
    flush("Benjamin Sheares Bridge")
    # Spiked sunshades on the two performing arts domes.
    for c in (pt(-992, 246), pt(-905, 295)):

        def dome(i, j):
            a = i * pi / 24
            b = (j + (i % 2) * 0.5) * pi / 30
            return c + pt(60 * cos(a) * cos(b), 43 * cos(a) * sin(b), 36 * sin(a))

        for i in range(12):
            for j in range(60):
                a, b, q, r = dome(i, j), dome(i, j + 1), dome(i + 1, j), dome(i + 1, j + 1)
                mid = (a + b + r + q) * 0.25 + Z * 2.13
                for k, t in enumerate([a, b, r, q]):
                    poly([t, [b, r, q, a][k], mid], [bronze, stone, gold, steel][k])
    flush("Esplanade   •   sunshades")
    avenues(
        [
            (580, 1180, 14, 13, Palm),
            (1350, 2490, -13, 14, Pine),
            (2490, 2710, 12, 13, Pine),
            (3010, 3480, -13, 17, Palm),
            (3930, 4190, -14, 14, Palm),
        ]
    )
    for i in (337, 614, 938, 1830, 2370, 3910, 3970, 4030, 4090):
        stands(i, -1, 13, 40, 28 if native and i == 337 else 12)
    views = [
        ("Anderson Bridge", at(d - 44, 0.23, 2.2), at(d + 6, 0, 6.35), 24),
        ("Singapore Flyer", pt(68, 465, 92), pt(-105, 258, 83), 24),
        ("Marina Bay Sands", pt(-1021, 341, 64), pt(-400, 924, 90), 41),
        ("Fullerton", pt(-1296, 368, 55), pt(-1232, 528, 17), 29),
        ("Sheares Viaduct", at(4138, 0, 1.5), at(4181, 0, 5.3), 19),
        ("Marina Bay", pt(527, 1280, 870), pt(-632, 170, 3), 29),
    ]
    markers = [
        (375, "Turn 1"),
        (906, "Raffles Boulevard"),
        (1941, "Stamford"),
        (2562, "Sling"),
        (d, "Anderson Bridge"),
        (2972, "Fullerton"),
        (3940, "Bay"),
        (4300, "Sheares"),
        (4550, "Flyer"),
    ]
    # Continuous low waterfront beneath the hotel and lit pier line.
    box(hotel(0, -20, 2), 483, 137, 8, concrete, u)
    for s in (-1, 1):
        box(hotel(0, s * 43 - 19, 12), 421, 34, 17, glass, u)
        for z in [7, 14, 20]:
            box(hotel(0, s * 43 - 19, z), 422, 35, 0.48, gold, u)
    for i in range(-13, 14):
        p = hotel(16 * i, 53, 4)
        plant(Palm, p, 0.96)
        rod(p, p + Z * 4, 0.13, pearl)
    for i in range(10):
        p = pt(-530, 655, 8)
        a = az(i * pi / 5)
        b = left(a)
        for k in range(8):

            def petal(f, s):
                t = f / 8
                return p + a * (12 + 43 * t) + b * (4 + 10 * t) * s + Z * (4 + t * t * 32)

            poly([petal(k, -1), petal(k, 1), petal(k + 1, 1), petal(k + 1, -1)], plaster)
            rod(petal(k, -1), petal(k + 1, -1), 0.31, ice)
        rod(p - Z * 8, petal(0, 0), 3, plaster)
    for i in range(0, 400, 12):
        p = pt(-820 + i, 255, 0.5)
        rod(p - Z * 2, p + Z * 3, 0.11, steel)
        rod(p + Z * 3, p + Z * 3.48, 0.28, gold)
        span(p, p + X * 12, 3, 1.27, stone)
    for i in range(13):
        p = pt(-1180 - i * 34, 990 + i * 11, 0)
        tower(p, 31, 37, uniform(55, 132), nightglass, az(0.15), gold if i % 2 else ice)
    flush("Bay promenade   •   lotus and podium")
if lv:
    group("08   /   Sphere and Koval Lane")
    # A continuous original LED design in spherical coordinates. No external images.
    spectrum = [
        neon("Spectrum " + str(i), col, 1.36)
        for i, col in enumerate(
            [
                "110847",
                "141398",
                "224ce9",
                "19cdfd",
                "48edff",
                "f5d994",
                "fc650a",
                "ff3553",
                "c811a8",
                "671aaf",
            ]
        )
    ]
    c = pt(-77, -1262, 26)

    def shell(a, b, r):
        return c + r * (az(a) * cos(b) + Z * sin(b))

    for k in range(110):
        y = -0.273 + k * (pi / 2 + 0.272) / 110
        y2 = -0.273 + (k + 1) * (pi / 2 + 0.272) / 110
        for j in range(256):
            a = j * pi / 128
            b = (j + 1) * pi / 128
            f = sin(4 * a + 6 * y + 2.3 * sin(a * 3 + y * 6)) * 0.34 + sin(9 * y - 2 * a) * 0.16 + 0.5
            m = spectrum[min(9, int(f * 10))]
            if j % 6 == 1 and k % 5 == 0:
                m = pearl if rng.random() < 0.45 else m
            poly([shell(a, y, 87), shell(b, y, 87), shell(b, y2, 87), shell(a, y2, 87)], m)
    rod(c - Z * 29, c - Z * 17, 91, glass, 88)
    for h in [4, 8, 11]:
        for j in range(96):
            rod(
                c + az(j * pi / 48) * 91 + Z * (h - 26),
                c + az((j + 1) * pi / 48) * 91 + Z * (h - 26),
                0.36,
                pink,
            )
    for j in range(12):
        p = c + az(j * pi / 6) * 94
        light("LED spill", p, 8500, 31, (0.23, 0.17, 1) if j % 2 else (1, 0.036, 0.23))
    flush("Exosphere   •   electric tides")
    wheel(pt(-626, -856, 91), 79, az(0.29), 28, pink)
    flush("High Roller")
    for i in [1575, 1640, 1710, 1780, 1840, 1910, 2110, 2210, 2270]:
        stands(i, 1, 14, 42)
    group("09   /   Paris Las Vegas")
    base = pt(-986, -282, 14)

    def leg(i, z):
        w = 1.2 + 24 * max(0, 1 - z / 150) ** 3.75 + 7 * (1 - z / 150)
        return base + pt(w * (-1 if i in [0, 3] else 1), w * (-1 if i < 2 else 1), z)

    for j in range(38):
        h = j * 4
        color = hot if j < 10 else gold if j < 25 else indigo
        for i in range(4):
            n = (i + 1) % 4
            a, b, f, g = leg(i, h), leg(n, h), leg(i, h + 4), leg(n, h + 4)
            rod(a, f, 0.81 if j < 15 else 0.43, color)
            if j >= 6:
                rod(a, b, 0.22, gold)
                rod(a, g, 0.15, color)
                rod(b, f, 0.15, color)
            else:
                for offset in [X, Y]:
                    rod(a + offset * 2.6, f - offset * 2.6, 0.28, gold)
                    rod(a - offset * 2.6, f + offset * 2.6, 0.28, hot)
            if j == 0:
                arch(a, b, 22, 0.77, gold)
    for z, w in [(27, 38), (58, 23), (138, 9)]:
        box(base + Z * z, w, w, 3.3, iron)
        box(base + Z * (z + 1.7), w + 0.5, w + 0.5, 0.72, gold)
    rod(base + Z * 151, base + Z * 166, 0.71, pearl, 8, 0.15)
    c = pt(-1025, -378, 59)
    rod(c - Z * 46, c - Z * 16, 4.9, iron, 16)
    for k in range(23):
        for j in range(36):

            def balloon(i, h):
                a = (h / 23 - 0.5) * pi
                return c + az(i * pi / 18) * cos(a) * 16.2 + Z * sin(a) * 19.4

            a, b, q, r = balloon(j, k), balloon(j + 1, k), balloon(j + 1, k + 1), balloon(j, k + 1)
            poly([a, b, q, r], spectrum[1 if j % 2 else 2])
            if j % 3 == 0:
                rod(a, r, 0.18, gold)
            if k in (5, 9, 14, 18):
                rod(a, b, 0.31, gold)
    screen(c - X * 16.5, -Y, 23, 6.5, "P A R I S", hot, navy, 4.17)
    for k in [18, 24, 27]:
        rod(c - Z * k, c - Z * (k + 0.7), 7.1, gold, 20)
    flush("Eiffel lattice and balloon")
    for j in range(4):
        a = az(pi / 4 + j * pi / 2)
        tower(pt(-836, -265, 14) + a * 51, 104, 43, 112, stone, a, gold)
        for k in [-1, 1]:
            p = pt(-836, -265, 14) + a * 99 + left(a) * k * 16
            cupola(p + Z * 112, 6.6, gold)
            rod(p, p + Z * 113, 5, bronze, 12)
    flush("Hotel wings")
    group("10   /   The Strip and Bellagio")
    for j in range(7):
        a = az((j - 3) * 0.142)
        p = pt(-1359, -329, 13) + a * 92
        tower(p, 34, 59, 116 + 7 * (j == 3), stone, a, gold)
    c = pt(-1164, -333, 14.3)
    ellipse(c, 73, 136, sea, 100)
    for k in range(91):
        p = c + pt(18 * cos(k * 0.064), k * 2.59 - 116)
        height = 7 + 14 * (0.5 + 0.5 * cos(k * 0.31)) + 13 * (0.5 + 0.5 * sin(k * 0.13))
        rod(p, p + Z * height + X * 4, 0.31, ice, 5, 0.069)
        rod(p + X * 3, p + Z * height * 0.73 + X * 10, 0.24, pearl, 5, 0.11)
    flush("Fountain pool")
    for i in range(3480, 5070, 39):
        for s in [-1, 1]:
            if (s == -1 and 4470 < i < 4780) or (s == 1 and 4450 < i < 4820):
                continue
            u = -s * heading(i)
            p = at(i, s * 34, 0)
            height = choice([9, 14, 19, 26])
            box(p + Z * height / 2, 38, 15, height, choice([slate, bronze, glass]), u)
            for k in range(3):
                screen(
                    p + Z * (height * 0.65) - left(u) * 8 + u * (k - 1) * 11.6,
                    u,
                    10.9,
                    height * 0.57,
                    choice(["VEGAS", "777", "LAS", "NEON", "ACE", "VIVA", "LUCKY", "SHOW"]),
                    choice([pink, gold, ice, hot, pearl]),
                    choice([blue, black, violet]),
                )
            for z in [2, 3, height]:
                box(p + Z * z - left(u) * 7.72, 38, 0.5, 0.32, choice([pink, hot, ice, gold]), u)
            if i % 5 == 0:
                screen(p + Z * (height + 5), u, 31, 9, "L A S   V E G A S", gold, black)
    flush("Marquees   •   Las Vegas Boulevard")
    avenues([(3540, 5000, -17, 17, Palm), (3560, 5020, 16, 19, Palm), (1050, 1490, -14, 15, Palm)])
    for i in [4100, 4870, 5010]:
        bridge(at(i, -39, 0), at(i, 39, 0), 6, 7.6)
    flush("Pedestrian crossings")
    views = [
        ("Sphere", pt(216, -1113, 93), pt(-62, -1260, 42), 32),
        ("Paris", pt(-1166, -460, 94), pt(-964, -284, 78), 22),
        ("The Strip", at(4456, 0.4, 3.6), at(4544, -7, 12.7), 18),
        ("High Roller", pt(-460, -599, 102), pt(-655, -861, 85), 25),
        ("Bellagio", pt(-952, -127, 135), pt(-1223, -330, 65), 26),
        ("Las Vegas", pt(712, 814, 1574), pt(-547, -792, 6), 32),
    ]
    markers = [
        (240, "Turn 1"),
        (1518, "Koval"),
        (1981, "Sphere"),
        (3149, "Boulevard"),
        (4140, "High Roller"),
        (4660, "Paris"),
        (5109, "Chicane"),
    ]
    # A second row of lower storefronts screens the bases of the resorts.
    for i in range(4410, 4820, 22):
        for side in [-1, 1]:
            if native and side == 1 and 4460 < i < 4750:
                continue
            p = at(i, side * 22, -0.42)
            u = heading(i) * (-side)
            for k in [-1, 0, 1]:
                box(p + u * k * 6.8 + Z * 2.6, 6.57, 6.1, 5.6, nightglass, u)
                for s in (-1, 1):
                    q = p + u * (k * 6.8 + 3 * s) - left(u) * 3.17
                    rod(q, q + Z * 5.6, 0.094, gold)
            screen(
                p + Z * 6.2 - left(u) * 3.31,
                u,
                20.9,
                1.74,
                choice(
                    [
                        "B O U L E V A R D",
                        "L A S    V E G A S",
                        "P A R I S" if side == -1 else "B E L L A G I O",
                    ]
                ),
                gold,
                black,
                1.04,
            )
    for i in range(18):
        p = pt(-1267, -493 + 19 * i, 13)
        plant(Palm, p, 1.64)
        rod(p, p + Z * 6, 0.15, gold)
    flush("Boulevard   •   promenade")
    for i in range(24):
        p = pt(-112 + 83 * cos(i * pi / 12), -1262 + 97 * sin(i * pi / 12), 1.42)
        if nearest(p)[1] > 20:
            box(p, 13, 10, 5.8, meshblack)
            box(p + Z * 2.97, 14, 11, 0.27, ice if i % 2 else pink)
    flush("Sphere concourse")
if night:
    group("10B   /   City at night")
    # Warm street lamps and traces of traffic away from the racing surface.
    for w, points in data["roads"]:
        if w < 8:
            continue
        for j in range(0, len(points), 4):
            x, y, z, d = points[j]
            if d < 19 or z < -0.74 or (native and pit_tree.find((x, -y, 0))[2] < 6):
                continue
            p = pt(x, y, z)
            rod(p, p + Z * 5.7, 0.084, iron, 4)
            box(p + Z * 5.8, 1, 0.43, 0.35, gold)
            if j % 8 == 0:
                box(p + X * 2 + Z * 0.39, 1.11, 2.38, 0.8, glass)
                box(p + X * 2 + Y + Z * 0.58, 0.94, 0.24, 0.21, hot)
    flush("Street lighting")
if sg:
    group("10C   /   Bayfront")
    for i in range(11):
        a = pt(-292 + i * 24, 369, 1.67)
        if nearest(a)[1] > 22:
            box(a, 22, 12, 5.4, glass)
            box(a + Z * 3.1, 24, 14, 0.53, ice)
            plant(Palm, a + Y * 8, 1.2)
    for j in range(30):
        a = az(j * pi / 15)
        p = pt(-105, 258, 1) + a * 46
        if nearest(p)[1] > 14:
            plant(Palm, p, 1.38)
            rod(p, p + Z * 4, 0.11, gold)
    for i in range(10):
        p = pt(-105, 258, 0) + X * (i - 5) * 7
        box(p + Z * 3.5, 6.9, 34, 6, nightglass)
        box(p + Z * 6.67, 6.95, 35, 0.37, ice)
    flush("Flyer plaza")
    for j in range(18):
        p = pt(-1180 - j * 36, 713 - j * 17, 2)
        if nearest(p)[1] > 60:
            tower(p, 29, 29, uniform(50, 131), slate, az(-0.45), choice([pearl, ice]))
    flush("Riverfront")
if ba:
    group("10B   /   Boulevard promenade")
    # Walks, seating and paved aprons around the old city walls.
    c = pt(-1359, 727, 0.9)
    ellipse(c, 46, 34, ground)
    for r in (21, 25, 29, 33):
        for j in range(60):
            p = c + az(j * pi / 30) * r
            q = c + az((j + 1) * pi / 30) * r
            if nearest(p)[1] > 12:
                span(p, q, 0.39, 0.15, ivory)
    for j in range(16):
        p = c + az(j * pi / 8) * 23
        if nearest(p)[1] < 14:
            continue
        box(p + Z * 0.8, 3, 0.79, 0.51, cedar, az(j * pi / 8))
        rod(p, p + Z * 4.5, 0.094, iron)
        rod(p + Z * 4.5, p + Z * 5.18, 0.23, plaster, 6, 0.35)
        rod(p + Z * 5.18, p + Z * 5.46, 0.37, iron, 6, 0.04)
    for i in range(4330, 5840, 6):
        for side in [29, 54]:
            a, b = at(i, side, 0.12), at(i + 6, side, 0.12)
            if nearest(a)[1] > 15:
                span(a, b, 6.44, 0.38, ivory)
    for i in range(2660, 2905, 10):
        p = at(i, -25)
        if nearest(p)[1] > 16:
            plant(Pine, p, uniform(0.7, 1.16))
    for k in range(14):
        p = pt(-44 + 9 * k, -62 - 3.9 * k, 0.68)
        if nearest(p)[1] > 20:
            box(p, 8.93, 23, 0.59, stone, az(0.41))
            plant(Pine, p, 1.17)
    flush("Esplanade and tower square")
    views[2] = ("Maiden Tower", pt(-1290, 776, 31), pt(-1357, 726, 14), 37)
    views[4] = ("Old City climb", pt(-1289, 368, 81), pt(-1404, 437, 9), 32)
if mi:
    group("10B   /   Stadium campus")
    # Keep the transport concourse within the grounds, clear of the race line.
    for j in range(-9, 10):
        p = stadium(j * 13, 127, 0.53)
        if nearest(p)[1] > 20:
            box(p, 13, 20, 0.32, concrete, u)
            plant(Palm, p + v * 6, 1.6)
    for i in range(620, 1090, 13):
        p = at(i, 21, 0.43)
        if nearest(p)[1] > 16:
            plant(Palm, p, 1.35)
    for i in range(3260, 3620, 8):
        p = at(i, -23, -0.48)
        if nearest(p)[1] > 16:
            plant(Pine, p, 1.3)
    for x, y in [(165, 149), (-445, 193), (-168, -98), (230, 261), (-623, 377)]:
        p = pt(x, y, 0.24)
        if nearest(p)[1] < 22:
            continue
        rod(p, p + Z * 23, 0.86, iron)
        screen(p + Z * 21, u, 28, 13, "M I A M I", white, coral)
    for j in range(35):
        p = pt(206 + j * 9, 274, 0.43)
        if nearest(p)[1] > 20:
            box(p, 8.97, 43, 0.55, concrete)
            plant(Palm, p + Y * 15, 1.24)
            box(p, 8.6, 13, 4.6, glass)
            rod(p + Z * 2.34, p + Z * 5.42, 6.83, white, 4, 0.08)
    for j in range(16):
        p = pt(-637 + 10 * j, 236, 0.97)
        if nearest(p)[1] > 20:
            plant(Palm, p, 1.26)
    flush("Plazas and hospitality")
    views[2] = ("Start straight", at(-117, 0, 5.3), at(13, 14, 10), 25)
if lv:
    # Six beams at the starting gantry and a low LED canopy on the pit side.
    for i in range(-118, 127, 6):
        a, b = at(i, 17, 13), at(i + 6, 17, 13)
        rod(a, b, 0.26, hot)
        rod(a + Z * 0.63, b + Z * 0.63, 0.22, pearl)
    flush("Pit canopy")
    views[4] = ("Bellagio", pt(-952, -127, 135), pt(-1223, -330, 65), 26)
if native:
    infrastructure.apron(site, *infrastructure.GARAGES[key])
    if lv:
        vegas.strip(site)
        vegas.plazas(site)
    else:
        infrastructure.dress(site)
    infrastructure.seat_plants(site)

group("11   /   Atmosphere")
if night:
    world = bpy.data.worlds.new("City sky")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.012, 0.018, 0.048, 1)
    bg.inputs[1].default_value = 0.65
    sun = light("Ambient city light", pt(90, 210, 300), 0.47, 0.6, (0.48, 0.65, 1), "SUN")
    sun.rotation_euler = (-sun.location).to_track_quat("-Z", "Y").to_euler()
    scene.use_nodes = True
    nt = scene.node_tree
    glare = nt.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "HIGH"
    nt.links.new(nt.nodes.get("Render Layers").outputs[0], glare.inputs[0])
    nt.links.new(glare.outputs[0], nt.nodes.get("Composite").inputs[0])
else:
    sky = bpy.data.worlds.new("June sky")
    scene.world = sky
    sky.use_nodes = True
    nt = sky.node_tree
    bg = nt.nodes.get("Background")
    bg.inputs["Strength"].default_value = 0.78
    tex = nt.nodes.new("ShaderNodeTexSky")
    tex.sky_type = "NISHITA"
    tex.sun_disc = False
    tex.sun_elevation = radians(44)
    tex.sun_rotation = radians(142)
    tex.air_density = 1.65
    tex.dust_density = 0.92
    nt.links.new(tex.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 0.18
    # Keep the sun and skylight above for indirect illumination.
    # A separate haze falloff controls the horizon in the camera and glass.
    coord = nt.nodes.new("ShaderNodeTexCoord")
    split = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Generated"], split.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.69, 0.87, 1, 1)
    ramp.color_ramp.elements[1].color = (0.047, 0.24, 0.69, 1)
    ramp.color_ramp.elements.new(0.19).color = (0.24, 0.52, 0.92, 1)
    ramp.color_ramp.elements.new(0.48).color = (0.085, 0.3, 0.74, 1)
    nt.links.new(split.outputs[2], ramp.inputs[0])
    clear = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(ramp.outputs[0], clear.inputs[0])
    clear.inputs[1].default_value = 1.7
    mix = nt.nodes.new("ShaderNodeMixShader")
    rays = nt.nodes.new("ShaderNodeLightPath")
    use = nt.nodes.new("ShaderNodeMath")
    use.operation = "MAXIMUM"
    nt.links.new(rays.outputs["Is Camera Ray"], use.inputs[0])
    nt.links.new(rays.outputs["Is Glossy Ray"], use.inputs[1])
    nt.links.new(use.outputs[0], mix.inputs[0])
    nt.links.new(bg.outputs[0], mix.inputs[1])
    nt.links.new(clear.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes.get("World Output").inputs[0])
    sun = light("Sunlight", pt(375, 230, 555), 7, 0.052, (1, 0.91, 0.78), "SUN")
    sun.rotation_euler = (-sun.location).to_track_quat("-Z", "Y").to_euler()
group("12   /   Perspectives")
scene.render.engine = "CYCLES"
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = "//frames/"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = -0.45

if night:
    scene.view_settings.exposure = 0.30
for number, (name, pos, target, lens) in enumerate(views):
    ob = camera(1 + number * 24, f"{number + 1:02}  " + name, pos, target, lens)
    if number == 0:
        first = ob
cam = camera(145, "07  Parcours", at(0), at(6), 18)
last = None
for i in range(N + 1):
    aim(cam, at(i, 0, 1.42), at(i + 7, 0, 1.46))
    if last and cam.rotation_quaternion.dot(last) < 0:
        cam.rotation_quaternion.negate()
    last = cam.rotation_quaternion.copy()
    for k in ["location", "rotation_quaternion"]:
        cam.keyframe_insert(k, frame=i + 145)
for i, name in markers:
    scene.timeline_markers.new(name, frame=i + 145)
scene.frame_end = N + 144
scene.frame_set(1)
scene.camera = first
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        space = area.spaces.active
        space.overlay.show_overlays = False
        space.clip_end = 9000
        space.shading.color_type = "MATERIAL"
        space.shading.light = "STUDIO"
        space.shading.show_cavity = True
        space.shading.cavity_type = "WORLD"
        space.region_3d.view_perspective = "CAMERA"
        space.region_3d.view_camera_zoom = 16
        space.region_3d.view_location = views[0][2]
        space.region_3d.view_distance = 65
bpy.data.texts.load(str(root.parents[1] / "public/credits.html"), internal=True)
if (root / "README.md").exists():
    bpy.data.texts.load(str(root / "README.md"), internal=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(native_dir / "native.blend" if native else out / (key + ".blend")), compress=True)
