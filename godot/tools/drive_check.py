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
    numbered = course.get("numbered_turns", len(turns))
    require(type(numbered) is int and 0 < numbered <= len(turns), "Invalid turn count")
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
    require(q.pit, "Pit survey missing")
    if "blend" in pit:
        # Match PitPath's local trajectory. Limit corrections to the open
        # apron, with no skipped, reversed or duplicate pit samples.
        import numpy as np
        from drive_survey import pit_metrics
        from drive_data import read

        count = pit["blend"]
        low, high = q.pit["service_bounds"]
        require(
            type(count) is int and 12 <= count < min(low, len(q.lane) - high)
            and max(q.pit["join_error_m"]) <= 2.5,
            "Unsafe pit taper",
        )
        lane = q.lane.copy()
        t = np.arange(count) / count
        weight = (1 - t * t * (3 - 2 * t))[:, None]
        for end, key in [(lane, "pit_in"), (lane[::-1], "pit_out")]:
            end[:count] += (q.line[pit[key]] - end[0]) * weight
        before, after = np.diff(q.lane, axis=0), np.diff(lane, axis=0)
        require(np.all((before * after).sum(axis=1) > 0), "Reversed pit sample")
        result = pit_metrics(q.line, lane, read(q.folder / "pit.json"))
        require(
            max(result["join_error_m"]) < 0.1
            and result["stripe_index"] == q.pit["stripe_index"],
            "Pit taper changed timing or missed the road",
        )
    else:
        require(max(q.pit["join_error_m"]) < 0.1, "Pit does not join the road continuously")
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
    size = 19 if q.session == 9488 else 20  # Williams entered one car in Melbourne.
    require([r["slot"] for r in grid] == list(range(1, size + 1)), "Missing grid slot")
    numbers = {r["number"] for r in grid}
    targets = {int(k): v for k, v in gp["targets"].items()}
    withdrawn = set(gp.get("withdrawn", []))
    require(
        len(numbers) == size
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
        len(winners) == 1 and winners[0]["laps"] == completed
        and targets[16]["laps"] >= ref["lap"] - gp.get("skipped", 0),
        "Incorrect race distance",
    )
    for n, target in targets.items():
        require(
            0 <= target["laps"] <= completed and target["end"] > 0
            and (target["place"] is None or 1 <= target["place"] <= size)
            and (not target.get("dsq") or target["place"] is None),
            f"Invalid classification for #{n}",
        )
        for key, distance in [("first", 1), ("third", 3)]:
            elapsed = target[key]
            require(
                (elapsed is None and target["laps"] < distance)
                or (target["laps"] >= distance and elapsed is not None and 0 < elapsed <= target["end"]),
                f"Invalid {key} crossing for #{n}",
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
            if box.get("estimated"):
                launch = target["pitStart"]
                require(
                    0 <= launch["pitIndex"] < q.shape["pit"] and launch["firstFixMs"] <= 0
                    and 0 <= launch["releaseMs"] < box["releaseMs"],
                    "Invalid recorded queue",
                )
            else:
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
                0 <= index < len(q.line) and offset and (not height or len(height) == 1 and height[0] > 0)
                for index, offset, *height in limits["led_banks"]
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
            command = [script] if script.is_file() else [script.with_name("season_races.mjs"), q.name]
            subprocess.run(["node", *command, "--check"], cwd=ROOT, check=True)
    numbered = course.get("numbered_turns", len(q.turns))
    print(q.name, "verified", numbered, "turns,", course["full_laps"], "laps")
