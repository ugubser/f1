"""Register a filmed lap against a road survey. Input coordinates are local metres."""

import csv
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree


def service_road(positions, line):
    """Keep the recorded plan, using a common road datum at both merges."""
    raw = np.asarray(positions, dtype=float)
    if raw.ndim != 2 or raw.shape[0] < 2 or raw.shape[1] < 2 or not np.isfinite(raw[:, :2]).all():
        raise ValueError("Missing pit positions")
    xy = raw[:, :2]
    distances = np.r_[0.0, np.linalg.norm(np.diff(xy, axis=0), axis=1).cumsum()]
    if distances[-1] < 4:
        raise ValueError("Insufficient pit road length")
    take = np.r_[True, np.diff(distances) > 1e-5]
    distance = np.linspace(0, distances[-1], 1 + round(distances[-1]))
    pit = PchipInterpolator(distances[take], xy[take])(distance)
    _, nearest = cKDTree(line[:, :2]).query(pit)
    heights = gaussian_filter1d(line[nearest, 2], 4, mode="nearest")
    # An offset of 8 mm prevents coplanar pavement at entry and exit.
    return np.c_[pit, heights + 0.008].round(4).tolist()


def reference_times(line, onboard, duration):
    """Unwrap the short overlap on either side of the timing line. No extrapolation."""
    lap = len(line)
    xy = np.asarray(onboard, dtype=float)
    if xy.ndim != 2 or len(xy) < 2 or xy.shape[1] != 3 or not np.isfinite(xy).all():
        raise ValueError("Expected finite time, east and south values")
    if not np.isfinite(duration) or duration <= 0 or np.any(np.diff(xy[:, 0]) <= 0):
        raise ValueError("Non-monotonic footage times")
    distance, station = cKDTree(line[:, :2]).query(xy[:, 1:])
    unwrapped = np.unwrap(station, period=lap)
    unwrapped -= round(unwrapped[0] / lap) * lap
    if (np.diff(unwrapped) < 0).any() or distance.max() > 15:
        raise ValueError("The filmed lap is not registered with this survey")
    if np.diff(xy[:, 0]).max() > 1.5 or unwrapped[0] > 0 or unwrapped[-1] < lap - 1:
        raise ValueError("Insufficient footage alignment samples")
    # Rounding at low speed can associate several samples with one station.
    stations, indices = np.unique(unwrapped, return_index=True)
    times = np.interp(np.arange(lap), stations, xy[indices, 0])
    if abs(times[0]) > 0.5 or abs(times[-1] - duration) > 0.5:
        raise ValueError("The measured lap and timing line disagree")
    return times


def inspection_points(length, corners, spacing=40):
    samples = set(range(0, length, spacing))
    for station in corners:
        samples.update((station + dx) % length for dx in (-24, -12, 0, 12, 24))
    return sorted(samples)


def schedule(folder: Path, line, data):
    times = reference_times(line, data["onboard"], data["duration"])
    _, turns = cKDTree(line[:, :2]).query(np.asarray(data["corners"])[:, :2])
    stations = inspection_points(len(line), turns.tolist())
    with (folder / "reference.csv").open("w", newline="") as f:
        table = csv.writer(f, lineterminator="\n")
        table.writerow(["station", "blender_frame", "turn", "lap_seconds", "video_seconds"])
        for i in stations:
            number = int(np.argmax(turns == i)) + 1 if i in turns else ""
            table.writerow([i, i + 145, number, round(times[i], 3), round(times[i] + data["videoStart"], 3)])
    print(folder.name, len(stations), "reference views,", len(turns), "turns")
    return turns.tolist()
