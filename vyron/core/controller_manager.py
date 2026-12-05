from PySide6.QtCore import QObject, Signal
from .hid_controller import HidController

class ControllerManager(QObject):
    status_changed = Signal(str)
    connection_changed = Signal(bool, str)

    def __init__(self):
        super().__init__()
        self.transport = HidController()

    @property
    def connected(self):
        return self.transport.connected

    def connect_device(self, info):
        try:
            self.transport.connect(info)
            label = f"{info.product_string} [{info.vendor_id:04X}:{info.product_id:04X}]"
            self.connection_changed.emit(True, label)
            self.status_changed.emit(f"Connected: {label}")
            return True
        except Exception as exc:
            try:
                self.transport.disconnect()
            except Exception:
                pass
            self.connection_changed.emit(False, "")
            self.status_changed.emit(f"Connection failed: {exc}")
            return False

    def set_rgb(self, rgb):
        if not self.connected:
            self.status_changed.emit("No controller connected.")
            return False
        try:
            self.transport.set_rgb(*rgb)
            return True
        except Exception as exc:
            self.status_changed.emit(f"LED output error: {exc}")
            self.disconnect()
            return False

    def disconnect(self):
        error = None
        try:
            self.transport.disconnect()
        except Exception as exc:
            error = exc
        finally:
            self.connection_changed.emit(False, "")
            self.status_changed.emit(
                f"Disconnected." if error is None else f"Disconnected with close warning: {error}"
            )

    def close(self):
        self.disconnect()
