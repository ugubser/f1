"""Support the original city-study command with the current venue builders.

A single script builds the editable .blend and the native export for each
venue. Preserve Blender's arguments so --native-base works with either entry.
"""

import runpy
import sys
from pathlib import Path

BUILDERS = {"Baku": "baku", "Singapore": "singapore", "LasVegas": "vegas"}


if __name__ == "__main__":
    city = sys.argv[-1]
    if city not in BUILDERS:
        raise ValueError(f"Choose one of {', '.join(BUILDERS)} after --")
    runpy.run_path(str(Path(__file__).with_name(BUILDERS[city] + ".py")), run_name="__main__")
