from pathlib import Path
import os

APP_DIR = Path(os.environ.get("APPDATA", Path.home())) / "ControllerRGB"
SETTINGS_FILE = APP_DIR / "settings.json"
PROFILES_DIR = APP_DIR / "profiles"

def ensure_data_dirs():
    APP_DIR.mkdir(parents=True, exist_ok=True)
    PROFILES_DIR.mkdir(parents=True, exist_ok=True)
