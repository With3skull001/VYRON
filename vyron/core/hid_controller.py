import hid
import struct
import zlib
from .device_detector import HidDeviceInfo

def ds4_bt_report(r, g, b):
    # DS4 Bluetooth output report, report ID 0x11 with CRC32.
    report = bytearray(78)
    report[0] = 0x11
    report[1] = 0xC4
    report[2] = 0x00
    report[3] = 0x07
    # DS4 Bluetooth report 0x11 layout:
    # bytes 6-7 = right/left rumble, 8-10 = RGB, 11-12 = LED flash timing.
    # Keep rumble and flash disabled while updating the lightbar.
    report[6] = 0  # right motor
    report[7] = 0  # left motor
    report[8] = max(0, min(255, int(r)))
    report[9] = max(0, min(255, int(g)))
    report[10] = max(0, min(255, int(b)))
    report[11] = 0  # flash on: disabled
    report[12] = 0  # flash off: disabled
    crc = zlib.crc32(b"\xA2" + report[:74]) & 0xFFFFFFFF
    report[74:78] = struct.pack("<I", crc)
    return bytes(report)


class HidController:
    """Single HID writer. Uses the verified v0.4.4 DS4 Bluetooth output report."""
    def __init__(self):
        self.device = None
        self.info = None

    @property
    def connected(self):
        return self.device is not None

    def connect(self, device_info):
        self.disconnect()
        dev = hid.device()
        try:
            dev.open_path(device_info.path)
            dev.set_nonblocking(True)
        except Exception:
            try:
                dev.close()
            except Exception:
                pass
            raise
        self.device = dev
        self.info = device_info
        return True

    def set_rgb(self, red, green, blue):
        if not self.device:
            return False
        report = ds4_bt_report(red, green, blue)
        written = self.device.write(report)
        if written <= 0:
            raise OSError("HID write returned no bytes.")
        return True

    def disconnect(self):
        if self.device:
            try:
                self.device.close()
            finally:
                self.device = None
                self.info = None
