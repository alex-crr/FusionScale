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

    def test_corrupt_json_falls_back_to_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "config.json")
            with open(p, "w", encoding="utf-8") as f:
                f.write("{corrupt")
            with patch.object(config, "_CONFIG_PATH", p):
                self.assertEqual(config.load(), config._DEFAULTS)
                self.assertFalse(config.is_calibrated())

    def test_is_calibrated_rejects_invalid_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "config.json")
            with patch.object(config, "_CONFIG_PATH", p):
                for bad in (0, 0.0, -10.0, float("inf"), float("nan"), True, "50"):
                    config.save({"px_per_cm": bad, "reference_length_mm": 50.0})
                    self.assertFalse(config.is_calibrated(), repr(bad))

    def test_parse_positive_mm(self):
        self.assertAlmostEqual(config.parse_positive_mm("50"), 50.0)
        self.assertAlmostEqual(config.parse_positive_mm(" 50.5 "), 50.5)
        for bad in ("0", "-5", "inf", "-inf", "nan", "abc", "", None):
            self.assertIsNone(config.parse_positive_mm(bad), repr(bad))


if __name__ == "__main__":
    unittest.main()
