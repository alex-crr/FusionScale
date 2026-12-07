import importlib
import sys
import types
import unittest
from unittest.mock import MagicMock, patch


def _make_adsk_stub():
    adsk = types.ModuleType("adsk")
    core = types.ModuleType("adsk.core")

    class CameraTypes:
        OrthographicCameraType = 1

    class Viewport:
        pass

    core.CameraTypes = CameraTypes
    core.Viewport = Viewport
    adsk.core = core
    return {"adsk": adsk, "adsk.core": core}


class TestCamera(unittest.TestCase):
    def test_compute_px_per_cm_and_apply_with_stub(self):
        stub = _make_adsk_stub()
        with patch.dict(sys.modules, stub):
            sys.modules.pop("lib.camera", None)
            camera = importlib.import_module("lib.camera")

            px = camera.compute_px_per_cm(1500, 50.0, 50.0)
            self.assertAlmostEqual(px, 100.0)

            cam = MagicMock()
            vp = MagicMock(width=1500, height=1000, camera=cam)
            camera.apply_1to1_scale(vp, 100.0)
            self.assertEqual(cam.cameraType, 1)
            self.assertFalse(cam.isSmoothTransition)
            cam.setExtents.assert_called_once_with(15.0, 10.0)
            vp.refresh.assert_called_once()

    def test_import_camera_without_adsk(self):
        with patch.dict(sys.modules, {"adsk": None, "adsk.core": None}):
            sys.modules.pop("lib.camera", None)
            camera = importlib.import_module("lib.camera")
            self.assertAlmostEqual(camera.compute_px_per_cm(1500, 50.0, 50.0), 100.0)

    def test_compute_px_per_cm_rejects_invalid_inputs(self):
        sys.modules.pop("lib.camera", None)
        camera = importlib.import_module("lib.camera")
        for args in [
            (0, 50.0, 50.0),
            (1500, 50.0, 0.0),
            (1500, 50.0, float("inf")),
            (1500, 50.0, float("nan")),
        ]:
            with self.assertRaises(ValueError):
                camera.compute_px_per_cm(*args)


if __name__ == "__main__":
    unittest.main()
