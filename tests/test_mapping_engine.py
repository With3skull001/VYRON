from vyron.core.mapping_engine import (
    map_report, BUTTON_BITS, axis_to_xinput, apply_radial_deadzone,
)


def test_cross_maps_to_xbox_a():
    state = map_report({"buttons": {"Cross": True}, "left_x": 0, "left_y": 0})
    assert state.buttons & BUTTON_BITS["A"]


def test_circle_maps_to_xbox_b():
    state = map_report({"buttons": {"Circle": True}})
    assert state.buttons & BUTTON_BITS["B"]


def test_dpad_and_trigger_conversion():
    state = map_report({"buttons": {"D-Pad": "Up-Right"}, "l2": 255, "r2": 32})
    assert state.buttons & BUTTON_BITS["DPad Up"]
    assert state.buttons & BUTTON_BITS["DPad Right"]
    assert state.left_trigger == 255
    assert state.right_trigger == 32


def test_axis_range():
    assert axis_to_xinput(-1) == -32768
    assert axis_to_xinput(1) == 32767


def test_radial_deadzone_suppresses_small_drift():
    x, y = apply_radial_deadzone(-0.071, -0.016, 0.08)
    assert x == 0.0
    assert y == 0.0


def test_radial_deadzone_preserves_full_deflection():
    x, y = apply_radial_deadzone(1.0, 0.0, 0.08)
    assert x == 1.0
    assert y == 0.0


def test_map_report_applies_separate_stick_deadzones():
    state = map_report(
        {"left_x": 0.01, "left_y": 0.0, "right_x": -0.071, "right_y": -0.016},
        left_deadzone=0.05,
        right_deadzone=0.08,
    )
    assert state.left_x == 0
    assert state.right_x == 0
    assert state.right_y == 0
