"""Release checks on the reviewed files, independent of the upstream caches."""

import math
import subprocess
from pathlib import Path

from drive_data import ROOT, check_settings, read_reviewed, require


def check_course(q, course):
    check_settings(course, q.session)
    require(
        course["survey"] == q.shape,
        "Wrong survey revision",
    )
    n = len(q.line)

    def station(i):
        return type(i) is int and 0 <= i < n

    def order(indices):
        return (
            indices and all(map(station, indices)) and indices == sorted(set(indices))
        )

    require(
        station(course["approach"]) and 0 < course["rolling_kmh"] <= 400,
        "Invalid rolling start",
    )
    turns = course["turns"]
    require(
        len(turns) == len(q.turns) and order([turn[0] for turn in turns]),
        "Missing or unordered turns",
    )
    for i, side, name, speed in turns:
        require(side in (-1, 1) and name and 0 < speed <= 400, f"Invalid turn at {i}")
    sections = course["sections"]
    starts = [s["turn"] for s in sections]
    require(
        starts
        and starts[0] == 0
        and starts == sorted(set(starts))
        and starts[-1] < len(turns),
        "Practice groups must cover every turn",
    )
    for section, stop in zip(sections, starts[1:] + [len(turns)]):
        first, last = section["start"], section["finish"]
        require(
            station(first)
            and station(last)
            and first < turns[section["turn"]][0] <= turns[stop - 1][0] < last
            and section["turns"]
            and section["name"]
            and 0 < section["kmh"] <= 400,
            "Invalid practice section",
        )
    for name in ("sectors", "gates", "checkpoints", "panels"):
        require(order(course[name]), "Invalid or unordered " + name)
    require(
        len(course["sectors"]) == 2 and set(course["sectors"]) <= set(course["gates"]),
        "Missing sector gate",
    )
    require(
        station(course["gantry"]) and course["gantry_height"] > 0,
        "Invalid starting gantry",
    )
    require(
        len(course["marks"]) == 4
        and course["marks"][0][0] == -1
        and all(station(i) and label for i, label in course["marks"][1:]),
        "Invalid camera marks",
    )
    for start, end in [
        course["queue_zone"],
        course["tunnel"],
        *course["passing_zones"],
    ]:
        require(
            station(start) and station(end) and start <= end, "Invalid track interval"
        )
    require(
        len(course["grid_range"]) == 2 and all(map(station, course["grid_range"])),
        "Invalid grid limits",
    )
    require(
        course["event"] and course["full_laps"] > 10 and course["pace_ms"] > 0,
        "Missing race information",
    )
    pit = course["pit"]
    require(
        q.pit and max(q.pit["join_error_m"]) < 0.1,
        "Pit does not join the road continuously",
    )
    for name in ("pit_in", "pit_out", "pit_side", "service_offset"):
        require(pit[name] == q.pit[name], "Pit survey mismatch at " + name)
    require(course["gates"][-1] < pit["pit_in"], "Timing gate on a pit bypass")
    require(
        0
        <= pit["limit_start"]
        < pit["limit_end"]
        <= pit["merge_start"]
        < q.shape["pit"]
        and pit["limit_start"] <= pit["safety_bay"] < pit["limit_end"],
        "Invalid limiter or safety bay",
    )
    require(
        0 < pit["pit_kmh"] <= 100
        and pit["pit_side"] * pit["pit_approach_lane"] >= 0
        and pit["merge_lane"] * q.pit["exit_side"] > 0
        and pit["pit_approach_distance"] > 0
        and pit["safety_offset"] * pit["service_offset"] > 0,
        "Invalid pit approach, bay or merge",
    )
    require(
        pit["uniform_pit"] == (q.slug == "monza")
        and pit["shared_entry_end"] < pit["limit_start"]
        and pit["entry_clearance"] >= 0,
        "Invalid pit transition",
    )


