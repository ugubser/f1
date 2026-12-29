"""Rebuild the Strip's street walls, kerbs and suspended lights from the 2024 survey."""

from street_limits import write

from blender.studies.vegas_survey import margins

if __name__ == "__main__":
    write(
        "Las Vegas",
        "vegas",
        margins=margins,
        sizes=(6155, 661),
        strips=8,
        kerb_file="vegas_road.py",
        light_file="vegas_bridges.py",
        pitch=3.31,
        fixture_offset=lambda _k, _side: -1.18,
    )
