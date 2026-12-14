"""Wide runoffs and independent survey paths for a permanent venue."""

from math import ceil
import json

from circuit import floor_at, ground_index
from clearance import rise
import studio as s
from trackside import Z, Road, Graphics, ground_material, footing


def cut_banks(points, walls):
    """Keep terrain below the runoff until it has passed the retaining wall.

    Limit the height against the closest actual wall as well as the road
    station. Across a sharp bend or switchback those can be quite different.
    """
    from mathutils.kdtree import KDTree
    from trackside import interpolate

    fence = KDTree(2 * s.N)
    spans = {side: interpolate(v, s.N) for side, v in walls.items()}
    normals = [-s.left(s.heading(i, 6)) for i in range(s.N)]
    for side in (-1, 1):
        course = s.data.get("margins", {}).get(str(side), {}).get("course", {})
        for i, loc in enumerate(s.line):
            p = loc + normals[i] * (side * spans[side][i])
            if str(i) in course:
                p += s.pt(*course[str(i)])
            fence.insert((p.x, p.y, 0), i)
    fence.balance()
    banking = s.data.get("banking")

    def bank_height(i, point):
        if not banking:
            return s.line[i].z
        radius = (point - s.line[i]).dot(normals[i])
        return s.line[i].z + rise(banking[i], radius)

    for p in points:
        k, distance = s.nearest(p)
        if distance > 150:
            continue
        side = 1 if (p - s.line[k]).dot(normals[k]) > 0 else -1
        _, j, gap = fence.find((p.x, p.y, 0))
        outside = min(distance - spans[side][k], gap)
        # A hairpin fans out to several metres per panel at the far
        # side of a large trap. Keep a full terrain cell clear there.
        if s.key == "Spa":
            # Follow both sides of the Endurance road and the skewed
            # Bus Stop outside wall, including the strip between them.
            if side > 0 and 460 <= k < 1504:
                outside -= 11.6
            if 96 < p.x < 153 and -303 < p.y < -253:
                p.z = min(p.z, 39.42)
        if distance > 90:
            outside -= 5
        height = bank_height(k, p)
        if gap < 4:
            height = min(height, bank_height(j, p))
        p.z = min(p.z, height - 0.46 + 0.47 * max(0.0, outside - 3.25))


def soft_terrain(earth):
    """Blend the terrain colours at shared vertices, leaving path edges crisp."""
    import numpy as np

    mesh = earth.data
    faces = np.asarray(s.data["faces"])
    indices = np.asarray(s.data["field"], dtype=np.int32)
    natural = np.array([m.name.startswith(("Turf", "Washed gravel")) for m in mesh.materials])[indices]
    rgb = np.array([m.diffuse_color[:3] for m in mesh.materials])[indices[natural]]
    # One pass from faces to points, one over the adjacent triangles. Only
    # average the vegetation and dry sand so a street cannot tint the grass.
    vertices = faces[natural].ravel()
    count = np.bincount(vertices, minlength=len(mesh.vertices)).clip(1)
    colors = np.ones((len(count), 4), dtype=np.float32)
    for _ in range(2):
        for i in range(3):
            colors[:, i] = np.bincount(vertices, rgb[:, i].repeat(3), minlength=len(count)) / count
        rgb = colors[faces[natural], :3].mean(axis=1)
    tint = mesh.color_attributes.new("LandTint", "FLOAT_COLOR", "POINT")
    tint.data.foreach_set("color", colors.ravel())
    mat = ground_material("Turf · drift", "798542", "trackside/sparse_grass_diff_1k.jpg", 0.35, 0.27)
    tree = mat.node_tree
    vertex = tree.nodes.new("ShaderNodeVertexColor")
    vertex.layer_name = tint.name
    mix = next(node for node in tree.nodes if node.type == "MIX_RGB")
    tree.links.new(vertex.outputs["Color"], mix.inputs[1])
    earth["tint_material"] = len(mesh.materials)
    indices[natural] = len(mesh.materials)
    mesh.materials.append(mat)
    mesh.polygons.foreach_set("material_index", indices)
    mesh.polygons.foreach_set("use_smooth", natural)
    mesh.update()


