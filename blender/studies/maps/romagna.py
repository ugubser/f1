"""Reduce Emilia-Romagna's open terrain and orthophotos to Imola's local grid.

See README.md for the WCS/WMS requests and attribution. Rasterio, pyproj
and Pillow are needed only here. No photos or raw tiles ship in the game.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d, map_coordinates

# Coordinates in RDN2008 / UTM zone 32N, meters. The 2023–24 tile supplies
# only the unmeasured hillside beyond the 2022 flight's south-east edge.
WEST, NORTH = 715080, 4914080
SITE = Path(__file__).resolve().parent
ORIGIN = (-1360, -320)
STEP = 2


def heights(folder):
    import rasterio

    def read(path, x0, step, rows):
        with rasterio.open(folder / path) as grid:
            upper_left = [step, 0, x0, 0, -step, NORTH]
            if (
                grid.crs.to_epsg() != 7791
                or grid.shape != (rows, 2480)
                or not np.allclose(grid.transform[:6], upper_left, atol=0.001, rtol=0)
            ):
                raise ValueError(
                    f"Unexpected Imola projection or dimensions for {path}"
                )
            return grid.read(1).astype(np.float32)

    terrain = np.hstack(
        [read(f"ground-{i}.tif", WEST + 1240 * i, 0.5, 3200) for i in range(2)]
    )
    missing = np.nonzero(terrain <= 0)
    fallback = read("overview.tif", WEST, 1, 1600)
    terrain[missing] = map_coordinates(
        fallback, np.array(missing) * 0.5 - 0.25, order=1, mode="nearest"
    )
    return terrain


def orthophoto(folder):
    from PIL import Image

    def strip(y):
        tiles = []
        for x in range(715200, 717400, 550):
            with Image.open(folder / f"photo-{x}-{y}.jpg") as image:
                if image.size != (2750, 2500):
                    raise ValueError("Expected 20 cm RER2022 imagery")
                tiles.append(np.asarray(image.convert("RGB")))
        return np.hstack(tiles)

    return np.vstack([strip(row) for row in (4913600, 4913100, 4912600)])


def project(east, south):
    from pyproj import Transformer
    from region import SITES

    lon, lat = SITES["Imola"][0]
    transform = Transformer.from_crs(4326, 7791, always_xy=True)
    return transform.transform(
        lon + east / (111320 * np.cos(np.deg2rad(lat))), lat - south / 111320
    )


# Signed approximate stripe locations read in the orthophoto, every 50 m,
# with extra guides for the rapid changes and the track's junctions.
# These disambiguate the two edge lines from grid boxes and other paint.
LEFT = [
    -7,
    -5.2,
    -3.4,
    -2.6,
    -3.4,
    -2.6,
    -5,
    -7.8,
    -8,
    -4.8,
    -2.4,
    -2.4,
    -2.6,
    -2.8,
    -2.7,
    -2.2,
    -1,
    0.4,
    -7.4,
    -6,
    -3.6,
    -0.4,
    -3,
    -3.2,
    -3.6,
    -3.8,
    -4,
    -4.2,
    -5.6,
    -7.6,
    -5.2,
    -8.2,
    -3.8,
    -4.6,
    -4.8,
    -2.8,
    -1.6,
    -3.4,
    -8.8,
    -10,
    -9.8,
    -8.8,
    -9,
    -10.2,
    -11,
    -12,
    -10.6,
    -8.2,
    -6,
    -3,
    -4.8,
    -8,
    -6.8,
    -2.4,
    -1.4,
    -2.8,
    -4.2,
    -5.2,
    -4.8,
    -1.6,
    -0.4,
    -4.8,
    -4.2,
    -5.6,
    -7,
    -8.4,
    -8.4,
    -5.8,
    -3.8,
    -6.4,
    -7,
    -6.4,
    -6,
    -2.4,
    -1,
    -2.2,
    -3,
    -4,
    -4.4,
    -3.8,
    -2.6,
    -1.2,
    0.4,
    0,
    -2.6,
    -2.2,
    -4.4,
    -7.8,
    -3.8,
    -10.4,
    -10.4,
    -9.4,
    -8.2,
    -7.4,
    -7.6,
    -7.8,
    -8,
    -7.6,
]
RIGHT = [
    8.8,
    10.2,
    11.4,
    12.1,
    12.2,
    10.2,
    8,
    5.8,
    5.8,
    7,
    7.4,
    7.1,
    7,
    7,
    7.4,
    8.2,
    9.8,
    10.8,
    3.6,
    4.2,
    6.6,
    10.2,
    7.2,
    7.6,
    6.6,
    6.4,
    6,
    5.8,
    5.4,
    3,
    5.4,
    2,
    7.2,
    6,
    4.8,
    6.6,
    8.6,
    9.6,
    3,
    0,
    0,
    1,
    1,
    0.2,
    -1.2,
    -2.2,
    -1.2,
    1.4,
    3.6,
    7.8,
    7.2,
    2.6,
    3.8,
    7.8,
    8.6,
    7.2,
    6.4,
    5.2,
    5.8,
    9,
    10,
    7,
    6.2,
    5,
    3,
    1.6,
    1.6,
    4.2,
    6.2,
    3.2,
    4.2,
    5.8,
    5.6,
    8,
    8.8,
    7.8,
    6.6,
    5.8,
    5,
    6.2,
    7.4,
    8.6,
    11,
    10.4,
    7.8,
    8.4,
    6.2,
    2.8,
    7,
    0.2,
    0,
    1,
    2.4,
    2.6,
    3.7,
    5,
    6.4,
    8.2,
]


def stripe(pixels, guides):
    """Follow white paint under tree shadows using a minimum-cost path.

    Track each boundary in its own direction. Prefer a white local ridge
    with temporal continuity, permitting at most 40 cm of drift per metre.
    """
    n, size = pixels.shape
    distance = (np.arange(size) - size // 2) * 0.2
    guide = np.array(sorted(guides.items()))
    target = np.interp(np.arange(n), *guide.T, period=n)
    noise = gaussian_filter1d(pixels, 4.6, axis=1)
    contrast = np.clip((pixels - noise) / np.maximum(noise, 63), 0, 0.56)
    cost = 0.063 * (target[:, None] - distance) ** 2 - contrast
    # Unroll through the control line and discard both boundary transients.
    trace = np.arange(-45, n + 45) % n
    path = np.empty((len(trace), size), np.int16)
    offset = np.arange(-2, 3)
    previous = np.clip(np.arange(size)[None, :] + offset[:, None], 0, size - 1)
    penalty = 0.062 * offset[:, None] ** 2
    value = cost[trace[0]]
    for j, k in enumerate(trace):
        option = value[previous] + penalty
        path[j] = option.argmin(0) - 2
        value = cost[k] + option.min(0)
    cursor = value.argmin()
    indices = np.empty(len(trace), np.int16)
    for j in range(len(trace) - 1, -1, -1):
        indices[j] = cursor
        cursor += path[j, cursor]
    return gaussian_filter1d(distance[indices[45:-45]], 2.7, mode="wrap")


def control(line):
    if line.shape != (4870, 3) or np.linalg.norm(line[0, :2] - [166.52, 3.01]) > 0.3:
        raise ValueError("Check the Imola timing survey before tracing the verges")
    origin = gaussian_filter1d(line[:, :2], 2.4, axis=0, mode="wrap")
    direction = np.roll(origin, -6, 0) - np.roll(origin, 6, 0)
    right = np.column_stack([-direction[:, 1], direction[:, 0]])
    return origin, right / np.linalg.norm(right, axis=1, keepdims=True)


def trace(image, origin, right):
    xy = (
        origin[:, None, :] + np.arange(-85, 86)[None, :, None] * 0.2 * right[:, None, :]
    )
    x, y = project(*xy.transpose(2, 0, 1))
    coordinates = [(4914100 - y) * 5 - 0.5, (x - 715200) * 5 - 0.5]
    pixels = np.min(
        [
            map_coordinates(channel, coordinates, order=1)
            for channel in image.transpose(2, 0, 1)
        ],
        axis=0,
    ).astype(float)
    guides = [
        {
            **dict(enumerate_at_50(LEFT)),
            183: -3.2,
            486: -2.5,
            516: -2.1,
            535: -1.9,
            875: -4.1,
            3526: -3.7,
        },
        {
            **dict(enumerate_at_50(RIGHT)),
            183: 12.2,
            500: 8.5,
            522: 8.2,
            538: 8.35,
            3032: 8.7,
            3481: 1.9,
        },
    ]
    return np.column_stack([stripe(pixels, side) for side in guides])


def enumerate_at_50(values):
    return zip(range(0, 4870, 50), values, strict=True)


def reduce(folder, survey):
    line = np.asarray(json.loads(survey.read_text())["line"])
    origin, right = control(line)
    z = heights(folder)

    def level(east, south):
        x, y = project(east, south)
        return map_coordinates(
            z, [(NORTH - y) * 2 - 0.5, (x - WEST) * 2 - 0.5], order=1
        )

    rows, columns = np.mgrid[ORIGIN[1] : 1090 : STEP, ORIGIN[0] : 850 : STEP]
    ground = level(columns, rows)
    if np.min(ground) < 10 or np.max(ground) > 185:
        raise ValueError("Missing ground return in the Imola survey")
    # Keep a dense profile through the racing surface. Bank measurements
    # taken too close to the verge can include a kerb or a drainage gutter.
    xy = origin[:, None, :] + np.arange(-5, 5.1, 0.5)[None, :, None] * right[:, None, :]
    profile = level(*xy.transpose(2, 0, 1))
    image = orthophoto(folder)
    stripes = trace(image, origin, right)
    if np.any(np.diff(stripes, axis=1) < 6.5) or np.any(profile < 12):
        raise ValueError("Recheck Imola track coverage")
    np.savez_compressed(
        SITE / "Imola-height.npz",
        origin=np.array(ORIGIN, dtype="<i4"),
        step=STEP,
        ground=np.rint(ground * 100).astype("<i2"),
        profile=np.rint(profile * 100).astype("<i2"),
        stripes=np.rint(stripes * 100).astype("<i2"),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tiles", type=Path)
    args = parser.parse_args()
    reduce(args.tiles, SITE.parent / "output" / "Imola" / "survey.json")
