"""Shared Blender primitives, materials, terrain coordinates and review cameras.

Run a study in a fresh Blender process. Geometry is batched until flush()
and the selected survey supplies one station per metre, positive to the right.
"""

from contextlib import contextmanager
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
if not key.isidentifier():
    raise ValueError("Pass a study name after --")
native_dir = Path(sys.argv[-2]) if sys.argv[-3:-2] == ["--native-base"] else None
native = native_dir is not None
night = key in ("Singapore", "LasVegas", "Lusail", "AbuDhabi", "Bahrain", "Jeddah")
out = root / "output" / key
data = json.loads((out / "land.json").read_text())
# In these studies the datum is local. Water is masked by footprint in land.py.
inland = key in ("Spielberg", "Spa", "Hungaroring", "Monza", "Madrid", "Sepang", "Austin", "Mexico", "Interlagos", "LasVegas", "Lusail", "Bahrain", "Imola")
rng = Random(1929)
uniform, choice = rng.uniform, rng.choice
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = key + "    •    Grand Prix " + str(data.get("year", 2024))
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


concrete = mat("Precast concrete", "a4a098", grain=3)
paving = mat("Tarmac", "686974", grain=8)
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
    return ob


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


def yacht(x, y, u, L, waterline=-0.84):
    stern = pt(x, y, waterline)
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
    return ob


@contextmanager
def local_mesh():
    """Isolate reusable geometry from any unfinished world-space batch."""
    global verts, faces, ids, slots
    pending = verts, faces, ids, slots
    verts, faces, ids, slots = [], [], [], {}
    try:
        yield
        if verts:
            raise ValueError("Unfinished local mesh")
    finally:
        verts, faces, ids, slots = pending


def prototype(fn):
    with local_mesh():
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


# Map axes, lighting palette and modular details.
sg, lv, ba = [key == v for v in ("Singapore", "LasVegas", "Baku")]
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


def overcast(world):
    """Match the cloudy HDR panorama in Godot without borrowing its ground."""
    from artwork import texture

    world.use_nodes = True
    graph = world.node_tree
    direction = graph.nodes.new("ShaderNodeTexCoord")
    tilt = graph.nodes.new("ShaderNodeVectorMath")
    tilt.operation = "ADD"
    tilt.inputs[1].default_value = (0, 0, 0.2)
    sky = graph.nodes.new("ShaderNodeTexEnvironment")
    sky.image = texture("trackside/overcast_soil_2k.hdr")
    background = graph.nodes["Background"]
    background.inputs["Strength"].default_value = 0.86
    graph.links.new(direction.outputs["Generated"], tilt.inputs[0])
    graph.links.new(tilt.outputs[0], sky.inputs["Vector"])
    graph.links.new(sky.outputs[0], background.inputs["Color"])


def finish(views, markers, native_dir=None, *, sun_position=pt(375, 230, 555), notes="README.md", clouds=False):
    if native_dir and "--drive-profile" in sys.argv:
        # The profile pass consumes the completed road in memory. It has
        # no cameras or scene file and must leave the study untouched.
        return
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
    elif clouds:
        scene.world = bpy.data.worlds.new("Cloud deck")
        overcast(scene.world)
        sun = light("Sunlight", sun_position, 1.48, 0.34, (1, 0.975, 0.93), "SUN")
        sun.rotation_euler = (-sun.location).to_track_quat("-Z", "Y").to_euler()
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
        sun = light("Sunlight", sun_position, 7, 0.052, (1, 0.91, 0.78), "SUN")
        sun.rotation_euler = (-sun.location).to_track_quat("-Z", "Y").to_euler()
    group("12   /   Perspectives")
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.cycles.transparent_max_bounces = 24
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
        # The close two-sided rig at Jeddah spills onto white painted
        # garages and the marina. Protect the Cycles highlights there.
        scene.view_settings.exposure = -0.59 if key == "Jeddah" else 0.30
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
    bpy.data.texts.load(str(root / notes), internal=True)
    if key == "Jeddah":
        bpy.data.texts.load(str(root / "maps/CDLA-Permissive-2.0.md"), internal=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(
        filepath=str(native_dir / "native.blend" if native_dir else out / (key + ".blend")), compress=True
    )
