"""Run in Blender. Prove that actual geometry defects trigger the right checks."""

from pathlib import Path
import sys

import bpy
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from inspection import Inspector, Rays
from artwork import attribute
from pitwall import service, trace


def sheet(name, quads):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([p for q in quads for p in q], [], [range(i * 4, i * 4 + 4) for i in range(len(quads))])
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def floor(x):
    return [(x, -2, 0), (x, 2, 0), (x + 1, 2, 0), (x + 1, -2, 0)]


def detections(scene, objects):
    bpy.context.view_layer.update()
    checks = Inspector(scene)
    checks.feet(objects)
    checks.crowds(objects)
    checks.enclosures(objects)
    for obj in objects:
        if "strip_lengths" in obj:
            checks.seams(obj)
    return checks.problems


def check_supports(scene):
    ground = sheet("Ground", [floor(0), floor(1)])
    ground.location = (4, 3, 2)
    ground["support_layer"] = "ground"
    ground["strip_lengths"] = [2]
    post = sheet("Tree", [floor(0)])
    post.location = (4.2, 3, 2)
    post["rest_on"] = "ground"
    post["support_type"] = "roots"
    post.data["footings"] = [0.0, 0.0, 0.0, 1.0, 0.0, 0.0]
    deck = sheet("Stand", [floor(0)])
    deck["enclosure"] = [0.5, 0.0, 0.0, 1.0, 0.0, 0.0, 1.0, 4.0]
    deck.location = (13, 2, 2)
    deck.rotation_euler.z = 0.18
    rail = sheet("Fence", [[(-7, 0, 0), (-7, 0, 1), (7, 0, 1), (7, 0, 0)]])
    rail.location = (13, -2, 0)
    rail["barrier"] = True
    things = [ground, post, deck, rail]
    assert not detections(scene, things)
    # Bury just the middle of a retaining wall, leaving both ends visible.
    bank = sheet("Bank", [floor(i) for i in range(3)])
    bank["support_layer"] = "terrain"
    wall = sheet("Low wall", [[(0.1, 0, 0), (0.1, 0, 1.1), (2.9, 0, 1.1), (2.9, 0, 0)]])
    wall["barrier"] = True
    scene["exposed_barriers"] = True
    assert not detections(scene, [bank, wall])
    for point in list(bank.data.vertices)[4:8]:
        point.co.z += 0.72
    assert len(detections(scene, [bank, wall])["wall exposure"]) == 1
    del scene["exposed_barriers"]
    fans = sheet("Spectators", [[(-0.5, 0, 0), (0.5, 0, 0), (0.5, 0, 1.7), (-0.5, 0, 1.7)]])
    fans["support_type"] = "spectator rows"
    fans.data["footings"] = [0.0, 0.0, 0.0]
    assert not detections(scene, [fans])
    fans.data.vertices[0].co.x = 125
    assert len(detections(scene, [fans])["crowd bounds"]) == 1
    # The two ends of this segment are outside the deck. It crosses the middle.
    rail.location.y = 2
    post.location.z += 0.35
    ground.data.vertices[4].co.x += 0.07
    faults = detections(scene, things)
    assert len(faults["roots"]) == 2 and len(faults["joints"]) == 1, faults
    assert len(faults["barrier clearance"]) == 1, faults
    post.location.z -= 0.95
    assert len(detections(scene, things)["roots"]) == 2
    post.location = (9, 3, 2)
    assert len(detections(scene, things)["roots"]) == 2


def check_pavement(scene):
    ground = sheet("Terrain", [floor(2)])
    ground["support_layer"] = "terrain"
    island = sheet("Service island", [floor(0)])
    island["exposed_surface"] = True
    for x, z, blocked in [(2, 0.1, False), (2, -0.3, True), (2, 0, True), (4, 0.5, True)]:
        island.location = (x, 0, z)
        problems = detections(scene, [island, ground])
        assert ("pavement exposure" in problems) == blocked
    island["skirt_material"] = 0
    assert not detections(scene, [island, ground])

    # The centre of this long runoff panel is clear. Only the near-end
    # sample at y = -4 can see a small raised patch in the terrain.
    strip = [(x, y * 2.5, z) for x, y, z in floor(8)]
    bump = [(x, -4 + y / 5, 0.2) for x, y, _ in floor(8)]
    bank = sheet("Uneven verge", [strip, bump])
    bank["support_layer"] = "terrain"
    for i in range(2):
        panel = sheet("Long runoff", [strip[i:] + strip[:i]])
        panel["exposed_surface"] = True
        panel.location.z = 0.1
        assert len(detections(scene, [panel, bank])["pavement exposure"]) == 1
        panel.location.z = 0.25
        assert not detections(scene, [panel, bank])


