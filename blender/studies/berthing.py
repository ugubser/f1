"""Boat clearances in a projected harbour plan, in metres."""

import numpy as np
import shapely as shp


def berth_outline(stern, direction, length):
    """Conservative rectangular clearance for the flybridge, rails and mooring gear."""
    u = np.asarray(direction)
    w = np.array([-u[1], u[0]]) * (0.122 * length + 0.36)
    p = np.asarray(stern) - 0.029 * length * u
    q = np.asarray(stern) + (length + 0.59) * u
    return shp.Polygon([p - w, p + w, q + w, q - w])


def place_fleet(piers, water, *, limit, seed, exclude=()):
    """Moor boats along the pier edges, clear of land, structures and one another."""
    docks = [shp.Polygon(c) for c in piers]
    allowed = water.difference(shp.union_all([*docks, *exclude]))
    shp.prepare(allowed)
    candidates = []
    for p in docks:
        edge = np.array(p.simplify(0.35).exterior.coords)
        for a, b in zip(edge, edge[1:]):
            span = np.linalg.norm(b - a)
            if span < 11:
                continue
            u = (b - a) / span
            for sign in (-1, 1):
                v = sign * np.array([-u[1], u[0]])
                # The finger piers are much closer together than the
                # long outer breakwater. Try both side-on and stern-in.
                for d in np.arange(3.5, span - 1.5, 4.6):
                    for length in (49, 42, 35, 29, 23, 17):
                        for angle in (0, 1, -1):
                            axis = angle * u if angle else v
                            origin = a + u * d + v * (2.17 if not angle else 0.122 * length + 1.12)
                            hull = berth_outline(origin, axis, length)
                            if shp.contains(allowed, hull):
                                candidates.append((length, origin, axis, hull))
    rng = np.random.default_rng(seed)
    scores = [length**0.19 * rng.uniform(0.1, 1.24) for length, *_ in candidates]
    fleet, occupied = [], []
    for k in np.argsort(scores)[::-1]:
        length, p, u, hull = candidates[k]
        if len(fleet) >= limit:
            break
        if any(q.intersects(hull) for q in occupied):
            continue
        occupied.append(hull)
        fleet.append([*p.round(3), *u.round(6), length])
    return fleet


def pier_decks(piers):
    """Triangulate concave floating piers without filling the berths."""
    return [
        shp.get_coordinates(triangle)[:3].round(3).tolist()
        for dock in piers
        for triangle in shp.get_parts(shp.constrained_delaunay_triangles(shp.Polygon(dock)))
    ]
