"""Translate normalized physical controller state into configurable Xbox 360 state."""
from copy import deepcopy
from vyron.backends.base import Xbox360State

BUTTON_BITS = {
    "DPad Up": 0x0001, "DPad Down": 0x0002, "DPad Left": 0x0004, "DPad Right": 0x0008,
    "Start": 0x0010, "Back": 0x0020, "LS": 0x0040, "RS": 0x0080,
    "LB": 0x0100, "RB": 0x0200, "Guide": 0x0400,
    "A": 0x1000, "B": 0x2000, "X": 0x4000, "Y": 0x8000,
}
TARGET_BUTTONS = ["None", "A", "B", "X", "Y", "LB", "RB", "Start", "Back", "LS", "RS", "Guide"]
DEFAULT_MAPPING = {
    "Cross": "A", "Circle": "B", "Square": "X", "Triangle": "Y",
    "L1": "LB", "R1": "RB", "L3": "LS", "R3": "RS",
    "Options": "Start", "Share": "Back",
}
DEFAULT_DPAD_MAPPING = {
    "Up": "DPad Up", "Down": "DPad Down", "Left": "DPad Left", "Right": "DPad Right",
}
_DEFAULT_CONFIG = {
    "preset": "Default",
    "buttons": DEFAULT_MAPPING,
    "dpad": DEFAULT_DPAD_MAPPING,
    "invert_left_y": False,
    "invert_right_y": False,
    "swap_triggers": False,
}
PRESETS = {
    "Default": deepcopy(_DEFAULT_CONFIG),
    "Shooter": {
        **deepcopy(_DEFAULT_CONFIG),
        "preset": "Shooter",
        "buttons": {**DEFAULT_MAPPING, "Cross": "A", "Circle": "B", "Square": "LB", "Triangle": "RB"},
    },
    "Racing": {
        **deepcopy(_DEFAULT_CONFIG),
        "preset": "Racing",
        "buttons": {**DEFAULT_MAPPING, "Cross": "A", "Square": "X"},
        "swap_triggers": True,
    },
}


def normalize_mapping_config(config):
    config = config if isinstance(config, dict) else {}
    preset = str(config.get("preset", "Default"))
    if preset not in ("Default", "Shooter", "Racing", "Custom"):
        preset = "Custom"
    base = deepcopy(PRESETS[preset]) if preset in PRESETS else deepcopy(_DEFAULT_CONFIG)
    buttons = config.get("buttons", {})
    dpad = config.get("dpad", {})
    if isinstance(buttons, dict):
        for source in DEFAULT_MAPPING:
            target = str(buttons.get(source, base["buttons"].get(source, "None")))
            base["buttons"][source] = target if target in TARGET_BUTTONS else "None"
    if isinstance(dpad, dict):
        for direction in DEFAULT_DPAD_MAPPING:
            target = str(dpad.get(direction, base["dpad"].get(direction, "DPad " + direction)))
            allowed = ["None", "DPad Up", "DPad Down", "DPad Left", "DPad Right"]
            base["dpad"][direction] = target if target in allowed else "None"
    base["preset"] = preset
    base["invert_left_y"] = bool(config.get("invert_left_y", base["invert_left_y"]))
    base["invert_right_y"] = bool(config.get("invert_right_y", base["invert_right_y"]))
    base["swap_triggers"] = bool(config.get("swap_triggers", base["swap_triggers"]))
    return base


def axis_to_xinput(value: float) -> int:
    value = max(-1.0, min(1.0, float(value)))
    return round(value * 32767 if value >= 0 else value * 32768)


def trigger_to_xinput(value: int | float) -> int:
    return max(0, min(255, round(float(value))))


def apply_radial_deadzone(x: float, y: float, deadzone: float) -> tuple[float, float]:
    deadzone = max(0.0, min(0.95, float(deadzone)))
    x = max(-1.0, min(1.0, float(x)))
    y = max(-1.0, min(1.0, float(y)))
    magnitude = min(1.0, (x * x + y * y) ** 0.5)
    if magnitude <= deadzone or magnitude == 0.0:
        return 0.0, 0.0
    scaled = (magnitude - deadzone) / (1.0 - deadzone)
    factor = scaled / magnitude
    return max(-1.0, min(1.0, x * factor)), max(-1.0, min(1.0, y * factor))


def map_report(decoded: dict, mapping: dict | None = None,
               left_deadzone: float = 0.08, right_deadzone: float = 0.08) -> Xbox360State:
    config = normalize_mapping_config(mapping or {})
    physical = decoded.get("buttons", {})
    bits = 0
    for source, target in config["buttons"].items():
        if physical.get(source) and target in BUTTON_BITS:
            bits |= BUTTON_BITS[target]
    hat = physical.get("D-Pad", "Neutral")
    for direction in ("Up", "Down", "Left", "Right"):
        if direction in hat:
            target = config["dpad"].get(direction, "None")
            if target in BUTTON_BITS:
                bits |= BUTTON_BITS[target]

    left_y = -decoded.get("left_y", 0) if config["invert_left_y"] else decoded.get("left_y", 0)
    right_y = -decoded.get("right_y", 0) if config["invert_right_y"] else decoded.get("right_y", 0)
    left_x, left_y = apply_radial_deadzone(decoded.get("left_x", 0), left_y, left_deadzone)
    right_x, right_y = apply_radial_deadzone(decoded.get("right_x", 0), right_y, right_deadzone)
    l2, r2 = decoded.get("l2", 0), decoded.get("r2", 0)
    if config["swap_triggers"]:
        l2, r2 = r2, l2
    return Xbox360State(
        buttons=bits,
        left_trigger=trigger_to_xinput(l2),
        right_trigger=trigger_to_xinput(r2),
        left_x=axis_to_xinput(left_x),
        left_y=axis_to_xinput(-left_y),
        right_x=axis_to_xinput(right_x),
        right_y=axis_to_xinput(-right_y),
    )
