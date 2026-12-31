"""Collect the actual edges, walls and kerbs after all local study adjustments.

The preparation tool launches this in a clean Blender process. Use the native
study code so tapers, banked roads, alternate lines and paint modules all run.
"""

import json
import runpy
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
if sys.argv[-4:-2] != ["--drive-profile", "--native-base"]:
    raise ValueError("Use prepare_drive.py draft with --blender")
directory, name = Path(sys.argv[-2]), sys.argv[-1]
study = json.loads((root.parents[1] / "godot/art/circuits.json").read_text())[
    "studies"
][name]
scope = runpy.run_path(str(root / (study["slug"] + ".py")))
road = scope["road"]
studio = scope["s"]
if studio.key != name or len(studio.line) != road.n or not road.kerb_ranges:
    raise ValueError("No complete road profile for " + name)


def godot(point):
    return [point.x, point.z, -point.y]


# Some distant barriers follow their own alignment around the outside
# of a hairpin. Mark such sections for review in the driving draft.
edges, walls, shifted = [], [], []
for i, point in enumerate(studio.line):
    edges.append([godot(road.at(i, side * road.limit(i, side))) for side in (-1, 1)])
    margins = [road.barrier(i, side) for side in (-1, 1)]
    for side, width in zip((-1, 1), margins):
        delta = road.roadside(i, side) - point - road.right[i] * (side * width)
        if delta.xy.length > 0.01:
            shifted.append([i, side])
    walls.append([round(1000 * w) for w in margins])

profile = {
    "study": name,
    "edges": edges,
    "walls_mm": walls,
    "kerbs": road.kerb_ranges,
    "shifted": shifted,
    "night": studio.night,
}
(directory / "profile.json").write_text(
    json.dumps(profile, allow_nan=False, separators=(",", ":"))
)
