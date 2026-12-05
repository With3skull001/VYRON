from types import SimpleNamespace

from vyron.backends.base import Xbox360State
from vyron.backends.vigem_backend import ViGEmBackend


class FakePad:
    def __init__(self):
        self.events = []
    def reset(self): self.events.append(("reset",))
    def press_button(self, button): self.events.append(("button", button))
    def left_trigger(self, value): self.events.append(("lt", value))
    def right_trigger(self, value): self.events.append(("rt", value))
    def left_joystick(self, x_value, y_value): self.events.append(("left", x_value, y_value))
    def right_joystick(self, x_value, y_value): self.events.append(("right", x_value, y_value))
    def update(self): self.events.append(("update",))


def test_backend_builds_full_report(monkeypatch):
    fake = FakePad()
    class Buttons:
        XUSB_GAMEPAD_A = 0x1000
        XUSB_GAMEPAD_GUIDE = 0x0400
    fake_module = SimpleNamespace(VX360Gamepad=lambda: fake, XUSB_BUTTON=Buttons)
    import sys
    monkeypatch.setitem(sys.modules, "vgamepad", fake_module)
    backend = ViGEmBackend()
    assert backend.connect()
    backend.update(Xbox360State(buttons=0x1400, left_x=32767, left_y=-1234, left_trigger=255))
    assert ("button", 0x1000) in fake.events
    assert ("button", 0x0400) in fake.events
    assert ("left", 32767, -1234) in fake.events
    assert ("lt", 255) in fake.events
    assert fake.events[-1] == ("update",)
    backend.disconnect()
