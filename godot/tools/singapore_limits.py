"""Rebuild wall profiles, kerbs and LED banks for Drive from the tracked Marina Bay survey."""

import argparse
import ast
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "godot/art/singapore"
STUDIES = ROOT / "blender/studies"
sys.path.insert(0, str(ROOT))

from blender.studies.singapore_survey import margins  # noqa: E402


def literal(file, name):
    # Only read the literal lists. Blender is not needed for this bake.
    tree = ast.parse((STUDIES / file).read_text())
    (value,) = [
        ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == name for t in node.targets)
    ]
    return value


def profile():
    survey = json.loads((ART / "singapore.json").read_text())
    line = np.asarray(survey["path"])[:, [0, 2, 1]]
    pit = np.asarray(survey["pit"])[:, [0, 2, 1]]
    assert len(line) == 4864 and len(pit) == 763
    # Same interpolated fascias and divider setbacks as the Blender export.
    # Keep the asymmetric painted edges in road.json as the single authority.
    walls = margins(line, pit)
    deck = np.asarray(json.loads((ART / "road.json").read_text()))
    edges = deck[: 2 * len(line) : 2, :2][:, :, [0, 2]]
    widths = np.linalg.norm(edges - line[:, None, :2], axis=2)
    assert np.min(widths) > 3 and np.min(walls - widths) > 0.40
    kerbs = literal("singapore.py", "KERBS")
    for a, b, d, w in kerbs:
        side = int(d > 0)
        assert np.min((walls - widths)[a:b, side]) > w
    # Match the housing pitch and setbacks in marina_lights.floodlights.
    # The stepping uses Python's round, including ties to even.
    banks = []
    for a, b, side in literal("marina_lights.py", "RUNS"):
        steps = round((b - a) / 2.96)
        for i in range(steps):
            k = round(a + (b - a) * i / steps)
            face = walls[k, int(side > 0)] + (12.55 if side < 0 and k <= 388 else 0)
            banks.append([k, round(side * (face - 1.45) * 1000)])
    return {
        "walls_mm": np.rint(walls * 1000).astype(int).tolist(),
        "kerbs": kerbs,
        "led_banks": sorted(banks),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    output = ART / "drive.json"
    data = profile()
    text = json.dumps(data, separators=(",", ":")) + "\n"
    if parser.parse_args().check:
        assert text == output.read_text(), "Singapore driving bake needs updating"
    else:
        output.write_text(text)
    print(
        f"Singapore · {len(data['walls_mm'])} cross sections, {len(data['kerbs'])} kerbs, "
        f"{len(data['led_banks'])} LED banks"
    )
