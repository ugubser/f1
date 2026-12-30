"""Rebuild the street car collision and lighting data from tracked Blender studies."""

import argparse
import ast
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
STUDIES = ROOT / "blender/studies"
sys.path.insert(0, str(ROOT))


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


def profile(
    art,
    margins,
    sizes,
    strips,
    kerb_file,
    light_file=None,
    pitch=None,
    fixture_offset=None,
    min_edge=2.7,
):
    survey = json.loads((art / f"{art.name}.json").read_text())
    line = np.asarray(survey["path"])[:, [0, 2, 1]]
    pit = np.asarray(survey["pit"])[:, [0, 2, 1]]
    assert (len(line), len(pit)) == sizes
    walls = margins(line, pit)
    # Each strip is its own lap of paired triangles. Vegas subdivides
    # the banked road eight ways. Inner seams are not track limits.
    deck = np.asarray(json.loads((art / "road.json").read_text()))
    span = 2 * len(line)
    edges = np.stack(
        [deck[:span:2, 0], deck[(strips - 1) * span : strips * span : 2, 1]], axis=1
    )[:, :, [0, 2]]
    widths = np.linalg.norm(edges - line[:, None, :2], axis=2)
    assert np.min(widths) > min_edge and np.min(walls - widths) > 0.40
    kerbs = literal(kerb_file, "KERBS")
    for a, b, d, w in kerbs:
        side = int(d > 0)
        assert np.min((walls - widths)[a:b, side]) > w
    # Match each study's floodlights function, including ties to even.
    banks = []
    for a, b, side in literal(light_file, "RUNS") if light_file else ():
        steps = round((b - a) / pitch)
        for i in range(steps):
            k = round(a + (b - a) * i / steps)
            face = walls[k, int(side > 0)]
            banks.append([k, round(side * (face + fixture_offset(k, side)) * 1000)])
    return {
        "walls_mm": np.rint(walls * 1000).astype(int).tolist(),
        "kerbs": kerbs,
        "led_banks": sorted(banks),
    }


def write(venue, slug, **options):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    art = ROOT / "godot/art" / slug
    output = art / "drive.json"
    data = profile(art, **options)
    text = json.dumps(data, separators=(",", ":")) + "\n"
    if args.check:
        assert text == output.read_text(), f"{venue} driving bake needs updating"
    else:
        output.write_text(text)
    print(
        f"{venue} · {len(data['walls_mm'])} cross sections, {len(data['kerbs'])} kerbs, "
        f"{len(data['led_banks'])} LED banks"
    )
