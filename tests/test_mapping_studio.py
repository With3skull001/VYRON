from vyron.core.mapping_engine import map_report, BUTTON_BITS, normalize_mapping_config


def neutral():
    return {
        "left_x": 0.0, "left_y": 0.0, "right_x": 0.0, "right_y": 0.0,
        "l2": 0, "r2": 0,
        "buttons": {
            "Cross": False, "Circle": False, "Square": False, "Triangle": False,
            "L1": False, "R1": False, "L3": False, "R3": False,
            "Options": False, "Share": False, "D-Pad": "Neutral",
        },
    }


def test_default_cross_maps_to_a():
    data = neutral()
    data["buttons"]["Cross"] = True
    assert map_report(data).buttons == BUTTON_BITS["A"]


def test_custom_cross_maps_to_b():
    data = neutral()
    data["buttons"]["Cross"] = True
    config = normalize_mapping_config({"preset": "Custom", "buttons": {"Cross": "B"}})
    assert map_report(data, config).buttons == BUTTON_BITS["B"]


def test_none_disables_button():
    data = neutral()
    data["buttons"]["Cross"] = True
    config = normalize_mapping_config({"preset": "Custom", "buttons": {"Cross": "None"}})
    assert map_report(data, config).buttons == 0


def test_dpad_can_be_remapped():
    data = neutral()
    data["buttons"]["D-Pad"] = "Up"
    config = normalize_mapping_config({"preset": "Custom", "dpad": {"Up": "DPad Right"}})
    assert map_report(data, config).buttons == BUTTON_BITS["DPad Right"]


def test_trigger_swap():
    data = neutral()
    data["l2"], data["r2"] = 20, 200
    config = normalize_mapping_config({"preset": "Custom", "swap_triggers": True})
    state = map_report(data, config)
    assert (state.left_trigger, state.right_trigger) == (200, 20)


def test_invert_left_y():
    data = neutral()
    data["left_y"] = 0.5
    normal = map_report(data, {"preset": "Default"}, left_deadzone=0)
    inverted = map_report(data, {"preset": "Custom", "invert_left_y": True}, left_deadzone=0)
    assert normal.left_y == -inverted.left_y


def test_profile_presets_are_defined():
    for name in ("Default", "Shooter", "Racing"):
        assert normalize_mapping_config({"preset": name})["preset"] == name
