from __future__ import annotations

import math
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import adsk.core

# Width of the calibration view extents in cm — must match scale_command.py
CALIBRATION_EXTENTS_WIDTH = 15.0


def _require_positive_finite(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be a positive finite number")
    return float(value)


def compute_px_per_cm(
    viewport_width_px: int,
    reference_length_mm: float,
    measured_mm: float,
) -> float:
    """Compute real screen pixels-per-cm from calibration data."""
    w = _require_positive_finite(viewport_width_px, "viewport_width_px")
    ref_mm = _require_positive_finite(reference_length_mm, "reference_length_mm")
    meas_mm = _require_positive_finite(measured_mm, "measured_mm")

    ref_line_cm = ref_mm / 10.0
    line_pixels = ref_line_cm * (w / CALIBRATION_EXTENTS_WIDTH)
    measured_cm = meas_mm / 10.0
    return line_pixels / measured_cm


def apply_1to1_scale(viewport: adsk.core.Viewport, px_per_cm: float):
    """Set the camera so that geometry appears at 1:1 on the physical screen."""
    import adsk.core

    density = _require_positive_finite(px_per_cm, "px_per_cm")
    visible_width_cm = viewport.width / density
    visible_height_cm = viewport.height / density

    cam = viewport.camera
    cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
    cam.isSmoothTransition = False
    cam.setExtents(visible_width_cm, visible_height_cm)
    viewport.camera = cam
    viewport.refresh()
