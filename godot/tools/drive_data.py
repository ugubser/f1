"""Shared release checks for course preparation and the standard-library Mac builder."""

import json
import math
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "godot/art"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read_reviewed(path):
    """A file copied by itself must still be recognisable as a draft."""
    data = read(path)
    require(isinstance(data, dict), f"Invalid Drive asset in {path}")
    require("draft" not in data, f"Unreviewed draft in {path}")
    return data


def registry(art=ART):
    data = read(art / "circuits.json")
    studies, drive = data["studies"], data["drive"]
    require(
        all(name.isascii() and name.isalnum() for name in studies),
        "Study names must be safe folder names",
    )
    require(
        len({v["session"] for v in studies.values()}) == len(studies),
        "Duplicate survey session",
    )
    require(
        all(re.fullmatch("[a-z0-9]+", row["slug"]) for row in studies.values()),
        "Invalid art directory",
    )
    selected = [studies[row["study"]]["slug"] for row in drive]
    require(
        len(selected) == len(set(selected)),
        "Two driving courses share the same art directory",
    )
    labels = [row["label"].strip().casefold() for row in drive]
    require(
        all(labels)
        and len(labels) == len(set(labels))
        and all(Path(label).name == label for label in labels),
        "Missing or duplicate Drive label",
    )
    codes = [row["trackId2020"] for row in drive if row["trackId2020"] is not None]
    require(
        len(set(codes)) == len(codes)
        and all(type(c) is int and 0 <= c <= 127 for c in codes),
        "Invalid or repeated SF1000 circuit ID",
    )
    return studies, drive


def check_performance(art, grids):
    """Each grid needs team laps and two compounds at both assist levels."""
    book = read_reviewed(art / "performance.json")
    laps = read_reviewed(art / "performance_laps.json")
    circuits = book.get("circuits")
    drivers = book.get("drivers")
    require(
        isinstance(circuits, dict) and isinstance(drivers, dict),
        "Missing performance table",
    )
    for session, grid in grids.items():
        field = circuits.get(str(session))
        times = laps.get(str(session))
        require(
            isinstance(field, dict) and isinstance(times, dict),
            f"Missing performance data for {session}",
        )
        equal = times.get("equal")
        require(
            isinstance(equal, list)
            and len(equal) == 2
            and all(isinstance(row, list) and len(row) == 2 for row in equal)
            and all(
                isinstance(t, list)
                and len(t) == 3
                and all(type(ms) is int for ms in t)
                and 0 < t[0] < t[1] < t[2]
                for row in equal
                for t in row
            ),
            f"Invalid equal performance splits for {session}",
        )
        for seat in grid:
            frame = seat["chassis"]
            driver = str(seat["number"])
            for row, keys, label in (
                (field.get(frame), ("pace", "speed"), frame),
                (drivers.get(driver), ("race", "qualifying"), "#" + driver),
            ):
                require(
                    isinstance(row, dict)
                    and all(type(row.get(k)) is int for k in keys),
                    f"Missing performance for {session} {label}",
                )
            marks = times.get(frame)
            require(
                isinstance(marks, list)
                and len(marks) == 4
                and all(type(ms) is int and ms > 0 for ms in marks),
                f"Invalid performance laps for {session} {frame}",
            )


def check_calendar(art, grids):
    """A packaged calendar must be playable from the opener to the finale."""
    season = read(art / "season_2024.json")
    book = read_reviewed(art / "weekends.json")
    require(isinstance(season, list) and len(season) == 24, "Incomplete 2024 calendar")
    sessions = [row["session"] for row in season]
    require(
        len(set(sessions)) == len(season)
        and set(sessions) == set(grids)
        and set(map(str, sessions)) == set(book),
        "Calendar, weekend and race sessions differ",
    )
    months = [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ]
    previous = date(2024, 1, 1)
    sprints = 0
    for row in season:
        session = row["session"]
        day, month = row["date"].split()
        current = date(2024, months.index(month) + 1, int(day))
        require(current > previous, f"Calendar date out of order at {session}")
        previous = current
        meeting = book[str(session)]
        sprint = "sprint" in row
        sprints += int(sprint)
        require(
            len(row["practice"]) == (1 if sprint else 3)
            and [fp["session"] for fp in meeting["practice"]] == row["practice"]
            and all(any(fp["times"].values()) for fp in meeting["practice"]),
            f"Invalid practice sessions for {session}",
        )
        require(
            sprint
            == ("shootout" in row)
            == ("sprint" in meeting)
            == ("shootout" in meeting)
            == ("laps" in meeting)
            and (
                not sprint
                or (meeting["sprint"] == row["sprint"] and 19 <= meeting["laps"] <= 24)
            ),
            f"Invalid Sprint format for {session}",
        )
        cars = [car["number"] for car in grids[session]]
        require(
            len(cars) == (19 if session == 9488 else 20)
            and len(set(cars)) == len(cars)
            and meeting["qualifying"]["grid"] == cars,
            f"Invalid starting grid for {session}",
        )
        for key in ("qualifying", "shootout") if sprint else ("qualifying",):
            q = meeting[key]
            require(
                q["session"] == row[key]
                and sorted(q["grid"]) == sorted(q["order"]) == sorted(cars)
                and len(q["times"]) == 3
                and all(any(t.values()) for t in q["times"]),
                f"Invalid {key} references for {session}",
            )
    require(sprints == 6, "Incomplete 2024 Sprint calendar")


def check_settings(data, session):
    """Reject unfinished course settings even if someone only deleted the draft flag."""
    require("draft" not in data, "This course is an unreviewed draft")
    require(data["session"] == session, "Wrong course session")

    def inspect(value, path):
        if isinstance(value, dict):
            for key, item in value.items():
                inspect(item, f"{path}.{key}")
        elif isinstance(value, list):
            for index, item in enumerate(value):
                inspect(item, f"{path}[{index}]")
        elif value is None or isinstance(value, float) and not math.isfinite(value):
            raise ValueError(f"Unresolved setting at {path}")

    inspect(data, "course")
