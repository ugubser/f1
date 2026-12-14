"""Reduce the City of São Paulo 2017 GeoSampa airborne laser survey.

Rebuild only. Input in SIRGAS 2000 / UTM zone 23S. The adapted data in
Interlagos-height.npz are CC BY-SA 4.0. See maps/README.md for credit,
tile list and details. No imagery or point cloud ships with the player.
"""

import argparse
from pathlib import Path

import numpy as np
from scipy.ndimage import (
    distance_transform_edt,
    gaussian_filter,
    maximum_filter,
    median_filter,
)

TILES = tuple(
    f"333{block}-{index}"
    for block, indices in (
        (3, (423, 424, 433, 434, 451, 452, 453, 454, 461, 462, 463, 464)),
        (5, (221, 222, 231, 232)),
    )
    for index in indices
)
ORIGIN = (-830, -1200)
SHAPE = (2240, 2048)
DATUM = 740


def reduce(folder):
    import laspy
    from pyproj import Transformer
    from region import SITES

    lon, lat = SITES["Interlagos"][0]
    project = Transformer.from_crs(31983, 4326, always_xy=True)
    unit = 111320 * np.cos(np.radians(lat))
    ground, canopy, roofs = np.zeros((3, *SHAPE), dtype="f4")
    count = 0
    for tile in TILES:
        points = laspy.read(folder / (tile + ".laz"))
        east, north = project.transform(points.x, points.y)
        x = np.rint((east - lon) * unit - ORIGIN[0]).astype("i4")
        y = np.rint((lat - north) * 111320 - ORIGIN[1]).astype("i4")
        z = np.asarray(points.z)
        valid = (x >= 0) & (x < SHAPE[1]) & (y >= 0) & (y < SHAPE[0]) & (z > 665) & (z < 885)
        x, y, z = x[valid], y[valid], z[valid].astype("f4")
        category = np.asarray(points.classification)[valid]
        count += len(z)
        # The graded circuit and hillside in these particular sheets are
        # primarily code 20. Do not use code 19 (gantries, wires, outliers).
        for raster, select in (
            (ground, (category == 2) | (category == 20)),
            (canopy, category == 5),
            (roofs, category == 6),
        ):
            np.maximum.at(raster, (y[select], x[select]), z[select])

    if count < 80_000_000 or np.count_nonzero(ground) < ground.size / 2:
        raise ValueError("Check Interlagos sheet coverage and projection")
    # Replace water, roofs and other holes by their closest ground return.
    ix = distance_transform_edt(ground == 0, return_distances=False, return_indices=True)
    surface = gaussian_filter(median_filter(ground[tuple(ix)], size=3), 0.95)

    def heights(layer):
        peaks = maximum_filter(np.maximum(layer - surface, 0), size=3)
        return np.rint(np.clip(peaks[::3, ::3] * 10, 0, 65535)).astype("<u2")

    print("Interlagos", count, "points within the study bounds")
    np.savez_compressed(
        Path(__file__).with_name("Interlagos-height.npz"),
        origin=np.array(ORIGIN, dtype="<i2"),
        datum=DATUM,
        ground=np.rint((surface - DATUM) * 100).astype("<i2"),
        crowns=heights(canopy),
        roofs=heights(roofs),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Sixteen LAZ sheets, e.g. 3333-423.laz")
    reduce(parser.parse_args().folder)
