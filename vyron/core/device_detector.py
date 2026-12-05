from dataclasses import dataclass
from typing import Optional
import time


@dataclass(frozen=True)
class HidDeviceInfo:
    path: bytes
    vendor_id: int
    product_id: int
    product_string: str
    manufacturer_string: str
    serial_number: str
    interface_number: Optional[int]
    usage_page: Optional[int] = None
    usage: Optional[int] = None
    input_active: bool = False
    input_report_length: int = 0


class DeviceDetector:
    """Enumerate controller HID interfaces and probe each path for live input."""
    SONY_DS4_IDS = {(0x054C, 0x05C4), (0x054C, 0x09CC), (0x054C, 0x0BA0)}
    KEYWORDS = ("wireless controller", "dualshock", "battletron", "gamepad", "controller")

    @staticmethod
    def _probe_path(path, duration=0.30):
        """Return (active, report_length); never sends output to the controller."""
        try:
            import hid
            dev = hid.device()
            try:
                dev.open_path(path)
                dev.set_nonblocking(True)
                deadline = time.monotonic() + duration
                longest = 0
                while time.monotonic() < deadline:
                    report = dev.read(128)
                    if report:
                        longest = max(longest, len(report))
                        return True, longest
                    time.sleep(0.01)
                return False, longest
            finally:
                dev.close()
        except Exception:
            return False, 0

    def scan(self):
        try:
            import hid
        except ImportError:
            return [], "hidapi is not installed."

        found = []
        try:
            for item in hid.enumerate():
                vid, pid = item.get("vendor_id", 0), item.get("product_id", 0)
                name = (item.get("product_string") or "").strip()
                maker = (item.get("manufacturer_string") or "").strip()
                searchable = (name + " " + maker).lower()
                if not ((vid, pid) in self.SONY_DS4_IDS or any(k in searchable for k in self.KEYWORDS)):
                    continue
                path = item.get("path", b"")
                active, report_len = self._probe_path(path)
                found.append(HidDeviceInfo(
                    path=path,
                    vendor_id=vid,
                    product_id=pid,
                    product_string=name or "HID controller",
                    manufacturer_string=maker,
                    serial_number=item.get("serial_number") or "",
                    interface_number=item.get("interface_number"),
                    usage_page=item.get("usage_page"),
                    usage=item.get("usage"),
                    input_active=active,
                    input_report_length=report_len,
                ))
            # Prefer endpoints that demonstrably deliver live input, but retain
            # inactive entries so unusual devices can still be selected manually.
            found.sort(key=lambda d: (not d.input_active, d.product_string.lower(), d.path))
            return found, None
        except Exception as exc:
            return [], str(exc)
