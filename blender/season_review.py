"""Rebuild the offline season review from the native API check and Godot stills."""

import argparse
import json
import shutil
import subprocess
from pathlib import Path

from PIL import Image
from produce import ROOT, STUDY, art_hash
from review import ALL_CAMERAS, LAP_CAMERAS
from shapely.geometry import LineString

REVIEWS = ROOT / "blender/studies/reviews"
STUDIES = {name: slug for name, (slug, _) in STUDY.items() if name != "Shanghai2026"}
# Resolve fences, lettering and distant grids before making the smaller
# gallery image. Both sizes keep the same 16:9 framing and camera lens.
CAPTURE_SIZE = (2560, 1440)
PHOTO_SIZE = (1440, 810)


# Zero-based native presets. Keep the stadium or the pit building in
# frame when comparing the two architectural editions of a circuit.
LANDMARKS = {
    "monaco": 0,
    "vegas": 0,
    "singapore": 2,
    "baku": 1,
    "miami": 0,
    "melbourne": 3,
    "shanghai": 0,
    "suzuka": 1,
    "montreal": 2,
    "barcelona": 3,
    "spielberg": 3,
    "silverstone": 1,
    "spa": 2,
    "hungaroring": 0,
    "zandvoort": 2,
    "monza": 1,
    "madrid": 3,
    "sepang": 0,
    "austin": 4,
    "mexico": 3,
    "interlagos": 1,
    "lusail": 1,
    "abudhabi": 4,
    "bahrain": 1,
    "jeddah": 3,
    "imola": 0,
}


def read(file):
    return json.loads(file.read_text())


def capture(folder, session, shots):
    # Only the camera script is part of the review. Real telemetry and
    # coordinates come from a disposable local replay view in record.mjs.
    folder.mkdir(parents=True, exist_ok=True)
    script = folder / "cuts.json"
    script.write_text(
        json.dumps({"session": session, "shots": shots, "duration": shots[-1][0] + 0.1})
    )
    subprocess.run(
        [
            "node",
            "godot/tools/record.mjs",
            str(session),
            str(folder),
            "--shotlist",
            str(script),
            "--size",
            "%dx%d" % CAPTURE_SIZE,
            "--stills",
        ],
        cwd=ROOT,
        check=True,
    )


def encode(folder, session, shots):
    settings = read(folder / "record.json")
    if (
        settings["session"] != session
        or settings["shots"] != shots
        or not settings["stills"]
    ):
        raise ValueError(f"Retake session {session} with the current camera settings")
    for i, _ in enumerate(shots):
        name = f"{session}-{i}.webp"
        source = folder / f"race-{i:05d}.jpg"
        with Image.open(source) as image:
            if image.size not in (CAPTURE_SIZE, PHOTO_SIZE):
                raise ValueError(f"Wrong viewport for {source}")
            image.load()
        dest = REVIEWS / "sessions" / name
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-y",
                "-i",
                source,
                "-vf",
                "scale=%d:%d:flags=lanczos" % PHOTO_SIZE,
                "-frames:v",
                "1",
                "-c:v",
                "libwebp",
                "-quality",
                "90",
                "-compression_level",
                "5",
                dest,
            ],
            check=True,
        )


def survey(slug):
    folder = ROOT / "godot/art"
    if slug != "monaco":
        folder /= slug
    return read(folder / (slug + ".json"))


def outline(data):
    """A compact thumbnail of the surveyed circuit, oriented like the city scene."""
    line = LineString([(x, z) for x, _, z in data["path"]])
    x, y, right, bottom = line.bounds
    scale = 94 / max(right - x, bottom - y)
    points = [
        f"{50 + scale * (a - (x + right) / 2):.1f},{50 + scale * (b - (y + bottom) / 2):.1f}"
        for a, b in line.simplify(0.46 / scale).coords
    ]
    return "M" + " ".join(points) + "Z"


def edition(study, session):
    """Select by season independently of Godot and check the recorded choice."""
    year = session["year"]
    variant = study == "Shanghai" and year == 2026
    expected = STUDY["Shanghai2026" if variant else study][1]
    rebuild = {"Hungaroring": 2025, "Mexico": 2024}.get(study)
    era = ("modern" if year >= rebuild else "classic") if rebuild else ""
    if session["survey"] != expected or session["architecture"] != era:
        raise ValueError(f"Wrong scenery for {study} {year}")
    if variant:
        return "review-2026.json"
    if study == "Hungaroring" and era == "modern":
        return "review-2025.json"
    if study == "Mexico" and era == "classic":
        return "review-2023.json"
    return "review.json"


def complete_views(report, survey):
    """A single pass can have the correct art hash and stride. Require the full lap."""
    counts = report["frames"]
    variant = survey.get("variants", {}).get(str(report["venue"]), {})
    lap = len(variant.get("path", survey["path"]))
    pit = len(variant.get("pit", survey["pit"]))
    corners = len(variant.get("landmarks", survey["landmarks"]))
    return (
        counts.keys() == ALL_CAMERAS
        and all(counts[mode] == lap for mode in LAP_CAMERAS)
        and counts["pit"] == pit
        and counts["corner"] == corners
        and counts["director"] > 0
        # The viewer adds detail cameras after the surveyed presets.
        and counts["preset"] >= len(survey["cameras"])
    )


