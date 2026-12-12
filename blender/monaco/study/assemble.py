"""Build the portable Fairmont review scene from the cropped Blender district."""

import sys
from pathlib import Path
from math import radians
import bpy
from mathutils import Vector as V

here = Path(__file__).resolve().parent
root = here.parent
sys.path.insert(0, str(here))
import district, vehicle, surfaces, planting

work = Path(sys.argv[-2]).resolve()
output = Path(sys.argv[-1]).resolve()
art = root.parents[1] / "godot/art"
scene = bpy.context.scene
scene.name = "Monaco · Fairmont 2024"
scene.frame_start = 1
scene.frame_end = 97
scene.frame_set(49)
district.load_road(root)
district.build(scene, work)
surfaces.build(scene, work, art)
surfaces.edge(scene)
planting.plant(scene)
car = vehicle.build(scene, work, art)
scene.frame_set(49)
collection = district.group(scene, "Lenses   /   Turn 6")


def lens(name, pos, aim, fov, aperture):
    data = bpy.data.cameras.new(name)
    ob = bpy.data.objects.new(name, data)
    collection.objects.link(ob)
    ob.location = V(pos)
    ob.rotation_euler = (V(aim) - V(pos)).to_track_quat("-Z", "Y").to_euler()
    data.angle = radians(fov)
    data.clip_end = 1300
    data.dof.use_dof = True
    data.dof.focus_distance = (V(aim) - V(pos)).length
    data.dof.aperture_fstop = aperture
    return ob


scene.camera = lens(
    "01 · Trackside", (197.847, 100.756, 19.608), (190.206, 98.203, 18.928), 47, 2.25
)
lens("02 · Hotel", (207, 87, 32.9), (184, 118, 20.1), 72, 6.3)
lens("03 · Above the rail", (188.3, 90.9, 27.4), (190.2, 98.21, 18.94), 35, 2.8)
lens("04 · Upper garden", (186, 109.3, 25.7), (194, 98, 21.4), 67, 5.6)
lens("05 · Exit", (197.1, 117.4, 22.5), (200.5, 107.8, 17.95), 52, 4.5)
# Broadcast pan across the bend. Track the animated car, never the other way round.
pan = lens("06 · Hairpin pan", (208.5, 90.3, 36.5), (190.2, 98.21, 18.94), 23.66, 4)
target = bpy.data.objects.new("Pan · focus", None)
collection.objects.link(target)
target.parent = car
target.location = (0, 0.43, 0)
target.empty_display_size = 0.08
constraint = pan.constraints.new("TRACK_TO")
constraint.target = target
constraint.track_axis = "TRACK_NEGATIVE_Z"
constraint.up_axis = "UP_Y"
pan.data.dof.focus_object = target
scene.cycles.device = "CPU"
scene.cycles.samples = 24
scene.cycles.transparent_max_bounces = 20
scene.render.resolution_x = 1600
scene.render.resolution_y = 1000
scene.render.filepath = "//fairmont-"
scene.render.use_motion_blur = False
scene.frame_set(49)
scene.timeline_markers.new("Trackside  ·  0:42", frame=49)
scene.timeline_markers.new("Exit  ·  0:43.5", frame=85)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.265
scene.view_settings.exposure = -0.28
bpy.context.preferences.filepaths.save_version = 0
guide = bpy.data.texts.new("Fairmont · guide")
guide.write((here / "README.md").read_text(encoding="utf-8"))
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True)
