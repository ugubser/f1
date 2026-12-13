"""Build the self-contained Monte Carlo architectural study in Blender 4.5 LTS."""

from pathlib import Path
from math import sin, cos, pi, radians
from random import Random
import json
import sys
import bpy
from mathutils import Vector as V, Matrix

root = Path(__file__).resolve().parent
out = root / "output"
# The optional Cycles study has its own cropped master and detailed cast.
native = sys.argv[-2:-1] == ["--native-base"]
study_dir = Path(sys.argv[-1]).resolve() if native or sys.argv[-2:-1] == ["--study-base"] else None
visitors = [] if study_dir else None
data = json.loads((out / "land.json").read_text())
rng = Random(1929)
uniform, choice = rng.uniform, rng.choice
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "Monte Carlo   /   Spring, 2024"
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
ground = mat("Paving", "a59788", grain=3)
cliff = mat("Hillside", "636d43", grain=0.34)
sea = mat("Ligurian Sea", "125671", 0.18, 0.32, grain=0.86)
aqua = mat("Pool", "37c8ce", 0.16, 0.25)
asphalt = mat("Aggregate", "505157", 0.86, grain=27)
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
scene["samples"] = N


def at(i, r=0, h=0):
    k = int(i) % N
    u = unit(line[(k + 2) % N] - line[k - 2])
    return line[k] - left(u) * r + Z * h


def heading(i, s=3):
    return unit(at(i + s) - at(i - s))


def strip(i, j, r, s, h, k, m):
    poly([at(i, r, h), at(i, s, k), at(j, s, k), at(j, r, h)], m)


# Service road control points, hand fitted to session 9523's pit trace and
# the continuation past Sainte Dévote. The feed has a flat z on this spur.
# Grade the surface between the surveyed heights at the two junctions.
controls = [
    at(2893), pt(-341, 780, 3.40), pt(-349, 770, 3.28), pt(-350, 743, 2.8),
    pt(-354, 733, 2.7), pt(-369, 719, 2.7), pt(-384, 696, 2.7),
    pt(-402, 658, 2.7), pt(-417, 616, 2.7), pt(-434, 554, 2.7),
    pt(-441, 537, 2.7), pt(-454, 515, 2.7), pt(-464, 485, 2.65),
    pt(-474, 462, 2.63), pt(-478, 424, 2.72), pt(-476, 388, 2.69), pt(-475, 378, 2.75),
    pt(-472, 357, 3.59), pt(-467, 337, 4.23), pt(-454, 306, 5.12),
    pt(-442, 283, 6.26), pt(-430, 273, 6.83), at(216), at(226),
]
for _ in range(3):
    controls = [controls[0]] + [p.lerp(q, t) for p, q in zip(controls, controls[1:]) for t in (0.25, 0.75)] + [controls[-1]]
pit = []
for p, q in zip(controls, controls[1:]):
    steps = 1 + int((q - p).length)
    pit.extend(p.lerp(q, j / steps) for j in range(steps))
pit.append(controls[-1])
scene["pit_line"] = [v for p in pit for v in (p.x, p.z, -p.y)]

# Lower the existing terrain bench only where it intersects the new apron.
from mathutils.kdtree import KDTree
pit_tree = KDTree(len(pit))
for i, p in enumerate(pit):
    pit_tree.insert((p.x, p.y, 0), i)
pit_tree.balance()
for vertex in data["ground"]:
    x, s, h = vertex
    if native and -350 < x < -306 and 745 < s < 776:
        vertex[2] = min(h, 0.8)
    if x < -300 and 238 < s < 800:
        _, i, d = pit_tree.find((x, -s, 0))
        if d < 8:
            vertex[2] = min(vertex[2], pit[i].z - 0.23)

group("01   /   Côte d’Azur")
terrain = mesh(
    "Relief   •   Cap to foothills",
    [(x, -s, h) for x, s, h in data["ground"]],
    [f[::-1] for f in data["faces"]],
    [ground, rock, cliff],
    data["field"],
)
terrain["support_layer"] = "terrain"
box(pt(0, 0, -0.94), 18000, 18000, 0.1, sea)
flush("Méditerranée")
# Paving, crossfall, the crown of the red-white kerbs and painted lane markings.
group("02   /   Circuit de Monaco")
def pit_edge(i, r, h=0):
    u = unit(pit[min(i+2, len(pit)-1)] - pit[max(0, i-2)])
    return pit[i] - left(u)*r + Z*h

# Keep the broad pit apron and the fast lane continuous through both tapers.
def service_edge(i):
    s = -pit[i].y
    width = 3.3 + 4.2 * max(0, min(1, (s - 473) / 7, (729 - s) / 7))
    return [pit_edge(i, -width, -0.025), pit_edge(i, 3.3, -0.025)]


for i in range(len(pit) - 1):
    poly(service_edge(i) + service_edge(i + 1)[::-1], asphalt)
flush("Pit lane   •   road bed")["strip_lengths"] = [len(pit) - 1]

