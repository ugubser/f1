"""Bake nine intersecting slices of the Fairmont tree for native instancing."""

from pathlib import Path
import sys
import bpy
from mathutils import Vector
import numpy as np

source = bpy.data.objects["island_tree_01"]
scene = bpy.data.scenes.new("Canopy")
bpy.context.window.scene = scene
tree = bpy.data.objects.new("Canopy", source.data)
scene.collection.objects.link(tree)
cam = bpy.data.objects.new("Slice", bpy.data.cameras.new("Orthographic"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = "ORTHO"
cam.data.ortho_scale = 5.4
scene.world = bpy.data.worlds.new("Dome")
scene.world.color = (1.3, 1.3, 1.3)
scene.render.engine = "CYCLES"
scene.render.film_transparent = True
scene.cycles.samples = 6
scene.cycles.max_bounces = 1
scene.cycles.transparent_max_bounces = 16
scene.cycles.use_denoising = True
scene.view_settings.view_transform = "Standard"
n = 512
scene.render.resolution_x = scene.render.resolution_y = n
scene.render.resolution_percentage = 100
out = Path(sys.argv[-1])
pixels = np.zeros((3 * n, 3 * n, 4), dtype=np.float32)
for axis, direction in enumerate(((0, -1, 0), (1, 0, 0), (0, 0, 1))):
    vec = Vector(direction)
    cam.location = Vector((0, 0, 2.5)) + vec * 6
    cam.rotation_euler = (
        (-vec).to_track_quat("-Z", "Y").to_euler() if axis != 2 else (0, 0, 0)
    )
    for layer in range(3):
        cam.data.clip_start = 3.3 + layer * 1.8
        cam.data.clip_end = cam.data.clip_start + 1.8
        scene.render.filepath = str(out / "slice.png")
        bpy.ops.render.render(write_still=True, scene=scene.name)
        image = bpy.data.images.load(scene.render.filepath)
        block = np.empty(n * n * 4, dtype=np.float32)
        image.pixels.foreach_get(block)
        pixels[axis * n : (axis + 1) * n, layer * n : (layer + 1) * n, :] = (
            block.reshape(n, n, 4)
        )
        bpy.data.images.remove(image)
atlas = bpy.data.images.new("Tree", width=n * 3, height=n * 3, alpha=True)
atlas.pixels.foreach_set(pixels.ravel())
atlas.filepath_raw = str(
    Path(__file__).resolve().parents[1] / "art/fairmont/canopy.png"
)
atlas.file_format = "PNG"
atlas.save()
