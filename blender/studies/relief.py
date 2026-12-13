"""Fit different water levels, cuttings and high ground around a hilly circuit."""

import numpy as np
import shapely as shp
from scipy.spatial import cKDTree


class Ponds:
    """Use one locally level surface per mapped body of water.

    Estimate levels from the lower part of the DEM at each shore. An extra
    metre of water under the bank avoids a gap along the triangulated margin.
    """

    def __init__(self, coast, dem):
        self.faces = []
        self.basins = [p for p in shp.get_parts(coast) if p.geom_type == "Polygon"]
        self.index = shp.STRtree(self.basins)
        levels = []
        for pond in self.basins:
            edge = shp.get_coordinates(shp.segmentize(pond.exterior, 19))
            level = round(float(np.percentile(dem(edge), 18)) - 0.96, 2)
            levels.append(level)
            for tri in shp.get_parts(shp.constrained_delaunay_triangles(pond.buffer(1.1, quad_segs=2))):
                self.faces.append(
                    [
                        level,
                        shp.get_coordinates(shp.orient_polygons(tri))[:3].round(3).tolist(),
                    ]
                )
        self.levels = np.array(levels)

    def banks(self, xy, ground, distance):
        # Preserve the road bench even if the map and lap disagree.
        indices, ponds = self.index.query(shp.points(xy), predicate="dwithin", distance=5.0)
        ok = distance[indices] > 12.5
        indices, ponds = indices[ok], ponds[ok]
        if not len(indices):
            return
        pts = shp.points(xy[indices])
        extent = self.index.geometries[ponds]
        shore = shp.distance(pts, shp.boundary(extent))
        delta = np.where(shp.contains(extent, pts), -shore, shore)
        level = self.levels[ponds]
        bank = level + np.clip(delta, -3, 3) * 0.56
        ground[indices] = np.where(
            delta < 1.2,
            bank,
            bank + (ground[indices] - bank) * np.clip((delta - 1.2) / 3.8, 0, 1),
        )


class Crossing:
    """Excavate terrain below the upper road where two sections cross."""

    def __init__(self, line, lower, upper, half_width):
        self.center = line[upper, :2]
        self.road = line[lower - 95 : lower + 96]
        self.search = cKDTree(self.road[:, :2])
        self.width = half_width
        if np.linalg.norm(line[lower, :2] - self.center) > 2 or line[upper, 2] - line[lower, 2] < 5.6:
            raise ValueError("Check survey registration at the crossing")

    def cutting(self, xy, ground):
        local = np.linalg.norm(xy - self.center, axis=1) < 79
        d, i = self.search.query(xy[local])
        profile = self.road[i, 2] - 0.34 + np.maximum(0, d - self.width) * 0.63
        ground[local] = np.minimum(ground[local], profile)


def terraces(points, line, d, i, banks):
    """Soft shoulders outside the racing surface. Each bank has tapered ends."""
    axis = line[(i + 4) % len(line), :2] - line[i - 4, :2]
    delta = points - line[i, :2]
    side = np.sign(axis[:, 0] * delta[:, 1] - axis[:, 1] * delta[:, 0])
    hills = np.zeros_like(d)
    for start, end, sign, setback, height, width in banks:
        mask = (i > start) & (i < end) & (side == sign) & (d > setback) & (d < setback + width + 65)
        j = i[mask]
        x = d[mask] - setback
        rise = np.minimum(np.clip(x / width, 0, 1), np.clip((width + 65 - x) / 65, 0, 1))
        taper = np.clip(np.minimum(j - start, end - j) / 47, 0, 1)
        hills[mask] = np.maximum(hills[mask], height * rise * taper)
    return hills
