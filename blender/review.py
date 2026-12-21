"""Check Godot inspection frames and emit a browsable, local contact sheet."""

import argparse
import csv
from html import escape
import json
from pathlib import Path

import numpy as np
from PIL import Image

LAP_CAMERAS = {"onboard", "chase", "pod"}
ALL_CAMERAS = LAP_CAMERAS | {"pit", "director", "corner", "preset"}


def thumbnail(path, size=None):
    # Ask libjpeg for a reduced decode. Avoid holding an entire lap in memory.
    with Image.open(path) as im:
        if size and tuple(size) != im.size:
            raise ValueError(f"Unexpected image size for {path.name}")
        im.draft("RGB", (80, 45))
        return np.asarray(im.convert("RGB").resize((80, 45)), dtype=np.float32)


def analyze(frame, previous=None):
    luma = frame @ np.array([0.213, 0.715, 0.072], dtype=np.float32)
    dark = float((luma < 12).mean())
    bright = float((luma > 249).mean())
    if dark > 0.84 or bright > 0.88 or float(luma.std()) < 6:
        return "low detail or clipped exposure"
    # Catch a close occluder / sudden camera discontinuity. Do not compare
    # adjacent shots for fixed lenses, director cuts or sparse inspections.
    if previous is not None:
        delta = float(np.abs(frame - previous).mean())
        if delta > 49:
            return "abrupt cut"
        if delta < 0.025:
            return "frozen view"
    return ""


def coverage_checks(report, full=False):
    groups = report["frames"]
    lap, pit = report["lap"], report["pit"]
    stride = report["stride"]
    if not groups.keys() <= ALL_CAMERAS or stride < 1 or lap < 1:
        raise ValueError("Invalid inspection manifest")
    if full and (groups.keys() != ALL_CAMERAS or stride != 1):
        raise ValueError(
            "A complete inspection requires all seven camera passes at stride 1"
        )
    offsets = report.get("lap_offsets", [0])
    service = report.get("service_offsets", [0])
    a, b = report.get("service_bounds", [0, 0])
    if not 0 <= a <= b <= pit or 0 not in offsets or 0 not in service:
        raise ValueError("Invalid wheel test lanes")
    if report["wheel_checks"] != 4 * (len(offsets) * lap + pit + (b - a) * (len(service) - 1)):
        raise ValueError("Incomplete wheel coverage")
    for mode, stations in groups.items():
        if mode in LAP_CAMERAS:
            required = list(range(0, lap, stride))
        elif mode == "pit":
            required = list(range(lap, lap + pit, stride))
            if required and required[-1] != lap + pit - 1:
                required.append(lap + pit - 1)
        elif mode == "preset":
            required = list(range(report.get("lenses", len(stations))))
        else:
            count = report["shots"] if mode == "director" else report.get("corners", len(stations))
            end = lap + (pit if mode == "director" else 0)
            if len(stations) != count or any(s < 0 or s >= end for s in stations):
                raise ValueError("Incorrect " + mode + " coverage")
            required = sorted(set(stations))
        if stations != required:
            raise ValueError("Missing or out-of-order " + mode + " view")


def combine(reports):
    """Require disjoint modes from the same build, settings and contact test."""
    result = {}
    frames = {}
    for report in reports:
        coverage_checks(report)
        settings = {k: v for k, v in report.items() if k != "frames"}
        if result and result != settings:
            raise ValueError("Inspection passes have different settings, art or contact results")
        if frames.keys() & report["frames"].keys():
            raise ValueError("Duplicate inspection pass")
        frames.update(report["frames"])
        result = settings
    if not frames:
        raise ValueError("No inspection passes")
    result["frames"] = frames
    coverage_checks(result, full=result["stride"] == 1)
    return result


