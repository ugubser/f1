"""Inspect circuit studies, prepare isolated Drive drafts and verify reviewed courses."""

import argparse
import itertools
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from drive_data import ART, ROOT, read, read_reviewed, registry, require
from drive_survey import GeometryIssue, Survey

STUDIES = ROOT / "blender/studies"


def write(directory, name, data):
    if data is None:
        return
    # Keep generated files identifiable even when copied out of their folder.
    if name in ("drive", "grand_prix", "opponents"):
        data = {**data, "draft": True}
    compact = name == "drive"
    with (directory / f"{name}.json").open("x", encoding="utf-8") as f:
        json.dump(
            data,
            f,
            ensure_ascii=False,
            allow_nan=False,
            indent=None if compact else 2,
            separators=(",", ":") if compact else None,
        )
        f.write("\n")


def output_folder(path):
    folder = path.resolve()
    require(
        not folder.is_relative_to(ART), "Drafts cannot be written into the game assets"
    )
    folder.mkdir(exist_ok=True, parents=True)
    require(not any(folder.iterdir()), "Choose an empty output directory")
    return folder


def blender_limits(q):
    # An existing checkout can run offline. Recreate the ignored inputs on
    # a fresh checkout using the same providers and fit as blender/produce.py.
    source = STUDIES / "output" / q.name
    if not all((source / file).exists() for file in ["survey.json", "land.json"]):
        subprocess.run(["node", STUDIES / "survey.mjs", q.name], cwd=ROOT, check=True)
        subprocess.run(
            [sys.executable, STUDIES / "land.py", q.name], cwd=ROOT, check=True
        )
    with TemporaryDirectory() as tmp:
        command = [
            os.environ.get("BLENDER", "blender"),
            "-b",
            "--factory-startup",
            "--python-exit-code",
            "1",
            "-P",
            STUDIES / "drive_profile.py",
            "--",
            "--drive-profile",
            "--native-base",
            tmp,
            q.name,
        ]
        process = subprocess.run(
            command,
            check=False,
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        require(process.returncode == 0, "Blender failed\n" + process.stdout[-900:])
        return q.compare(read(Path(tmp) / "profile.json"))


def report(q, active):
    notes = []
    if not q.pit:
        notes.append("No pit survey for this layout")
    elif max(q.pit["join_error_m"]) >= 0.1:
        notes.append("Pit joins exceed 10 cm")
    if q.pit and q.pit["pit_side"] != q.pit["exit_side"]:
        notes.append("Pit exit changes side")
    weak = [t[2] for t in q.turns if t[1] is None]
    if weak and not active:
        notes.append("Check turn direction at " + ", ".join(weak))
    return {
        "study": q.name,
        "session": q.session,
        "active": active,
        "survey": q.shape,
        "turns": len(q.turns),
        "pit": q.pit,
        "grid_center": q.grid[0] if q.grid else None,
        "issues": notes,
    }


def sections(turns, length):
    # Use the longest six breaks in the sequence for a first pass. Leave
    # start speeds for a driving test. The named turns retain their original IDs.
    positions = [row[0] for row in turns]
    gaps = sorted(range(1, len(turns)), key=lambda k: positions[k - 1] - positions[k])
    cuts = [0, *sorted(gaps[:6]), len(turns)]
    result = []
    for i, j in itertools.pairwise(cuts):
        first, last = positions[i], positions[j - 1]
        start = max(first - 340, (first + positions[i - 1]) // 2 if i else 1)
        end = min(
            last + 190, (last + positions[j]) // 2 if j < len(turns) else length - 1
        )
        number, name = turns[i][2].split(maxsplit=1)
        group = "T" + number.lstrip("0")
        if j > i + 1:
            group += "–" + turns[j - 1][2].split()[0].lstrip("0")
        result.append(
            {
                "start": start,
                "finish": end,
                "turn": i,
                "name": name,
                "turns": group,
                "kmh": None,
            }
        )
    return result


def draft_course(q, event):
    data = event.get("report", {})
    turns = [row.copy() for row in q.turns]
    for turn, sample in zip(turns, data.get("corners", [])):
        turn[3] = sample["kmh"]
    length = len(q.line)
    practice = sections(turns, length)
    pit = {k: q.pit[k] for k in ("pit_in", "pit_out", "pit_side", "service_offset")}
    pit.update(
        pit_kmh=None,
        pit_approach_distance=None,
        pit_approach_lane=None,
        shared_entry_end=None,
        entry_clearance=None,
        limit_start=None,
        limit_end=None,
        merge_lane=None,
        merge_start=None,
        safety_bay=None,
        safety_offset=None,
        uniform_pit=False,
    )
    splits = data.get("sectors", [None, None])
    gates = {s for s in splits if s is not None}
    for i, turn in enumerate(turns):
        following = turns[i + 1][0] if i + 1 < len(turns) else length
        gate = turn[0] + min(42, (following - turn[0]) // 2)
        if gate < pit["pit_in"] and all(abs(gate - s) > 12 for s in gates):
            gates.add(gate)
    return {
        "draft": True,
        "session": q.session,
        "event": None,
        "notes": "Review all driving values before enabling.",
        "survey": q.shape,
        "approach": None,
        "rolling_kmh": None,
        "turns": turns,
        "sections": practice,
        "checkpoints": [s["start"] for s in practice],
        "sectors": splits,
        "gates": sorted(gates),
        "recorded_slot": data.get("slot"),
        "grid_range": data.get("gridRange"),
        "full_laps": data.get("distance"),
        "pace_ms": data.get("paceMs"),
        "marks": [[-1, "Your car"]],
        "passing_zones": None,
        "queue_zone": None,
        "gantry": None,
        "gantry_height": None,
        "panels": None,
        "tunnel": None,
        "pit": pit,
    }


def read_event(q, measure_only=False):
    args = ["node", Path(__file__).with_name("drive_event.mjs"), q.name]
    if measure_only:
        args.append("--measure")
    process = subprocess.run(args, cwd=ROOT, check=True, stdout=subprocess.PIPE)
    return json.loads(process.stdout)


def profile(q, data):
    try:
        limits, data["geometry"] = blender_limits(q)
    except ValueError as error:
        data["issues"].append(str(error))
        if isinstance(error, GeometryIssue):
            data["inspect"] = error.stations
        return None
    return limits


def benchmark(q, data, use_blender, event):
    """Test the estimates against reviewed courses without generating new files."""
    installed = read_reviewed(q.folder / "course.json")
    recorded = read_reviewed(q.folder / "grand_prix.json")
    require(installed["session"] == recorded["session"] == q.session, "Wrong course")
    baseline = data["reviewed"] = {
        "sectors": installed["sectors"],
        "reference": recorded["reference"],
        "pit_starts": sorted(
            int(n) for n, row in recorded["targets"].items() if "pitStart" in row
        ),
    }
    if q.slug == "monaco":
        data["issues"].append(
            "Monaco uses a separate coordinate frame, road model and restart grid."
        )
        return
    if use_blender:
        if q.slug == "monza":
            data["issues"].append("Monza has a separate runoff and barrier model.")
        elif (limits := profile(q, data)) is not None:
            saved = read_reviewed(q.folder / "drive.json")
            q.check_limits(saved)
            pairs = zip(limits["walls_mm"], saved["walls_mm"], strict=True)
            error = max(
                abs(a - b) for new, old in pairs for a, b in zip(new, old, strict=True)
            )
            baseline["wall_delta_mm"] = error
            baseline["same_kerbs"] = saved["kerbs"] == limits["kerbs"]
            # The two routes round Blender coordinates to the nearest mm.
            if error > 1 or not baseline["same_kerbs"]:
                data["issues"].append(
                    "Check the installed barriers and kerb ranges against Blender."
                )
    if event:
        measured = data["event"] = read_event(q, measure_only=True)["report"]
        require(measured["session"] == q.session, "Wrong timing source")
        baseline["sector_delta"] = [
            estimate - original if estimate is not None else None
            for estimate, original in zip(
                measured["sectors"], baseline["sectors"], strict=True
            )
        ]
        if None in baseline["sector_delta"]:
            data["issues"].append("Too few timed laps to check both sector gates.")
        if not measured["reference"]:
            data["issues"].append(
                "The recording did not yield a complete comparison lap."
            )


def draft(q, folder, use_blender, event):
    require(
        q.pit and q.edges is not None,
        "This variant needs a dedicated road or pit survey",
    )
    data = report(q, False)
    if use_blender:
        limits = profile(q, data)
        if limits is not None:
            write(folder, "drive", limits)
            if data["geometry"]["night"]:
                data["issues"].append(
                    "Review night lighting and add the floodlight banks"
                )
            if data["geometry"]["shifted_walls"]:
                data["issues"].append(
                    "Inspect non-radial barriers against the runoff mesh"
                )
    else:
        data["issues"].append("Run the Blender profile pass")
    result = {}
    if event:
        result = read_event(q)
        data["event"] = result["report"]
        data["issues"].extend(data["event"]["issues"])
        for name in ("grand_prix", "opponents"):
            write(folder, name, result.get(name))
    else:
        data["issues"].append("Review recorded timing, grid and strategy")
    write(folder, "course", draft_course(q, result))
    write(folder, "report", data)
    return data


def batch(studies, active, folder, use_blender, event):
    """Build an offline review set. Keep variants with missing surveys visible."""
    rows, maps = [], []
    for name, row in studies.items():
        q = Survey(name, row)
        data = report(q, name in active)
        if name in active:
            benchmark(q, data, use_blender, event)
        else:
            target = output_folder(folder / name)
            if q.pit and q.edges is not None:
                data = draft(q, target, use_blender, event)
            else:
                if q.pit:
                    data["issues"].append("This variant needs a dedicated road survey")
                write(target, "report", data)
            data["files"] = sorted(p.name for p in target.glob("*.json"))
            print(name, "·", ", ".join(data["files"]), flush=True)
        rows.append(data)
        # Drawing only. Retain station indices for jumping to a flagged strip.
        plan = {
            "line": q.line[:, [0, 2]].round().astype(int).tolist(),
            "lane": q.lane[:, [0, 2]].round().astype(int).tolist(),
            "corners": [turn[0] for turn in q.turns],
        }
        maps.append({**data, **plan})
    write(folder, "inventory", rows)
    page = Path(__file__).with_name("course_review.html").read_text(encoding="utf-8")
    payload = json.dumps(maps, allow_nan=False, separators=(",", ":")).replace(
        "<", r"\u003c"
    )
    with (folder / "index.html").open("x", encoding="utf-8") as f:
        f.write(page.replace("/* SURVEYS */ []", payload))


def show_draft(q, folder, data):
    print(q.name, "draft", folder)
    for reason in data["issues"]:
        print(" •", reason)
    print("Review the draft, including all null fields. Drive selection is unchanged.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest="command", required=True)
    inventory = cmd.add_parser(
        "inventory", help="inspect every local survey without network access"
    )
    inventory.add_argument(
        "--out", type=Path, help="empty directory for inventory.json"
    )
    build = cmd.add_parser(
        "draft", help="prepare an inactive course in a separate directory"
    )
    build.add_argument("study")
    all_drafts = cmd.add_parser(
        "batch",
        help="draft inactive studies and compare estimates with playable courses",
    )
    for mode in (build, all_drafts):
        mode.add_argument("--out", required=True, type=Path, help="empty directory")
        mode.add_argument(
            "--blender",
            action="store_true",
            help="run study code to measure walls and kerbs",
        )
        mode.add_argument(
            "--event",
            action="store_true",
            help="read the recorded session via the history service",
        )
    check = cmd.add_parser(
        "check", help="check reviewed courses against the installed game assets"
    )
    check.add_argument("study", nargs="?")
    check.add_argument(
        "--events",
        action="store_true",
        help="cross-check the recordings using the existing bakes",
    )
    args = parser.parse_args()
    studies, drive = registry()
    active = [item["study"] for item in drive]
    if args.command == "draft":
        require(
            args.study in studies and args.study not in active,
            "Choose an inactive study from inventory",
        )
        q = Survey(args.study, studies[args.study])
        folder = output_folder(args.out)
        show_draft(q, folder, draft(q, folder, args.blender, args.event))
    elif args.command == "batch":
        batch(studies, active, output_folder(args.out), args.blender, args.event)
        print("Open index.html for the maps. The findings are in inventory.json.")
    elif args.command == "inventory":
        rows = []
        for name, row in studies.items():
            data = report(Survey(name, row), name in active)
            rows.append(data)
            sizes = data["survey"]
            status = "Drive" if data["active"] else "Review"
            print(
                f"{name:13} {data['session']:5}  {data['turns']:2} turns  {sizes['stations']:4} road  "
                f"{sizes['pit']:4} pit  {sizes['strips']} strips  {status:6}",
                *data["issues"],
            )
        if args.out:
            write(output_folder(args.out), "inventory", rows)
    else:
        from drive_check import check_study

        require(
            not args.study or args.study in active, "Study is not enabled for Drive"
        )
        for name in [args.study] if args.study else active:
            check_study(Survey(name, studies[name]), args.events)


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Drive preparation failed · {error}")