def landmark_title(slug, survey, era):
    preset = LANDMARKS[slug]
    if era == "modern":
        if slug == "hungaroring" and preset == 0:
            return "Hungaroring grandstand"
        if slug == "mexico" and preset == 3:
            return "Estadio GNP Seguros"
    return survey["cameras"][preset][0][4:]


def check_photo(name, size):
    path = REVIEWS / "sessions" / name
    with Image.open(path) as image:
        if image.size != size:
            raise ValueError(f"Wrong viewport for {path}")
        image.load()


def index(results, scripts, captures=None):
    if len(results) != len(scripts) or {str(s["id"]) for s in results} != set(scripts):
        raise ValueError("The race list and the camera scripts must match")
    sites = []
    for study, slug in STUDIES.items():
        folder = REVIEWS / study
        physical = read(folder / "geometry.json")
        if physical["defects"] or physical["venue"] != slug:
            raise ValueError(f"Check the saved Blender review at {study}")
        data = survey(slug)
        renders = {}
        signature = art_hash(study)
        races = sorted(
            (r for r in results if r["venue"] == slug), key=lambda r: r["year"]
        )
        if not races or len({r["year"] for r in races}) != len(races):
            raise ValueError(f"Missing or duplicate native replay for {study}")
        for race in races:
            file = edition(study, race)
            if file not in renders:
                report = read(folder / file)
                if (
                    report["art_hash"] != signature
                    or report["flags"]
                    or report["wheel_defects"]
                    or report["stride"] != 1
                    or report["quality"] != 3
                    or report["size"] != [1280, 720]
                    or report["venue"] != race["survey"]
                    or report["architecture"] != race["architecture"]
                    or not complete_views(report, data)
                ):
                    raise ValueError(f"Check the native inspection in {folder / file}")
                name = study if file == "review.json" else study + str(report["year"])
                preset = LANDMARKS[slug]
                title = landmark_title(slug, data, report["architecture"])
                if captures:
                    source = captures / ("full-" + name)
                    if read(source / "review.json") != report:
                        raise ValueError(f"Mismatched capture in {source}")
                    shutil.copyfile(
                        source / f"preset-{preset:05d}.jpg",
                        REVIEWS / "sessions" / (name + ".jpg"),
                    )
                check_photo(name + ".jpg", (1280, 720))
                renders[file] = {
                    "frames": sum(report["frames"].values()),
                    "contacts": report["checks"],
                    "landmark": title,
                    "image": name + ".jpg",
                }
            race["report"] = file
            shots = scripts[str(race["id"])]
            if (
                len(shots) != 2
                or shots[0][1] not in ("fixed", "chase")
                or shots[1][1] not in ("fixed", "onboard")
            ):
                raise ValueError(f"Expected a pair of replay views for {race['id']}")
            race["cuts"] = [shot[:3] for shot in shots]
            for i in range(len(shots)):
                check_photo(f"{race['id']}-{i}.webp", PHOTO_SIZE)
        sites.append(
            {
                "study": study,
                "slug": slug,
                "outline": outline(data),
                "races": races,
                "renders": renders,
            }
        )
    if sum(len(site["races"]) for site in sites) != len(results):
        raise ValueError("Unmatched circuit")
    # A classic script works directly from file:// without fetch or a web server.
    lines = [json.dumps(site, separators=(",", ":")) for site in sites]
    (REVIEWS / "season-data.js").write_text(
        "// Generated by blender/season_review.py\nconst seasonReview = [\n"
        + ",\n".join(lines)
        + "\n];\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "folder", type=Path, help="Temporary directory for numbered Godot stills"
    )
    parser.add_argument("--capture", action="store_true")
    parser.add_argument("--encode", action="store_true")
    parser.add_argument(
        "--results", type=Path, help="Aggregate JSON written by godot/tests/seasons.mjs"
    )
    parser.add_argument(
        "--landmarks", type=Path, help="Parent folder of full-Study native inspections"
    )
    parser.add_argument(
        "--session", type=int, help="Limit capture and encoding to one session"
    )
    args = parser.parse_args()
    if args.landmarks and not args.results:
        parser.error("--landmarks needs the corresponding --results")
    if not (args.capture or args.encode or args.results):
        parser.error("Select --capture, --encode or --results")
    scripts = read(REVIEWS / "shots.json")
    if args.session is not None and str(args.session) not in scripts:
        parser.error("Unknown session")
    if args.encode or args.landmarks:
        (REVIEWS / "sessions").mkdir(exist_ok=True)
    for key, shots in scripts.items():
        if args.session is not None and int(key) != args.session:
            continue
        if args.capture:
            capture(args.folder / key, int(key), shots)
        if args.encode:
            encode(args.folder / key, int(key), shots)
    if args.results:
        index(read(args.results), scripts, args.landmarks)


if __name__ == "__main__":
    main()
