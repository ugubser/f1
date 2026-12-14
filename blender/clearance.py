"""Lateral clearance along the lap, measured from the driving line."""


def constrained(divider, length, index, signed, limits=None):
    """Reproduce the room for estimated moves on each side of a lap station."""
    if not 0 <= index < length:
        return signed
    if limits is not None:
        signed = max(-limits[2 * index], min(limits[2 * index + 1], signed))
    if not divider:
        return signed
    side = divider[1]
    j = (index - int(divider[0])) % length
    if side * signed <= 0 or j + 2 >= len(divider):
        return signed
    return side * min(abs(signed), divider[j + 2])


def rise(section, lateral):
    """Height at an offset from the survey line. Level off beyond each shoulder."""
    r = min(8.2, max(-8.2, lateral))
    slope, curve = section
    return r * (slope + r * curve)


def elevation_delta(banking, index, lateral):
    """Read the compact [slope, curvature] pairs shared with Godot."""
    if not banking:
        return 0.0
    return rise((banking[2 * index], banking[2 * index + 1]), lateral)


def runoff_index(objects):
    """Project authored verge faces to the ground plane, including wide chutes.

    An escape road can be behind a different corner's short side when
    projected to the nearest metre of the driving line.
    """
    from mathutils.bvhtree import BVHTree

    vertices, faces = [], []
    for obj in objects:
        if not obj.get("exposed_surface"):
            continue
        base = len(vertices)
        for v in obj.data.vertices:
            p = obj.matrix_world @ v.co
            vertices.append((p.x, p.y, 0.0))
        faces.extend([base + i for i in f.vertices] for f in obj.data.polygons)
    if faces:
        return BVHTree.FromPolygons(vertices, faces)


def on_runoff(index, point, margin=0.0):
    return index is not None and index.find_nearest((point.x, point.y, 0.0), max(0.01, margin))[0] is not None