def check_verges(scene):
    tree = sheet("Shrub", [floor(0)])
    tree["support_type"] = "plantings"
    road = [V((x, y, 0)) for y in (0, 21) for x in range(6)]
    pit = [V((x, -11, 0)) for x in range(6)]
    for y, safe in [(10, True), (20, False), (-8, False)]:
        tree.location = (2, y, 0)
        bpy.context.view_layer.update()
        checks = Inspector(scene)
        checks.trackside([tree], road, pit)
        assert bool(checks.problems) != safe

    fork = sheet("Service exit", [floor(0)])
    fork.location = (1.5, 10, 0.08)
    fork["pit_fork"] = True
    for x, blocked in [(2.0, True), (4.0, False)]:
        tree.location = (x, 10, 0)
        bpy.context.view_layer.update()
        checks = Inspector(scene)
        checks.trackside([tree, fork], road, pit)
        assert ("pit fork clearance" in checks.problems) == blocked
        assert "trackside clearance" not in checks.problems


def check_rays(scene):
    # The same mesh is instanced with different rotations and nonuniform scales
    # across both positive and negative grid boundaries, with a large background.
    bpy.ops.mesh.primitive_cube_add(size=2, location=(12.3, -13.01, 8))
    cube = bpy.context.object
    cube.scale = (0.95, 1.4, 0.48)
    cube.rotation_euler = (0.2, 0.35, 0.6)
    for p in [(-12, 12.4, 4), (11.65, -13.3, 4)]:
        ob = cube.copy()
        ob.location = p
        ob.scale = (1.7, 0.64, 1.6)
        ob.rotation_euler = (0.44, 0.53, 1.83)
        scene.collection.objects.link(ob)
    bpy.ops.mesh.primitive_plane_add(size=580, location=(0, 0, -1))
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    rays = Rays(scene, graph)
    for target in [V((12.3, -13.01, 8)), V((-12, 12.4, 4)), V((-8.5, -13, 0)), V((11.65, -13.3, 4))]:
        for delta in (V((0, 0, -24)), V((21, 0.76, -19)), V((16, 0, 0)), V((0, 0, 19))):
            eye = target - delta * 0.6
            for distance in (delta.length, 0.41):
                cast = delta.normalized() * distance
                obj, hit, normal = rays.cast(eye, cast)
                yes, q, n, _, reference, _ = scene.ray_cast(graph, eye, cast.normalized(), distance=distance)
                assert (obj is not None) == yes
                if yes:
                    assert obj == reference and (q - hit).length < 0.001, (obj, reference, q, hit)
                    assert normal.dot(n) > 0.999
    checks = Inspector(scene)
    checks.rays = rays
    checks.clear("blocked", V((-12, 12.4, 13)), V((-12, 12.4, 0)), 0)
    assert len(checks.problems["blocked"]) == 1


def check_fixed(scene):
    roof = sheet("roof", [floor(0)])
    roof["support_layer"] = "terrain"
    bpy.context.view_layer.update()
    checks = Inspector(scene)
    checks.rays = Rays(scene, checks.graph)
    basis = [[1, 0, 0], [0, 0, 1], [0, 1, 0]]
    checks.fixed_views([("far", [*basis, [0.5, 20, 0]], 45), ("near", [*basis, [0.5, 3, 0]], 45)])
    key = "fixed view clearance"
    assert checks.counts[key] == 18
    assert len(checks.problems[key]) == 9
    assert all(point[0] == "near" and ob == "roof" for point, ob in checks.problems[key])
    assert not checks.problems["fixed view subject"]
    terrain = checks.feet([roof])
    checks.fixed_views(
        [
            ("normal", [*basis, [0.5, 20, 0]], 45),
            # Centre ray misses the thin roof. The left sample at x=.51 hits it.
            ("off-centre", [*basis, [2.5, 20, 0]], 45),
            ("empty", [*basis, [80, 20, 0]], 45),
            ("buried", [*basis, [0.5, -30, 0]], 45),
        ],
        terrain,
    )
    assert checks.problems["fixed view elevation"] == ["buried"]
    assert checks.problems["fixed view subject"] == ["empty", "buried"]


def check_escape_lane(scene):
    scene["inspect_runoff"] = True
    lane = sheet("Offset escape lane", [floor(0)])
    lane.location = (47,0,3)
    lane["exposed_surface"] = True
    tree = sheet("Plant", [floor(0)])
    tree["support_type"] = "plantings"
    for x,intrudes in ((47.35,True),(48.5,False),(46.7,False)):
        tree.location = (x,.7,-2)
        bpy.context.view_layer.update()
        checks=Inspector(scene)
        checks.trackside([tree,lane],[V((0,0,2))],[])
        assert checks.counts["runoff clearance"] == 1
        assert ("runoff clearance" in checks.problems) == intrudes, checks.problems


