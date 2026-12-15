"""Separate the painted starting boxes from the permanent road and finish stripe."""

import hashlib

import numpy as np


def box_faces(edges, monaco=False):
    """Locate the repeated transverse bars in a painted Blender mesh.

    The original masters batch other paint and, in Monaco, even the road
    into this mesh. Flat tracks use a solid crossbar, banked ones a quad.
    Validate the entire repeated pattern before exporting any of it.
    """
    short, long = edges.min(axis=1), edges.max(axis=1)
    if monaco:
        bars = np.flatnonzero(
            (short > 0.87) & (short < 1.04) & (abs(long - 2.4) < 0.01)
        )
        step = 3  # Nose and two sides
    else:
        bars = np.flatnonzero((abs(short - 0.135) < 0.01) & (abs(long - 2.7) < 0.09))
        step = 6  # Nose, two pairs of side strips and yellow check
        if len(bars) >= 40:
            # Solids have a top and a bottom face, followed by four edges.
            if len(bars) % 2 or not np.all(np.diff(bars)[::2] == 1):
                raise ValueError("Incomplete starting bars")
            bars = bars[::2]
            step = 16
    if (
        len(bars) not in (20, 22)
        or not np.all(np.diff(bars) == step)
        or bars[-1] + step > len(edges)
    ):
        raise ValueError("Check starting paint before replacing the grid")
    return int(bars[0]), int(bars[-1]) + step


def starting_stripe(edges, end, solid):
    """The regular master has two transverse lines, followed by the chequers.

    The first belongs to the starting grid. Never remove the second (finish)
    or the earlier Melbourne and Monaco masters' distinct timing artwork.
    """
    step = 6 if solid else 1
    if end + step >= len(edges):
        raise ValueError("Missing finish stripe")
    for width, length in edges[end : end + step + 1 : step]:
        if not (abs(width - 0.25) < 0.005 and 10 < length < 20):
            raise ValueError("Check the start and finish stripes")
    return end + step, float(edges[end, 1])


def grid_mask(name, mesh):
    if name not in (
        "Grid and start line",
        "Grid   •   Boulevard Albert Ier",
        "Street paint and apex bollards",
    ):
        return None
    edges = np.empty((len(mesh.polygons), 2))
    for face in mesh.polygons:
        lengths = [
            (mesh.vertices[a].co - mesh.vertices[b].co).length
            for a, b in face.edge_keys
        ]
        edges[face.index] = min(lengths), max(lengths)
    begin, end = box_faces(edges, name.startswith("Grid   •"))
    ids = np.empty(len(mesh.loop_triangles), dtype=np.int32)
    mesh.loop_triangles.foreach_get("polygon_index", ids)
    stripe = None
    stop = end
    if name == "Grid and start line":
        stop, width = starting_stripe(
            edges, end, solid=end - begin in (20 * 16, 22 * 16)
        )
        center = mesh.polygons[end].center
        stripe = [round(center.x, 4), round(-center.y, 4), round(width, 4)]
    return (begin <= ids) & (ids < stop), (begin <= ids) & (ids < end), stripe


def collect(layout, vertices, indices, marks):
    """Key the painted index ranges to the exact mesh Godot will draw."""
    if not np.any(marks):
        return
    key = hashlib.sha256()
    key.update(vertices.astype("<f4", copy=False).tobytes())
    key.update(indices.astype("<i4", copy=False).tobytes())
    # Consecutive triangle runs expressed in Godot index-buffer positions.
    spans = np.flatnonzero(np.diff(marks, prepend=False, append=False)) * 3
    layout["surfaces"][key.hexdigest()] = spans.tolist()
    if len(vertices) not in layout["sizes"]:
        layout["sizes"].append(len(vertices))
