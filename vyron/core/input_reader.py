from PySide6.QtCore import QThread, Signal
import time

def decode_ds4_report(report):
    """Decode DS4-compatible USB (0x01) and Sony Bluetooth (0x11) reports.

    The Battletron 3013054 uses the observed 0x01 layout. The original Sony
    DualShock 4 Bluetooth endpoint uses a 128-byte 0x11 report; its Cross bit
    was verified against a neutral/pressed capture (byte 7, bit 5).
    """
    data = list(report)
    report_id = data[0] if data else None

    def axis(value):
        return round((int(value) - 128) / 127.0, 3)

    hat_names = {
        0: "Up", 1: "Up-Right", 2: "Right", 3: "Down-Right",
        4: "Down", 5: "Down-Left", 6: "Left", 7: "Up-Left",
        8: "Neutral",
    }
    face_bits = {
        "Square": 0x10, "Cross": 0x20, "Circle": 0x40, "Triangle": 0x80,
    }
    misc_bits = {
        "L1": 0x01, "R1": 0x02, "L2 digital": 0x04, "R2 digital": 0x08,
        "Share": 0x10, "Options": 0x20, "L3": 0x40, "R3": 0x80,
    }

    if report_id == 0x01:
        if len(data) < 10:
            return None
        stick = data[1:5]
        b_hat, b_misc, b_system = data[5], data[6], data[7]
        l2, r2 = data[8], data[9]
    elif report_id == 0x11:
        # Sony DualShock 4 Bluetooth: report ID + BT header, then sticks,
        # buttons and analog triggers. Minimum through R2 analog value.
        if len(data) < 12:
            return None
        stick = data[3:7]
        b_hat, b_misc, b_system = data[7], data[8], data[9]
        l2, r2 = data[10], data[11]
    else:
        return None

    buttons = {name: bool(b_hat & mask) for name, mask in face_bits.items()}
    buttons.update({name: bool(b_misc & mask) for name, mask in misc_bits.items()})
    buttons.update({"PS": bool(b_system & 0x01), "Touchpad": bool(b_system & 0x02)})
    buttons["D-Pad"] = hat_names.get(b_hat & 0x0F, "Unknown")

    return {
        "left_x": axis(stick[0]), "left_y": axis(stick[1]),
        "right_x": axis(stick[2]), "right_y": axis(stick[3]),
        "l2": l2, "r2": r2,
        "buttons": buttons,
        "raw": data,
    }


class HidInputReader(QThread):
    report_received = Signal(dict)
    reader_status = Signal(str)

    def __init__(self, path, parent=None):
        super().__init__(parent)
        self.path = path
        self._stop_requested = False

    def stop(self):
        self._stop_requested = True
        self.wait(1200)

    def run(self):
        dev = None
        try:
            import hid
            dev = hid.device()
            dev.open_path(self.path)
            dev.set_nonblocking(True)
            self.reader_status.emit("Live input connected.")
            while not self._stop_requested:
                report = dev.read(128)
                if report:
                    decoded = decode_ds4_report(report)
                    if decoded is not None:
                        self.report_received.emit(decoded)
                else:
                    self.msleep(5)
        except Exception as exc:
            self.reader_status.emit(f"Input reader error: {exc}")
        finally:
            if dev is not None:
                try:
                    dev.close()
                except Exception:
                    pass
            self.reader_status.emit("Input reader stopped.")