def check_deck(scene):
    deck = sheet("bank", [floor(0), floor(1)])
    deck.location = V((4, 1, 3))
    deck.data["clear_above"] = [.5, 0., 0., 1.5, 0., 0.]
    sheet("transom", [floor(5)]).location.z = 4.25
    sheet("base", [floor(4)]).location.z = 2.74
    bpy.context.view_layer.update()
    checks = Inspector(scene)
    checks.rays = Rays(scene, checks.graph)
    checks.deck(deck)
    assert checks.counts["deck clearance"] == 2
    assert checks.problems["deck clearance"] == [[["bank", 1], "transom"]]


def check_lettering(scene):
    # One panel is correctly printed. Its reflected instance reads backwards.
    panel = sheet("paint", [floor(0)[::-1]])
    attribute(panel, [(0, 1), (1, 1), (1, 0), (0, 0)], "Boards", uv=True)
    checks = Inspector(scene)
    for scale, count in [(1, 0), (-1, 2)]:
        panel.scale.x = scale
        bpy.context.view_layer.update()
        checks.ground_graphics(panel)
        assert len(checks.problems["ground lettering"]) == count
    panel.rotation_euler.x = 1.570796
    bpy.context.view_layer.update()
    checks.ground_graphics(panel)
    assert checks.counts["ground lettering"] == 4


def check_pit_wall(scene):
    # A gap between two wall ends must remain open. Kerbs and the deck of a
    # grade-separated crossing have no vertical divider at chassis height.
    def panel(a, b, height):
        return [(a, 4, 0), (a, 4, height), (b, 4, height), (b, 4, 0)]

    sheet("walls", [panel(2.5, 12, 1), panel(12, 24, .12), panel(24, 39.5, 1)])
    bpy.context.view_layer.update()
    rays = Rays(scene, bpy.context.evaluated_depsgraph_get())
    road = [[i, 1.42, 0] for i in range(42)]
    walls = trace({"path": road, "pit": [[i, 0, -8] for i in range(42)]}, rays)
    assert len(walls) == 2 and all(len(w) == 2 for w in walls)
    for segment, expected in zip(walls, [(2.5, 12), (24, 39.5)]):
        for (x, z), end in zip(segment, expected):
            assert abs(x - end) < .03 and z == -4, walls
    assert not trace({"path": road, "pit": [[i, -6, -8] for i in range(42)]}, rays)
    assert not trace({"path": road, "pit": []}, rays)


def check_service_apron(scene):
    pit = [V((i, 0, 0)) for i in range(36)]
    data = dict(pit=pit, service_bounds=[5, 30], box_distance=5, service_offsets=[5])
    layout = service("fixture", data)
    ground = sheet("apron", [[(0, 0, 0), (0, -7, 0), (36, -7, 0), (36, 0, 0)]])

    def inspect():
        bpy.context.view_layer.update()
        checks = Inspector(scene)
        checks.rays = Rays(scene, checks.graph)
        checks.service_apron(pit, layout, 0)
        return checks

    good = inspect()
    assert not good.problems and good.counts["service surface"] == 101
    assert good.counts["service clearance"] == 606
    # A thin hose occupies only a quarter station and only the lower body.
    sheet("hose", [[(13.2, -5.8, .4), (13.2, -5.8, .6), (13.3, -5.8, .6), (13.3, -5.8, .4)]])
    assert inspect().problems["service clearance"] == [[[13.25, .52], "hose"]]
    ground.location.z = -.2
    assert len(inspect().problems["service surface"]) == 101
    try:
        service("fixture", dict(data, service_bounds=[5, 32]))
    except ValueError:
        return
    raise AssertionError("Invalid last tangent accepted")


def check_joins(scene):
    path = [V((i, 0, 0)) for i in range(35)]
    pit = [V((i, 0.44, 0)) for i in range(10, 24)]
    good = Inspector(scene)
    good.joins(path, pit)
    assert not good.problems
    bad = Inspector(scene)
    bad.joins(path, pit[::-1])
    assert len(bad.problems["pit merges"]) == 2
    pit[0].y = 5
    other = Inspector(scene)
    other.joins(path, pit)
    assert len(other.problems["pit merges"]) == 1


if __name__ == "__main__":
    for case in (
        check_supports, check_rays, check_joins, check_fixed, check_pit_wall,
        check_lettering, check_pavement, check_verges, check_deck, check_escape_lane,
        check_service_apron,
    ):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        case(bpy.context.scene)
        print("OK", case.__name__)
