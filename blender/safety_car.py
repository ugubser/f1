"""Original Monza safety coupé and working light kit. Blender 4.5, metres.

The paint, long bonnet and light bar take cues from the 2024 safety car.
The shell, glazing, lettering, wheels and lamp geometry are drawn here.
"""

import math
import sys
from pathlib import Path

import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from racing_mesh import (  # noqa: E402
    add,
    box,
    export,
    face,
    material,
    mesh,
    oval,
    shell,
    steel,
    tube,
    visor,
)

DEST = Path(__file__).resolve().parents[1] / "godot/art/monza/SafetyCar.glb"
PAINT, GREEN, LIME = "008276", "05534e", "d4ff26"
GLASS, GLINT, BLACK, GRILLE = "173341", "47616e", "0a1016", "222932"
RED, AMBER, SILVER, WHITE = "ef2036", "ffad16", "bac6d2", "f6feff"


rubber = material("Tyre", 0.86, 0.01)


def section(values, x):
    for a, b in zip(values, values[1:]):
        if a[0] <= x <= b[0]:
            t = (x - a[0]) / (b[0] - a[0])
            return [u + (v - u) * t for u, v in zip(a[1:], b[1:])]
    raise ValueError(x)


def sweep(rings, finishes, ends):
    for a, b in zip(rings, rings[1:]):
        for i, (color, finish) in enumerate(finishes):
            face((a[i - 1], a[i], b[i], b[i - 1]), color, finish)
    for i in [0, -1]:
        face(rings[i], ends, shell, False)


def shell_panels():
    # Length, half breadth, centre line, shoulder. Double curvature over
    # the wheelarches keeps the outer wing proud of the bonnet.
    profile = [
        (-2.26, 0.72, 0.815, 0.758),
        (-2.21, 0.86, 0.838, 0.793),
        (-2.04, 0.964, 0.80, 0.824),
        (-1.73, 1.012, 0.80, 0.86),
        (-1.38, 1.02, 0.80, 0.892),
        (-1.02, 0.997, 0.793, 0.863),
        (-0.72, 0.976, 0.782, 0.809),
        (-0.08, 0.967, 0.79, 0.78),
        (0.53, 0.981, 0.811, 0.777),
        (0.91, 0.996, 0.791, 0.817),
        (1.33, 1.014, 0.74, 0.852),
        (1.62, 1.005, 0.715, 0.828),
        (1.83, 0.984, 0.673, 0.749),
        (2.08, 0.922, 0.61, 0.654),
        (2.23, 0.83, 0.561, 0.556),
        (2.29, 0.704, 0.496, 0.49),
    ]
    rings = []
    stations = {x for x, *_ in profile}
    for hub in (-1.35, 1.35):
        for i in range(25):
            stations.add(hub + 0.416 * math.cos(math.pi * i / 24))
        for side in (-1, 1):
            stations.add(hub + 0.425 * side)
    for x in sorted(stations):
        w, hood, wing = section(profile, x)
        d = abs(abs(x) - 1.35)
        low = 0.35 + math.sqrt(max(0, 0.416**2 - d**2)) if d < 0.417 else 0.157
        y = max(low + 0.04, min(hood, wing) - 0.068)
        flank = [
            (w * 0.55, 0.157),
            (w * 0.92, low),
            (w * 0.98, low + 0.024),
            (w * 0.973, low + (y - low) * 0.49),
            (w, max(y, low + 0.03)),
            (w * 0.975, wing - 0.033),
            (w * 0.875, wing),
            (w * 0.685, (wing + hood) * 0.5),
            (w * 0.56, hood - 0.018),
            (w * 0.495, hood + 0.007),
        ]
        loop = flank + [(0, hood + 0.027)] + [(-z, h) for z, h in flank[::-1]]
        rings.append([add((x, h, z)) for z, h in loop])
    sweep(
        rings,
        [(BLACK, rubber)] * 2
        + [(GREEN, shell)]
        + [(PAINT, shell)] * 16
        + [(GREEN, shell), (BLACK, rubber)],
        PAINT,
    )
    # Glasshouse pulled inward above the belt, with swept C pillars.
    rings = []
    for x, width, base, top in [
        (-1.82, 0.69, 0.785, 0.826),
        (-1.56, 0.793, 0.78, 0.923),
        (-1.09, 0.844, 0.784, 1.129),
        (-0.72, 0.86, 0.78, 1.262),
        (-0.42, 0.869, 0.761, 1.308),
        (-0.1, 0.873, 0.76, 1.31),
        (0.143, 0.87, 0.767, 1.277),
        (0.32, 0.85, 0.77, 1.195),
        (0.62, 0.841, 0.771, 1.003),
        (0.88, 0.833, 0.782, 0.822),
    ]:
        inset = 0.18 * (top - base) / 0.53
        edge = [
            (width, base),
            (width - 0.008, base + 0.04),
            (width - inset, max(top - 0.106, base + 0.027)),
            (width - inset - 0.062, max(top - 0.046, base + 0.03)),
            (0.43, top - 0.013),
        ]
        shape = edge + [(0, top)] + [(-z, y) for z, y in edge[::-1]]
        rings.append([add((x, y, z)) for z, y in shape])
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(11):
            glass = j in [2, 9] or ((i < 3 or i >= 6) and 4 <= j <= 7)
            if i < 2 and j in [2, 9]:
                glass = False
            mat = visor if glass else shell
            ink = (
                (GLINT if i in [2, 6] and j not in [2, 9] else GLASS)
                if glass
                else PAINT
            )
            face((a[j - 1], a[j], b[j], b[j - 1]), ink, mat)
    for row in [rings[0], rings[-1]]:
        face(row, PAINT, shell, False)