def landscape(walls=None):
    """Fit roads, fields, planting and stepped water edges to one terrain surface."""
    s.group("01   /   Landscape and access")
    turf = ground_material("Turf · circuit", "89994f", "trackside/sparse_grass_diff_1k.jpg", 0.37, 0.35)
    meadow = ground_material("Turf · short grass", "84994a", "trackside/sparse_grass_diff_1k.jpg", 0.36, 0.38)
    distant = s.mat("Turf · fields", "7b8a57")
    materials = dict(
        forest=s.leaf[4],
        orchard=s.leaf[1],
        farmland=s.mat("Turf · crops", "999859"),
        industrial=s.mat("Works", "888980"),
        grass=meadow,
        meadow=turf,
        carpark=s.mat("Service yard", "817f76"),
        path=s.mat("Access path", "a7a395"),
        street=s.mat("Access road", "565758"),
        court=s.mat("Court", "4789a4"),
        runway=s.mat("Old runway", "69686a", grain=2),
        practice=s.mat("Training lanes", "686361"),
        apron=s.mat("Skid pad", "acaeaf"),
        paint=s.white,
    )
    if s.key == "LasVegas":
        materials.update(
            paving=s.mat("Paradise · limestone walk", "8c827e", grain=4),
            apron=s.mat("Paddock · concrete", "797583", grain=4),
            park=meadow,
            oval=meadow,
            forest=s.mat("Boulevard · garden", "364938", grain=3),
        )
        for surface, shade in ((turf, "79736d"), (meadow, "42543a"), (distant, "6c5f55")):
            surface.diffuse_color = s.rgb(shade)
    if s.key == "Singapore":
        materials.update(
            granite=s.mat("Promenade · granite", "b3a893", grain=3),
            paving=s.mat("Civic District · paving", "968e85", grain=3),
            apron=s.mat("Garage forecourt", "878387", grain=4),
            works=s.mat("NS Square · excavation", "897257", grain=3),
            park=meadow,
        )
        for surface, shade in ((turf, "777871"), (meadow, "437234"), (distant, "5e6267")):
            surface.diffuse_color = s.rgb(shade)
    if s.key in ("Lusail", "AbuDhabi", "Bahrain", "Jeddah"):
        turf = s.mat("Desert · rolled limestone", "b29d83", grain=4)
        meadow = s.mat("Desert · sand", "af9776", grain=3)
        distant = s.mat("Desert · plain", "ac997e", grain=3)
        materials.update(
            apron=s.mat("Paddock · pavers", "908985", grain=5),
            kart=s.mat("Karting · asphalt", "505258", grain=5),
            concrete=s.mat("Spectator plaza", "aea18f", grain=4),
            forest=s.mat("Desert · scrub", "6e7246"),
            practice=s.mat("Club links", "626264", grain=4),
            meadow=turf,
        )
    if s.key == "Imola":
        for surface, shade in ((turf, "607835"), (meadow, "61793b"), (distant, "677648")):
            surface.diffuse_color = s.rgb(shade)
        materials.update(
            apron=s.mat("Paddock · concrete", "8e8b82", grain=4),
            helipad=s.mat("Eliporto", "676868", grain=4),
            stadium=meadow,
            pitch=s.mat("Turf · Stadio Romeo Galli", "376439"),
            cinder=s.mat("Athletics · cinder", "b64e36", grain=4),
            fruit=s.mat("Turf · fruit trees", "736f42"),
        )
    if s.key == "Jeddah":
        materials["lawn"] = ground_material(
            "Turf · Corniche", "518347", "trackside/sparse_grass_diff_1k.jpg", 0.37, 0.31
        )
    if s.key == "AbuDhabi":
        materials.update(
            lawn=ground_material("Turf · Abu Dhabi Hill", "598634", "trackside/sparse_grass_diff_1k.jpg", 0.37, 0.32),
            sand=s.mat("Yas · sand", "d1bd9c", grain=3),
        )
    if s.key == "Interlagos":
        materials.update(
            apron=s.mat("Pátio · ballast", "978d81", grain=4),
            kart=s.mat("Kartódromo Ayrton Senna", "545356", grain=5),
            concrete=s.mat("Box · concrete", "898680", grain=4),
            oval=s.mat("Turf · fanzone", "7e934c"),
            forest=s.mat("Turf · Cidade Dutra", "486537"),
            practice=s.mat("Historic straight", "605e60", grain=5),
        )
        for surface, shade in ((turf, "5d7838"), (meadow, "5f783f"), (distant, "71785f")):
            surface.diffuse_color = s.rgb(shade)
    if s.key == "Mexico":
        materials.update(
            apron=s.mat("Magdalena Mixiuhca · paving", "8a8580", grain=4),
            kart=s.mat("Kartódromo", "515256", grain=5),
            concrete=s.mat("Foro · floor", "787777", grain=4),
            athletics=s.mat("Athletics · running surface", "a65c48", grain=6),
            oval=s.mat("Turf · Ciudad Deportiva", "748353"),
            forest=s.mat("Turf · park", "5c663b"),
        )
        for surface, shade in ((turf, "a29e64"), (meadow, "939455"), (distant, "938974")):
            surface.diffuse_color = s.rgb(shade)
    if s.key == "Austin":
        materials.update(
            apron=s.mat("Support paddock", "777478", grain=4),
            kart=s.mat("Karting · asphalt", "4e5052", grain=5),
            concrete=s.mat("Grand Plaza · paving", "c8b8a7", grain=4),
            oval=s.mat("Turf · concert lawn", "858449"),
            forest=s.mat("Turf · post oak", "646131"),
        )
        for surface, shade in ((turf, "ba9f63"), (meadow, "97864b"), (distant, "928352")):
            surface.diffuse_color = s.rgb(shade)
    if s.key == "Sepang":
        materials.update(
            apron=s.mat("Garages · warm grey", "7b7872", grain=4),
            kart=s.mat("Kart circuit", "555451", grain=3),
            concrete=s.mat("Main mall · paving", "c9c2ab", grain=4),
            forest=s.mat("Turf · plantations", "445722"),
        )
        for surface, shade in ((turf, "63792d"), (meadow, "53692c"), (distant, "4f6128")):
            surface.diffuse_color = s.rgb(shade)
    if s.key == "Baku":
        materials.update(
            granite=s.mat("Caspian promenade", "cebda1", grain=3),
            paving=s.mat("Old City · limestone paving", "bdab94", grain=3),
            apron=s.mat("Azadlıq · marshalling", "817e7d", grain=4),
            park=meadow,
            old_city=s.mat("Paving", "d6c6aa", grain=3),
            quay=s.mat("Promenade · tile", "d7c8b6", grain=5),
            paths=s.mat("Sandstone", "c7ae90", grain=3),
        )
        for surface, shade in ((turf, "afa693"), (meadow, "7a873e"), (distant, "b9ab8e")):
            surface.diffuse_color = s.rgb(shade)
    if s.key == "Madrid":
        materials.update(
            apron=s.mat("IFEMA · exhibition access", "817f7d", grain=3),
            concrete=s.mat("Granite forecourt", "bfb9aa", grain=3),
            dirt=s.mat("Valdebebas · dry embankments", "c9ac81", grain=4),
            lawn=meadow,
        )
        for surface, shade in ((turf, "b2a26b"), (meadow, "89944b"), (distant, "ab926a")):
            surface.diffuse_color = s.rgb(shade)
    if s.key == "Monza":
        materials.update(
            apron=s.mat("Paddock · worn asphalt", "69696c", grain=4),
            concrete=s.concrete,
            tiles=s.plaster,
            pool=s.aqua,
            channel=s.mat("River Lambro", "36594a", 0.27, 0.18),
            oval=meadow,
            fairway=s.mat("Turf · golf course", "769442"),
            green=s.mat("Turf · putting green", "89aa5d"),
            bunker=s.mat("Golf sand", "d6cbaa"),
            forest=s.mat("Turf · oak litter", "3d4724"),
        )
        for surface, shade in ((turf, "758443"), (meadow, "697637"), (distant, "5b6b35")):
            surface.diffuse_color = s.rgb(shade)
    if s.key == "Zandvoort":
        materials.update(
            apron=s.mat("Paddock · gravel grey", "737579", grain=4),
            dune=ground_material("Washed gravel", "d8c9a8", "trackside/sparse_grass_diff_1k.jpg", 0.35, 0.14),
            marram=ground_material("Turf · marram", "a7986d", "trackside/sparse_grass_diff_1k.jpg", 0.37, 0.42),
            scrub=ground_material("Turf · buckthorn", "505e37", "trackside/sparse_grass_diff_1k.jpg", 0.39, 0.55),
        )
        for surface, shade in ((turf, "637637"), (meadow, "747842"), (distant, "666c40")):
            surface.diffuse_color = s.rgb(shade)
    points = [s.pt(*xyz) for xyz in s.data["ground"]]
    if walls:
        cut_banks(points, walls)
        s.scene["exposed_barriers"] = True
    earth = s.mesh(
        "Landform",
        points,
        s.data["faces"],
        [turf, meadow, distant, *(materials.get(k, meadow) for k in s.data["surfaces"])],
        s.data["field"],
    )
    if s.key in ("Zandvoort", "Austin", "Mexico", "Interlagos", "Imola"):
        soft_terrain(earth)
    earth["support_layer"] = "terrain"
    base = ground_index([earth])
    s.sea.name = "Open sea"
    if s.key == "Miami":
        for surface, shade in ((turf, "427439"), (meadow, "4d793e"), (distant, "507541")):
            surface.diffuse_color = s.rgb(shade)
    if s.key == "Silverstone":
        for surface, shade in (
            (turf, "54662c"),
            (meadow, "607235"),
            (distant, "576343"),
            (materials["apron"], "777677"),
        ):
            surface.diffuse_color = s.rgb(shade)
    if s.key == "Spa":
        for surface, shade in ((turf, "648237"), (meadow, "5c732e"), (distant, "35482c"), (materials["forest"], "283c21")):
            surface.diffuse_color = s.rgb(shade)
    if s.key == "Spielberg":
        for surface, shade in ((turf, "4e7028"), (meadow, "577337"), (distant, "415736")):
            surface.diffuse_color = s.rgb(shade)
    if s.key == "Hungaroring":
        for surface, shade in (
            (turf, "63723f"),
            (meadow, "67773a"),
            (distant, "57683d"),
            (materials["forest"], "374627"),
            (materials["carpark"], "77746f"),
        ):
            surface.diffuse_color = s.rgb(shade)
    if s.key == "Barcelona":
        for surface, shade in ((turf, "65713c"), (meadow, "6a723b"), (distant, "686c47")):
            surface.diffuse_color = s.rgb(shade)
    if s.key == "Montreal":
        for surface, shade in ((turf, "507534"), (meadow, "526e3a"), (distant, "557846")):
            surface.diffuse_color = s.rgb(shade)
    if s.key == "Suzuka":
        for surface, shade in (
            (turf, "60703b"),
            (meadow, "647443"),
            (distant, "61764f"),
        ):
            surface.diffuse_color = s.rgb(shade)
    if "relief" in s.data:
        ridges(s.data["relief"])
    water = s.mat("Water", "294744", 0.2, 0.12, grain=0.64)
    if "ponds" in s.data:
        for height, triangle in s.data["ponds"]:
            s.poly([s.pt(*xy, height) for xy in reversed(triangle)], water)
    else:
        s.box(s.pt(230, -380, -1), 8600, 8200, 0.16, water)
    if s.key == "Zandvoort":
        # Clip at the surveyed beach. The inland ponds are each above NAP.
        s.box(s.pt(0, 0, -0.14), 8600, 8200, 0.16, s.mat("North Sea", "386479", 0.18, 0.2))
    s.flush("Open water")
    return lambda p: floor_at(base, p.x, p.y)


