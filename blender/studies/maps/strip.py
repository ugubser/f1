"""Reduce USGS NV_ClarkCo_2_B22 first returns to a two-metre roof survey.

Optional offline authoring tool. Read the project metadata and a complete
local EPT selection from a user-supplied folder. --download can populate it
from the public USGS collection. The replay uses no network map resources.
"""

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

import numpy as np

SOURCE = "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/"
ORIGIN = (-115.161202, 36.109904)
LEFT, TOP = -1900, -2220
STEP = 2


def select(folder, download):
    from pyproj import Transformer

    def cache(filename):
        path = folder / filename.split("/")[-1]
        if not path.exists() and download:
            temp = path.with_suffix(path.suffix + ".part")
            with urlopen(SOURCE + filename, timeout=90) as handle:
                temp.write_bytes(handle.read())
            temp.replace(path)
        return path

    metadata = json.loads(cache("ept.json").read_text())
    if str(metadata["srs"]["horizontal"]) != "3857":
        raise ValueError("Check the USGS point-cloud projection")
    xp, yp = Transformer.from_crs(4326, 3857, always_xy=True).transform(*ORIGIN)
    x, y, z, X, _, _ = metadata["bounds"]

    def near(key):
        depth, i, j, k = map(int, key.split("-"))
        size = (X - x) / (2**depth)
        east = x + i * size - xp
        north = y + j * size - yp
        high = z + k * size
        return (
            depth <= 10
            and east <= 1300
            and east + size >= -2570
            and north <= 3450
            and north + size >= -1530
            and high <= 919
            and high + size >= 560
        )

    hierarchy = {"0-0-0-0": -1}
    with ThreadPoolExecutor(max_workers=5) as pool:
        while True:
            names = ["ept-hierarchy/" + k + ".json" for k, n in hierarchy.items() if n == -1 and near(k)]
            if not names:
                break
            for path in pool.map(cache, names):
                hierarchy.update(json.loads(path.read_text()))
        names = [
            "ept-data/" + k + ".laz"
            for k, n in hierarchy.items()
            if n > 0 and near(k) and int(k.split("-")[0]) >= 3
        ]
        return list(pool.map(cache, sorted(names)))


def surface(paths, dest):
    import laspy
    from pyproj import Transformer

    project = Transformer.from_crs(3857, 4326, always_xy=True)
    lon, lat = ORIGIN
    scale = 111320 * np.cos(np.radians(lat))
    cloud = np.zeros((1600, 1500), dtype="<i2")
    count = 0
    for path in paths:
        with laspy.open(path, laz_backend=laspy.LazBackend.Lazrs) as handle:
            for pts in handle.chunk_iterator(750000):
                x, y = project.transform(pts.x, pts.y)
                z = np.array(pts.z)
                col = np.floor(((x - lon) * scale - LEFT) / STEP).astype(int)
                row = np.floor(((lat - y) * 111320 - TOP) / STEP).astype(int)
                good = (
                    (col >= 0)
                    & (col < cloud.shape[1])
                    & (row >= 0)
                    & (row < cloud.shape[0])
                    & (z > 580)
                    & (z < 920)
                    & (~np.isin(pts.classification, [7, 18]))
                )
                np.maximum.at(
                    cloud,
                    (row[good], col[good]),
                    np.rint(10 * z[good]).astype(np.int16),
                )
                count += good.sum()
    if np.count_nonzero(cloud) < 0.97 * cloud.size:
        raise ValueError("Incomplete rooftop coverage")
    np.savez_compressed(dest, origin=np.array([LEFT, TOP]), step=STEP, decimetres=cloud)
    print(len(paths), "cloud nodes,", count, "returns")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    args.folder.mkdir(parents=True, exist_ok=True)
    surface(
        select(args.folder, args.download),
        Path(__file__).with_name("LasVegas-surface.npz"),
    )
