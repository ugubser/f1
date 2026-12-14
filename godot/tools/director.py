"""Build a deterministic sequence of trackside shots from the final native scene.
Run after extract.py. Test the view to both sides of every station in Blender.
"""

from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector

folder = Path(sys.argv[-1])
venue = bpy.context.scene.get("venue", "monaco")
survey = json.loads((folder / (venue + ".json")).read_text())
scene = bpy.context.scene
graph = bpy.context.evaluated_depsgraph_get()
up = Vector((0, 0, 1))
shots = []
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "blender"))
from rays import Rays
from clearance import constrained, elevation_delta

rays = Rays(scene, graph)


def clear(eye, point):
    return rays.cast(eye, point - eye)[0] is None


def direct(path, offset, width):
    road = [Vector((x, -south, h - offset)) for x, h, south in path]

    # Use the same chassis tangent as Road.tangent and the geometry check.
    # The lap wraps through the timing line. The pit lane has two open ends.
    def sample(i):
        return road[i % len(road) if offset else min(len(road) - 1, max(0, i))]

    right = [(sample(i + 3) - sample(i - 3)).cross(up).normalized() for i in range(len(road))]
    divider = chart.get("divider") if offset else None
    limits = chart.get("passing_limits") if offset else None
    banking = chart.get("banking")
    base = 0 if offset else len(chart["path"])

    def target(i, x):
        r = constrained(divider, len(road), i, x, limits)
        return road[i] + up * (0.64 + elevation_delta(banking, base + i, r)) + right[i] * r

    targets = [[target(i, x) for x in (0, -width, width)] for i in range(len(road))]
    start = 0
    while start < len(road):
        # Prefer a long incoming shot from just above a barrier, switching sides
        # across successive cuts. A gantry view can see over a tight switchback.
        side = -1 if len(shots) % 2 else 1
        best = start
        for span in (76, 55, 36, 22, 13, 7, 3, 1):
            end = min(start + span, len(road))
            if end <= best:
                break
            anchor = min(len(road) - 1, start + int((end - start) * 0.8))
            tunnel = venue == "monaco" and offset > 0 and 1440 <= anchor <= 1830
            edge = (
                {"vegas": 6.75, "singapore": 5.7, "miami": 6.45, "baku": 3.54, "melbourne": 5.75}.get(venue, 4.63)
                if offset
                else 1.91
            )
            for dx, height in [
                (side * edge, 3.74),
                (-side * edge, 4.04),
                (side * edge * 0.8, 8.6),
                (0, 4.15),
                (0, 2.9),
            ]:
                if tunnel and height > 4.2:
                    continue
                eye = (
                    road[anchor] + right[anchor] * dx + up * (height + elevation_delta(banking, base + anchor, dx))
                )
                if not clear(eye, targets[anchor][0]):
                    continue
                i = start
                while i < end and all(clear(eye, t) for t in targets[i]):
                    i += 1
                if i > best:
                    best = i
                    chosen = eye
                if best == end:
                    break
        assert best > start, start
        shots.append(
            [best - start, *[round(x, 4) for x in (chosen.x, chosen.z, -chosen.y)]]
        )
        start = best


for key, chart in [("", survey), *survey.get("variants", {}).items()]:
    shots.clear()
    direct(chart["path"], 1.42, 2.4)
    direct(chart["pit"], 0, 1.0)
    print("Broadcast shots", key, len(shots), "minimum run", min(s[0] for s in shots))
    filename = "shots-" + key + ".json" if key else "shots.json"
    (folder / filename).write_text(json.dumps(shots, separators=(",", ":")) + "\n")