def envelope(offsets, width):
    """Preserve usable lanes on both surveys, including passing and tyre overhang.

    A sliding maximum protects a wheelbase either side of the sample. Blend the
    boundary to keep the painted edge smooth as the lines cross one another.
    """
    n = len(offsets)
    result = {}
    for d in (-1, 1):
        edge = []
        for i, other in enumerate(offsets):
            extra = max(0, width[i] - 12.24 - abs(other)) * 0.5
            edge.append(6.12 + max(0, d * other) + extra)
        safe = [max(edge[(i + j) % n] for j in range(-5, 6)) for i in range(n)]
        result[d] = [sum(safe[(i + j) % n] for j in range(-5, 6)) / 11 for i in range(n)]
    return result


def survey_variant(variant, names):
    """Drape a second recorded line on the same asphalt, without changing plan coordinates."""
    deck = ground_index([s.bpy.data.objects["Road   •   Racing surface"]])
    points = [[x, round(floor_at(deck, x, -south) + 1.42, 4), south] for x, south in variant["path"]]
    chart = dict(
        path=points,
        pit=[],
        service_bounds=[0, 0],
        service_offsets=[],
        landmarks=[(j, name) for j, name in zip(variant["turns"], names, strict=True)],
    )
    s.scene["survey_variants"] = json.dumps({str(variant["session"]): chart}, separators=(",", ":"))


