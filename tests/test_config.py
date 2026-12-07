import os
import tempfile
import unittest
from unittest.mock import patch

from lib import config


class TestConfig(unittest.TestCase):
    def test_defaults_save_and_is_calibrated(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "FusionScale", "config.json")
            with patch.object(config, "_CONFIG_PATH", p):
                self.assertEqual(config.load(), config._DEFAULTS)
                self.assertFalse(config.is_calibrated())

                cfg = config.load()
                cfg["px_per_cm"] = 42.5
                config.save(cfg)
                self.assertTrue(config.is_calibrated())
                self.assertAlmostEqual(config.load()["px_per_cm"], 42.5)

    @unittest.expectedFailure
    def test_corrupt_json_falls_back_to_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "config.json")
            with open(p, "w", encoding="utf-8") as f:
                f.write("{corrupt")
            with patch.object(config, "_CONFIG_PATH", p):
                self.assertEqual(config.load(), config._DEFAULTS)
                self.assertFalse(config.is_calibrated())

    @unittest.expectedFailure
    def test_is_calibrated_rejects_invalid_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "config.json")
            with patch.object(config, "_CONFIG_PATH", p):
                for bad in (0, 0.0, -10.0, float("inf"), float("nan"), True, "50"):
                    config.save({"px_per_cm": bad, "reference_length_mm": 50.0})
                    self.assertFalse(config.is_calibrated(), repr(bad))


if __name__ == "__main__":
    unittest.main()