def check_event(q, course, gp, opponents):
    ref = gp["reference"]
    require(
        q.session == opponents["session"] == gp["session"] == ref["sessionKey"],
        "Mismatched event",
    )
    require(
        ref["driverNumber"] == 16
        and 1 <= ref["lap"] <= course["full_laps"]
        and ref["start"] >= gp["start"]
        and len(ref["sectorsMs"]) == 3
        and min(ref["sectorsMs"]) > 0
        and ref["durationMs"] == sum(ref["sectorsMs"]),
        "Invalid reference lap",
    )
    grid = opponents["grid"]
    require([r["slot"] for r in grid] == list(range(1, 21)), "Missing grid slot")
    numbers = {r["number"] for r in grid}
    targets = {int(k): v for k, v in gp["targets"].items()}
    withdrawn = set(gp.get("withdrawn", []))
    require(
        len(numbers) == 20
        and set(targets) | withdrawn == numbers
        and not withdrawn.intersection(targets),
        "Historical starters and interactive roster disagree",
    )
    require(
        1 <= course["recorded_slot"] <= len(grid)
        and grid[course["recorded_slot"] - 1]["number"] == 16,
        "Player starts in the wrong slot",
    )
    winners = [r for r in targets.values() if r["place"] == 1]
    completed = course["full_laps"] - gp.get("skipped", 0)
    require(
        len(winners) == 1 and winners[0]["laps"] == targets[16]["laps"] == completed,
        "Incorrect race distance",
    )
    if gp.get("skipped"):
        require(
            set(gp["restart"]) == set(targets)
            and gp["restart"][course["recorded_slot"] - 1] == 16,
            "Check the restart grid",
        )
    bays = {}
    for r in grid:
        n, box = r["number"], r["box"]
        require(
            r["median"] > 0 and r["code"] and r["chassis"],
            f"Missing driver data for #{n}",
        )
        target = targets.get(n, {})
        require(
            ("pitIndex" in box) == ("pitStart" in target),
            f"Incorrect start type for #{n}",
        )
        if "pitIndex" in box:
            for key in ("pitIndex", "releaseMs"):
                require(box[key] == target["pitStart"][key], "Pit release mismatch")
            require(
                course["pit"]["limit_end"] <= box["pitIndex"] < q.shape["pit"] - 1
                and box["releaseMs"] > 0,
                "Invalid pit starter",
            )
        else:
            require(
                math.isfinite(box["offset"])
                and ("station" in box or {"x", "y"} <= box.keys()),
                "Missing grid box",
            )
        previous = 0
        for stop in r["strategy"]:
            require(
                previous < stop["lap"] <= course["full_laps"]
                and stop["stationary"] > 0,
                "Invalid pit strategy",
            )
            previous = stop["lap"]
            if q.slug != "monza":
                low, high = q.pit["service_bounds"]
                bay = stop["bay"]
                require(
                    low <= bay <= high and bays.setdefault(r["chassis"], bay) == bay,
                    "Invalid team bay",
                )
    require(len(set(bays.values())) == len(bays), "Two teams share one bay")


def check_study(q, events):
    course = read_reviewed(q.folder / "course.json")
    check_course(q, course)
    if q.slug == "monza":
        limits = read_reviewed(q.folder / "drive.json")
        require(
            len(limits["left"])
            == len(limits["right"])
            == limits["stations"]
            == len(q.line),
            "Incorrect Monza runoff data",
        )
    elif q.slug != "monaco":
        limits = read_reviewed(q.folder / "drive.json")
        q.check_limits(limits)
        require(
            all(
                0 <= index < len(q.line) and offset
                for index, offset in limits["led_banks"]
            ),
            "Invalid lighting station",
        )
    check_event(
        q,
        course,
        read_reviewed(q.folder / "grand_prix.json"),
        read_reviewed(q.folder / "opponents.json"),
    )
    if events:
        for part in ["race", "opponents"] if q.slug == "monza" else ["race"]:
            script = Path(__file__).with_name(f"{q.slug}_{part}.mjs")
            subprocess.run(["node", script, "--check"], cwd=ROOT, check=True)
    print(q.name, "verified", len(q.turns), "turns,", course["full_laps"], "laps")
