from vyron.core.input_reader import decode_ds4_report


def test_decode_neutral_report():
    report = [1, 128, 128, 128, 128, 8, 0, 0, 0, 0] + [0] * 54
    decoded = decode_ds4_report(report)
    assert decoded is not None
    assert decoded["left_x"] == 0
    assert decoded["left_y"] == 0
    assert decoded["buttons"]["D-Pad"] == "Neutral"
    assert decoded["l2"] == 0 and decoded["r2"] == 0


def test_decode_face_button_and_trigger():
    report = [1, 128, 128, 128, 128, 0x28, 0x01, 0, 173, 255] + [0] * 54
    decoded = decode_ds4_report(report)
    assert decoded["buttons"]["Cross"] is True
    assert decoded["buttons"]["L1"] is True
    assert decoded["l2"] == 173 and decoded["r2"] == 255


def test_ignore_unrecognized_report():
    assert decode_ds4_report([0x11] + [0] * 8) is None
    assert decode_ds4_report([0x22] + [0] * 63) is None



def test_decode_sony_bluetooth_cross_button():
    # Captured from the user's original Sony DS4: neutral byte 7 = 0x08,
    # Cross pressed byte 7 = 0x28.
    neutral = [17, 192, 0, 124, 129, 125, 129, 8, 0, 72, 0, 0] + [0] * 116
    pressed = [17, 192, 0, 124, 127, 124, 129, 40, 0, 44, 0, 0] + [0] * 116
    assert decode_ds4_report(neutral)["buttons"]["Cross"] is False
    assert decode_ds4_report(pressed)["buttons"]["Cross"] is True


def test_decode_sony_bluetooth_axes_and_triggers():
    report = [17, 192, 0, 124, 129, 125, 129, 8, 0, 72, 33, 44] + [0] * 116
    decoded = decode_ds4_report(report)
    assert decoded is not None
    assert decoded["left_x"] == round((124 - 128) / 127.0, 3)
    assert decoded["l2"] == 33 and decoded["r2"] == 44
