"""Rebuild wall profiles, kerbs and LED banks for Drive from the Marina Bay survey."""

from street_limits import write

from blender.studies.singapore_survey import margins

if __name__ == "__main__":
    write(
        "Singapore",
        "singapore",
        margins=margins,
        sizes=(4864, 763),
        strips=1,
        kerb_file="singapore.py",
        light_file="marina_lights.py",
        pitch=2.96,
        fixture_offset=lambda k, side: (12.55 if side < 0 and k <= 388 else 0) - 1.45,
    )
