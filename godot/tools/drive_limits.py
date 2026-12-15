"""Bake Monza practice bounds from the same survey as the Blender walls."""

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "godot/art/monza"
STEP = 10


def main():
    land = json.loads((ROOT / "blender/studies/output/Monza/land.json").read_text())
    survey = json.loads((ART / "monza.json").read_text())
    n = len(survey["path"])
    for (x, z, _), (east, _, south) in zip(land["line"], survey["path"], strict=True):
        if math.hypot(x - east, z - south) > 0.002:
            raise ValueError("The Monza landscape and Godot survey differ")

    walls = [land["margins"][side]["wall"] for side in ("-1", "1")]
    # monza.py overrides the pit divider after generating the landscape.
    first, side, *divider = survey["divider"]
    assert side == 1
    for j, offset in enumerate(divider):
        walls[1][(int(first) + j) % n] = offset + 1.32

    # Decimetres, rounded inward. Cover the whole interval plus the car's
    # overhang. These are recovery limits, not a mesh for resolving contact.
    bounds = []
    for i in range(0, n, STEP):
        span = range(i - 3, min(i + STEP, n) + 4)
        bounds.append([math.floor(10 * min(w[j % n] for j in span)) for w in walls])
    (ART / "drive.json").write_text(
        json.dumps({"step": STEP, "stations": n, "bounds": bounds}, separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    main()