class Autodrome(Road):
    def __init__(self, widths, walls, floor, directory):
        from trackside import interpolate

        super().__init__({-1: {0: 7}, 1: {0: 7}}, walls, Graphics(directory), floor)
        self.banking = s.data.get("banking")
        if self.banking:
            self.bands = 8
            s.scene["banking"] = [v for pair in self.banking for v in pair]
        self.course = {
            (int(side), int(i)): s.pt(*delta)
            for side, profile in s.data.get("margins", {}).items()
            for i, delta in profile.get("course", {}).items()
        }
        offsets = s.data.get("variant", {}).get("lateral", [0.0] * s.N)
        self.edge = envelope(offsets, interpolate(widths, s.N))
        for d in (-1, 1):
            for i in range(s.N):
                self.wall[d][i] = max(self.wall[d][i], self.edge[d][i] + 1.75)
        self.blue = s.mat("Runoff paint", "32789a", grain=4)
        self.buff = s.mat("Runoff paint", "d8c671", grain=4)
        self.olive = s.mat("Runoff paint", "5e7649", grain=4)
        self.maroon = s.mat("Runoff paint", "932635", grain=4)

    def at(self, i, r=0, h=0):
        if self.banking:
            h += rise(self.banking[i % self.n], r)
        p = super().at(i, r, h)
        if self.course and abs(r) > 10:
            side = 1 if r > 0 else -1
            shift = self.course.get((side, i % self.n))
            if shift is not None:
                p += shift * min(1, (abs(r) - 10) / max(0.01, self.barrier(i, side) - 10))
        return p

    def across(self, i, left, right, width=0.15, color=None):
        if not self.banking:
            return super().across(i, left, right, width, color)
        forward = s.heading(i) * (width * 0.5)
        a, b = self.at(i, left, 0.023), self.at(i, right, 0.023)
        s.poly([a - forward, b - forward, b + forward, a + forward], color or self.up)

    def signs(self, marks):
        """Single-sided distance boards oriented across the approach, outside the white line."""
        feet = []
        for station, d, label in marks:
            direction = self.right[station]
            point = self.at(station, d * (self.limit(station, d) + 1.68))
            point.z = max(self.floor(point), point.z)
            for x in (-0.4, 0.4):
                p = point + direction * x
                base = p.copy()
                base.z = self.floor(p) - 0.08
                feet.append(base)
                s.rod(base, p + Z * 0.56, 0.035, s.steel, 5)
            center = point + Z * 0.5
            s.box(center, 1.28, 0.11, 0.66, s.white, direction)
            self.graphics.panel(center - s.left(direction) * 0.061, direction, 1.26, 0.65, label)
        footing(s.flush("Distance markers"), "braking board posts", feet)

    def stripes(self, start, stop, d, width, color, gap=0.0, level=0.015):
        for i in range(start, stop):

            def ends(j):
                k = d * (self.limit(j, d) + gap)
                return [self.at(j, k, level), self.at(j, k + width * d, level)]

            s.poly(ends(i)[::d] + ends(i + 1)[::-d], color)

    def link(self, start, stop, d, finish, *, material=None):
        """Painted service-road fork. 'finish' produces a point on the secondary lane."""
        for i in range(start, stop):

            def pair(j):
                p = finish(j)
                q = self.at(j, d * self.limit(j, d), -0.005)
                return [q, p]

            s.poly(pair(i)[::d] + pair(i + 1)[::-d], material or self.pavement)

    def grid(self, front, count, finish=0, pole=-1):
        for j in range(count):
            i = front - j * 8
            offset = pole * (-2.75 if j % 2 else 2.75)
            self.across(i, offset - 1.32, offset + 1.32, 0.135)
            for d in (-1, 1):
                self.marking(i - 2, i, offset + 1.31 * d, 0.115)
            self.across(i - 1, offset - 0.17, offset + 0.17, 0.12, self.gold)
        for j in (front + 2, finish):
            self.across(j, -self.limit(j, -1), self.limit(j, 1), 0.25)
        left_edge = -self.limit(finish, -1)
        length = self.limit(finish, 1) - left_edge
        pieces = ceil(length / 0.29)
        for j in range(pieces):
            a = left_edge + j * length / pieces
            b = a + length / pieces + 0.002
            s.box(
                self.at(finish, (a + b) * 0.5, 0.027) + s.heading(finish) * 0.30,
                b - a,
                0.27,
                0.01,
                s.black if j % 2 else self.up,
                self.right[finish],
            )
        s.flush("Grid and start line")


