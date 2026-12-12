"""Verify a cold open of Fairmont.blend. Optionally compare against the temporary take."""

from pathlib import Path
import json
import math
import sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V

scene = bpy.context.scene
assert not bpy.data.libraries
assert not [
    im.name
    for im in bpy.data.images
    if im.source == "FILE" and im.filepath and not im.packed_file
]
assert scene.frame_current == 49 and scene.frame_start == 1 and scene.frame_end == 97
assert scene.render.fps == 24 and scene.camera.name.startswith("01")
cameras = {int(o.name[:2]): o for o in scene.objects if o.type == "CAMERA"}
assert set(cameras) == set(range(1, 7))
car = scene.objects["Leclerc · session 9523"]
roads = [o for o in scene.objects if o.name.startswith("Boulevard")]
assert roads and all(o.matrix_world.is_identity for o in roads)
wheels = [o for o in scene.objects if o.name.endswith(" · wheel")]
assert len(wheels) == 4 and len([o for o in scene.objects if o.type == "LATTICE"]) == 4
assert all(o.data.materials[0] and len(o.data.polygons) > 500 for o in wheels)
assert (car.location - V((190.1819, 98.20943, 18.47868))).length < 0.005
ref = json.loads(Path(sys.argv[-1]).read_text()) if "--" in sys.argv else None
if ref:
    assert len(ref) == 97
previous = {}
max_steer = 0
for i in range(97):
    scene.frame_set(i + 1)
    if ref:
        for axis, (x, y, z) in enumerate(ref[i]):
            actual = car.matrix_world.col[axis].to_3d()
            assert (actual - V((x, -z, y))).length < 0.0001, (i, axis)
    aim = car.matrix_world @ V((0, 0.43, 0))
    frame = world_to_camera_view(scene, cameras[6], aim)
    assert frame.z > 0 and abs(frame.x - 0.5) < 0.005 and abs(frame.y - 0.5) < 0.005, (
        i,
        frame,
    )
    for w in wheels:
        assert w.parent.parent == car
        upright = w.parent
        hub = upright.matrix_world.translation
        down = -car.matrix_world.col[1].to_3d()
        hits = [o.ray_cast(hub, down, distance=0.36) for o in roads]
        assert any(
            ok and abs((hub - p).length - 0.348) < 0.001 for ok, p, *_ in hits
        ), (
            i,
            w.name,
        )
        steer = abs(upright.rotation_euler.y)
        assert steer < math.radians(50)
        if w.name.startswith("Rear"):
            assert steer < 0.0001
        max_steer = max(steer, max_steer)
        spin = w.rotation_euler.z
        if i:
            assert spin < previous[w.name], (w.name, i)
        previous[w.name] = spin
assert max_steer > math.radians(10)
print(
    "Validated all 97 poses, wheel motion, camera tracking and packed textures. Peak estimated steering",
    round(math.degrees(max_steer), 1),
)