def trim():
    for sign in [-1, 1]:
        tube((-0.64, 0.826, 0.89 * sign), (-0.53, 1.205, 0.70 * sign), 0.034, BLACK)
        tube((0.788, 0.819, 0.84 * sign), (0.136, 1.181, 0.714 * sign), 0.03, PAINT)
        tube((0.56, 0.832, 0.83 * sign), (0.47, 0.906, 1.06 * sign), 0.03, GRILLE)
        oval((0.454, 0.921, 1.057 * sign), (0.116, 0.061, 0.116), BLACK, visor)
        oval((0.427, 0.939, 1.06 * sign), (0.114, 0.048, 0.115), PAINT, shell)
        oval((0.349, 0.92, 1.06 * sign), (0.009, 0.038, 0.084), GLINT, visor)
        box((0, 0.169, 0.967 * sign), (1.86, 0.114, 0.098), GRILLE)
        box((0, 0.138, 1.016 * sign), (1.86, 0.021, 0.009), LIME)
        tube((-0.876, 0.227, 0.965 * sign), (0.618, 0.341, 0.968 * sign), 0.022, GREEN)
        tube((-0.682, 0.714, 0.981 * sign), (-0.552, 0.711, 0.981 * sign), 0.012, BLACK)
        for x in [0.723, 0.77, 0.817]:
            tube(
                (x, 0.685, 0.998 * sign), (x + 0.044, 0.56, 0.991 * sign), 0.016, GRILLE
            )
        for x in [-1.35, 1.35]:
            tube((x, 0.352, 0), (x, 0.352, 0.694 * sign), 0.4, BLACK, rubber, n=32)
            for i in range(24):
                a, b = math.pi * i / 24, math.pi * (i + 1) / 24
                z = 0.968 * sign
                tube(
                    (x + 0.418 * math.cos(a), 0.35 + 0.418 * math.sin(a), z),
                    (x + 0.418 * math.cos(b), 0.35 + 0.418 * math.sin(b), z),
                    0.022,
                    GREEN,
                )
        tube(
            (0.95, 0.812, 0.38 * sign), (1.96, 0.657, 0.308 * sign), 0.011, GREEN, shell
        )
        for i in range(6):
            box(
                (1.13 + 0.045 * i, 0.789 - 0.007 * i, 0.461 * sign),
                (0.021, 0.014, 0.146),
                BLACK,
            )
        # Lower outer cheeks and a narrow contrasting splitter.
        oval((2.082, 0.318, 0.814 * sign), (0.134, 0.164, 0.095), BLACK, steel)
        box((2.09, 0.136, 0.814 * sign), (0.345, 0.074, 0.185), BLACK)
        tube((2.31, 0.129, 0.643 * sign), (2.147, 0.128, 0.898 * sign), 0.013, LIME)
        tube(
            (2.259, 0.569, 0.626 * sign),
            (1.862, 0.747, 0.836 * sign),
            0.076,
            GLASS,
            visor,
        )
        tube(
            (2.297, 0.633, 0.624 * sign),
            (1.88, 0.821, 0.854 * sign),
            0.016,
            WHITE,
            shell,
        )
        tube(
            (2.3, 0.63, 0.624 * sign), (2.31, 0.553, 0.676 * sign), 0.014, WHITE, shell
        )
        tube((2.277, 0.55, 0.625 * sign), (1.966, 0.712, 0.829 * sign), 0.014, SILVER)
        # Wing stanchions, endplates and rear extractor.
        tube((-1.841, 0.807, 0.512 * sign), (-2.005, 1.067, 0.512 * sign), 0.032, BLACK)
        box((-2.045, 1.065, 0.954 * sign), (0.279, 0.131, 0.02), GREEN)
        oval((-2.153, 0.389, 0.796 * sign), (0.09, 0.138, 0.104), GRILLE, steel)
        for offset in [0.553, 0.706]:
            tube(
                (-2.282, 0.296, offset * sign),
                (-2.12, 0.296, offset * sign),
                0.073,
                SILVER,
            )
            tube(
                (-2.29, 0.296, offset * sign),
                (-2.195, 0.296, offset * sign),
                0.058,
                BLACK,
            )
        tube((-2.259, 0.176, 0.432 * sign), (-2.19, 0.117, 0.841 * sign), 0.015, LIME)
    box((2.301, 0.333, 0), (0.032, 0.334, 1.393), BLACK)
    for i in range(7):
        box(
            (2.331, 0.192 + i * 0.049, 0),
            (0.035, 0.012, 1.419 - 0.028 * abs(i - 2)),
            GRILLE,
            steel,
        )
    for i in range(-5, 6):
        box((2.326, 0.332, i * 0.123), (0.013, 0.279, 0.009), SILVER, steel)
    box((2.214, 0.124, 0), (0.238, 0.05, 1.381), BLACK)
    box((2.334, 0.137, 0), (0.011, 0.026, 1.376), LIME)
    box((-2.164, 0.218, 0), (0.186, 0.19, 1.664), BLACK)
    for i in range(-3, 4):
        box((-2.197, 0.167, i * 0.133), (0.215, 0.129, 0.016), GRILLE)
    box((-2.275, 0.437, 0), (0.041, 0.134, 0.68), BLACK)
    box((-2.281, 0.736, 0), (0.044, 0.084, 1.50), BLACK)
    box((-2.042, 1.06, 0), (0.231, 0.054, 1.897), BLACK)
    box((-2.16, 1.085, 0), (0.017, 0.033, 1.905), LIME)
    oval((-0.269, 1.334, 0), (0.157, 0.058, 0.644), BLACK, steel)
    box((-0.274, 1.391, 0), (0.193, 0.085, 1.113), GRILLE)
    tube((-0.737, 1.232, 0), (-0.871, 1.556, 0), 0.007, BLACK)
    mesh("Body")