def gantry(v, station, tile, side=-1, tip=9, height=6.23, depth=1.78, *, reverse=None, repeat=None):
    """Over-track advertising on the long single-sided steel cantilevers."""
    r = v.road
    u = r.right[station]
    f = s.left(u)
    root = r.roadside(station, side, 1.48)
    head = root + Z * (height + 1.29)
    width = r.barrier(station, side) + 1.48 + tip
    c = head - u * (side * width * 0.5)
    legs = []
    for d in (-1, 1):
        p = root + f * (d * depth * 0.34)
        p.z = v.floor(p) - 0.13
        legs.append(p)
        q = head + f * (d * depth * 0.34)
        s.rod(p, q + Z * 1.18, 0.28, s.slate, 8)
        s.box(p + Z * 1.13, 0.92, 0.72, 2.32, s.concrete, u)
        s.rod(q - Z * 2.54, q - u * (side * 3.44), 0.17, s.steel, 6)
        for z in (-1.09, 1.09):
            s.rod(q + Z * z, q - u * (side * width) + Z * z, 0.105, s.steel, 6)
        count = ceil(width / 1.62)
        for j in range(count):
            a = q - u * (side * width * j / count)
            b = q - u * (side * width * (j + 1) / count)
            dz = Z * (1.09 if j % 2 else -1.09)
            s.rod(a - dz, b + dz, 0.096, s.steel, 4)
    footing(s.flush(f"Arm {station} · mast and braces"), "sign piers", legs)
    v.exclude(root, u, 2.71, 2.52)
    for d in (-1, 1):
        p = c + f * (depth * 0.5 + 0.05) * d
        s.box(p, width + 0.27, 0.18, 2.76, s.iron, u)
        face = reverse if d == 1 and reverse else tile
        v.graphics.panel(p + f * (d * 0.1), -u * d, width + 0.21, 2.72, face, repeat or max(1, round(width / 12)))
    s.box(
        c + u * (side * width * 0.5) - f * (depth * 0.5 + 0.01) - Z * (height * 0.5 + 0.56),
        1.73,
        0.18,
        height + 1.66,
        s.iron,
        u,
    )
    v.graphics.panel(
        c + u * (side * width * 0.5) - f * (depth * 0.5 + 0.12) - Z * (height * 0.5 + 0.56),
        u,
        1.73,
        height + 1.65,
        tile,
    )
    s.box(c - Z * 1.27, width + 0.25, depth, 0.23, s.slate, u)
    s.flush(f"Arm {station} · sign faces")


