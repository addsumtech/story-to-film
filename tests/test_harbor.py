"""Headless shot regression. Run with the same Python environment as spatial.py."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "story-to-film"


@unittest.skipUnless(importlib.util.find_spec("bpy"), "requires the optional Blender module")
class HarborShot(unittest.TestCase):
    def test_fixed_landmarks_clear_gate_and_ground(self):
        import bpy
        import numpy as np
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree

        if not bpy.app.background:
            self.skipTest("run from headless Python, outside an interactive Blender session")
        spec = importlib.util.spec_from_file_location("harbor", SKILL / "assets/spatial/harbor.py")
        harbor = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(harbor)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "shot.blend"
            harbor.main(path)
            bpy.ops.wm.open_mainfile(filepath=str(path.resolve()), load_ui=False, use_scripts=False)
            self.check_shot(bpy, np, Vector, BVHTree)

    def check_shot(self, bpy, np, Vector, BVHTree):
        scene = bpy.context.scene
        graph = bpy.context.evaluated_depsgraph_get()
        objects = scene.objects
        ground = BVHTree.FromObject(objects["Aeolian dunes"], graph)
        gate = BVHTree.FromObject(objects["Strata • vaulted gate"], graph)
        camera = scene.camera
        # Same action, three viewpoints. A lens change on the same tripod isn't coverage.
        scene.frame_set(scene.frame_start + 27)
        views = [camera, objects["SailCam"], objects["RunnerCam"]]
        self.assertEqual(len({tuple(cam.matrix_world.translation) for cam in views}), 3)
        for cam, anchor in zip(views[1:], [(0, 0, 1.9), (1.2, .05, .19)]):
            point = objects["Skiff"].matrix_world @ Vector(anchor)
            eye = cam.matrix_world.inverted() @ point
            self.assertLess(eye.z, -cam.data.clip_start)
            self.assertLess(max(abs(eye.x), abs(eye.y)), .01)
        projection = camera.calc_matrix_camera(
            graph, x=scene.render.resolution_x, y=scene.render.resolution_y
        )
        towers = [objects["Near"], objects["Far"]]
        anchors = [ob.matrix_world.copy() for ob in towers]
        hull = {
            obj.name: np.array([(*v.co, 1) for v in obj.data.vertices]).T
            for obj in bpy.data.collections["03 • Windrunner"].objects
            if obj.type == "MESH"
        }
        gaps, boat_crossing, camera_crossing = [], [], []
        for frame in range(scene.frame_start, scene.frame_end + 1):
            with self.subTest(frame=frame):
                scene.frame_set(frame)
                origin = camera.matrix_world.translation
                body = objects["Skiff"].matrix_world.translation
                mast = objects["Gimbal"].matrix_world @ Vector((0, 0.26, 3.95))
                for point in (body, mast):
                    ray = point - origin
                    self.assertIsNone(gate.ray_cast(origin, ray.normalized(), ray.length)[0])
                if body.y >= 0:
                    boat_crossing.append(frame)
                if origin.y >= 0:
                    camera_crossing.append(frame)

                # Track the projected tower origins; moving the towers would fake the reveal.
                matrix = np.array(projection @ camera.matrix_world.inverted())
                self.assertEqual(anchors, [obj.matrix_world for obj in towers])
                marks = matrix @ np.array([(*m.translation, 1) for m in anchors]).T
                gaps.append(float(np.diff(marks[0] / marks[3])[0]) / 2)

                world = np.concatenate(
                    [np.array(objects[name].matrix_world) @ xyz for name, xyz in hull.items()], axis=1
                )
                clip = matrix @ world
                self.assertTrue((clip[3] > 0).all())
                self.assertLess(float(np.abs(clip[:2] / clip[3]).max()), 1)
                for x, y, z, _ in world[:, world[2] < body.z + 0.25].T:
                    surface = ground.ray_cast((x, y, 12), (0, 0, -1))[0]
                    self.assertIsNotNone(surface)
                    self.assertGreater(z, surface.z)
        self.assertLess(boat_crossing[0], camera_crossing[0])
        self.assertLess(abs(gaps[0]), 0.001)
        self.assertGreater(gaps[-1], 0.09)


if __name__ == "__main__":
    unittest.main()
