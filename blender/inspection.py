"""Inspect the saved Blender scene, including instances and the exported director.

Run with Blender 4.5 after extract.py and director.py, passing the work directory
after --. Always write the JSON report before failing on a geometric defect.
"""

from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


sys.path.insert(0, str(Path(__file__).resolve().parent))
from rays import Rays
import pitwall
from clearance import constrained, elevation_delta, on_runoff, runoff_index

UP = V((0, 0, 1))


def vector(point):
    return V((point[0], -point[2], point[1]))


class Inspector:
    def __init__(self, scene):
        self.scene = scene
        self.counts = Counter()
        self.problems = defaultdict(list)
        self.graph = bpy.context.evaluated_depsgraph_get()

    def test(self, name, ok, detail):
        self.counts[name] += 1
        if not ok:
            self.problems[name].append(detail)

    def clear(self, name, a, b, location):
        obj, _, _ = self.rays.cast(a, b - a)
        self.test(name, obj is None, [location, obj.name if obj else ""])

    def deck(self, obj):
        """Check the upper surface at a crossing, separate from the road below."""
        for i, xyz in enumerate(np.asarray(obj.data["clear_above"]).reshape(-1, 3)):
            p = obj.matrix_world @ V(xyz)
            self.clear("deck clearance", p + UP * 0.06, p + UP * 2.25, [obj.name, i])

    def ground_graphics(self, obj):
        """Check the visible side of painted lettering, including clipped panels."""
        mesh = obj.data
        vertices = [obj.matrix_world @ p.co for p in mesh.vertices]
        # Read the UVs actually sent to Godot. Their vertical coordinate
        # increases downward, so a readable print has opposite winding.
        uv = [V(p.vector) for p in mesh.attributes["motion"].data]
        for face in mesh.loop_triangles:
            i, j, k = face.vertices
            normal = (vertices[j] - vertices[i]).cross(vertices[k] - vertices[i])
            if abs(normal.z) > 0.85 * normal.length:
                winding = (uv[j] - uv[i]).cross(uv[k] - uv[i])
                self.test("ground lettering", winding * normal.z < 0, [obj.name, face.index])

    def fixed_views(self, cameras, terrain=None):
        # Test the exported horizontal FOV in camera space. A photo taken
        # behind a roof can be bright and detailed yet miss the race.
        for name, basis, fov in cameras:
            right, up, back, eye = map(vector, basis)
            if terrain is not None:
                surface = terrain.ray_cast(eye + UP * 9000, -UP, 9000)[0]
                self.test("fixed view elevation", surface is None, name)
            half = float(np.tan(np.deg2rad(fov) * 0.5))
            # The central ray can pass through the open spokes of Suzuka's
            # wheel or just above a straight's vanishing point. Require a
            # subject within the central patch, and keep all nine near tests.
            subject = None
            for x in (0, -1, 1):
                for y in (0, -1, 1):
                    aim = -back + right * (x * half * 0.24) + up * (y * half * 0.15)
                    self.clear("fixed view clearance", eye, eye + aim * 8, [name, x, y])
                    if subject is None:
                        subject, _, _ = self.rays.cast(eye, aim * 9000)
            self.test("fixed view subject", subject is not None, name)

    def feet(self, objects):
        # Compare each actual planted instance / authored footing with the
        # corresponding transformed deck or terrain, ignoring the asset itself.
        layers = defaultdict(list)
        for obj in objects:
            if kind := obj.get("support_layer"):
                layers[kind].append(obj)
        surfaces = {}
        for kind, meshes in layers.items():
            verts, faces = [], []
            for obj in meshes:
                start = len(verts)
                verts.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
                faces.extend([start + j for j in f.vertices] for f in obj.data.polygons)
            surfaces[kind] = BVHTree.FromPolygons(verts, faces)
        if self.scene.get("exposed_barriers"):
            self.retaining_walls(objects, surfaces["terrain"])
        for obj in objects:
            if obj.get("exposed_surface"):
                self.pavement(obj, surfaces["terrain"])
            if not (layer := obj.get("rest_on")):
                continue
            points = obj.data.get("footings", [0, 0, 0])
            for i in range(0, len(points), 3):
                p = obj.matrix_world @ V(points[i : i + 3])
                above, below = obj.get("tolerance", (0.055, 0.35))
                hit = surfaces[layer].ray_cast(p + UP * (below + 0.02), -UP, below + above + 0.04)[0]
                gap = p.z - hit.z if hit is not None else None
                self.test(
                    obj["support_type"],
                    gap is not None and -below <= gap <= above,
                    [obj.name, *[round(v, 2) for v in p], gap],
                )
        return surfaces.get("terrain")

    def pavement(self, obj, terrain):
        """Sample the centre and the long span of wide runoff panels."""
        matrix = obj.matrix_world
        skirt = obj.get("skirt_material", -1)
        for face in obj.data.polygons:
            if face.material_index == skirt or abs(face.normal.z) < 0.6:
                continue
            points = [matrix @ face.center]
            if len(face.vertices) == 4:
                # Some trapezoids extend forty metres from a kerb to the
                # nearest fence. A narrow bump can miss the centre entirely.
                a, b, c, d = (matrix @ obj.data.vertices[j].co for j in face.vertices)
                x, y = (a + b - c - d) * 0.25, (a + d - b - c) * 0.25
                span = x if x.length > y.length else y
                if span.length > 4.0:
                    for t in (-0.8, -0.4, 0.4, 0.8):
                        points.append(points[0] + span * t)
            for p in points:
                hit = terrain.ray_cast(p + UP * 100, -UP, 200)[0]
                gap = p.z - hit.z if hit is not None else None
                self.test("pavement exposure", gap is not None and gap > 0.005, [obj.name, face.index, gap])

    def retaining_walls(self, objects, terrain):
        """Check face exposure at the ends and centre of every wall panel."""
        for obj in objects:
            if not obj.get("barrier"):
                continue
            mesh = obj.data
            for i, face in enumerate(mesh.polygons):
                a, b = [obj.matrix_world @ mesh.vertices[k].co for k in face.vertices[1:3]]
                for p in (a, a.lerp(b, 0.5), b):
                    ground = terrain.ray_cast(p + UP * 100, -UP, 200)[0]
                    height = p.z - ground.z if ground is not None else None
                    self.test(
                        "wall exposure",
                        height is not None and height >= 0.95,
                        [obj.name, i, [round(x, 2) for x in p], height],
                    )

    def crowds(self, objects):
        """A shared row must contain only its local seats and spectators.

        A pending batch from a world-space building can otherwise be
        instanced with every row, despite all of its feet passing inspection.
        """
        meshes = {obj.data for obj in objects if obj.get("support_type") == "spectator rows"}
        for mesh in sorted(meshes, key=lambda m: m.name):
            anchors = np.asarray(mesh["footings"]).reshape(-1, 3)
            verts = np.array([tuple(v.co) for v in mesh.vertices])
            inside = np.all(verts.min(0) >= anchors.min(0) - [0.86, 0.86, 0.18])
            inside &= np.all(verts.max(0) <= anchors.max(0) + [0.86, 0.86, 2.7])
            self.test("crowd bounds", inside, mesh.name)

    def trackside(self, objects, path, pit):
        """Catch small props between ray samples or on an adjacent straight."""
        # A broad pit fork may extend well beyond either centreline.
        # Test the actual paved area, including the road between both traces.
        runoff = runoff_index(objects) if self.scene.get("inspect_runoff") else None
        forks = []
        for obj in objects:
            if obj.get("pit_fork"):
                forks.append(
                    BVHTree.FromPolygons(
                        [obj.matrix_world @ v.co for v in obj.data.vertices],
                        [tuple(face.vertices) for face in obj.data.polygons],
                    )
                )
        index = KDTree(len(path) + len(pit))
        for station, p in enumerate([*path, *pit]):
            index.insert((p.x, p.y, 0), station)
        index.balance()
        for obj in objects:
            kind = obj.get("support_type")
            if kind not in ("plantings", "event equipment", "parking spaces"):
                continue
            p = obj.matrix_world.translation
            _, i, d = index.find((p.x, p.y, 0))
            for fork in forks:
                hit = fork.ray_cast(p + UP * 1.4, -UP, 2.4)[0]
                self.test("pit fork clearance", hit is None, [obj.name, i, list(p)])
            buffer = 0 if kind == "plantings" else 1.5
            if runoff is not None:
                self.test("runoff clearance", not on_runoff(runoff,p,buffer), [obj.name,i,list(p)])
            gap = (7.0 if i < len(path) else 3.6) + buffer
            self.test("trackside clearance", d >= gap, [obj.name, i, round(d, 2)])

    def seams(self, obj):
        """Each strip contains disjoint quads with their two ends across the width."""
        start = 0
        mesh = obj.data
        for length in obj["strip_lengths"]:
            closed = length < 0
            n = abs(length)
            for k in range(n if closed else n - 1):
                a = mesh.polygons[start + k].vertices
                b = mesh.polygons[start + (k + 1) % n].vertices
                error = max((mesh.vertices[a[x]].co - mesh.vertices[b[y]].co).length for x, y in [(3, 0), (2, 1)])
                self.test("joints", error < 0.002, [obj.name, start + k, round(error, 4)])
            start += n
        self.test("strips", start == len(mesh.polygons), obj.name)

    def enclosures(self, objects):
        """Check each surveyed guard segment against the occupied stands in plan.

        A projection on the normal of the segment and both deck axes is a
        separating-axis test. Include a 45 cm allowance for the wall returns.
        """
        fences = [ob for ob in objects if ob.get("barrier")]
        decks = [ob for ob in objects if ob.get("enclosure")]
        for barrier in fences:
            points = np.array([barrier.matrix_world @ v.co for v in barrier.data.vertices])[:, :2]
            segments = points[[[p.vertices[0], p.vertices[3]] for p in barrier.data.polygons]]
            for obj in decks:
                values = obj["enclosure"]
                center = obj.matrix_world @ V(values[:3])
                u = V(values[3:6])
                axes = obj.matrix_world.to_3x3()
                basis = np.array([axes @ u, axes @ UP.cross(u)])[:, :2]
                scale = np.linalg.norm(basis, axis=1)
                half = np.asarray(values[6:]) * scale * 0.5 + 0.45
                local = (segments - center[:2]) @ (basis / scale[:, None]).T
                mid = local.mean(axis=1)
                edge = (local[:, 1] - local[:, 0]) * 0.5
                along = np.all(abs(mid) <= half + abs(edge), axis=1)
                normals = edge[:, ::-1] * [1, -1]
                across = abs((mid * normals).sum(axis=1)) <= abs(normals) @ half
                overlap = np.flatnonzero(along & across)
                self.test("barrier clearance", not len(overlap), [obj.name, barrier.name, overlap[:12].tolist()])

    def joins(self, path, pit):
        """Both merges must lie on the main ribbon and run with traffic."""
        for i, tip, along in [(0, pit[0], pit[3] - pit[0]), (-1, pit[-1], pit[-1] - pit[-4])]:
            nearest = min(range(len(path)), key=lambda j: (path[j] - tip).length_squared)
            tangent = (path[(nearest + 3) % len(path)] - path[nearest - 3]).normalized()
            dist = (path[nearest] - tip).length
            heading = tangent.dot(along.normalized())
            self.test("pit merges", dist < 3.2 and heading > 0.65, [i, nearest, dist, heading])

    def track(self, road, pit, eyes, prefix=""):
        # Match the engine's chassis orientation, including the wrap and pit endpoints.
        width = 1.1 if pit else self.scene.get("passing_width", 3.2)
        target = 1 if pit else 2.4
        divider = None if pit else self.scene.get("divider")
        limits = None if pit else self.scene.get("passing_limits")
        bank = self.scene.get("banking")
        base = self.scene.get("samples") if pit and bank else 0
        name = prefix + ("pit" if pit else "lap")
        for i, p in enumerate(road):
            if pit:
                u = (road[min(i + 3, len(road) - 1)] - road[max(0, i - 3)]).normalized()
            else:
                u = (road[(i + 3) % len(road)] - road[i - 3]).normalized()
            side = u.cross(UP).normalized()
            # Legacy pit splines are sampled by chord, with shorter steps at
            # clamped endpoints. The main survey is sampled by arc length.
            if not pit or i:
                stride = (p - road[i - 1]).length
                self.test("station spacing", (0.05 if pit else 0.68) < stride < 1.22, [name, i, stride])
            for k in (-1, 0, 1):
                r = constrained(divider, len(road), i, k * width, limits)
                h = elevation_delta(bank, base + i, r)
                q = p + side * r + UP * (1.42 + h)
                obj, spot, normal = self.rays.cast(q, -UP * 1.8)
                ok = obj and abs(spot.z - p.z - h) < 0.13 and abs(normal.z) > 0.85
                self.test(name + " surface", ok, [i, k, obj.name if obj else "void"])
                self.clear(name + " headroom", q, q + UP * 2.88, [i, k])
                self.clear(name + " forward", q, q + u * 1.25, [i, k])
                aim = constrained(divider, len(road), i, k * target, limits)
                target_height = 0.64 + elevation_delta(bank, base + i, aim)
                self.clear(name + " director", eyes[i], p + side * aim + UP * target_height, [i, k])
            self.clear(name + " chase", p - u * 8.8 + UP * 3.03, p + UP * 0.6, i)

    def service_apron(self, pit, layout, base):
        """Check the width of the whole car, including on the tapered returns."""
        first, last = layout["service_bounds"]
        bank = self.scene.get("banking")
        # A thin air hose can fall between metre-spaced stations.
        for step in range(first * 4, last * 4 + 1):
            i, quarter = divmod(step, 4)
            u = quarter / 4
            station = i + u
            p = pit[i].lerp(pit[i + 1], u)
            direction = (pit[i + 3] - pit[i - 3]).lerp(pit[i + 4] - pit[i - 2], u)
            side = direction.cross(UP).normalized() * layout["garage_side"]
            # Match Road.estimated_shift. Include the body overhang at both ends.
            t = min(1.0, min(station - first + 3, last - station + 3) / 8)
            reach = 1.05 + layout["box_distance"] * t * t * (3 - 2 * t)
            across = layout["garage_side"] * reach
            h = (1 - u) * elevation_delta(bank, base + i, across) + u * elevation_delta(bank, base + i + 1, across)
            edge = p + side * reach + UP * h
            for z in (0.15, 0.32, 0.52, 0.86, 1.10):
                self.clear("service clearance", p + UP * z, edge + UP * z, [station, z])
            # Only the airbox and roll hoop reach this high.
            self.clear("service clearance", p + UP * 1.2, edge - side * 0.55 + UP * 1.2, [station, 1.2])
            obj, spot, normal = self.rays.cast(edge + UP * 0.35, -UP * 0.65)
            ok = obj and abs(spot.z - edge.z) < 0.13 and abs(normal.z) > 0.85
            self.test("service surface", ok, [station, obj.name if obj else "void"])

    def check(self, folder):
        s = self.scene
        venue = s.get("venue", "monaco")
        data = json.loads((folder / (venue + ".json")).read_text())
        shots = json.loads((folder / "shots.json").read_text())
        eyes = [vector(point) for length, *point in shots for _ in range(length)]
        for n in range(7):
            s.frame_set(1 + 24 * n)
            self.test("camera bindings", s.camera.name.startswith(f"{n + 1:02}"), s.camera.name)
        self.test("camera count", len([m for m in s.timeline_markers if m.camera]) == 7, "timeline")
        self.test("duration", s.frame_end == len(data["path"]) + 144, s.frame_end)
        for im in bpy.data.images:
            self.test("packed", im.source != "FILE" or not im.filepath or im.packed_file is not None, im.name)
        s.frame_set(1)
        objects = [o for o in s.objects if o.type == "MESH"]
        self.rays = Rays(s, self.graph)
        terrain = self.feet(objects)
        self.fixed_views(data["cameras"], terrain)
        self.crowds(objects)
        self.enclosures(objects)
        for obj in objects:
            if obj.get("motion") == "Boards":
                self.ground_graphics(obj)
            if "clear_above" in obj.data:
                self.deck(obj)
            if "strip_lengths" in obj:
                self.seams(obj)
        print("Foundations and seams", dict(self.counts), flush=True)
        path = [vector(p) - UP * 1.42 for p in data["path"]]
        pit = [vector(p) for p in data["pit"]]
        self.trackside(objects, path, pit)
        if len(eyes) != len(path) + len(pit):
            raise ValueError("Director duration does not cover the lap and pit road")
        self.track(path, False, eyes)
        if pit:
            dividers = pitwall.trace(data, self.rays)
            self.test("pit divider", bool(dividers), venue)
            layout = pitwall.service(venue, data)
            self.service_apron(pit, layout, len(path))
            layout["pit_walls"] = dividers
            (folder / "pit.json").write_text(json.dumps(layout, separators=(",", ":")) + "\n")
            if s.get("samples"):
                self.joins(path, pit)
            self.track(pit, True, eyes[len(path) :])
        variants = {}
        for key, chart in data.get("variants", {}).items():
            cuts = json.loads((folder / f"shots-{key}.json").read_text())
            cameras = [vector(point) for length, *point in cuts for _ in range(length)]
            route = [vector(p) - UP * 1.42 for p in chart["path"]]
            lane = [vector(p) for p in chart["pit"]]
            if len(cameras) != len(route) + len(lane):
                raise ValueError("Incomplete alternate camera coverage")
            self.track(route, False, cameras, key + " ")
            if lane:
                self.joins(route, lane)
                self.track(lane, True, cameras[len(route):], key + " ")
            variants[key] = dict(stations=len(route), pit=len(lane), cameras=len(cuts))
        report = dict(
            venue=venue,
            stations=len(path),
            pit=len(pit),
            cameras=len(shots),
            objects=len(objects),
            mesh_faces=sum(len(m.polygons) for m in bpy.data.meshes),
            checks=self.counts,
            defects=self.problems,
        )
        if variants:
            report["variants"] = variants
        (folder / "geometry.json").write_text(json.dumps(report, indent=2) + "\n")
        print("Inspected", venue, dict(self.counts))
        for name, cases in self.problems.items():
            print(name, len(cases), cases[:8])
        if self.problems:
            raise ValueError("Geometry inspection failed. See geometry.json.")


if __name__ == "__main__":
    Inspector(bpy.context.scene).check(Path(sys.argv[-1]))
