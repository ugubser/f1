"""Bake Monza surface and contact profiles from the Blender study, in decimetres."""

import ast
import json
import math
from bisect import bisect_right
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "godot/art/monza"
STUDIES = ROOT / "blender/studies"


def profiles():
    # Read the study's literals without importing Blender or executing the scene.
    tree = ast.parse((STUDIES / "monza.py").read_text())
    return {
        target.id: ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign)
        for target in node.targets
        if isinstance(target, ast.Name) and target.id in {"PAVED", "KERBS"}
    }


def interpolate(keys, n):
    xs = sorted(keys)
    ys = [keys[x] for x in xs]
    xs = [xs[-1] - n, *xs, xs[0] + n]
    ys = [ys[-1], *ys, ys[0]]
    for i in range(n):
        k = bisect_right(xs, i)
        f = (i - xs[k - 1]) / (xs[k] - xs[k - 1])
        yield ys[k - 1] + (ys[k] - ys[k - 1]) * f


def main():
    land = json.loads((STUDIES / "output/Monza/land.json").read_text())
    survey = json.loads((ART / "monza.json").read_text())
    n = len(survey["path"])
    for (x, z, _), (east, _, south) in zip(land["line"], survey["path"], strict=True):
        if math.hypot(x - east, z - south) > 0.002:
            raise ValueError("The Monza landscape and Godot survey differ")

    # monza.py overrides the pit divider after generating the landscape.
    first, side, *divider = survey["divider"]
    assert side == 1
    for j, offset in enumerate(divider):
        land["margins"]["1"]["wall"][(int(first) + j) % n] = offset + 1.32

    study = profiles()
    result = {"stations": n, "kerbs": study["KERBS"]}
    for direction, name in [(-1, "left"), (1, "right")]:
        margin = land["margins"][str(direction)]
        rows = []
        paved = interpolate(study["PAVED"][direction], n)
        for i, (wall, apron, (a, b)) in enumerate(
            zip(margin["wall"], paved, margin["gravel"], strict=True)
        ):
            if b - a < .08:
                a = b = 0
            # Custom escape apron and pit entry/exit replace the standard shoulders.
            if (direction < 0 and 839 <= i < 944) or (
                direction > 0 and (379 <= i < 661 or 5480 <= i < 5632)
            ):
                apron, a, b = wall, 0, 0
            rows.append([math.floor(wall * 10), round(apron * 10), round(a * 10), round(b * 10)])
        result[name] = rows
    (ART / "drive.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
