"""Measure walls and gravel from each side of a driven lap in local metres."""

import numpy as np
import shapely as shp
from scipy.ndimage import gaussian_filter1d, median_filter


def hits(origin, rays, shapes, *, area=False):
    """Return the closest intersection per ray. A miss stays infinite.

    Keep the entry and exit from the same piece. A ray through a service
    gap, an island or a second corner must not join two separate traps.
    """
    result = np.full((len(rays), 2), np.inf)
    if not len(shapes):
        return result
    tree = shp.STRtree(shapes)
    row, col = tree.query(rays, predicate="intersects")
    cut = shp.intersection(rays[row], tree.geometries[col])
    pieces, index = shp.get_parts(cut, return_index=True)
    if area:
        allow = shp.length(pieces) > 0.1
        pieces, index = pieces[allow], index[allow]
    if not len(pieces):
        return result
    stations = row[index]
    coord, parent = shp.get_coordinates(pieces, return_index=True)
    distances = np.linalg.norm(coord - origin[stations[parent]], axis=1)
    lo, hi = np.full(len(pieces), np.inf), np.zeros(len(pieces))
    np.minimum.at(lo, parent, distances)
    np.maximum.at(hi, parent, distances)
    order = np.lexsort((-hi, lo, stations))
    first = order[np.r_[True, np.diff(stations[order]) != 0]]
    result[stations[first]] = np.column_stack([lo[first], hi[first]])
    return result


def normals(line):
    """Right-hand normals on the same twelve-metre tangent as the Blender road."""
    origin = line[:, :2]
    step = np.roll(origin, -6, axis=0) - np.roll(origin, 6, axis=0)
    lengths = np.linalg.norm(step, axis=1)
    if np.any(lengths < 0.01):
        raise ValueError("Undefined cross-section on collapsed road")
    return np.column_stack([-step[:, 1], step[:, 0]]) / lengths[:, None]


def follow_wall(points, first, last, anchors):
    """Sample an independent wall course through a fold in the road normals.

    Leave both ends and all other stations fixed. The offsets apply to the
    apron and fence only and are in metres east and south.
    """
    if not 0 <= first < last < len(points):
        raise ValueError("The wall must have two distinct endpoints")
    guide = shp.LineString([points[first], *anchors, points[last]])
    if not guide.is_simple or guide.length < 0.1:
        raise ValueError("Invalid wall course")
    ids = np.arange(first + 1, last)
    along = (ids - first) / (last - first)
    xy = shp.get_coordinates(shp.line_interpolate_point(guide, along, normalized=True))
    return {int(i): delta.tolist() for i, delta in zip(ids, (xy - points[ids]).round(3))}


def bent_gravel(start, hinge, end, width, traps):
    """Measure the nearest trap on a verge whose outer end was moved.

    Intersections are in length along the two legs. The renderer expects
    the original lateral coordinate, which is unchanged up to the hinge.
    """
    path = shp.LineString([start, hinge, end])
    pivot = np.linalg.norm(hinge - start)
    if width <= pivot or path.length <= pivot:
        raise ValueError("The outer verge must extend beyond the hinge")
    spans = []
    for trap in traps:
        if not trap.intersects(path):
            continue
        for part in shp.get_parts(path.intersection(trap)):
            if part.length > 0.1:
                span = shp.line_locate_point(path, shp.points(shp.get_coordinates(part)))
                spans.append((span.min(), span.max()))
    if not spans:
        return 0.0, 0.0
    return np.interp(min(spans), [0.0, pivot, path.length], [0.0, pivot, width])


def cross_sections(line, features, reach=139):
    """Cast each side separately, preserving the first visible gravel bed."""
    origin = line[:, :2]
    right = normals(line)
    walls = [shp.LineString(c) for c in features["barriers"]]
    gravel = [shp.Polygon(c).buffer(0) for c in features["traps"]]
    answer = {}
    for side in (-1, 1):
        rays = shp.linestrings(np.stack([origin, origin + right * (reach * side)], axis=1))
        dist = hits(origin, rays, walls)[:, 0]
        start, end = hits(origin, rays, gravel, area=True).T
        # Roads can run close together. Do not measure through a wall
        # into the trap belonging to the return leg.
        end = np.minimum(end, dist)
        sand = np.where((start + 0.1 < end)[:, None], np.column_stack([start, end]), 0.0)
        answer[side] = dict(
            wall=np.where(np.isfinite(dist), dist, 0).round(2).tolist(),
            gravel=sand.round(2).tolist(),
        )
    return answer


def fairing(values, fallback, *, minimum, sigma=4.0, gap=22):
    """Join short breaks in the walls around the timing line, preserving large openings."""
    values = np.asarray(values, dtype=float)
    valid = np.flatnonzero(values > 0)
    if not len(valid):
        return np.broadcast_to(np.maximum(minimum, fallback), values.shape).copy()
    station = np.arange(len(values))
    anchors = np.r_[valid[-1] - len(values), valid, valid[0] + len(values)]
    upper = np.searchsorted(anchors, station)
    small = anchors[upper] - anchors[upper - 1] <= gap
    filled = np.interp(station, valid, values[valid], period=len(values))
    x = np.where(small | (values > 0), filled, fallback)
    x = median_filter(x, size=7, mode="wrap")
    return gaussian_filter1d(np.maximum(minimum, x), sigma=sigma, mode="wrap")