def street_lamps(v, runs, *, height=13.7, twins=False):
    bases = []
    for start, stop, side, interval in runs:
        for i in range(start, stop, interval):
            p = v.road.roadside(i, side, 3.91)
            if v.occupied(p, 0.7):
                continue
            p.z = v.floor(p) - 0.1
            if p.z < -0.74:
                continue
            u = v.road.right[i]
            f = s.left(u)
            bases.append(p)
            top = p + Z * height
            s.rod(p, top, 0.126, s.steel, 6, 0.065)
            s.rod(p, p + Z * 1.28, 0.21, s.slate, 6, 0.184)
            s.box(p + Z * 0.28, 0.59, 0.61, 0.72, s.concrete, u)
            for d in (-1, 1) if twins else (-side,):
                q = top + u * (d * 1.8) + Z * 0.32
                s.rod(top - Z * 0.71, q, 0.046, s.steel, 5)
                s.rod(top, q, 0.047, s.steel, 5)
                s.box(q, 0.93, 0.53, 0.19, s.steel, u)
                s.box(q - Z * 0.095, 0.78, 0.43, 0.052, s.pearl, u)
            for d in (-0.15, 0.15):
                s.rod(top + f * d, top + f * d + Z * 0.74, 0.022, s.steel, 4)
    if bases:
        footing(s.flush("Circuit luminaires"), "lamp posts", bases)


def facing_rail(r, intervals, colour):
    """Corrugated guard rail in front of an otherwise unpainted plinth."""
    profile = [(0, 0.044), (0.07, 0.141), (0.137, 0.046), (0.207, 0.141), (0.28, 0.044)]
    for start, stop, side in intervals:
        for i in range(start, stop):
            for h in (0.056, 0.387, 0.718):
                for (z0, x0), (z1, x1) in zip(profile, profile[1:]):
                    s.poly(
                        [
                            r.roadside(j, side, -x, h + z)
                            for j, x, z in ((i, x0, z0), (i + 1, x0, z0), (i + 1, x1, z1), (i, x1, z1))
                        ][::side],
                        colour,
                    )
            if i % 4 == 0:
                p = r.roadside(i, side, -0.094, 0.537)
                s.box(p, 0.086, 0.132, 1.024, s.steel, s.heading(i))
    s.flush("Rolled rail · track face")


def guard_rail(v, intervals):
    """Galvanized three-course Armco behind the catch fence and openings."""
    bases = []
    for a, b, d in intervals:
        for i in range(a, b, 4):
            p = v.road.roadside(i, d, 0.69)
            q = v.road.roadside(min(i + 4, b), d, 0.69)
            ground = p.copy()
            ground.z = v.floor(p) - 0.096
            bases.append(ground)
            s.rod(ground, p + Z * 1.06, 0.1, s.steel, 5)
            for j in range(3):
                c = p + Z * (0.21 + j * 0.32)
                e = q + Z * (0.21 + j * 0.32)
                s.poly([c - Z * 0.14, e - Z * 0.14, e + Z * 0.14, c + Z * 0.14], s.steel)
                s.rod(c + Z * 0.115, e + Z * 0.115, 0.036, s.chrome, 4)
    if bases:
        footing(s.flush("Service side · guard rail"), "guard posts", bases)


def start_survey(slug, *, service, reach=(2.65, 4.8), passing=4.6):
    """Export only presentation geometry. The recorded positions remain in the API."""
    survey = json.loads((s.out / "survey.json").read_text())
    s.scene["venue"] = slug
    s.scene["offset"] = survey["offset"]
    s.scene["fit"] = survey["fit"]
    s.scene["samples"] = s.N
    s.scene["passing_width"] = passing
    s.scene["service_offsets"] = list(reach)
    s.scene["service_bounds"] = list(service)


def service_lane(
    r, start, finish, width=3.56, side=1, depth=12.1, taper=23, grade=None, markings=None, crossfall=None
):
    """Lay the measured service path and blend out the workshop-facing apron."""
    pit = [s.pt(*p) for p in s.data["pit"]]
    s.scene["pit_line"] = [v for p in pit for v in (p.x, p.z, -p.y)]
    if r.banking and crossfall is None:

        def crossfall(i):
            return r.banking[s.N + i][0]

    lane = r.asphalt(pit, width, crossfall)

    def strip(j):
        w = width + depth * min(1, (j - start) / taper, (finish - j) / taper)
        return [lane(j, side * (width - 0.15), -0.006), lane(j, side * w, -0.016)]

    for i in range(start, finish):
        s.poly((strip(i) + strip(i + 1)[::-1])[::side], r.pavement)
    s.flush("Service apron")["contact_material"] = r.pavement.name
    if grade:
        # The visible edge of a tapered apron can be half a metre above
        # the underlying terrain. Carry the shoulder down to the real
        # ground on both sides of the taper and audit each contact.
        ends = []
        for j in range(len(pit)):
            outer = strip(j)[1] if start <= j <= finish else lane(j, side * width)
            # Recess only where the main track overlaps the pit pavement.
            if j <= grade[0] or j >= grade[1]:
                outer -= Z * 0.019
            base = outer + (lane(j, side * 1.34) - pit[j])
            base.z = r.floor(base) - 0.094
            ends.append((outer, base))
        for (a, b), (c, d) in zip(ends, ends[1:]):
            s.poly([a, b, d, c][::side], r.grass)
        footing(s.flush("Pit lane · earth shoulder"), "apron contacts", [b for _, b in ends])
    for i in range(*(markings or (17, len(pit) - 15))):
        for u in (2.59 * side, -1.9 * side):
            s.poly(
                [
                    lane(i, u, 0.021),
                    lane(i, u + 0.14, 0.021),
                    lane(i + 1, u + 0.14, 0.021),
                    lane(i + 1, u, 0.021),
                ],
                s.white,
            )
    s.flush("Pit separators")
    return lane


