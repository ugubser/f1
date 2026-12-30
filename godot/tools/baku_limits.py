"""Bake Baku's split boulevard, castle walls, pit divider and kerbs."""

from street_limits import write

from blender.studies.baku_survey import margins

if __name__ == "__main__":
    write(
        "Baku",
        "baku",
        margins=margins,
        sizes=(5962, 824),
        strips=1,
        kerb_file="baku.py",
        # T1's inside kerb leaves 1.95 m from the survey line to the paint.
        min_edge=1.94,
    )
