"""Render selected frames. Set percentage, samples and frame numbers after --."""

import bpy
import sys
from pathlib import Path

scale, samples, *frames = map(int, sys.argv[sys.argv.index("--") + 1 :])
s = bpy.context.scene
s.render.resolution_percentage = scale
s.cycles.samples = samples
s.render.use_persistent_data = True
for i in frames:
    s.frame_set(i)
    print("Review", i, s.camera.name, flush=True)
    s.render.filepath = str(Path(bpy.data.filepath).parent / f"view-{i:04d}.png")
    bpy.ops.render.render(write_still=True)
