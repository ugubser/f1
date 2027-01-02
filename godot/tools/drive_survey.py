"""Read the same course, pit overrides and survey variant as the native client."""

import numpy as np
from drive_data import ART, read, require


class GeometryIssue(ValueError):
    """Locations to highlight when a draft fails its road checks."""

    def __init__(self, message, stations):
        super().__init__(message)
        self.stations = stations


def wall_ranges(shifted):
    """Inclusive review intervals, separated by side even on parallel walls."""
    ranges = []
    for i, side in sorted(shifted, key=lambda pair: (pair[1], pair[0])):
        if ranges and ranges[-1][2] == side and ranges[-1][1] + 1 == i:
            ranges[-1][1] = i
        else:
            ranges.append([i, i, side])
    return ranges


def deck_edges(faces, count):
    """Follow only contiguous *closed* strips. Pit and apron triangles follow."""
    size = count * 2
    left = right = None
    bands = 0
    for offset in range(0, len(faces) - size + 1, size):
        a, b = faces[offset : offset + size : 2], faces[offset + 1 : offset + size : 2]
        if right is not None and not np.allclose(right, a[:, 0], rtol=0, atol=0.001):
            break
        if not np.allclose(np.roll(a[:, 0], -1, axis=0), b[:, 2], rtol=0, atol=0.001):
            break
        require(
            np.allclose(a[:, [0, 2]], b[:, :2], rtol=0, atol=0.001)
            and np.allclose(np.roll(a[:, 1], -1, axis=0), a[:, 2], rtol=0, atol=0.001),
            "Broken deck seam",
        )
        if left is None:
            left = a[:, 0]
        bands += 1
        right = a[:, 1]
    require(bands > 0, "Road triangles do not follow the survey")
    return bands, np.stack((left, right), axis=1)


def nearest(line, point):
    distances = np.linalg.norm(line - point, axis=1)
    index = int(distances.argmin())
    return index, float(distances[index])


def sideways(line, point):
    i, _ = nearest(line, point)
    direction = line[(i + 3) % len(line)] - line[i - 3]
    return np.dot(point - line[i], [-direction[2], 0, direction[0]]) / np.linalg.norm(
        direction
    )


def pit_metrics(path, pit, garage):
    """Match pit_path.gd. The limiter uses 3D distance, the stripe uses a plane."""
    entry, start_error = nearest(path, pit[0])
    exit_at, end_error = nearest(path, pit[-1])
    require(entry > exit_at, "Pit lane does not span the timing line")
    travel = np.linalg.norm(np.diff(pit, axis=0), axis=1).cumsum()
    plane = (pit - path[0]) @ (path[3] - path[-3])
    crossings = np.flatnonzero((plane[:-1] < 0) & (plane[1:] >= 0))
    require(len(crossings) == 1, "Pit timing stripe missing or ambiguous")
    i = int(crossings[0])
    stripe = i - plane[i] / (plane[i + 1] - plane[i])
    start, end = garage["service_bounds"]
    require(
        0 <= start < end < len(pit)
        and garage["garage_side"] in (-1, 1)
        and garage["box_distance"] > 0
        and garage["pit_walls"],
        "Incomplete pit apron",
    )
    return {
        "join_error_m": [round(start_error, 4), round(end_error, 4)],
        "pit_in": entry,
        "pit_out": exit_at,
        "pit_side": int(np.sign(sideways(path, pit[60]))),
        "exit_side": int(np.sign(sideways(path, pit[-40]))),
        "service_offset": garage["garage_side"] * garage["box_distance"],
        "service_bounds": [start, end],
        "length_m": round(float(travel[-1]), 3),
        "stripe_index": round(float(stripe), 3),
        "stripe_m": round(float(np.interp(stripe, np.arange(1, len(pit)), travel)), 3),
    }


def corners(line, landmarks):
    indices = [i for i, _ in landmarks]
    require(
        indices
        and indices == sorted(set(indices))
        and 0 <= indices[0] < indices[-1] < len(line),
        "Missing or unordered corner landmarks",
    )
    result = []
    for k, (i, label) in enumerate(landmarks):
        # Limit the chord length on paired chicanes. Preserve a weak signal
        # as unresolved rather than guessing from the previous turn.
        gap = min(
            (i - indices[k - 1]) % len(line),
            (indices[(k + 1) % len(indices)] - i) % len(line),
        )
        radius = min(22, round(0.46 * gap))
        a, b, c = line[[i - radius, i, (i + radius) % len(line)]][:, [0, 2]]
        u, v = b - a, c - b
        angle = np.degrees(np.arctan2(u[0] * v[1] - u[1] * v[0], u @ v))
        side = int(np.sign(angle)) if abs(angle) >= 1 else None
        result.append([i, side, label.removeprefix("T"), None])
    return result