for i, p in enumerate(pit[:-1]):
    def lane(a, b, h, mat):
        poly([pit_edge(i, a, h), pit_edge(i, b, h), pit_edge(i+1, b, h), pit_edge(i+1, a, h)], mat)
    s = -p.y
    apron = 480 < s < 722
    for side in (-1, 1):
        lane(2.58*side, 2.74*side, -0.006, white)
        if side == 1 and 276 < s < 775 or side == -1 and (489 if native else 478) < s < 770:
            r = (3.15 if side==1 else 7.25)*side
            for h, finish in [(0.42, white), (0.92, red if i//6%2 else white)]:
                span(pit_edge(i,r,h), pit_edge(i+1,r,h), 0.35, 0.98 if h<0.8 else 0.18, finish)
    if apron:
        lane(-6.82, -6.6, -0.003, yellow)
        if i%13==0:
            lane(-6.6,-3.1,0,white)
    if 306 < s < 457 and i%4<2:
        lane(-1.95,-1.8,0.035,yellow)
flush("Pit lane   •   apron and exit")

turns = [
    (139, 193, 1),
    (672, 821, -1),
    (835, 900, 1),
    (1060, 1112, 1),
    (1183, 1238, -1),
    (1258, 1304, 1),
    (1345, 1400, 1),
    (2027, 2055, -1),
    (2055, 2100, 1),
    (2310, 2370, -1),
    (2448, 2498, -1),
    (2498, 2530, 1),
    (2643, 2668, 1),
    (2671, 2724, -1),
    (2819, 2876, 1),
    (2925, 2963, 1),
]
# At Fairmont, extending the inner asphalt 6.4 m under the raised island
# folds the deck back on itself. End it under the kerb at the apex.
def road_edges(i):
    inside = min(6.4, 5.36 + max(0, abs(i - 1210) - 6) * 0.15)
    return [at(i, -inside), at(i, 6.4)]


for i in range(N):
    poly(road_edges(i) + road_edges((i + 1) % N)[::-1], asphalt)
flush("Boulevard   •   driving surface")["strip_lengths"] = [-N]

for i in range(N):
    for sign in (-1, 1):
        edge = sign * 5.34
        strip(i, i + 1, edge, edge, 0, -4, stone)
        strip(i, i + 1, sign * 4.89, sign * 5, 0.012, 0.012, white)
        if not native and any(a < i < b and side == sign for a, b, side in turns):
            strip(i, i + 1, sign * 4.08, edge, 0.019, 0.116, red if i % 4 < 2 else white)
    if (
        i < 160
        or 215 < i < 675
        or 911 < i < 1185
        or 1232 < i < 1355
        or 1440 < i < 2020
        or 2100 < i < 2306
        or 3020 < i
    ):
        if 1440 < i < 1900 or i % 8 < 5:
            strip(i, i + 1, -0.065, 0.065, 0.014, 0.014, white)
    if 1135 < i < 1185 or 1230 < i < 1264:
        if i % 4 < 2:
            strip(i, i + 1, 3.15, 3.29, 0.017, 0.017, white)
    if i in (599, 1199, 1799, 2399, 2999):
        flush("Boulevard   •   " + str(i + 1))
for i in range(20):
    pos = (-32 if native else -9) - 8 * i
    r = (-1) ** i * (3.05 if native else 2.35)
    strip(pos, pos + 1, r - 1.2, r + 1.2, 0.02, 0.02, white)
    for j in (-1, 1):
        strip(pos - 2, pos, r + j * 1.2, r + j * 1.1, 0.02, 0.02, white)
for r in range(-10, 10):
    for i in range(2):
        c = at(0, r * 0.5 + 0.25, 0.027) + heading(0) * (0.5 * i)
        box(c, 0.5, 0.5, 0.012, white if (r + i) % 2 else black, heading(0))
flush("Grid   •   Boulevard Albert Ier")
group("03   /   Race weekend   •   removable")
if native:
    sys.path[:0] = [str(root), str(root.parent)]
    from artwork import Graphics
    import weekend

    site = sys.modules[__name__]
    graphics = Graphics(site, "monaco")
    weekend.median(site, graphics)



def board(i):
    if i < 190 or i > 2990:
        return green
    if i < 635:
        return azure
    if i < 932:
        return red
    if i < 1110:
        return green
    if i < 1390:
        return black
    if i < 1445:
        return blue
    if i < 1826:
        return None
    if i < 2390:
        return blue
    if i < 2600:
        return red
    if i < 2970:
        return yellow
    return black


for i in range(N):
    for sign in [-1, 1]:
        if sign == 1 and (i > 3235 or i < 217 or 2886 < i < 2914):
            continue
        r = 5.35 * sign
        m = board(i)
        if 1182 <= i <= 1239 and sign < 0:
            continue
        painted = weekend.wall(site, graphics, i, sign) if native else m and (i % 176 < 142 or 1110 < i < 1390)
        if painted:
            if not m:
                m = iron
            strip(i, i + 1, r, r, -0.08, 1.04, m)
            strip(i, i + 1, r, r + 0.22 * sign, 1.04, 1.04, steel)
            if not native and i % 9 == 0 and (at(i - 3) + at(i + 3) - 2 * at(i)).length < 0.48:
                u = heading(i) * (-sign)
                caption = "M O N A C O" if i < 630 or i > 1000 else "CASINO    MONTE-CARLO"
                label(
                    caption,
                    at(i, r - 0.16 * sign, 0.56),
                    u,
                    0.56 if i < 630 or i > 1000 else 0.38,
                    red if m == yellow else white,
                )
        else:
            strip(i, i + 1, r, r, -0.08, 0.99, iron)
            for z in [0.18, 0.49, 0.8]:
                strip(i, i + 1, r, r - sign * 0.1, z - 0.15, z, steel)
                strip(i, i + 1, r - sign * 0.1, r, z, z + 0.14, steel)
        if 1445 <= i < 1826 or (1155 < i < 1263 and sign < 0):
            continue
        if i % 3 == 0:
            rod(at(i, r, 0.12), at(i, r, 3.34), 0.052, iron, 5)
            rod(at(i, r, 3.34), at(i, r - sign * 0.4, 3.79), 0.047, iron, 5)
        if i % 6 == 0:
            for dz in [1.25, 2.28, 3.32, 3.76]:
                rr = r - sign * 0.4 if dz > 3.5 else r
                rod(at(i, rr, dz), at(i + 6, rr, dz), 0.019, steel, 4)
            # Slim woven wire behind the Armco, with open visibility over the harbour.
            if not native and (i % N < 1145 or 1270 < i < 1440 or 1830 < i < 3160):
                for j in range(15):
                    p = at(i, r, 1.05).lerp(at(i + 6, r, 1.05), j / 15)
                    span(p + Z * 1.12 - X * 0.006, p + Z * 1.12 + X * 0.006, 0.013, 2.25, iron)
    if i % 300 == 299:
        flush("Armco & catch fence   •   " + str(i + 1))
flush("Pit wall")
if native:
    weekend.gantries(site, graphics)
else:
    for i in (68, 333, 723, 1034, 1327, 1930, 2246, 2478, 2760, 3128):
        u = heading(i)
        for sign in (-1, 1):
            box(at(i, sign * (9 if i==68 else 5.75), 3), 0.8, 0.7, 6, iron, u)
        box(at(i, 0, 6), 1.6, 19 if i==68 else 13, 1.6, red if i in (723, 2478, 2760) else green, u)
        label("M O N T E  -  C A R L O", at(i, 0, 6) - u * 0.83, -left(u), 1.06)
    flush("Timing bridges")
group("04   /   Galerie du Portier")
ceramic = mat("Tunnel tiles", "b3afaa", .43, .06, grain=7)
grout = mat("Amber grout", "6a6863", .62)
for i in range(1445, 1826):
    strip(i, i + 1, -7, 7, 5.9, 5.9, slate if native else stone)
    strip(i, i + 1, -7, 7, 6.35, 6.35, ground)
    strip(i, i + 1, 6.27, 6.27, -1, 5.92, ceramic if native else ivory)
    if native:
        for side in (1, -1):
            if side < 0 and i <= 1610:
                strip(i, i + 1, -6.15, -6.15, .17, 2.18, ceramic)
                strip(i, i + 1, -6.15, -6.15, 4.7, 5.72, slate)
                strip(i, i + 1, -6.11, -6.11, 2.11, 2.22, steel)
                for h in (2.69, 3.23, 3.77, 4.31):
                    strip(i, i + 1, -6.33, -6.37, h, h + .068, steel)
            else:
                for j in range(9):
                    h = .79 + j * .542
                    strip(i, i + 1, side * 6.22, side * 6.22, h, h + .022, grout)
                if i % 2 == 0:
                    box(at(i, side * 6.225, 2.97), .032, .04, 5.16, grout, heading(i))
            if i % 3 == 0:
                box(at(i, side * 4.77, 5.67), 2.84, .52, .14, iron, heading(i))
    if i > 1610:
        strip(i, i + 1, -6.27, -6.27, -1, 5.92, ceramic if native else stone)
    if i % 3 == 0:
        box(at(i, 6.24, 3), 0.038, 0.06, 5.9, ground, heading(i))
    for sign in (-1, 1):
        strip(i, i + 1, sign * 6.3, sign * 5.03, 5.1, 5.89, stone)
        strip(i, i + 1, sign * 5, sign * 4.57, 5.65, 5.65, iron)
        if i % 2 == 0:
            box(at(i, sign * 4.77, 5.59), 0.94, 0.26, 0.13, lamp, heading(i))
    if i % 6 == 0:
        box(at(i, -6.17, 2.8), 1.32, 1.35, 6.6, stone, heading(i))
        box(at(i, 0, 5.97), 0.47, 13, 0.36, stone, heading(i))
        light("Gallery   •   " + str(i), at(i, 0, 5.48), 460 if i > 1609 else 165, 5, (1, 0.75, 0.44))
for dz in [1, 1.83, 2.66, 3.49, 4.32, 5.15]:
    for i in range(1445, 1826, 3):
        strip(i, i + 3, 6.235, 6.235, dz, dz + 0.024, ground)
for i in (1445, 1825):
    box(at(i, 0, 7), 1.55, 18, 2.36, ivory, heading(i))
    if native:
        box(at(i, 0, 6.05), 1.65, 18, .39, red, heading(i))
        for d in (-1, 1):
            box(at(i, d * 7.5, 4.1), 1.56, 2.31, 8.73, ivory, heading(i))
            box(at(i, d * 7.5, 2.72), 1.8, 2.33, .47, red, heading(i))
    label("M O N T E  -  C A R L O", at(i, 0, 7) - heading(i) * 0.82, -left(heading(i)), 1.23, bronze)
flush("Ventilation slots   •   tiled gallery   •   luminaires")


# Building frontages run left to right as seen from the street.
def facade(a, b, floors, wall, step=3.12, luxury=False, balcony=True, terrace=False):
    u = unit(b - a)
    front = -left(u)
    L = (b - a).length
    count = max(1, round(L / (4.25 if luxury else 3.65)))
    w = L / count
    for f in range(floors):
        p = a + Z * (f * step) + front * 0.08
        span(
            p + Z * 0.12,
            p + u * L + Z * 0.12,
            3.68 if terrace else 1.9 if balcony else 0.43,
            0.24,
            plaster,
        )
        if balcony:
            for z in [0.4, 0.92, 1.07]:
                span(
                    p + front * (1.69 if terrace else 0.89) + Z * z,
                    p + u * L + front * (1.69 if terrace else 0.89) + Z * z,
                    0.044,
                    0.055,
                    iron if luxury else steel,
                )
        for j in range(count):
            c = p + u * (j + 0.5) * w
            box(c + Z * step * 0.47, w * 0.78, 0.11, step * 0.76, choice(glasses), u)
            box(
                c + front * 0.09 + Z * step * 0.47, 0.065, 0.09, step * 0.76, plaster, u
            )
            if balcony:
                box(
                    c
                    + front * (0.81 if terrace else 0.43)
                    + u * (w * 0.5)
                    + Z * (step * 0.5),
                    0.18,
                    1.68 if terrace else 1,
                    step,
                    wall,
                    u,
                )
                for k in range(1, 6 if luxury else 3):
                    box(
                        c
                        + front * (1.69 if terrace else 0.89)
                        + u * w * (k / (6 if luxury else 3) - 0.5)
                        + Z * 0.67,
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
                box(
                    c + Z * step * 0.88 + front * 0.13, w * 0.91, 0.48, 0.19, plaster, u
                )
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
                    box(
                        c + front * 0.93 + Z * 0.73, w * 0.44, 0.26, 0.22, terracotta, u
                    )
                    box(c + front * 0.93 + Z * 0.9, w * 0.48, 0.3, 0.2, choice(leaf), u)


def block(
    a, b, depth, floors, wall, step=3.12, luxury=False, foundation=12, terrace=False
):
    u = unit(b - a)
    inward = left(u) * depth
    p = [a, b, b + inward, a + inward]
    H = floors * step
    solid([q - Z * foundation for q in p], [q + Z * H for q in p], wall, stone)
    facade(a, b, floors, wall, step, luxury, terrace=terrace)
    for x, y in [(p[1], p[2]), (p[3], p[0])]:
        facade(x, y, floors, wall, step, False, False)
    for v, w in ring(p):
        span(v + Z * H, w + Z * H, 0.45, 0.87, plaster)
    return p


group("05   /   Condamine & hillside")
for idx, base, H, d, points in data["houses"]:
    if idx in (8, 43, 27, 6, 9, 15, 16):
        continue
    # Retain the original random sequence for the surrounding buildings.
    start_v, start_f = len(verts), len(faces)
    p = [pt(x, y, base) for x, y in points]
    wall = choice(stucco)
    H = max(H, choice([11, 14, 17]) if d > 80 else 7)
    top = [q + Z * H for q in p]
    solid([q - Z * 15 for q in p], top, wall, choice([stone, plaster, terracotta, ground]))
    center = sum(p, V()) / len(p)
    box(center + Z * (H + 0.68), 4.2, 3.8, 1.5, stone)
    for a, b in ring(p):
        L = (a - b).length
        if L < 3:
            continue
        u = unit(b - a)
        n = -left(u)
        span(a + Z * H, b + Z * H, 0.32, 0.65, plaster)
        floors = max(2, round(H / 3.25))
        if d < 58 and L > 6 and (at(min(range(0, N, 15), key=lambda i: (at(i) - a).length)) - a).dot(n) > 0:
            facade(a, b, floors, wall, H / floors, False, H > 13)
        else:
            for j in range(floors):
                c = a + n * 0.06 + u * L * 0.5 + Z * ((j + 0.52) * H / floors)
                box(c, L * 0.85, 0.14, 1.56, choice(glasses), u)
                if d < 170:
                    box(c - Z * 0.97, L, 0.7, 0.21, plaster, u)
                    for k in range(1, int(L / 4)):
                        box(c + u * (4 * k - L * 0.5) + n * 0.08, 0.38, 0.24, 1.83, wall, u)
    if native and idx in (24, 29, 32, 34, 36, 154):  # Replaced with surveyed façades.
        del verts[start_v:]
        del faces[start_f:]
        del ids[start_f:]
    if len(verts) > 90000:
        flush("Quartier   •   " + str(idx))
flush("Terraces")
group("06   /   Place du Casino")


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


def palace(a, b, dep, floors, title):
    u = unit(b - a)
    F = -left(u)
    count = round((b - a).length / 4.6)
    w = (b - a).length / count
    H = 4.25 * floors
    p = block(a, b, dep, floors, ivory, 4.25, True)
    roof = [q + Z * H for q in p]
    mid = sum(roof, V()) / 4
    solid(roof, [q.lerp(mid, 0.19) + Z * 4 for q in roof], slate, stone)
    for k in range(count):
        c = a + u * w * (k + 0.5)
        # Street-level arches, capped stone pilasters and pedimented dormers.
        for j in range(10):

            def arc(t):
                return c + F * 1.03 + Z * (2.3 + sin(t) * 1.77) + u * (cos(t) * w * 0.46)

            rod(arc(j * pi / 10), arc((j + 1) * pi / 10), 0.16, plaster, 6)
        q = c + F * 1.03 + u * w * 0.49
        rod(q - Z * 1.2, q + Z * H, 0.23, plaster, 10)
        for h in [2.32, 4.25, H - 0.55, H]:
            box(q + Z * h, 0.76, 0.85, 0.27, white, u)
        box(c + Z * (H + 1.06), 1.84, 2.5, 2.47, ivory, u)
        box(c + Z * (H + 1.1) + F * 1.27, 1.27, 0.08, 1.82, glass, u)
        for j in [-1, 1]:
            rod(c + Z * (H + 2.2) + F * 1.32 + u * j * 1.17, c + Z * (H + 3.05) + F * 1.32, 0.18, plaster)
    for q in [a, b]:
        c = q - F * 1.7
        rod(c - Z * 6, c + Z * (H + 2), 3.53, ivory, 16)
        for f in range(floors + 1):
            rod(c + Z * (4.25 * f), c + Z * (4.25 * f + 0.35), 3.88, plaster, 16)
            for j in range(8):
                v = az(j * pi / 4)
                box(c + Z * (4.25 * f + 1.54) + v * 3.51, 1.41, 0.11, 1.8, glass, left(v))
        cupola(c + Z * (H + 2.4), 3.67, slate if floors == 5 else teal)
    c = (a + b) * 0.5 + Z * 4.85
    box(c + F * 2, 19, 5, 0.65, iron, u)
    box(c + F * 4.4, 19, 0.34, 1.1, iron, u)
    label(title, c + F * 4.59, u, 1.02, ivory)


palace(pt(-21, 26, 41), pt(-12, -43, 41), 21, 5, "H Ô T E L   D E   P A R I S")
palace(pt(89, -27, 41), pt(27, -25, 41), 30, 4, "C A S I N O   D E   M O N T E  -  C A R L O")
for k in range(3):
    p = pt(36 + k * 7, -42, 41.4)
    rod(p - Z * 5, p, 3.1, plaster, 30)
    rod(p, p + Z * 0.04, 2.9, aqua, 30)
    rod(p, p + Z * 2, 0.34, ivory)
    rod(p + Z * 1.94, p + Z * 2.33, 0.57, plaster, 24, 1.35)
flush("Belle Époque   •   Hôtel de Paris & Casino")
group("07   /   Fairmont & Mirabeau")
fronts = [
    pt(x, y, 17.25)
    for x, y in [(135, -79), (171, -79), (201, -80), (216, -86), (222, -97), (226, -122), (225, -149)]
]
for a, b in zip(fronts, fronts[1:]):
    a, b = b, a
    u = unit(b - a)
    # The seaward edge cantilevers over the portal. Recess the foot of
    # the hotel behind the gallery without moving the balconies above it.
    gallery = native and max(a.x, b.x) > 220
    block(a, b, 23, 5, plaster, 3.57, True, foundation=4.31 if gallery else 12, terrace=True)
    if gallery:
        depth = left(u) * 18.7
        support = [a, b, b + depth, a + depth]
        solid([p - Z * 13 for p in support], [p - Z * 4.27 for p in support], stone)
    c = (a + b) * 0.5 + Z * 18.11
    box(c, (a - b).length, 2, 1.3, iron, u)
    for j in range(int((a - b).length / 4)):
        q = a + u * (j * 4 + 2) + Z * 19.45 + left(u) * 2
        rod(q - Z * 1.5, q, 0.045, steel)
        rod(q, q + Z * 0.72, 1.91, white, 12, 0.05)
# Street frontage above the split in the roads, with light blue balconies.
apartments = block(pt(205, -144, 12), pt(198, -132, 12), 17, 10, stucco[4], 3.08, True)
block(pt(151, -112, 24), pt(129, -161, 24), 14, 5, ivory, 3.35, True)
block(pt(145, -211, 20), pt(130, -214, 20), 17, 14, stucco[0], 3.15, True)
for i in range(1165, 1246):
    strip(i, i + 1, -5.15, -5.15, -0.12, 0.82, ivory)
    strip(i, i + 1, -5.15, -5.68, 0.82, 0.82, plaster)
    strip(i, i + 1, -5.68, -7.07, 0.79, 0.79, leaf[0])
    strip(i, i + 1, 5.39, 8, -0.04, -0.04, stucco[0])
p = pt(191, -108, 18.77)
rod(p - Z * 2, p, 4.18, stone, 36)
rod(p, p + Z * 0.32, 4.32, plaster, 36)
rod(p + Z * 0.32, p + Z * 0.4, 4, leaf[1], 36)
flush("Les Spélugues   •   terraces & island")


sys.path.insert(0, str(root))
from fairmont import detail

detail(sys.modules[__name__], fronts, apartments, visitors)
sys.path.pop(0)


def animated_batch(name, kind, motion):
    # The Godot baker preserves these two per-point values through cell splitting.
    assert len(motion) == len(verts)
    ob = flush(name)
    ob["motion"] = kind
    attr = ob.data.attributes.new("motion", "FLOAT2", "POINT")
    attr.data.foreach_set("vector", [value for pair in motion for value in pair])


def flags(poles, name, width):
    for c in poles:
        rod(c - Z * 2, c + Z * 0.16, 0.045, chrome)
        rod(c + Z * 0.15, c + Z * 0.24, 0.07, chrome, 8, 0.03)
    flush(name + " poles")
    motion = []
    for c in poles:

        def cloth(j, k):
            x = j / 24
            z = k / 8
            motion.append((x, z))
            return c + X * (width * x) + Y * (sin(x * 7) * x * 0.19) - Z * width * (0.6 * z + 0.09 * x)

        for j in range(24):
            for k in range(8):
                poly(
                    [cloth(j, k), cloth(j + 1, k), cloth(j + 1, k + 1), cloth(j, k + 1)],
                    white if k >= 4 else red,
                )
    animated_batch(name, "Flags", motion)


fairmont = [pt(164 + 6 * i, -85, 29.4) for i in range(9)]
for c in fairmont:
    rod(c - Z * 14.9, c - Z * 2, 0.078, chrome)
flush("Fairmont masts")
flags(fairmont, "Fairmont colours", 2.8)

group("08   /   Port Hercule")


def yacht(x, y, u, L, fixed, width=None, index=0):
    stern = pt(x, y, -0.84)
    v = left(u)
    W = width or L * uniform(0.177, 0.235)
    if native:
        stern += u * 2.46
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

    if native:
        for side in (-1, 1):
            for a in (0.15, 0.38, 0.61):
                base = q(a, side * 0.515, 1.02)
                rod(base, base + Z * 1.1, 0.19, blue, 8, 0.15)
                rod(base + Z * 1.1, q(a, side * 0.48, 3.86), 0.024, ivory, 4)
            box(q(0.15, side * 0.25, 3.69), L * 0.065, W * 0.21, 0.53, white, u)
            box(q(0.18, side * 0.25, 4.12), 0.28, W * 0.21, 0.54, ivory, u)
            start = len(verts)
            anchor = stern - u * 1.76 + v * side * W * 0.54 + Z * 1.72
            rod(q(0.04, side * 0.39, 3.54), anchor, 0.047, ivory, 5)
            fixed.extend(i for i in range(start, len(verts)) if (V(verts[i]) - anchor).length < 0.06)
            start = len(verts)
            rod(anchor - Z * 0.05, anchor + Z * 0.32, 0.14, iron, 8)
            rod(anchor + Z * 0.32, anchor + Z * 0.38, 0.23, iron, 8)
            fixed.extend(range(start, len(verts)))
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

    if native:
        harbour.flybridge(site, q, u, v, L, W, z, index)


def old_berths():
    # Keep the cropped Fairmont study reproducible with its original seed.
    quays = [
        (-367, 310, 13, -1.65, -1.62, 17, 41),
        (-405, 352, 0.6, 12, -0.08, 7, 37),
        (-318, 454, 1.73, 13, 0.12, 14, 42),
        (-185, 462, 2.3, 15, 3.17, 11, 47),
        (-72, 280, 1.7, 16, -3.09, 10, 44),
        (-7, 492, 1, 17, 3.11, 8, 52),
        (-298, 687, 13, -1.85, 1.52, 7, 32),
        (-106, 630, 13, -1.75, 1.57, 8, 37),
    ]
    for x, y, dx, dy, angle, n, length in quays:
        yield (x, y), (x + dx * (n - 1), y + dy * (n - 1)), (
            (x + dx * j, y + dy * j, angle + uniform(-.05, .05), length + uniform(-7, 3), None, j)
            for j in range(n)
        )


if native:
    import harbour

for k, (a, b, boats) in enumerate(harbour.fleet() if native else old_berths()):
    if native:
        harbour.quay(site, pt(*a, .04), pt(*b, .04), 4.5)
    else:
        span(pt(*a, .04), pt(*b, .04), 4.5, 1.65, stone)
    flush("Quay   •   " + str(k + 1))
    pivots, fixed = [], []
    for x, y, angle, size, beam, key in boats:
        u = az(angle)
        yacht(x, y, u, size, fixed, beam, key)
        center = pt(x, y) + u * (size * .5 + (2.46 if native else 0))
        pivots.extend([(center.x, -center.y)] * (len(verts) - len(pivots)))
    # Zero pivot is reserved for the shore end of the lines and the bollards.
    for vertex in fixed:
        pivots[vertex] = (0, 0)
    animated_batch("Moorings   •   " + str(k + 1), "Yachts", pivots)
# Layered façades of the embankment below the Beau Rivage climb.
for i, j in [
    (1860, 1910),
    (1912, 1974),
    (1975, 2020),
    (2043, 2093),
    (2095, 2155),
    (2156, 2214),
    (2218, 2267),
    (2268, 2302),
]:
    a, b = at(j, 13), at(i, 13)
    a.z = b.z = min(a.z, b.z) - 0.5
    block(a, b, 9, 3 if i > 2050 else 6, choice(stucco), 3.24, True)
v0, f0 = len(verts), len(faces)
for i, j in [(260, 315), (316, 381), (382, 425), (428, 500), (503, 553), (557, 610), (611, 675)]:
    a, b = at(i, -12), at(j, -12)
    a.z = b.z = min(a.z, b.z) - 0.6
    block(a, b, 11, choice([4, 5, 7]), choice(stucco), 3.34, True)
if native:
    # Preserve the procedural sequence of the waterfront below. The native
    # scene replaces this row with individual fronts and a stepped gallery.
    del verts[v0:]
    del faces[f0:]
    del ids[f0:]
for i in range(1452, 1794, 32):
    a, b = at(i + 32, -7), at(i, -7)
    a.z = b.z = 12.6
    block(a, b, 17, choice([4, 5, 6]) if i < 1690 else 3, ivory, 3.14, foundation=0.12)
flush("Beau Rivage   •   Quai des États-Unis")


# Independent seed keeps the survey, planting and liveries stable as the crowd evolves.
fans = Random(2340)
skin = [mat("Skin " + str(i), c) for i, c in enumerate(["6c402e", "ad6644", "d89161", "f1b58a", "ffcca3"])]


def spectator(q, u, v, shirt, hair, motion):
    phase = fans.uniform(0.0, 6.28)
    tone = fans.choice(skin)
    height = fans.uniform(0.91, 1.08)
    shoulder = q + Z * (0.43 * height) - v * 0.065
    head = shoulder + Z * 0.21 - v * 0.042

    # Tapered seated silhouette, with a short neck and a cap or hair.
    def oval(p, w, d):
        return [p + u * (w * cos(j * pi / 3)) + v * (d * sin(j * pi / 3)) for j in range(6)]

    solid(oval(q, 0.17, 0.13), oval(shoulder, 0.216, 0.116), shirt)
    rod(shoulder, head, 0.066, tone, 5)
    rod(head - Z * 0.112, head + Z * 0.065, 0.084, tone, 6, 0.115)
    cap = fans.random() < 0.43
    rod(head + Z * 0.051, head + Z * 0.14, 0.124, shirt if cap else hair, 6, 0.083)
    if cap:
        box(head + Z * 0.058 - v * 0.103, 0.175, 0.154, 0.022, shirt, u)
    if fans.random() < 0.39:
        box(head - v * 0.095, 0.192, 0.036, 0.052, black, u)
    trousers = fans.choice([iron, blue, slate, stone])
    for side in [-1, 1]:
        hip = q + u * side * 0.09
        knee = hip - v * 0.34 + Z * 0.025
        ankle = knee - Z * 0.43 - v * 0.049
        rod(hip, knee, 0.104, trousers, 4, 0.077)
        rod(knee, ankle, 0.072, trousers, 4, 0.05)
        box(ankle - v * 0.058, 0.129, 0.218, 0.092, fans.choice([black, white]), u)
    # Lean from the waist while keeping the seat and feet still.
    for point in verts[len(motion) :]:
        motion.append((phase, -min(1.0, max(0, (point[2] - q.z) / 0.43))))
    for side in [-1, 1]:
        joint = shoulder + u * side * 0.176
        wave = fans.random() < 0.135
        elbow = joint + u * side * 0.055 - v * 0.12 + Z * (0.24 if wave else -0.245)
        hand = elbow - v * 0.08 + Z * 0.30 if wave else q - v * 0.28 + u * side * 0.084 + Z * 0.095
        rod(joint, elbow, 0.072, shirt, 5, 0.053)
        rod(elbow, hand, 0.053, tone, 5, 0.035)
        rod(hand, hand + Z * 0.09, 0.049, tone, 5, 0.043)
        # Positive weights identify raised arms. The shoulder stays attached.
        for point in verts[len(motion) :]:
            weight = max(0, point[2] - joint.z) if wave else 0
            motion.append((phase, weight if weight else -1))


def stands(i, side, rows, length):
    u = heading(i)
    v = -left(u) * side
    start = at(i, side * (19 if i == 120 else 9))
    people = []
    for j in range(rows):
        p = start + v * (j * 0.86) + Z * (1.5 + j * 0.49)
        box(p, length, 0.86, 0.58, steel, u)
        box(p + Z * 0.38, length, 0.49, 0.28, azure, u)
        for k in range(int(length / 0.61)):
            if k % 24 < 3 or rng.random() < 0.14:
                continue
            q = p + u * (k * 0.61 - length * 0.5) + Z * 0.52
            shirt = choice([red, black, white, blue, white, azure, stucco[0], ivory])
            people.append((q, shirt, choice([cedar, stone, ivory, black])))
    for k in range(0, length, 4):
        a = start + u * (k - length * 0.5)
        rod(a - Z, p + u * (k - length * 0.5), 0.18, steel)
        rod(a + v * (rows - 1) * 0.86 - Z * 4, p + u * (k - length * 0.5), 0.14, steel)
    flush("Tribune   •   " + str(i))
    poles = [p + u * k + v * 0.37 + Z * 3.7 for k in range(-length // 2 + 3, length // 2, 8)]
    for c in poles:
        rod(c - Z * 3.9, c - Z * 2, 0.052, chrome)
    flags(poles, "Tribune colours " + str(i), 2.05)
    motion = []
    for q, shirt, hair in people:
        spectator(q, u, v, shirt, hair, motion)
    animated_batch("Spectators " + str(i), "Fans", motion)
    # A much lighter silhouette for cameras on the far side of the harbour.
    for q, shirt, hair in people:
        box(q + Z * 0.2, 0.41, 0.3, 0.54, shirt, u)
        box(q + Z * 0.64 - v * 0.09, 0.224, 0.219, 0.275, hair, u)
    far = flush("Distant spectators " + str(i))
    far["distant_crowd"] = True
    far.hide_render = True
    far.hide_set(True)


tribunes = [
    (2340, 1, 12, 32),
    (2380, 1, 14, 38),
    (2421, 1, 13, 39),
    (2460, 1, 10, 30),
    (2545, -1, 9, 35),
    (2690, -1, 8, 37),
    (2750, -1, 8, 28),
    (120, 1, 8, 32),
]
for args in tribunes:
    stands(*args)
box(pt(-414, 536, 0.23), 23, 51, 0.28, aqua)
for k in range(9):
    box(pt(-424 + k * 2.5, 536, 0.39), 0.12, 48, 0.055, blue)
# Recess garages behind the apron. Keep the through lane clear of the old block.
for j, s in enumerate(range(523, 691, 8)):
    k = min(range(len(pit)), key=lambda i: abs(pit[i].y+s))
    p = pit_edge(k, -12.5)
    u = unit(pit[k+2]-pit[k-2])
    front = -left(u)
    box(p + Z*3.86, 8.12, 9.5, 7.8, white, u)
    box(p + Z*7.93, 8.18, 10.8, 0.45, white, u)
    box(p + front*4.81 + Z*2.01, 7.4, 0.12, 3.89, iron, u)
    box(p + front*4.98 + Z*4.36, 8, 1.38, 0.55, [red, blue, black, azure, yellow][j//2%5], u)
    box(p + front*4.81 + Z*6.3, 7.61, 0.22, 2.28, glass, u)
    for side in (-1, 1):
        box(p + front*4.98 + u*side*3.86 + Z*2.17, 0.32, 0.58, 4.33, steel, u)
flush("Stade Nautique   •   pit buildings")
group("09   /   Jardins & pins parasols")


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


Palm, Pine, Shrub = map(prototype, [palm, pine, shrub])
for x, y, h in data["trees"]:
    plant(Pine, pt(x, y, h), uniform(0.55, 1.48))
for i, j, step, side, species in [
    (8, 151, 14, 1, Pine),
    (340, 772, 15, 1, Palm),
    (772, 832, 12, 1, Pine),
    (887, 1015, 13, -1, Palm),
    (970, 1079, 10, 1, Pine),
    (1115, 1188, 7, 1, Pine),
    (1837, 2020, 15, 1, Pine),
    (2100, 2300, 13, -1, Pine),
    (3050, 3140, 12, -1, Pine),
]:
    for k in range(i, j, step):
        p = at(k, side * (20 if k < 151 else 8.9), -0.29)
        plant(species, p, uniform(0.77, 1.25))
        plant(Shrub, p, 1.25)
for j in range(30):
    p = pt(191, -108, 19.15) + az(j * 2.4) * uniform(0.3, 3.07)
    plant(Shrub, p, uniform(0.43, 1.18))
plant(Palm, pt(191, -108, 19.02), 1.09)
for j in range(37):
    i = 1166 + 2 * j
    plant(Shrub, at(i, -6.4, 0.97), uniform(0.41, 0.71))
for j in range(16):
    p = pt(172, -134, 18).lerp(pt(188, -111, 18.5), j / 15)
    plant(Shrub, p, 0.89)
for j in range(26):
    p = pt(144 + uniform(-19, 14), -111 + uniform(-10, 19), 23)
    plant(Pine, p, uniform(0.9, 1.7))
for p in [pt(18, -21, 41), pt(17, -7, 41), pt(16, -33, 41), pt(7, -56, 41), pt(34, -53, 41), pt(38, -40, 41)]:
    rod(p - Z * 3, p + Z * 0.34, 2.33, plaster, 16)
    plant(Palm, p + Z * 0.31, 1.46)
    plant(Shrub, p + Z * 0.33, 1.59)
for j in range(36):
    p = pt(uniform(-10, 23), uniform(30, 69), 40)
    plant(Pine, p, uniform(0.77, 1.35))
for j in range(9):
    p = pt(154 + j * 7, -84, 18.1)
    plant(Shrub, p, 1.95)
flush("Jardinières")
group("10   /   Street furniture & terraces")
for i in range(0, N, 27):
    if 1440 < i < 1830 or 1150 < i < 1260:
        continue
    side = choice([1, -1])
    p = at(i, side * (18 if i < 218 else 6.42), -0.35)
    if pit_tree.find((p.x, p.y, 0))[2] < 4.0:
        continue
    if 650 < i < 1070:
        rod(p - Z, p + Z * 4.6, 0.094, iron, 7, 0.068)
        for j in (-1, 0, 1):
            c = p + Z * (4.42 if j else 4.94) + X * j * 0.69
            rod(p + Z * 4, c, 0.042, iron, 6)
            rod(c, c + Z * 0.46, 0.14, ivory, 6, 0.24)
            rod(c + Z * 0.46, c + Z * 0.7, 0.26, iron, 6, 0.044)
    else:
        q = p + Z * 7.8
        rod(p - Z * 2, q, 0.095, steel, 8, 0.054)
        rod(q, q + left(heading(i)) * side * 1.46 + Z * 0.31, 0.05, steel, 6)
        box(q + left(heading(i)) * side * 1.46 + Z * 0.31, 0.37, 0.91, 0.15, iron, heading(i))
for i in range(1170, 1252):
    strip(i, i + 1, -5.66, -5.66, 0.85, -4, ivory)
# Arcade at the foot of Mirabeau, stepped retaining wall and balustrades.
for i in range(1130, 1187):
    strip(i, i + 1, 6.76, 6.76, -4, 2.41, stone)
    strip(i, i + 1, 6.69, 6.69, 2.4, 2.59, plaster)
    if i % 2 == 0:
        rod(at(i, 6.76, 2.39), at(i, 6.76, 3.64), 0.05, iron)
    rod(at(i, 6.76, 3.62), at(i + 1, 6.76, 3.62), 0.047, iron, 5)
block(pt(201, -167, 11), pt(184, -151, 11), 11, 9, stucco[2], 3.31, True)
for i in range(3):
    a = pt(190 + i * 23, -237, 9)
    block(a, a - X * 21, 16, choice([7, 12, 15]), choice(stucco), 3.23, True)
flush("Street lamps   •   Mirabeau")
# Last bend, pedestrian bridge, podium and the pale stone church below the climb.
group("10   /   Street furniture & terraces")
block(pt(-301, 801, 2), pt(-365, 801, 2), 14, 5, stucco[0], 3.46, True)
block(pt(-343, 759, 1), pt(-320, 759, 1), 9, 2, ivory, 3.29, True)
if not native:
    label("L A    R A S C A S S E", pt(-335, 760.2, 6), X, 1.01, iron)
for s in [-1, 1]:
    box(at(3193, s * 6, 3), 2, 1, 6, white, heading(3193))
box(at(3193, 0, 6.5), 4, 15, 1.15, white, heading(3193))
if native:
    for d in (-1, 1):
        c = at(3193, 0, 6.57) - heading(3193) * 2.01 * d
        graphics.panel(c, -left(heading(3193)) * d, 15, 1.27, "time", 3)
    box(at(3193, 0, 8.16), 4.14, 15.06, .19, steel, heading(3193))
for k in range(24):
    box(at(3193, k * 0.58 - 6.75, 7.58), 4, 0.047, 1.24, steel, heading(3193))
v0, f0 = len(verts), len(faces)
a = pt(-480, 265, 5)
block(a, a + X * 15, 16, 2, ivory, 3.74)
rod(a + X * 3, a + X * 3 + Z * 16, 2.75, plaster, 8)
rod(a + X * 3 + Z * 16, a + X * 3 + Z * 21, 3.25, slate, 8, 0.05)
if native:
    del verts[v0:]
    del faces[f0:]
    del ids[f0:]
for x, y, h in [(-476, 263, 22), (-319, 793, 4), (-276, 753, 6)]:
    plant(Pine, pt(x, y, h - 6), 1.16)
for i in range(6):
    a = pt(-440 + 53 * i, 195 - 9 * i, 23 + i * 3)
    block(a, a + X * 48, 16, choice([5, 6, 8, 11]), choice(stucco), 3.24, True)
for i in range(1815, 2015, 12):
    plant(Pine, at(i, 17, 8.5), uniform(0.95, 1.46))
for i in range(2110, 2305, 10):
    plant(Palm, at(i, 9, 0.19), uniform(0.82, 1.04))
# Quay paving and bollards alongside the berths.
for i in range(2110, 2305):
    strip(i, i + 1, -5.88, -10, -0.14, -0.14, stone)
    if i % 7 == 0:
        rod(at(i, -9.65, -0.28), at(i, -9.65, 0.48), 0.19, iron)
        rod(at(i, -9.65, 0.44), at(i, -9.65, 0.51), 0.26, iron)
flush("Quays   •   Sainte Dévote & La Rascasse")
# Low flowering bank and stone wall between the two levels at the hairpin.
a = pt(174, -134, 20.2)
b = pt(189, -109, 19.3)
for k in range(20):
    p = a.lerp(b, k / 20)
    box(p - Z * 3, 1.63, 3.3, 5.7, ivory, unit(b - a))
    plant(Shrub, p - Z * 0.3, uniform(1.16, 1.58))
for j in range(45):
    p = pt(191, -108, 19.96) + az(j * 2.399) * uniform(1.63, 3.61)
    for k in range(6):
        c = p + az(k) * 0.16
        color = choice([white, red, red, stucco[0]])
        if not study_dir:
            box(c, 0.16, 0.16, 0.115, color)
for j in range(14):
    p = pt(211 + uniform(-2, 5), -108 - j * 1.46, 16)
    plant(Shrub, p, uniform(1.01, 1.92))
for k in range(8):
    p = pt(170 + 3 * k, -171, 13)
    if k > 4:
        plant(Palm, p, 1.17)
flush("Jardins de la Petite Afrique")
group("02   /   Circuit de Monaco")
scuffs = [
    mat("Braking dust " + str(i), t, 0.84, grain=21)
    for i, t in enumerate(["494a50", "48494e", "45464a", "4b4d51"])
]
for a, b, side in turns:
    for k in range(11):
        delta = uniform(-1.21, 1.21)
        width = uniform(0.048, 0.29)
        start = a - rng.randint(0, 16)
        end = b + rng.randint(0, 13)

        def tyre(i):
            return delta + side * (0.38 - 1.83 * cos(2 * pi * (i - start) / (end - start)))

        if native or a == 1183:  # Native asphalt already carries continuous rubber wear.
            continue
        for i in range(start, end):
            rr, ss = tyre(i), tyre(i + 1)
            dz = 0.002 + 0.00068 * k
            poly(
                [at(i, rr, dz), at(i, rr + width, dz), at(i + 1, ss + width, dz), at(i + 1, ss, dz)],
                scuffs[k % 4],
            )
for i in range(0, N, 17):
    for r in [-4.69, 4.69]:
        box(at(i, r, 0.018), 0.75, 0.29, 0.018, iron, heading(i))
        for k in range(8):
            box(at(i, r, 0.033) + heading(i) * (0.085 * k - 0.32), 0.028, 0.29, 0.018, steel, heading(i))
flush("Braking marks   •   drains")
group("09   /   Jardins & pins parasols")
# Terraced planting along the cliff at Beau Rivage.
for j in range(83):
    i = 1840 + 4 * j
    for offset in (21, 26):
        p = at(i, offset, 7 + (0.4 if offset == 21 else 4.2))
        plant(Pine, p, uniform(0.71, 1.42))
for i in range(12):
    plant(Pine, at(1114 + i * 3, 9.7, -1), uniform(0.8, 1.27))
for i in range(1168, 1186, 2):
    plant(Shrub, at(i, 6.95, 2.5), 0.87)
for i in range(10):
    plant(Palm, pt(214, -104 - i * 2, 16.1), uniform(0.65, 1.2))
group("10   /   Street furniture & terraces")
# Balconies at Mirabeau and the terraces overlooking the switchback.
mirabeau = block(pt(166, -209, 19), pt(134, -214, 19), 16, 7, stucco[2], 3.15, True)
facade(mirabeau[2], mirabeau[3], 7, stucco[2], 3.15, True)
# Plant the retaining bank below the hotel entry, at the height of the street.
for k in range(16):
    plant(Shrub, pt(165.5, -84 - k * 1.05, 20.12), uniform(1.24, 1.76))
for k in range(4):
    plant(Palm, pt(164.6, -85 - k * 4.1, 20.18), uniform(.67, .92))
flush("Mirabeau   •   terraces")
group("11   /   Riviera daylight")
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


first = camera(1, "01  Fairmont", pt(207, -87, 32.9), pt(184, -118, 20.1), 23)
camera(25, "02  Hôtel de Paris", pt(24, -47, 46.3), pt(-11, -6, 51.5), 22)
camera(49, "03  Port Hercule", pt(-456, 396, 60), pt(-296, 352, 7), 24)
camera(73, "04  Galerie", at(1566, 0.52, 1.38), at(1586, 0, 1.8), 19)
camera(97, "05  Spélugues", at(1168, 0, 1.43), at(1191, -1, 2.65), 22)
camera(121, "06  The circuit", pt(676, 1110, 870), pt(-125, 268, 4), 31)
cam = camera(145, "07  Parcours", at(0), at(6), 18)
last = None
for i in range(N + 1):
    aim(cam, at(i, 0, 1.42), at(i + 7, 0, 1.46))
    if last and cam.rotation_quaternion.dot(last) < 0:
        cam.rotation_quaternion.negate()
    last = cam.rotation_quaternion.copy()
    for k in ["location", "rotation_quaternion"]:
        cam.keyframe_insert(k, frame=i + 145)
names = [
    "Sainte Dévote", "Beau Rivage", "Massenet", "Casino", "Mirabeau Haute",
    "Fairmont", "Mirabeau Bas", "Portier", "Tunnel", "Nouvelle Chicane",
    "Nouvelle Chicane · sortie", "Tabac", "Louis Chiron · entry", "Louis Chiron · exit",
    "Piscine right", "Piscine left", "Rascasse approach", "La Rascasse", "Antony Noghès",
]
for number, (i, name) in enumerate(zip(data["turns"], names, strict=True), 1):
    scene.timeline_markers.new(f"T{number:02}  {name}", frame=i + 145)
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
        space.region_3d.view_location = pt(184, -115, 19)
        space.region_3d.view_distance = 65
bpy.data.texts.load(str(root.parents[1] / "public/credits.html"), internal=True)
if (root / "README.md").exists():
    bpy.data.texts.load(str(root / "README.md"), internal=True)
bpy.context.preferences.filepaths.save_version = 0
if native:
    # Keep the full tour and animation attributes. Replace the study's static
    # details here and let the native baker instance the textured assets.
    for ob in list(scene.objects):
        x, y, _ = ob.location
        if (
            (ob.name.startswith("pine") and 120 < x < 244 and 64 < y < 192)
            or (ob.name.startswith("shrub") and 118 < x < 250 and 68 < y < 175)
            or (ob.name.startswith("palm") and abs(x - 191) < 0.1 and abs(y - 108) < 1)
        ):
            bpy.data.objects.remove(ob, do_unlink=True)
    with bpy.data.libraries.load(str(root / "study/Fairmont.blend")) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith((
            "Fairmont · terraced walkway", "Jardin · rosettes", "Fairmont · painted kerb",
            "Phoenix · pinnate crown", "Yellow flag · furled",
        ))]
    for ob in dst.objects:
        scene.collection.objects.link(ob)
        if ob.parent:
            ob.data.transform(ob.parent.matrix_local @ ob.matrix_local)
            ob.parent = None
            ob.matrix_basis.identity()
    sys.path[:0] = [str(root), str(root.parent)]
    from riviera import Riviera
    Riviera(site).build(study_dir)
    graphics.flush("Grand Prix de Monaco · trackside graphics")
    bpy.ops.wm.save_as_mainfile(filepath=str(study_dir / "native.blend"), compress=True)
elif study_dir:
    sys.path.insert(0, str(root))
    from study.base import crop

    crop(scene, visitors, study_dir)
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "MonteCarlo.blend"), compress=True)