def stripes(r, side, runs, colors, *, paint=s.poly):
    """Bands on the escape road, defined by the width of each colour at key stations."""
    for (a, *p), (b, *q) in zip(runs, runs[1:]):

        def row(k):
            d = r.limit(k, side)
            points = [d]
            for lo, hi in zip(p, q):
                points.append(min(r.barrier(k, side) - 0.13, points[-1] + lo + (hi - lo) * (k - a) / (b - a)))
            return [r.at(k, side * x, 0.021) for x in points]

        for i in range(a, b):
            x, y = row(i), row(i + 1)
            for j, mat in enumerate(colors):
                if mat and (x[j] != x[j + 1] or y[j] != y[j + 1]):
                    paint([x[j], x[j + 1], y[j + 1], y[j]][::side], mat)


def shoulders(r, widths, gravel, skip, adjust=None, *, escape=None):
    """Drape a sealed apron, grass shoulder and individual traps on each side."""
    from trackside import interpolate

    for side in (-1, 1):
        sealed = interpolate(widths[side], s.N)

        def section(k):
            i = k % s.N
            edge = r.limit(i, side)
            far = r.barrier(i, side) + 0.22
            a, b = gravel[side][i]
            if adjust:
                a, b = adjust(side, i, a, b, edge, far)
            if b - a < 0.08:
                a = b = far
            start = min(far, max(a, edge))
            end = min(far, max(b, start))
            offsets = (edge, min(edge + sealed[i], start), start, end, far)
            return [r.at(k, side * d, -0.009 - 0.068 * (d - edge) / (far - edge)) for d in offsets]

        for k in range(s.N):
            if skip(k, side):
                continue
            a, b = section(k), section(k + 1)
            rest = r.pavement if escape and escape(k, side) else r.grass
            for j, m in enumerate((r.pavement, rest, r.sand, rest)):
                if a[j] == a[j + 1] and b[j] == b[j + 1]:
                    continue
                s.poly([a[j], a[j + 1], b[j + 1], b[j]][::side], m)
    shoulders = s.flush("Grass shoulders, gravel and escape roads")
    shoulders["contact_material"] = r.pavement.name
    shoulders["exposed_surface"] = True


def branches(r, lane, windows, name, *, side=1):
    """Connect each split using paired ranges on the main road and in the pit lane."""
    for a, b, c, d in windows:

        def end(k):
            j = round(c + (k - a) * (d - c) / (b - a))
            delta = (lane(j, 0) - s.line[k]).dot(r.right[k]) * side
            edge = min(delta - 2.9, r.limit(k, side) - 0.17)
            return [
                r.at(k, side * edge, -0.031),
                lane(j, side * -2.78, -0.055),
                lane(j, side * 2.79, -0.059),
                r.roadside(k, side, 0.09, -0.093)
                if delta + 3.1 < r.barrier(k, side)
                else lane(j, side * 3.12, -0.079),
            ]

        for k in range(a, b):
            x, y = end(k), end(k + 1)
            s.poly([x[0], x[1], y[1], y[0]][::side], r.pavement)
            s.poly([x[2], x[3], y[3], y[2]][::side], r.pavement)
    surface = s.flush(name)
    surface["pit_fork"] = True
    surface["exposed_surface"] = True
    surface["contact_material"] = r.pavement.name


def curbs(r, ranges, green, grid, count=20, pole=-1, finish=0, colors=None):
    """Alternating kerb stones and outsides, white lines and a staggered grid."""
    r.kerbs(ranges, colors or (s.white, s.red))
    for d in (-1, 1):
        r.marking(0, s.N, lambda i: d * (r.limit(i, d) - 0.09), 0.158)
    for a, b, side, w in green:
        r.stripes(a, b, side, w, r.green, 1.45)
    s.flush("White lines and painted escape roads")
    r.grid(grid, count, finish, pole)


def distance_boards(r, approaches):
    marks = []
    for station, side, distances in approaches:
        for number in distances:
            marks.append(
                (
                    station - number,
                    side,
                    {150: "distance", 100: "hundred", 50: "fifty"}[number],
                )
            )
    r.signs(marks)


