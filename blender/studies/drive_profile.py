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
    edge = (
        road.deck_edges[i]
        if hasattr(road, "deck_edges")
        else [road.at(i, side * road.limit(i, side)) for side in (-1, 1)]
    )
    edges.append([godot(p) for p in edge])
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
    # Where a temporary pit wall crosses the asphalt, keep the physical
    # deck for the mesh check and the inside paint for driving limits.
    "paint_caps": [
        [i, side, round(1000 * road.limit(i, side))]
        for i, edge in enumerate(getattr(road, "deck_edges", []))
        for side, point in zip((-1, 1), edge)
        if (point - studio.line[i]).xy.length > road.limit(i, side) + 0.001
    ],
    "led_banks": [
        [i, round(1000 * (p - studio.line[i]).dot(road.right[i])), round(1000 * (p.z - studio.line[i].z))]
        for i, p in getattr(road, "floodlight_masts", [])
    ],
}
(directory / "profile.json").write_text(
    json.dumps(profile, allow_nan=False, separators=(",", ":"))
)