class Survey:
    def __init__(self, name, row):
        self.name = name
        self.session = row["session"]
        self.slug = row["slug"]
        self.folder = ART / self.slug
        directory = ART if self.slug == "monaco" else self.folder
        data = read(directory / (self.slug + ".json"))
        variant = data.pop("variants", {}).get(str(self.session))
        if variant:
            data.update(variant)
        # The replay path is at camera height. Pit samples already lie on the deck.
        self.line = np.asarray(data["path"]) - [0, 1.42, 0]
        self.turns = corners(self.line, data["landmarks"])
        self.lane = np.asarray(data["pit"]).reshape((-1, 3))
        self.pit = None
        self.edges = None
        self.widths = None
        bands = 0
        if data["pit"]:
            self.pit = pit_metrics(self.line, self.lane, read(self.folder / "pit.json"))
            # Monaco has a bespoke pit-first bake. A second survey must
            # never assume the first survey's vertex order or timing stripe.
            if self.slug != "monaco" and not variant:
                bands, self.edges = deck_edges(
                    np.asarray(read(directory / "road.json")), len(self.line)
                )
                delta = (self.edges - self.line[:, None])[:, :, [0, 2]]
                self.widths = np.linalg.norm(delta, axis=2)
                tangent = np.roll(self.line, -3, axis=0) - np.roll(self.line, 3, axis=0)
                signed = (
                    tangent[:, 0, None] * delta[:, :, 1]
                    - tangent[:, 2, None] * delta[:, :, 0]
                )
                require(
                    np.all(signed[:, 0] < 0)
                    and np.all(signed[:, 1] > 0)
                    and self.widths.min() > 1.35,
                    "Survey leaves the painted road",
                )
        self.shape = {
            "stations": len(self.line),
            "pit": len(data["pit"]),
            "banking": len(data.get("banking", [])),
            "strips": bands,
        }
        self.grid = (
            nearest(self.line[:, [0, 2]], read(self.folder / "grid.json")["center"])
            if not variant
            else None
        )

    def check_limits(self, limits):
        walls = np.asarray(limits["walls_mm"]) * 0.001
        require(
            walls.shape == self.widths.shape and np.all(np.isfinite(walls)),
            "Wrong wall count",
        )
        widths = self.widths.copy()
        for station, side, mm in limits.get("paint_caps", []):
            require(
                0 <= station < len(widths) and side in (-1, 1)
                and 1350 < mm < 1000 * widths[station, int(side > 0)],
                "Invalid inset paint line",
            )
            widths[station, int(side > 0)] = mm / 1000
        available = walls - widths
        if available.min() <= 0:
            station = int(available.min(axis=1).argmin())
            raise GeometryIssue(f"Wall inside the road at {station}", [station])
        require(limits["kerbs"], "No kerbs")
        crossings = []
        for a, b, side, width in limits["kerbs"]:
            require(
                type(a) is int
                and type(b) is int
                and 0 <= a < b <= len(self.line)
                and side in (-1, 1)
                and np.isfinite(width)
                and width > 0,
                "Invalid kerb",
            )
            i = np.arange(a, b)
            taper = np.minimum(1, np.minimum(i - a + 1, b - i + 1) * 0.23)
            if np.any(available[a:b, int(side > 0)] <= width * taper):
                crossings.append(a)
        if crossings:
            label = ", ".join(map(str, crossings))
            raise GeometryIssue("Kerb and wall overlap at strips " + label, crossings)
        return round(float(available.min()), 3)

    def compare(self, profile):
        require(profile["study"] == self.name, "Blender study does not match session")
        deviation = np.linalg.norm(self.edges - profile["edges"], axis=2)
        error = float(deviation.max())
        if not error < 0.01:
            station, side = np.unravel_index(deviation.argmax(), deviation.shape)
            edge = "right" if side else "left"
            raise GeometryIssue(
                f"Installed deck differs from Blender by {error:.3f} m at {station} ({edge})",
                [int(station)],
            )
        limits = {
            "walls_mm": profile["walls_mm"],
            "kerbs": profile["kerbs"],
            "led_banks": profile.get("led_banks", []),
        }
        if profile.get("paint_caps"):
            limits["paint_caps"] = profile["paint_caps"]
        result = {
            "deck_error_mm": round(error * 1000, 3),
            "kerbs": len(limits["kerbs"]),
            "wall_clearance_m": self.check_limits(limits),
            "shifted_walls": len(profile["shifted"]),
            "wall_ranges": wall_ranges(profile["shifted"]),
            "night": profile["night"],
        }
        return limits, result
