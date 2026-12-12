"""Detailed helmet shell, wing fittings, carbon edge trim and sidewall markings."""

import bpy
from math import pi, sin, cos, copysign


def detail(root, wheels):
    collection = root.users_collection[0]
    mats = []
    for name, color, metal, rough in [
        ("Vermilion lacquer", (0.68, 0.004, 0.009), 0.2, 0.23),
        ("Carbon lip", (0.008, 0.008, 0.012), 0.23, 0.3),
        ("Ivory pinstripe", (0.91, 0.92, 0.93), 0.12, 0.28),
        ("Giallo", (0.88, 0.58, 0.015), 0.23, 0.23),
        ("Screw heads", (0.3, 0.33, 0.36), 0.79, 0.27),
        ("Smoked visor", (0.019, 0.027, 0.065), 0.82, 0.095),
        ("Hard · sidewall", (0.6, 0.59, 0.58), 0.0, 0.67),
    ]:
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*color, 1)
        m.use_nodes = True
        sh = m.node_tree.nodes.get("Principled BSDF")
        sh.inputs["Base Color"].default_value = m.diffuse_color
        sh.inputs["Roughness"].default_value = rough
        sh.inputs["Metallic"].default_value = metal
        mats.append(m)

    def surface(name, parent, nu, nv, fn, color):
        pts = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
        faces = []
        for j in range(nv):
            for i in range(nu):
                k = j * (nu + 1) + i
                faces.append([k, k + 1, k + nu + 2, k + nu + 1])
        geo = bpy.data.meshes.new(name)
        geo.from_pydata(pts, [], faces)
        geo.materials.append(mats[color])
        for f in geo.polygons:
            f.use_smooth = True
        geo.update()
        o = bpy.data.objects.new(name, geo)
        collection.objects.link(o)
        o.parent = parent
        return o

    def tube(name, points, radius, color):
        g = bpy.data.curves.new(name, "CURVE")
        g.dimensions = "3D"
        g.bevel_depth = radius
        g.bevel_resolution = 2
        g.materials.append(mats[color])
        path = g.splines.new("POLY")
        path.points.add(len(points) - 1)
        for p, q in zip(path.points, points):
            p.co = (*q, 1)
        o = bpy.data.objects.new(name, g)
        o.parent = root
        collection.objects.link(o)

    # Monegasque red and white helmet trim. Follow the curved dome in local metres.
    def dome(a, b, r):
        return (
            -0.105 + r * 0.168 * cos(a) * cos(b),
            0.746 + r * 0.181 * sin(b),
            r * 0.162 * sin(a) * cos(b),
        )

    surface(
        "Helmet clearcoat",
        root,
        72,
        26,
        lambda u, v: dome(2 * pi * u, 0.08 + 1.49 * v, 1.023),
        0,
    )
    for i, (h, width, color) in enumerate(
        [
            (0.45, 0.042, 1),
            (0.496, 0.069, 2),
            (0.572, 0.172, 0),
            (0.759, 0.044, 2),
            (0.827, 0.024, 1),
        ]
    ):
        surface(
            "Crown ribbon",
            root,
            72,
            4,
            lambda u, v: dome(
                2 * pi * u, h + width * v + 0.087 * cos(2 * pi * u), 1.037
            ),
            color,
        )
    for a in [0, pi]:
        surface(
            "Crown · white",
            root,
            8,
            24,
            lambda u, v: dome(a + (u - 0.5) * 0.58, 0.82 + 0.75 * v, 1.048),
            2,
        )
    surface(
        "Visor",
        root,
        56,
        16,
        lambda u, v: (
            -0.049 + 0.146 * cos((u - 0.5) * 3.45) * cos(v * 1.42 - 0.61),
            0.771 + 0.09 * sin(v * 1.42 - 0.61),
            0.165 * sin((u - 0.5) * 3.45) * cos(v * 1.42 - 0.61),
        ),
        5,
    )

    # Close the square nose end with a rounded fairing.
    def fairing(u, v):
        def contour(x):
            return copysign(abs(x) ** 0.66, x)

        taper = cos(v * pi * 0.5) ** 0.47
        return (
            2.751 + 0.024 * sin(v * pi * 0.5),
            0.129 + 0.066 * contour(cos(2 * pi * u)) * taper,
            0.067 * contour(sin(2 * pi * u)) * taper,
        )

    surface("Nose cone", root, 48, 12, fairing, 0)
    for s in (-1, 1):
        tube(
            "Antenna mount",
            [
                (0.86, 0.622, 0.15 * s),
                (0.805, 0.665, 0.155 * s),
                (0.75, 0.665, 0.151 * s),
            ],
            0.005,
            1,
        )
        tube(
            "Nose seam",
            [
                (0.604, 0.573, 0.319 * s),
                (0.94, 0.556, 0.287 * s),
                (1.34, 0.5, 0.224 * s),
                (1.83, 0.406, 0.172 * s),
                (2.37, 0.293, 0.122 * s),
            ],
            0.003,
            1,
        )
        # Narrow racing stripes on the sloping shoulders and the backbone.
        for side, color in [(0, 3), (1, 2)]:
            path = [
                (0.384, 0.627, 0.801),
                (0.205, 0.648, 0.819),
                (-0.13, 0.621, 0.793),
                (-0.48, 0.573, 0.727),
                (-0.89, 0.507, 0.612),
                (-1.26, 0.434, 0.474),
            ]
            tube(
                "Radiator shoulder",
                [(x, y + 0.005, s * (z - 0.014 * side)) for x, y, z in path],
                0.006,
                color,
            )
        tube(
            "Engine spine",
            [
                (-0.43, 1.098, s * 0.012),
                (-0.686, 1.1, s * 0.012),
                (-0.98, 1.018, s * 0.012),
                (-1.35, 0.918, s * 0.012),
                (-1.78, 0.813, s * 0.012),
                (-2.12, 0.732, s * 0.012),
            ],
            0.007,
            3 if s > 0 else 2,
        )
        for j in range(4):
            tube(
                "Trailing edge",
                [
                    (
                        2.765 - 0.137 * j - 0.087 * (i / 48) ** 2,
                        0.084 + 0.042 * j + 0.049 * sin(i * pi / 24) ** 2,
                        s * 0.978 * i / 48,
                    )
                    for i in range(49)
                ],
                0.0045,
                1,
            )
        for i in range(7):
            x = 0.077 - i * 0.193
            tube("Floor stud", [(x, 0.13, 0.874 * s), (x, 0.136, 0.874 * s)], 0.008, 4)
    # The opening hard tyres have a narrow white circumferential band.
    for pivot, wheel, hub in wheels:
        side = 1 if hub.z > 0 else -1
        for r, width, m in [(0.311, 0.009, 6), (0.331, 0.002, 1), (0.243, 0.002, 4)]:
            surface(
                "Sidewall · bead",
                wheel,
                112,
                1,
                lambda u, v: (
                    (r + width * (v - 0.5)) * cos(2 * pi * u),
                    (r + width * (v - 0.5)) * sin(2 * pi * u),
                    side * 0.997 - hub.z,
                ),
                m,
            )