def spielberg(line, features):
    """The Grand Prix route crosses a motorcycle chicane and a club layout.

    At splits and hairpins the next ray can hit the opposite leg. Replace
    only the ambiguous windows with offsets read from the event footage.
    The barrier at the start of the pit lane is the divider, not the
    wall across the workshops.
    """
    sections = cross_sections(line, features)
    for side, profile in sections.items():
        offsets = np.asarray(profile["wall"])
        if side == 1:
            overrides = (
                # Start straight, pit wall and the separate Lauda exit.
                [
                    (0, 9.45),
                    (183, 9.45),
                    (287, 9.3),
                    (356, 8.74),
                    (370, 8.5),
                    (388, 19),
                    (410, 20.6),
                    (440, 22.5),
                    (479, 21.1),
                    (513, 20.4),
                ],
                # Open the short-course link on the right, before the MotoGP chicane.
                [(755, 10.7), (774, 13.7), (798, 38), (818, 48), (844, 40), (883, 17.3), (913, 13.9)],
                # Inside of the uphill hairpin.
                [(1300, 25.1), (1319, 14.3), (1329, 10.4), (1353, 10.25), (1374, 12.5)],
                # The route returning from T6 passes the chicane again.
                [(2835, 38.0), (2850, 37.5), (2864, 41.1), (2881, 39.3)],
                # The pit entry separates between T9 and T10.
                [
                    (3844, 25.7),
                    (3865, 16.3),
                    (3884, 14.2),
                    (3914, 12.4),
                    (3958, 11.95),
                    (4008, 10.6),
                    (4072, 9.46),
                    (4296, 9.45),
                ],
            )
            for points in overrides:
                stations, depth = np.array(points).T
                j = np.arange(int(stations[0]), int(stations[-1]) + 1)
                offsets[j] = np.interp(j, stations, depth)
        wall = fairing(offsets, 13.8, minimum=8.55)
        profile["wall"] = wall.round(2).tolist()
        gravel = np.asarray(profile["gravel"])
        if side == 1:
            gravel[:908] = 0
            gravel[1330:1368] = 0
        # Interpolate only the extent of the nearest gravel bed. The paint
        # strips and newly installed narrow 2024 traps follow the filmed lap.
        start, end = gaussian_filter1d(gravel, 2.3, axis=0, mode="wrap").T
        begin = np.maximum(7.8, start)
        finish = np.minimum(wall - 0.93, end)
        profile["gravel"] = np.column_stack([begin, np.maximum(finish, begin)]).round(2).tolist()
    return sections


def pit_descent(path):
    """Ease the inferred T10 height across the shorter diagonal to the garages.

    Nearest stations jump between arms of the bend. Retain the actual
    surveyed plan and both merge heights, replacing only the grade inside.
    """
    lane = np.array(path, dtype=float)
    h = lane[:, 2]
    j = np.arange(len(lane))
    weight = np.clip(np.minimum((j - 8) / 22, (138 - j) / 34), 0, 1)
    h += (gaussian_filter1d(h, 22, mode="nearest") - h) * weight
    return lane.round(4)


def measured_margins(line, data, anchors, *, guides=None, minimum=8.45, match=3.4, smooth=4.4):
    """Combine a filmed event perimeter with mapped walls and gravel.

    Only accept mapped wall hits near the known event perimeter. On a
    folded bend, project the far end of each cross-section onto a separate
    guide and remeasure the trap on the resulting two-leg path.
    """
    n = len(line)
    ids = np.arange(n)
    base = dict(barriers=data.get("barriers", []), traps=data.get("traps", []))
    sections = cross_sections(line, base)
    traps = [shp.Polygon(c).buffer(0) for c in base["traps"]]
    right = normals(line)
    for side in (-1, 1):
        sample = sections[side]
        k, value = np.asarray(anchors[side]).T
        if np.any(np.diff(k) <= 0) or k[0] < 0 or k[-1] >= n:
            raise ValueError("Unordered perimeter anchors")
        offsets = np.interp(ids, k, value, period=n)
        mapped = np.asarray(sample["wall"])
        near = (abs(mapped - offsets) < match) & (mapped > minimum)
        offsets[near] = mapped[near]
        widths = np.round(fairing(offsets, 13, minimum=minimum, sigma=smooth), 2)
        sample["wall"] = widths.tolist()
        gravel = np.asarray(sample["gravel"])
        course = {}
        if guides:
            edge = line[:, :2] + side * right * widths[:, None]
            for first, last, points in guides.get(side, []):
                for i, move in follow_wall(edge, first, last, points).items():
                    if i in course or widths[i] <= 10:
                        raise ValueError("Overlapping wall guides or no space around the hinge")
                    course[i] = move
                    origin = line[i, :2]
                    hinge = origin + 10 * side * right[i]
                    gravel[i] = bent_gravel(origin, hinge, edge[i] + move, widths[i], traps)
        if course:
            sample["course"] = course
        start, stop = gaussian_filter1d(gravel, 1.56, axis=0, mode="wrap").T
        start = np.maximum(7.68, start)
        stop = np.maximum(start, np.minimum(stop, widths - 0.38))
        sample["gravel"] = np.column_stack([start, stop]).round(2).tolist()
    return sections


def passing(wall, *, ramp=0.085):
    """Allow for the wheelbase and nose. Ease out before a tight section."""
    from scipy.ndimage import minimum_filter1d

    ceiling = np.minimum(4.6, minimum_filter1d(wall, 9, axis=0, mode="wrap") - 1.34)
    limit = ceiling.copy()
    # Work in both directions before smoothing. Each step is one metre
    # along the survey. Allow enough steps for the entire lateral range.
    for _ in range(int(np.ceil(4.6 / ramp))):
        limit = np.minimum(
            limit,
            np.minimum(np.roll(limit, 1, axis=0), np.roll(limit, -1, axis=0)) + ramp,
        )
    return np.minimum(
        ceiling, gaussian_filter1d(limit, 2.5, axis=0, mode="wrap")
    ).round(3)
