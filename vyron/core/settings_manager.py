import json
import os
import sys
import tempfile
from pathlib import Path
from .app_paths import SETTINGS_FILE, ensure_data_dirs

DEFAULTS = {
    "start_with_windows": False,
    "start_minimized": False,
    "auto_connect_last": True,
    "minimize_to_tray": True,
    "last_device": None,
    "auto_load_last_profile": True,
    "last_active_profile": None,
    "theme": "dark",
    "left_stick_deadzone": 8,
    "right_stick_deadzone": 8,
    "ui_animations": True,
    "page_transitions": True,
    "glitch_enabled": True,
    "ambient_glow": False,
    "accent_color": "#7768FF",
    "animation_speed": 100,
    "glitch_frequency": 3,
    "glow_intensity": 25,
}

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_VALUE = "VYRON"


def _startup_command():
    """Return a quoted command that starts this app on the current Windows user login."""
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    entry = Path(sys.argv[0]).resolve()
    return f'"{sys.executable}" "{entry}"'


def set_windows_startup(enabled: bool):
    if os.name != "nt":
        return
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            winreg.SetValueEx(key, RUN_VALUE, 0, winreg.REG_SZ, _startup_command())
        else:
            try:
                winreg.DeleteValue(key, RUN_VALUE)
            except FileNotFoundError:
                pass


class SettingsManager:
    def __init__(self):
        ensure_data_dirs()
        self.data = dict(DEFAULTS)
        self.load_error = None
        self.load()

    def load(self):
        try:
            if SETTINGS_FILE.exists():
                loaded = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    self.data.update(loaded)
            # Keep persisted values inside the ranges/types consumed by widgets and routing.
            for key in ("start_with_windows", "start_minimized", "auto_connect_last",
                        "minimize_to_tray", "auto_load_last_profile"):
                if not isinstance(self.data.get(key), bool):
                    self.data[key] = DEFAULTS[key]
            for key in ("ui_animations", "page_transitions", "glitch_enabled", "ambient_glow"):
                if not isinstance(self.data.get(key), bool):
                    self.data[key] = DEFAULTS[key]
            for key, low, high in (("animation_speed", 50, 150), ("glitch_frequency", 1, 10), ("glow_intensity", 0, 100)):
                try:
                    self.data[key] = max(low, min(high, int(self.data.get(key, DEFAULTS[key]))))
                except (TypeError, ValueError):
                    self.data[key] = DEFAULTS[key]
            if self.data.get("accent_color") not in ("#7768FF", "#22C9E8", "#B05AFF", "#72A7FF", "#36D6A0"):
                self.data["accent_color"] = DEFAULTS["accent_color"]
            for key in ("left_stick_deadzone", "right_stick_deadzone"):
                try:
                    self.data[key] = max(0, min(30, int(self.data.get(key, DEFAULTS[key]))))
                except (TypeError, ValueError):
                    self.data[key] = DEFAULTS[key]
            if self.data.get("last_active_profile") is not None and not isinstance(self.data.get("last_active_profile"), str):
                self.data["last_active_profile"] = None
            if self.data.get("last_device") is not None and not isinstance(self.data.get("last_device"), dict):
                self.data["last_device"] = None
        except (OSError, json.JSONDecodeError):
            # Retain defaults; malformed user settings are not allowed to prevent launch.
            self.load_error = "Settings file could not be read; defaults are active."

    def save(self):
        ensure_data_dirs()
        temp_name = None
        try:
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", newline="\n", dir=SETTINGS_FILE.parent,
                prefix=".settings.", suffix=".tmp", delete=False
            ) as handle:
                temp_name = handle.name
                json.dump(self.data, handle, indent=2, ensure_ascii=False)
                handle.flush()
            Path(temp_name).replace(SETTINGS_FILE)
        finally:
            if temp_name and Path(temp_name).exists():
                Path(temp_name).unlink(missing_ok=True)

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, value):
        old_value = self.data.get(key)
        self.data[key] = value
        try:
            if key == "start_with_windows":
                set_windows_startup(bool(value))
            self.save()
        except Exception:
            self.data[key] = old_value
            raise
