"""Shared release checks for course preparation and the standard-library Mac builder."""

import json
import math
import re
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
