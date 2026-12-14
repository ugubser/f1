"""Register a filmed lap against a road survey. Input coordinates are local metres."""

import csv
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree


def service_road(positions, line, *, pin_ends=False):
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
    if pin_ends:
        # A one-sided smoothing kernel cuts into a steep road at the
        # attachment. Ease the missing height back over the first 9 m.
        t = np.linspace(0, 1, min(10, len(pit) // 2))
        for k, step in ((0, 1), (-1, -1)):
            ids = k + step * np.arange(len(t))
            heights[ids] += (line[nearest[k], 2] - heights[k]) * (1 - t) ** 2
    # An offset of 8 mm prevents coplanar pavement at entry and exit.
    return np.c_[pit, heights + 0.008].round(4).tolist()


def match_merges(line, lane, selected, *, inner, outer):
    """Blend only the shared pit pavement into the racing surface.

    Project onto the local tangent to avoid one-metre height steps along a
    shallow diagonal. The unselected route can run next to the race track
    at an independent height, even where the two lanes pass close together.
    """
    if not 0 <= inner < outer:
        raise ValueError("Expected increasing merge radii")
    out = np.array(lane, dtype=float, copy=True)
    delta = out[selected, :2].copy()
    _, closest = cKDTree(line[:, :2]).query(delta)
    tangent = (line[(closest + 4) % len(line), :2] - line[closest - 4, :2]) / 8
    length2 = np.sum(tangent**2, axis=1)
    if np.any(length2 < 1e-10):
        raise ValueError("Collapsed tangent at pit merge")
    delta -= line[closest, :2]
    along = np.sum(delta * tangent, axis=1) / length2
    shared = np.interp(closest + along, np.arange(len(line)), line[:, 2], period=len(line))
    distance = np.linalg.norm(delta - along[:, None] * tangent, axis=1)
    mix = np.clip((outer - distance) / (outer - inner), 0, 1)
    # Recess the secondary mesh by 11 mm where the two strips overlap.
    out[selected, 2] += (shared - 0.011 - out[selected, 2]) * mix**2 * (3 - 2 * mix)
    return out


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
    labels = data.get("turnLabels", range(1, len(turns) + 1))
    if "turnLabels" in data and (len(set(labels)) != len(labels) or len(set(turns)) != len(turns)):
        raise ValueError("Each local turn must have its own name and station")
    by_station = dict(zip(turns, labels, strict=True))
    stations = inspection_points(len(line), turns.tolist())
    with (folder / "reference.csv").open("w", newline="") as f:
        table = csv.writer(f, lineterminator="\n")
        table.writerow(["station", "blender_frame", "turn", "lap_seconds", "video_seconds"])
        for i in stations:
            number = by_station.get(i, "")
            table.writerow([i, i + 145, number, round(times[i], 3), round(times[i] + data["videoStart"], 3)])
    print(folder.name, len(stations), "reference views,", len(turns), "turns")
    return turns.tolist()


def second_survey(line, alternate, corners):
    """Measure a second driving line without moving its samples to the original one.

    The signed separation in the local right direction controls the width of the
    pavement. Each line keeps its own station indices, cameras and turn marks.
    Both charts must describe the same route, in the same coordinate frame.
    """
    line = np.asarray(line, dtype=float)
    xy = np.asarray(alternate["path"], dtype=float)[:, :2]
    if min(len(xy), len(line)) < 20 or not np.isfinite(xy).all():
        raise ValueError("Missing second survey")
    xy = gaussian_filter1d(xy, 2.4, axis=0, mode="wrap")
    delta = np.roll(line, -6, axis=0) - np.roll(line, 6, axis=0)
    right = np.column_stack((-delta[:, 1], delta[:, 0]))
    right /= np.linalg.norm(right, axis=1)[:, None]
    distance, stations = cKDTree(xy).query(line[:, :2])
    reverse, _ = cKDTree(line[:, :2]).query(xy)
    passage = np.unwrap(np.r_[stations, stations[0]], period=len(xy))
    if (
        max(distance.max(), reverse.max()) > 12
        or abs(passage[-1] - passage[0] - len(xy)) > 1
        or np.diff(passage).min() < -3
        or np.diff(passage).max() > 14
    ):
        raise ValueError("The second survey is not aligned with the main circuit")
    offset = ((xy[stations] - line[:, :2]) * right).sum(axis=1)
    return dict(
        session=alternate["session"],
        path=xy.round(4).tolist(),
        lateral=offset.round(4).tolist(),
        turns=stations[corners].tolist(),
    )
