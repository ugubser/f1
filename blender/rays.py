"""Read-only ray queries for densely instanced circuit scenery.

Blender's scene.ray_cast walks all objects per ray. Cache evaluation once for
the static inspection frame. Share a BVH per mesh and index its instances by
the horizontal extents of their *transformed* bounding boxes.
"""

from collections import defaultdict
from math import floor

from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

STEP = 12


class Rays:
    def __init__(self, scene, graph):
        self.local = defaultdict(list)
        self.large = []
        meshes = {}
        for obj in scene.objects:
            if obj.type not in ("MESH", "FONT") or obj.hide_render:
                continue
            evaluated = obj.evaluated_get(graph)
            key = obj.data if not obj.modifiers else obj
            if key not in meshes:
                meshes[key] = BVHTree.FromObject(obj, graph)
            matrix = evaluated.matrix_world
            if abs(matrix.to_3x3().determinant()) < 1e-10:
                raise ValueError("Degenerate transform on " + obj.name)
            world = [matrix @ V(v) for v in evaluated.bound_box]
            xs, ys, zs = zip(*world)
            left, right = floor(min(xs) / STEP), floor(max(xs) / STEP)
            bottom, top = floor(min(ys) / STEP), floor(max(ys) / STEP)
            inverse = matrix.inverted()
            item = (
                obj,
                meshes[key],
                inverse,
                inverse.to_3x3(),
                matrix,
                min(xs),
                max(xs),
                min(ys),
                max(ys),
                min(zs),
                max(zs),
            )
            if (right - left + 1) * (top - bottom + 1) > 400:
                self.large.append(item)
                continue
            for x in range(left, right + 1):
                for y in range(bottom, top + 1):
                    self.local[x, y].append(item)

    def cast(self, origin, delta):
        end = origin + delta
        left, right = sorted((origin.x, end.x))
        bottom, top = sorted((origin.y, end.y))
        low, high = sorted((origin.z, end.z))
        nearest = delta.length
        result = (None, None, None)
        candidates = self.large.copy()
        for x in range(floor(left / STEP), floor(right / STEP) + 1):
            for y in range(floor(bottom / STEP), floor(top / STEP) + 1):
                candidates.extend(self.local.get((x, y), ()))
        seen = set()
        for obj, bvh, inv, axes, model, x, X, y, Y, z, Z in candidates:
            if x > right or X < left or y > top or Y < bottom or z > high or Z < low or obj in seen:
                continue
            seen.add(obj)
            ray = axes @ delta
            if ray.length_squared == 0:
                continue
            p, normal, _, distance = bvh.ray_cast(inv @ origin, ray.normalized(), ray.length)
            if distance is None:
                continue
            hit = model @ p
            value = (hit - origin).length
            if value <= nearest:
                nearest = value
                result = (obj, hit, (axes.transposed() @ normal).normalized())
        return result
