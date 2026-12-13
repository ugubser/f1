"""Check the finished file in a fresh Blender process, including the camera path."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from clearance import constrained  # noqa: E402

s = bpy.context.scene
g = bpy.context.evaluated_depsgraph_get()
for number, frame in enumerate([1, 25, 49, 73, 97, 121, 145], 1):
    s.frame_set(frame)
    assert s.camera.name.startswith(f"{number:02}"), (frame, s.camera.name)
s.frame_set(s.frame_end)
assert s.camera.name.startswith("07")
s.frame_set(145)
cam = s.camera
assert cam.name.startswith("07")
assert len([m for m in s.timeline_markers if m.camera]) == 7
assert not [i for i in bpy.data.images if i.source == "FILE" and not i.packed_file and i.filepath]
curves = {fc.array_index: fc for fc in cam.animation_data.action.fcurves if fc.data_path == "location"}


def pos(f):
    return Vector([curves[k].evaluate(f) for k in range(3)])


problems = {}
divider = s.get("divider")
width = s.get("passing_width", 3.2)
count = s.frame_end - 144
for i in range(145, s.frame_end + 1):
    p = pos(i)
    direction = pos(i + 1) - p
    assert 0.7 < direction.length < 1.2, (i, direction)
    right = direction.cross(Vector((0, 0, 1))).normalized()
    for r in (-width, 0, width):
        q = p + right * constrained(divider, count, i - 145, r)
        hit, loc, n, idx, ob, mat = s.ray_cast(g, q, Vector((0, 0, -1)), distance=1.85)
        if not hit or (q - loc).length < 1.26:
            problems.setdefault("road " + (ob.name if hit else "void"), []).append(i - 145)
        hit, loc, n, idx, ob, mat = s.ray_cast(g, q, direction.normalized(), distance=1.19)
        if hit:
            problems.setdefault("blocked " + ob.name, []).append(i - 145)
        hit, loc, n, idx, ob, mat = s.ray_cast(g, q, Vector((0, 0, 1)), distance=1.5)
        if hit:
            problems.setdefault("low " + ob.name, []).append(i - 145)
# Include the service road and the choke points at its two merges.
raw = list(s["pit_line"])
lane = [Vector((x, -z, y)) for x, y, z in zip(raw[::3], raw[1::3], raw[2::3])]
for i, (a, b) in enumerate(zip(lane, lane[1:])):
    u = (b - a).normalized()
    side = u.cross(Vector((0, 0, 1))).normalized()
    for r in (-1.1, 0, 1.1):
        q = a + side*r + Vector((0, 0, 1.2))
        hit, loc, _, _, ob, _ = s.ray_cast(g, q, Vector((0, 0, -1)), distance=1.6)
        if not hit or (q - loc).length < 0.98:
            problems.setdefault("pit road " + (ob.name if hit else "void"), []).append(i)
        hit, loc, _, _, ob, _ = s.ray_cast(g, q, u, distance=1.1)
        if hit:
            problems.setdefault("pit blocked " + ob.name, []).append(i)
for kind, frames in problems.items():
    print(kind, len(frames), sorted(set(frames))[:25])
print(
    "Inspected",
    s.frame_end - 144,
    "positions",
    len(s.objects),
    "objects",
    sum(len(m.polygons) for m in bpy.data.meshes),
    "faces",
)
assert not problems
