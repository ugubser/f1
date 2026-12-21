"""Build a native city study or inspect an installed Blender circuit in Godot."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from review import combine, review

ROOT = Path(__file__).resolve().parents[1]
STUDIES = ROOT / "blender/studies"
# The reference session also selects the offline study in the native viewer.
STUDY = {
    "Monaco": ("monaco", 9523),
    "LasVegas": ("vegas", 9644),
    "Singapore": ("singapore", 9606),
    "Baku": ("baku", 9598),
    "Miami": ("miami", 9507),
    "Melbourne": ("melbourne", 9488),
    "Shanghai": ("shanghai", 9673),
    "Suzuka": ("suzuka", 9496),
    "Montreal": ("montreal", 9531),
    "Barcelona": ("barcelona", 9539),
    "Spielberg": ("spielberg", 9550),
    "Silverstone": ("silverstone", 9558),
    "Spa": ("spa", 9574),
    "Hungaroring": ("hungaroring", 9566),
    "Zandvoort": ("zandvoort", 9582),
    "Monza": ("monza", 9590),
    "Madrid": ("madrid", 11369),
    "Sepang": ("sepang", 11731),
    "Austin": ("austin", 9617),
    "Mexico": ("mexico", 9625),
    "Interlagos": ("interlagos", 9636),
    "Lusail": ("lusail", 9655),
    "AbuDhabi": ("abudhabi", 9662),
    "Bahrain": ("bahrain", 9472),
    "Jeddah": ("jeddah", 9480),
    "Imola": ("imola", 9515),
    "Shanghai2026": ("shanghai", 11245),
}
PASSES = {
    "onboard": "onboard",
    "chase": "chase",
    "pod": "pod",
    "views": "pit,director,corner,preset",
}


def run(*command):
    print("Running", *command, flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def build(name, folder, blender, godot, stills):
    slug, _ = STUDY[name]
    native = folder / "native.blend"
    args = ["--python-exit-code", "1", "-P"]
    monte_carlo = name == "Monaco"
    source = STUDIES.parent / "monaco" if monte_carlo else STUDIES
    for program, command in [("survey.mjs", "node"), ("land.py", sys.executable)]:
        run(command, source / program, *([] if monte_carlo else [name]))
    builder = source / ("build.py" if monte_carlo else slug + ".py")
    run(blender, "-b", "--factory-startup", *args, builder, "--", "--native-base", folder, *([] if monte_carlo else [name]))
    run(blender, "-b", native, *args, ROOT / "godot/tools/extract.py", "--", folder)
    if monte_carlo:
        for tool in ["canopy.py", "study.py"]:
            run(blender, "-b", source / "study/Fairmont.blend", *args, ROOT / "godot/tools" / tool, "--", folder)
        run(blender, "-b", native, *args, source / "dress.py", "--", folder)
        native = folder / "MonteCarlo.blend"
        run(blender, "-b", native, *args, source / "validate.py")
    run(blender, "-b", native, *args, ROOT / "godot/tools/director.py", "--", folder)
    run(blender, "-b", native, *args, ROOT / "blender/inspection.py", "--", folder)
    target = ROOT / "godot/art"
    if not monte_carlo:
        target = target / slug
    target.mkdir(exist_ok=True)
    for filename in ("pit.json", "grid.json"):
        shutil.copyfile(folder / filename, ROOT / "godot/art" / slug / filename)
    run(godot, "--headless", "--path", "godot", "--import")
    run(
        godot,
        "--path",
        "godot",
        "--audio-driver",
        "Dummy",
        "--script",
        "tools/bake.gd",
        "--",
        folder / (slug + ".bin"),
    )
    files = [slug, "road", "shots"]
    for variant in json.loads((folder / (slug + ".json")).read_text()).get("variants", {}):
        files.append("shots-" + variant)
    for key in files:
        shutil.copyfile(folder / (key + ".json"), target / (key + ".json"))
    if stills:
        run(
            blender,
            "-b",
            native,
            *args,
            ROOT / "blender/monaco/render.py",
            "--",
            "80",
            "40",
            "1",
            "25",
            "49",
            "73",
            "97",
            "121",
        )


def reference_year(study):
    return 2026 if study in ("Shanghai2026", "Madrid", "Sepang") else 2024


def art_hash(study):
    slug = STUDY[study][0]
    art = ROOT / "godot/art"
    scene = art / slug
    # The Monaco survey predates per-venue directories. Its districts
    # and service layout live in the same place as every other venue.
    directory = art if slug == "monaco" else scene
    files = sorted(scene.glob("*.scn")) + [directory / (name + ".json") for name in (slug, "shots", "road")]
    files.extend(sorted(directory.glob("shots-*.json")))
    files.append(scene / "pit.json")
    # Same atlas selection as tools/bake.gd, including Melbourne's shared sheet.
    panels = scene / "boards.png"
    if not panels.exists():
        panels = art / "trackside/boards.png"
    files.append(panels)
    # The close signs also use the pixel bounds stored next to the atlas.
    if panels.with_suffix(".json").exists():
        files.append(panels.with_suffix(".json"))
    # A renderer-only change can alter every circuit without touching the
    # baked districts. Prevent stitching views from two different finishes.
    game = art.parent
    for folder, patterns in [
        (
            game,
            [
                "main.tscn",
                "main.gd",
                "venues.gd",
                "night.gd",
                "scenery.gd",
                "tools/inspect.gd",
            ],
        ),
        (game / "visuals", ["*.gd", "*.gdshader", "*.gdshaderinc"]),
        (game / "replay", ["field.gd", "road.gd", "vehicle.gd", "screens.gd"]),
        (art, ["**/*.gdshader", "**/*.gdshaderinc", "**/*.tres"]),
        (art / "cockpit", ["*.res", "*.png"]),
        (art / "cars", ["*.res", "*.png", "*.json"]),
        (game / "benchmark/art", ["*.png"]),
        (art / "fairmont", ["*.jpg", "*.png", "*.hdr"]),
        (art / "trackside", ["*.jpg", "*.hdr", "spruce.png"]),
    ]:
        for pattern in patterns:
            files.extend(sorted(folder.glob(pattern)))
    # Include source import settings (e.g. mipmaps and filtering), never a
    # machine's generated .godot cache or the inspection output itself.
    settings = [Path(str(source) + ".import") for source in files]
    files.extend(path for path in settings if path.is_file())
    key = hashlib.sha256()
    for path in files:
        key.update(path.relative_to(game).as_posix().encode() + b"\0")
        with path.open("rb") as source:
            key.update(hashlib.file_digest(source, "sha256").digest())
    return key.hexdigest()


def capture(args):
    # Isolate the four passes. A failed pass can be repeated without
    # replacing another pass's images. A merged report requires matching inputs.
    folder = args.folder
    digest = art_hash(args.study)
    for part, modes in PASSES.items():
        if args.capture not in ("all", part):
            continue
        output = folder / (part + ".json")
        output.unlink(missing_ok=True)
        (folder / "inspection.json").unlink(missing_ok=True)
        run(
            args.godot,
            "--path",
            "godot",
            "--audio-driver",
            "Dummy",
            "--resolution",
            args.size,
            "--disable-vsync",
            "--script",
            "tools/inspect.gd",
            "--",
            str(STUDY[args.study][1]),
            folder,
            str(args.stride),
            modes,
            str(args.quality),
            output.name,
            str(args.year),
        )
        if not output.is_file():
            raise RuntimeError("Missing report for " + part)
        if art_hash(args.study) != digest:
            raise ValueError("Circuit assets changed during capture")
        report = json.loads(output.read_text())
        report["art_hash"] = digest
        output.write_text(json.dumps(report) + "\n")
    if args.capture not in ("all", "assemble"):
        return
    reports = [json.loads((folder / (part + ".json")).read_text()) for part in PASSES]
    manifest = combine(reports)
    if manifest.get("year", 2024) != args.year:
        raise ValueError("Inspection uses scenery from a different season")
    if manifest["art_hash"] != digest or manifest["venue"] != STUDY[args.study][1]:
        raise ValueError("Inspection reports are stale or for a different venue")
    (folder / "inspection.json").write_text(json.dumps(manifest) + "\n")
    source = STUDIES.parent / "monaco/output" if args.study == "Monaco" else STUDIES / "output" / args.study
    ref = source / "reference.csv"
    result = review(folder, args.baseline, full=manifest["stride"] == 1, reference=ref if ref.exists() else None)
    if result["wheel_defects"]:
        raise SystemExit("The vehicle left the contact mesh")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=STUDY)
    parser.add_argument("folder", type=Path, help="Scratch directory for this build or inspection")
    parser.add_argument(
        "--build", action="store_true", help="Rebuild a city study and replace its local Godot art"
    )
    parser.add_argument(
        "--stills", action="store_true", help="Render the six Blender review stills after building"
    )
    parser.add_argument(
        "--capture",
        nargs="?",
        choices=["all", *PASSES, "assemble"],
        const="all",
        help="Inspect installed art, repeat one pass, or assemble and inspect existing passes",
    )
    parser.add_argument("--year", type=int, help="Season for the inspection car and any rebuilt scenery")
    parser.add_argument("--stride", type=int, default=1, help="One for complete coverage, larger for spot checks")
    parser.add_argument("--quality", type=int, choices=[1, 2, 3], default=3)
    parser.add_argument("--size", default="1280x720")
    parser.add_argument("--baseline", type=Path, help="Compare with a previous capture of the same survey")
    parser.add_argument("--godot", default=os.getenv("GODOT", "godot"))
    parser.add_argument("--blender", default=os.getenv("BLENDER", "blender"))
    args = parser.parse_args()
    if args.year is None:
        args.year = reference_year(args.study)
    if not (args.build or args.capture) or args.stride < 1 or (args.stills and not args.build):
        parser.error("Choose --build or --capture with positive stride. Stills require --build.")
    if args.build and args.study == "Shanghai2026":
        parser.error("Build Shanghai to generate both the earlier survey and the 2026 survey.")
    args.folder = args.folder.resolve()
    if args.baseline and args.folder == args.baseline.resolve():
        parser.error("Use a different directory for the baseline")
    args.folder.mkdir(parents=True, exist_ok=True)
    if args.build:
        build(args.study, args.folder, args.blender, args.godot, args.stills)
    if args.capture:
        capture(args)


if __name__ == "__main__":
    main()
