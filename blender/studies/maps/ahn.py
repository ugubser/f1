"""Reduce PDOK AHN ground and surface GeoTIFFs to the Zandvoort study grid.

Only this optional regeneration step needs pyproj and rasterio. Ground is in
centimetres NAP, crown height in decimetres above the ground at the same cell.
The simulation and normal Blender builds use the reduced grid directly.
"""

import argparse
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates


def read(path, grid):
    import rasterio

    with rasterio.open(path) as src:
        if src.crs.to_epsg() != 28992 or src.res != (0.5, 0.5):
            raise ValueError("Expected half-metre AHN in Amersfoort / RD New")
        col, row = (~src.transform) * grid
        if min(col.min(), row.min(), src.width - col.max(), src.height - row.max()) < 1:
            raise ValueError("Input tiles must cover the Zandvoort grid")
        data = src.read(1, masked=True).filled(np.nan)
    # A water surface, roof or bridge can interrupt ground returns.
    gaps = ~np.isfinite(data) | (data < -9) | (data > 200)
    if gaps.all():
        raise ValueError("Empty AHN tile")
    if gaps.any():
        nearest = distance_transform_edt(gaps, return_distances=False, return_indices=True)
        data[gaps] = data[tuple(nearest[:, gaps])]
    return map_coordinates(gaussian_filter(data, 0.8), [row - 0.5, col - 0.5], order=1)


def reduce(ground, surface):
    from pyproj import Transformer
    from region import SITES

    lon, lat = SITES["Zandvoort"][0]
    x0, y0 = -760, -870
    y, x = np.mgrid[y0:906, x0:1071]
    project = Transformer.from_crs(4326, 28992, always_xy=True)
    grid = project.transform(lon + x / (111320 * np.cos(np.deg2rad(lat))), lat - y / 111320)
    base = read(ground, grid)
    height = read(surface, grid) - base
    np.savez_compressed(
        Path(__file__).with_name("Zandvoort-height.npz"),
        origin=np.array([x0, y0], dtype="<i2"),
        ground=np.rint(base * 100).astype("<i2"),
        canopy=np.rint(np.clip(height[::3, ::3] * 10, 0, 255)).astype("u1"),
    )


def ground_cover(tiles):
    """Classify two-metre patches of the 2024 PDOK aerial mosaic.

    Input files orthoXY.jpg are 2400 px tiles, X and Y counting from
    the southwest corner of the RD bounding box in ZANDVOORT.md.
    Only the surface classes are retained. Race-weekend structures and
    all pavement are selected independently when building the land.
    """
    from PIL import Image
    from pyproj import Transformer
    from region import SITES

    rgb = np.empty((600, 600, 3))
    for j in range(3):
        for i in range(3):
            with Image.open(tiles / f"ortho{i}{j}.jpg") as image:
                if image.size != (2400, 2400):
                    raise ValueError("Expected the 2024 400 m orthoHR tiles at six pixels per metre")
                rgb[(2 - j) * 200 : (3 - j) * 200, i * 200 : (i + 1) * 200] = image.convert("RGB").reduce(12)
    lon, lat = SITES["Zandvoort"][0]
    south, east = np.mgrid[-650:650:2, -260:1100:2]
    x, y = Transformer.from_crs(4326, 28992, always_xy=True).transform(
        lon + east / (111320 * np.cos(np.deg2rad(lat))), lat - south / 111320
    )
    pixel = [(489840 - y) / 2 - 0.5, (x - 97120) / 2 - 0.5]
    red, green, blue = [map_coordinates(gaussian_filter(c, 0.61), pixel, order=1) for c in rgb.transpose(2, 0, 1)]
    # Sparse vegetation, dry grass and exposed shell sand. Do not
    # treat a dark shadow or a neutral grey hardstanding as vegetation.
    cover = np.select(
        [
            (red > 173) & (red > blue + 8),
            (red > 126) & (red > blue + 14) & (red >= green - 1),
            (green > red + 5) & (green > blue + 6) & (red < 99),
        ],
        [1, 2, 3],
        default=0,
    )
    np.savez_compressed(
        Path(__file__).with_name("Zandvoort-cover.npz"),
        origin=np.array([east[0, 0], south[0, 0]], dtype="<i2"),
        cover=cover.astype("u1"),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dtm", type=Path)
    parser.add_argument("dsm", type=Path)
    parser.add_argument("--ortho", type=Path)
    args = parser.parse_args()
    reduce(args.dtm, args.dsm)
    if args.ortho:
        ground_cover(args.ortho)
