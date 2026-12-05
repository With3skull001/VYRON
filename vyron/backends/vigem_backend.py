"""Xbox 360 virtual controller backend using the maintained vgamepad API wrapper.

The ViGEmBus driver must be installed separately. vgamepad bundles the matching
ViGEmClient native library and provides the tested ctypes declarations.
"""
from __future__ import annotations

from .base import Xbox360State, VirtualControllerBackend


class ViGEmError(RuntimeError):
    pass


class ViGEmBackend(VirtualControllerBackend):
    _BUTTON_MAP = {
        0x0001: "XUSB_GAMEPAD_DPAD_UP",
        0x0002: "XUSB_GAMEPAD_DPAD_DOWN",
        0x0004: "XUSB_GAMEPAD_DPAD_LEFT",
        0x0008: "XUSB_GAMEPAD_DPAD_RIGHT",
        0x0010: "XUSB_GAMEPAD_START",
        0x0020: "XUSB_GAMEPAD_BACK",
        0x0040: "XUSB_GAMEPAD_LEFT_THUMB",
        0x0080: "XUSB_GAMEPAD_RIGHT_THUMB",
        0x0100: "XUSB_GAMEPAD_LEFT_SHOULDER",
        0x0200: "XUSB_GAMEPAD_RIGHT_SHOULDER",
        0x0400: "XUSB_GAMEPAD_GUIDE",
        0x1000: "XUSB_GAMEPAD_A",
        0x2000: "XUSB_GAMEPAD_B",
        0x4000: "XUSB_GAMEPAD_X",
        0x8000: "XUSB_GAMEPAD_Y",
    }

    def __init__(self):
        self._gamepad = None
        self._vg = None
        self._last_state = Xbox360State()

    def connect(self):
        if self._gamepad is not None:
            return True
        try:
            import vgamepad as vg
            self._vg = vg
            self._gamepad = vg.VX360Gamepad()
            # Send a neutral report immediately so the device starts in a known state.
            self.update(Xbox360State())
            return True
        except Exception as exc:
            self._gamepad = None
            self._vg = None
            raise ViGEmError(
                "Virtueller Xbox-Controller konnte nicht erstellt werden. "
                "Prüfe, ob ViGEmBus 1.22.0 installiert ist. "
                f"Details: {type(exc).__name__}: {exc}"
            ) from exc

    def diagnostics(self):
        return {
            "connected": self._gamepad is not None,
            "attached": self._gamepad is not None,
            "user_index": None,
            "user_index_result": "vgamepad API verwaltet den Geräteindex intern",
            "report_size": 12,
        }

    def update(self, state: Xbox360State):
        if self._gamepad is None or self._vg is None:
            raise ViGEmError("Virtueller Xbox-Controller ist nicht verbunden.")

        pad = self._gamepad
        vg = self._vg
        try:
            # Rebuild the entire report from a neutral state to avoid stuck inputs.
            pad.reset()
            for bit, enum_name in self._BUTTON_MAP.items():
                if int(state.buttons) & bit:
                    button = getattr(vg.XUSB_BUTTON, enum_name)
                    pad.press_button(button=button)

            pad.left_trigger(value=max(0, min(255, int(state.left_trigger))))
            pad.right_trigger(value=max(0, min(255, int(state.right_trigger))))
            pad.left_joystick(
                x_value=max(-32768, min(32767, int(state.left_x))),
                y_value=max(-32768, min(32767, int(state.left_y))),
            )
            pad.right_joystick(
                x_value=max(-32768, min(32767, int(state.right_x))),
                y_value=max(-32768, min(32767, int(state.right_y))),
            )
            pad.update()
            self._last_state = Xbox360State(
                buttons=int(state.buttons),
                left_trigger=int(state.left_trigger),
                right_trigger=int(state.right_trigger),
                left_x=int(state.left_x), left_y=int(state.left_y),
                right_x=int(state.right_x), right_y=int(state.right_y),
            )
        except Exception as exc:
            raise ViGEmError(f"XInput-Report konnte nicht übertragen werden: {type(exc).__name__}: {exc}") from exc

    def disconnect(self):
        if self._gamepad is not None:
            try:
                self._gamepad.reset()
                self._gamepad.update()
            except Exception:
                pass
            # vgamepad removes the virtual device when the object is released.
            self._gamepad = None
            self._vg = None
