"""Resample open GeoTIFFs onto a circuit's metric grid for offline use.

Only the reduction step needs rasterio and pyproj. The source and its
licence, coordinate system and cropping window belong in maps/README.md.
"""

from pathlib import Path
import argparse
import numpy as np
from scipy.ndimage import map_coordinates


def reduce_grid(path, site, bounds, step):
    from pyproj import Transformer
    import rasterio
    from region import SITES

    lon, lat = SITES[site][0]
    left, top, right, bottom = bounds
    if step <= 0 or left >= right or top >= bottom:
        raise ValueError("Expected a positive spacing and ordered bounds")
    south, east = np.mgrid[top:bottom:step, left:right:step]
    with rasterio.open(path) as tile:
        project = Transformer.from_crs(4326, tile.crs, always_xy=True)
        xy = project.transform(lon + east / (111320 * np.cos(np.deg2rad(lat))), lat - south / 111320)
        x, y = (~tile.transform) * xy
        z = tile.read(1, masked=True).astype(np.float32).filled(np.nan)
    grid = map_coordinates(z, [y - 0.5, x - 0.5], order=1, cval=np.nan)
    if not np.isfinite(grid).all() or np.abs(grid).max() > 3276:
        raise ValueError("Input must have a ground return at every sample in the requested extent")
    np.savez_compressed(
        Path(__file__).with_name(site + "-height.npz"),
        origin=np.array([left, top], dtype="<i4"),
        step=step,
        decimetres=np.rint(grid * 10).astype("<i2"),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site")
    parser.add_argument("tile", type=Path)
    parser.add_argument("bounds", type=int, nargs=4, metavar="metres")
    parser.add_argument("--step", type=int, default=10)
    args = parser.parse_args()
    reduce_grid(args.tile, args.site, args.bounds, args.step)
