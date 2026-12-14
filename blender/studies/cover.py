"""Drape mapped gardens, sports grounds and street edges into the terrain mesh."""

import numpy as np
import shapely as shp
from scipy.spatial import Delaunay


class GroundCover:
    """Classify the ground itself to avoid hovering ribbons and coplanar decals."""

    def __init__(self, data, line, lake):
        main = shp.LineString(np.vstack((line[:, :2], line[0, :2])))
        restricted = main.buffer(32, quad_segs=2).union(lake)
        self.regions = {}
        self.contours = []
        fields = {}
        for name, ring in data["pitches"]:
            shape = shp.Polygon(ring).buffer(0)
            if shape.area < 8 or "athletics" in name:
                continue
            if name in ("tennis", "netball", "field_hockey", "basketball", "bowls"):
                kind = "court"
            else:
                kind = name if name in ("fairway", "green", "bunker") else "oval"
            fields.setdefault(kind, []).append(shape)
        for kind in ("oval", "court", "fairway", "green", "bunker"):
            self.add(kind, shp.union_all(fields.get(kind, [])).difference(restricted).simplify(0.55), 12)
        for name, ring in data.get("land", []):
            fields.setdefault(name, []).append(shp.Polygon(ring).buffer(0))
        for outer, *holes in data.get("woods", []):
            fields.setdefault("forest", []).append(shp.Polygon(outer, holes).buffer(0))
        for name in ("forest", "orchard", "farmland", "industrial", "grass", "meadow", "carpark"):
            if name in fields:
                self.add(name, shp.union_all(fields[name]).difference(restricted).simplify(0.6), 19)
        routes = {"path": [], "street": []}
        for width, points in data["roads"]:
            shape = shp.LineString(points)
            x, y = points[0]
            if width < 5.0 and not (-966 < x < 1340 and -1650 < y < 900):
                continue
            routes["path" if width < 4 else "street"].append(
                shape.buffer(width * 0.5, cap_style="flat", quad_segs=2)
            )
        for name, parts in routes.items():
            self.add(name, shp.union_all(parts).difference(restricted).simplify(0.45), 24)
        self.avoid = shp.STRtree(
            [
                *self.regions.values(),
                *(shp.Polygon(p) for _, _, p in data["buildings"]),
            ]
        )

    def add(self, name, shape, spacing):
        shp.prepare(shape)
        self.regions[name] = shape
        if shape.is_empty:
            return
        lines = shp.get_parts(shp.segmentize(shp.boundary(shape), spacing))
        pts, ring = shp.get_coordinates(lines, return_index=True)
        self.contours.append(np.stack([pts[:-1], pts[1:]], axis=1)[ring[1:] == ring[:-1]])

    def mesh(self, terrain):
        """Insert midpoints of missing border edges to stop sawtooth streets.

        Each pass retains existing samples. Very short edges at crossings
        need no more refinement, even where two land uses overlap.
        """
        if not self.contours:
            xy = np.unique(terrain.round(3), axis=0)
            return xy, Delaunay(xy).simplices
        edges = np.concatenate(self.contours, axis=0)
        base = terrain
        for _ in range(6):
            xy, mapping = np.unique(np.vstack([edges.reshape(-1, 2), base]).round(3), axis=0, return_inverse=True)
            mesh = Delaunay(xy)
            pair = mapping[: len(edges) * 2].reshape(-1, 2)

            # Compare undirected edges using a compact integer key per pair.
            def keys(ab):
                a, b = ab.T
                return np.minimum(a, b) * np.int64(len(xy)) + np.maximum(a, b)

            faces = mesh.simplices.astype(np.int64)
            present = np.vstack([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
            missing = ~np.isin(keys(pair), keys(present), kind="sort")
            todo = edges[missing & (np.linalg.norm(edges[:, 0] - edges[:, 1], axis=1) > 0.78)]
            if not len(todo):
                break
            midpoint = todo.mean(axis=1)
            base = xy
            edges = np.concatenate(
                [np.stack([todo[:, 0], midpoint], axis=1), np.stack([midpoint, todo[:, 1]], axis=1)]
            )
        return xy, mesh.simplices

    def apply(self, coordinates, faces, surface):
        x, y = coordinates[faces].mean(axis=1).T
        for i, shape in enumerate(self.regions.values(), 3):
            surface[shp.contains_xy(shape, x, y)] = i
        return surface

    def planting(self, data, previous):
        trees = [np.asarray(data["trees"]).reshape(-1, 2), np.asarray(previous).reshape(-1, 2)]
        for row in data["rows"]:
            path = shp.LineString(row)
            trees.append(shp.get_coordinates(shp.line_interpolate_point(path, np.arange(0, path.length, 10.0))))
        xy = np.unique(np.vstack(trees), axis=0)
        touched, _ = self.avoid.query(shp.points(xy), predicate="dwithin", distance=0.62)
        return np.delete(xy, np.unique(touched), axis=0)

    def woodland(self, line, *, seed, near=360, reach=900, spacing=8.3):
        """Break up the forest outline with trunks, thinning on the distant hills.

        Keep planting off mapped paths, streets and other land cover. Local
        density depends on distance to the circuit, not scene object order.
        """
        from scipy.spatial import cKDTree

        forest = self.regions.get("forest")
        if forest is None or forest.is_empty:
            return []
        extent = line[:, :2]
        x, y = extent.min(axis=0) - reach
        u, v = extent.max(axis=0) + reach
        p = np.mgrid[x:u:spacing, y:v:spacing].reshape(2, -1).T
        rng = np.random.default_rng(seed)
        p += rng.uniform(-0.45, 0.45, p.shape) * spacing
        p = p[shp.contains_xy(forest, *p.T)]
        d = cKDTree(extent).query(p)[0]
        keep = (d <= reach) & (rng.random(len(d)) <= np.minimum(1, (near / np.maximum(d, 1)) ** 2))
        # The avoid index contains the forest itself. Use its geometry key
        # to keep other polygons, including individual buildings, clear.
        i, j = self.avoid.query(shp.points(p), predicate="dwithin", distance=2.1)
        keep[i[j != list(self.regions).index("forest")]] = False
        return p[keep].round(2).tolist()