def barrier_paint(r, runs, colours, length=4):
    """Follow the curved concrete face, alternating adjacent painted sections."""
    for start, stop, side in runs:
        for i in range(start, stop):
            palette = colours[(i // length) % len(colours)]
            s.poly(
                [
                    r.roadside(j, side, -0.023, h)
                    for j, h in ((i, -0.026), (i + 1, -0.026), (i + 1, 1.05), (i, 1.05))
                ][::-side],
                palette,
            )
    s.flush("Alternating safety blocks")


def bleachers(v, name, guide, rows, *, banner=None, rise=0.392, lift=1.7, fill=0.93, sections=1):
    """Align short banks to a mapped front edge and maintain access to the wall.

    The map gives the orientation and nominal position. In a tight turn
    the registered road envelope has priority over the spectator outline.
    """
    a, b = (s.pt(*p) for p in guide)
    step = (b - a).length / sections
    for j in range(sections):
        c = a.lerp(b, (j + 0.5) / sections)
        k, d = s.nearest(c)
        sign = 1 if (c - s.line[k]).dot(v.road.right[k]) > 0 else -1
        nominal = s.heading(k, 10) * -sign
        u = s.unit(b - a)
        if u.dot(nominal) < 0:
            u = -u
        depth = rows * 0.84
        rear = s.left(u)
        # Test endpoints too. A tangent fitted to the middle of the stand
        # may intersect the expanding runoff a few metres along the front.
        allowance = max((v.road.roadside(i, sign) - c).dot(rear) for i in range(k - 55, k + 56))
        front = c + rear * max(0, 1.38 + allowance)
        front.z = s.line[k].z
        delta = max(
            v.floor(front + u * dx + rear * (depth * t)) - front.z - rows * rise * t
            for dx in (-step * 0.5, 0, step * 0.5)
            for t in (0.0, 0.4, 1.0)
        )
        deck = max(lift, delta + 0.64)
        v.stand(
            name,
            k,
            sign,
            d,
            step - 0.72,
            rows,
            deck=deck,
            footprint=(front, u),
            rise=rise,
            occupancy=fill,
            banner=banner,
        )


def equipment(v, staff, posts, cameras, service):
    """Distribute track workers at selected gaps, leaving both lane merges clear."""
    from equipment import Equipment

    for i in range(0, len(s.data["pit"]) - 10, 9):
        a, b = (s.pt(*s.data["pit"][i + j]) for j in (0, 9))
        v.exclude((a + b) * 0.5, s.unit(b - a), 12.4, 14)
    kit = Equipment(v, staff)
    for locations, tv in ((posts, False), (cameras, True)):
        for i, side in locations:
            kit.post(i, side, tv)
    for i, d, depth in service:
        for n in range(-2, 3):
            k = i + n * 7
            p = v.road.roadside(k, d, depth + s.uniform(-0.74, 0.74))
            kit.place(s.choice(kit.vans) if n else kit.genset, p, s.heading(k), 5.9, 2.65)
    return kit


def forests(v, belts, *, patches=(), palms=(), extra=(), low=8.0, high=15.7, tree=None):
    """Add irregular, staggered wind-animated canopies and low scrub."""
    from park import Park, broadleaf

    park = Park(v, tree or broadleaf)
    for a, b, side, offset, spacing, h in belts:
        park.avenue(a, b, side, offset, spacing, h)
        if spacing < 9:
            park.avenue(a + 2, b, side, offset + 8, spacing, h * 1.09)
            park.undergrowth(a, b, side, offset - 0.78, 4)
    for a, b, side, offset, spacing, h in palms:
        park.avenue(a, b, side, offset, spacing, h, True)
    for point in s.data["trees"]:
        park.plant(s.pt(*point), s.uniform(low, high), minimum=5.64)
    for x, y, radius, depth, count in patches:
        for _ in range(count):
            p = s.pt(x + s.uniform(-radius, radius), y + s.uniform(-depth, depth))
            park.plant(p, s.uniform(low, high), minimum=5.08)
    for p, h in extra:
        park.plant(p, h)
    s.bpy.data.orphans_purge(do_recursive=True)
    return park


def ridges(field):
    """Show distant relief within the far clip, preserving angles from the centre.

    Near terrain keeps its survey scale. At the edge of the local elevation
    grid, contract both the horizontal and vertical distance to each sample.
    """
    from math import pi

    colors = ("454f40", "525f52", "56645e", "5c6b6c", "687586", "748292", "85929e", "929eae")
    palette = [s.mat(f"Ridge {j}", color) for j, color in enumerate(colors)]
    center = s.pt(*field["center"], field["eye"])
    rings = field["rings"]
    count = len(rings[0]) - 1
    axes = [s.az(2 * pi * j / count) for j in range(count)]
    verts, faces, colors = [], [], []
    for i, (distance, *heights) in enumerate(rings):
        radius = 1850 + (distance - 1850) / (1 + (distance - 1850) / 2550)
        tone = min(len(palette) - 1, int(i * len(palette) / len(rings)))
        for j, height in enumerate(heights):
            h = max(0, height) - field["datum"] - field["eye"]
            verts.append(center + axes[j] * radius + Z * (h * radius / distance))
            if i:
                a, b = (i - 1) * count + j, (i - 1) * count + (j + 1) % count
                faces.append((a, a + count, b + count, b))
                colors.append(tone)
    s.mesh("Regional relief", verts, faces, palette, colors)