def lights():
    for sign, name in [(-1, "AmberL"), (1, "AmberR")]:
        box((-0.276, 1.396, sign * 0.302), (0.212, 0.072, 0.508), AMBER)
        for offset in [0.09, 0.174, 0.258, 0.342, 0.426, 0.51]:
            box((-0.39, 1.397, sign * offset), (0.018, 0.064, 0.034), WHITE)
        box((-2.291, 0.434, 0.401 * sign), (0.033, 0.074, 0.083), AMBER)
        mesh(name)
    box((-2.311, 0.745, 0), (0.023, 0.033, 1.39), RED)
    for sign in [-1, 1]:
        tube((-2.31, 0.742, 0.676 * sign), (-2.24, 0.662, 0.829 * sign), 0.021, RED)
        tube((-2.24, 0.662, 0.829 * sign), (-1.975, 0.685, 0.985 * sign), 0.026, RED)
        tube((-2.247, 0.689, 0.76 * sign), (-2.28, 0.683, 0.487 * sign), 0.011, RED)
    box((-2.285, 0.181, 0), (0.034, 0.048, 0.105), RED)
    mesh("Brake")


def wheel():
    tube((0, 0, -0.142), (0, 0, 0.142), 0.355, "171921", rubber, n=48)
    for sign in [-1, 1]:
        for z, radius, rgb in [
            (0.148, 0.345, "30333a"),
            (0.151, 0.329, "171a1e"),
            (0.155, 0.271, SILVER),
            (0.158, 0.259, BLACK),
            (0.159, 0.199, GRILLE),
            (0.17, 0.06, SILVER),
            (0.178, 0.034, BLACK),
        ]:
            tube(
                (0, 0, 0.107 * sign),
                (0, 0, z * sign),
                radius,
                rgb,
                rubber if radius > 0.31 else steel,
                n=36,
            )
        for i in range(10):
            a = math.tau * i / 10
            for s in [-1, 1]:
                b = a + 0.119 * s
                tube(
                    (0.04 * math.cos(a), 0.04 * math.sin(a), 0.164 * sign),
                    (0.255 * math.cos(b), 0.255 * math.sin(b), 0.167 * sign),
                    0.010,
                    SILVER,
                    n=5,
                )
    mesh("Wheel")


def lettering(title, location, right, up, size):
    # Convert Blender's built-in vector lettering to white painted strokes.
    font = bpy.data.curves.new("Mark", "FONT")
    font.body, font.size, font.align_x, font.shear = title, size, "CENTER", 0.17
    font.space_character = 1.09
    font.resolution_u = 3
    obj = bpy.data.objects.new("Stencil", font)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.update()
    geo = obj.to_mesh()
    offset = []
    for v in geo.vertices:
        p = [
            origin + v.co.x * dx + v.co.y * dy
            for origin, dx, dy in zip(location, right, up)
        ]
        offset.append(add(p))
    for poly in geo.polygons:
        face([offset[i] for i in poly.vertices], WHITE, shell, False)
    obj.to_mesh_clear()
    bpy.data.objects.remove(obj, do_unlink=True)


shell_panels()
trim()
wheel()
lights()
lettering("SAFETY CAR", (-2.302, 0.413, 0), (0, 0, 1), (0, 1, 0), 0.094)
lettering("R A C E   C O N T R O L", (-2.272, 0.59, 0), (0, 0, 1), (0, 1, 0), 0.064)
for sign in [-1, 1]:
    lettering(
        "SAFETY CAR", (-0.107, 0.507, 0.994 * sign), (sign, 0, 0), (0, 1, 0), 0.219
    )
    lettering(
        "R A C E   C O N T R O L",
        (-0.107, 0.412, 0.986 * sign),
        (sign, 0, 0),
        (0, 1, 0),
        0.067,
    )
mesh("Livery")
export(DEST)
