"""Render review stills or a 24 fps tracking take from the standalone blend."""

from pathlib import Path
import sys
import bpy

scene = bpy.context.scene
dest = Path(sys.argv[-2]).resolve()
dest.mkdir(exist_ok=True, parents=True)
mode = sys.argv[-1]
assert mode in ["stills", "clip"]
cameras = {int(o.name[:2]): o for o in scene.objects if o.type == "CAMERA"}
scene.cycles.device = "CPU"
scene.render.image_settings.file_format = "PNG"
scene.render.use_persistent_data = True
if mode == "clip":
    scene.camera = cameras[6]
    scene.render.resolution_x = 960
    scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.36
    scene.cycles.samples = 5
    scene.cycles.use_denoising = True
    scene.render.filepath = str(dest / "clip") + "/"
    scene.frame_end = 96
    bpy.ops.render.render(animation=True)
else:
    scene.cycles.samples = 16
    scene.render.resolution_x = 1440
    scene.render.resolution_y = 900
    for i, title in enumerate(["trackside", "hotel", "overhead", "garden", "exit"], 1):
        scene.frame_set(85 if i == 5 else 49)
        scene.camera = cameras[i]
        scene.render.filepath = str(dest / (title + ".png"))
        bpy.ops.render.render(write_still=True)
