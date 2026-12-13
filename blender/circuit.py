"""Shared native circuit furniture and planting checks in Blender metres."""

from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


def ground_index(meshes):
    return [
        BVHTree.FromPolygons(
            [obj.matrix_world @ v.co for v in obj.data.vertices],
            [face.vertices[:] for face in obj.data.polygons],
        )
        for obj in meshes
    ]


def floor_at(surfaces, x, y):
    hits = [tree.ray_cast((x, y, 1000), (0, 0, -1))[0] for tree in surfaces]
    return max(p.z for p in hits if p is not None)


def corridor(points):
    index = KDTree(len(points))
    for i, (x, y, _) in enumerate(points):
        index.insert((x, y, 0), i)
    index.balance()
    return index


def catch_fence(site, width, skip, profile):
    low, top, tip, inset = profile
    # Two quads per panel in this order for the baker's fabric coordinates.
    for i in range(site.N):
        for side in (-1, 1):
            if skip(i, side):
                continue
            r = side * width
            site.strip(i, i + 1, r, r, low, top, site.iron)
            site.strip(i, i + 1, r, r - side * inset, top, tip, site.iron)
    site.flush("Mesh fence")
