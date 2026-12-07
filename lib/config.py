import json
import math
import os

# Outside the add-in folder so calibration survives App Store updates/reinstalls.
_BASE = os.environ.get("APPDATA") or os.path.expanduser("~/Library/Application Support")
_CONFIG_PATH = os.path.join(_BASE, "Autodesk", "FusionScale", "config.json")

_DEFAULTS = {
    "px_per_cm": None,
    "reference_length_mm": 50.0,
}


def is_valid_positive_number(val) -> bool:
    return (
        isinstance(val, (int, float))
        and not isinstance(val, bool)
        and math.isfinite(val)
        and val > 0
    )


def parse_positive_mm(text: str):
    """Parse a user-entered positive finite millimeter value, or None if invalid."""
    if text is None:
        return None
    try:
        val = float(str(text).strip())
    except (ValueError, TypeError):
        return None
    return val if is_valid_positive_number(val) else None


def load() -> dict:
    if os.path.exists(_CONFIG_PATH):
        try:
            with open(_CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                return {**_DEFAULTS, **data}
        except (OSError, json.JSONDecodeError, ValueError, TypeError):
            return dict(_DEFAULTS)
    return dict(_DEFAULTS)


def save(cfg: dict):
    os.makedirs(os.path.dirname(_CONFIG_PATH), exist_ok=True)
    with open(_CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)


def is_calibrated() -> bool:
    return is_valid_positive_number(load().get("px_per_cm"))