def review(folder, baseline=None, *, full=False, reference=None):

    report = json.loads((folder / "inspection.json").read_text())
    coverage_checks(report, full)
    groups = report["frames"]
    if baseline is not None:
        prior = json.loads((baseline / "inspection.json").read_text())
        baseline_frames = {mode: set(values) for mode, values in prior.get("frames", {}).items()}
        if any(prior[k] != report[k] for k in ("venue", "lap", "pit")):
            raise ValueError("Baseline uses a different venue or sampling grid")
    landmarks = {}
    if reference is not None:
        with reference.open(newline="") as f:
            for row in csv.DictReader(f):
                landmarks[int(row["station"])] = row
        if full and {i for i, ref in landmarks.items() if ref["turn"]} != set(groups["corner"]):
            raise ValueError("Reference corner stations and camera pass disagree")
    coverage = {}
    cards = []
    flags = []
    comparisons = {}
    for mode, stations in groups.items():
        coverage[mode] = len(stations)
        previous = None
        changes = []
        moving = mode in LAP_CAMERAS or mode == "pit"
        continuous = moving and report["stride"] <= 3
        cards.append(f"<h2>{escape(mode)} · {len(stations)}</h2>")
        for i, station in enumerate(stations):
            name = f"{mode}-{station:05}.jpg"
            frame = thumbnail(folder / name, report.get("size"))
            issue = analyze(frame, previous if continuous else None)
            if issue:
                flags.append([name, issue])
            previous = frame
            if baseline is not None and station in baseline_frames.get(mode, ()):
                delta = float(np.abs(frame - thumbnail(baseline / name)).mean())
                changes.append((round(delta, 2), name))
            ref = (
                landmarks.get(station)
                if mode in LAP_CAMERAS or mode == "corner"
                else None
            )
            if (
                issue
                or ref
                or i == len(stations) - 1
                or not moving
                or i % max(1, 40 // report["stride"]) == 0
            ):
                caption = str(station)
                timestamp = ""
                if ref:
                    timestamp = f' data-seconds="{float(ref["video_seconds"])}"'
                    turn = (" · Turn " + ref["turn"]) if ref["turn"] else ""
                    caption += turn + " · video " + ref["video_seconds"] + " s · Blender " + ref["blender_frame"]
                cards.append(
                    f'<a href="{name}"{timestamp}><img alt="{mode} {station}" loading="lazy" src="{name}">{escape(caption)} <b>{issue}</b></a>'
                )
        if changes:
            comparisons[mode] = {
                "count": len(changes),
                "largest_pixel_differences": sorted(changes, reverse=True)[:12],
            }
    if not sum(coverage.values()):
        raise ValueError("No frames to inspect")
    summary = dict(
        venue=report["venue"],
        frames=coverage,
        checks=report["wheel_checks"],
        wheel_defects=report["defects"],
        stride=report["stride"],
        quality=report["quality"],
        max_contact_error_m=report["max_contact_error_m"],
        flags=flags,
        comparison=comparisons,
    )
    for key in ("lap_offsets", "service_offsets", "service_bounds", "art_hash", "year", "architecture"):
        if key in report:
            summary[key] = report[key]
    if "size" in report:
        summary["size"] = report["size"]
    if landmarks:
        summary["reference_views"] = len(landmarks.keys() & set(groups.get("onboard", [])))
    (folder / "review.json").write_text(json.dumps(summary, indent=2) + "\n")
    template = Path(__file__).with_name("contact.html").read_text()
    heading = f"{int(report['venue'])} · {sum(coverage.values()):,} frames · {len(flags)} flagged"
    (folder / "index.html").write_text(
        template.replace("{{summary}}", heading).replace("{{cards}}", "".join(cards))
    )
    print("Frames", coverage, "wheel failures", len(report["defects"]), "review", len(flags), flags[:8])
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--baseline", type=Path, help="Previous capture of the same survey and camera stations")
    parser.add_argument("--full", action="store_true", help="Require seven complete camera passes")
    parser.add_argument("--reference", type=Path, help="Video and Blender frame schedule, reference.csv")
    args = parser.parse_args()
    if review(args.folder, args.baseline, full=args.full, reference=args.reference)["wheel_defects"]:
        raise SystemExit(1)
