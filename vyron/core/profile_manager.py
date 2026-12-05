"""Validated JSON profile storage for VYRON."""
import json
import re
import tempfile
from pathlib import Path
from .app_paths import PROFILES_DIR, ensure_data_dirs
from .mapping_engine import normalize_mapping_config

PROFILE_VERSION = 1


def safe_name(name: str) -> str:
    # Preserve international letters (e.g. German umlauts), but never allow
    # separators, dots, or Windows-invalid filename characters.
    raw = str(name)
    cleaned = "".join(ch for ch in raw if ch.isalnum() or ch in " _-").strip()
    cleaned = re.sub(r"\s+", " ", cleaned)[:48].strip()
    if not cleaned:
        raise ValueError("Profile name is empty or invalid.")
    if cleaned.upper() in {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}:
        raise ValueError("This profile name is reserved by Windows. Choose another name.")
    return cleaned


class ProfileManager:
    def __init__(self):
        ensure_data_dirs()

    def list_profiles(self):
        return sorted((p.stem for p in PROFILES_DIR.glob("*.json")), key=str.casefold)

    def existing_name(self, name):
        """Return the stored spelling of a matching name (case-insensitive)."""
        wanted = safe_name(name).casefold()
        for existing in self.list_profiles():
            if existing.casefold() == wanted:
                return existing
        return None

    def next_available_name(self, name):
        base = safe_name(name)
        if self.existing_name(base) is None:
            return base
        index = 1
        while True:
            suffix = f" {index}"
            candidate = safe_name(f"{base[:48 - len(suffix)].rstrip()}{suffix}")
            if self.existing_name(candidate) is None:
                return candidate
            index += 1

    def load(self, name):
        stored_name = self.existing_name(name) or safe_name(name)
        path = PROFILES_DIR / f"{stored_name}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        return self.validate(data)

    def validate(self, profile):
        if not isinstance(profile, dict):
            raise ValueError("Profile must be a JSON object.")
        try:
            incoming_version = int(profile.get("version", PROFILE_VERSION))
        except (TypeError, ValueError):
            raise ValueError("Invalid profile version.")
        if incoming_version > PROFILE_VERSION or incoming_version < 1:
            raise ValueError(f"Unsupported profile version: {incoming_version}.")
        name = safe_name(profile.get("name", ""))
        rgb = profile.get("rgb", {})
        controller = profile.get("controller", {})
        mapping = profile.get("mapping", {})
        if not all(isinstance(v, dict) for v in (rgb, controller, mapping)):
            raise ValueError("Profile sections rgb, controller and mapping must be objects.")
        effect = str(rgb.get("effect", "Static"))
        allowed_effects = {"Static", "Breathing", "Rainbow", "Color Flow", "Fire", "Pulse", "Strobe", "Police", "Random"}
        if effect not in allowed_effects:
            raise ValueError(f"Unsupported RGB effect: {effect}")
        color = str(rgb.get("color", "#00D9FF"))
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
            raise ValueError("RGB color must be a six-digit hex color.")
        def bounded(key, default, low, high, section):
            try:
                value = int(section.get(key, default))
            except (TypeError, ValueError):
                raise ValueError(f"Invalid value for {key}.")
            if not low <= value <= high:
                raise ValueError(f"{key} must be between {low} and {high}.")
            return value
        return {
            "version": PROFILE_VERSION,
            "name": name,
            "rgb": {
                "effect": effect, "color": color.upper(),
                "speed": bounded("speed", 50, 1, 100, rgb),
                "brightness": bounded("brightness", 85, 0, 100, rgb),
            },
            "controller": {
                "left_deadzone": bounded("left_deadzone", 8, 0, 30, controller),
                "right_deadzone": bounded("right_deadzone", 8, 0, 30, controller),
            },
            "mapping": normalize_mapping_config(mapping),
        }

    def _atomic_write(self, path, data):
        payload = json.dumps(data, indent=2, ensure_ascii=False)
        temp_name = None
        try:
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", newline="\n", dir=path.parent,
                prefix=f".{path.stem}.", suffix=".tmp", delete=False
            ) as handle:
                temp_name = handle.name
                handle.write(payload)
                handle.flush()
            Path(temp_name).replace(path)
        finally:
            if temp_name and Path(temp_name).exists():
                Path(temp_name).unlink(missing_ok=True)

    def save(self, profile, *, overwrite=False):
        data = self.validate(profile)
        existing = self.existing_name(data["name"])
        if existing and not overwrite:
            raise FileExistsError(f"A profile named '{existing}' already exists.")
        if existing:
            data["name"] = existing  # preserve canonical filename casing
        path = PROFILES_DIR / f"{data['name']}.json"
        self._atomic_write(path, data)
        return path

    def delete(self, name):
        existing = self.existing_name(name)
        if existing:
            (PROFILES_DIR / f"{existing}.json").unlink(missing_ok=True)

    def export_to(self, name, destination):
        data = self.load(name)
        destination = Path(destination)
        self._atomic_write(destination, data)

    def import_from(self, source, *, overwrite=False, name=None):
        data = self.validate(json.loads(Path(source).read_text(encoding="utf-8")))
        if name is not None:
            data["name"] = safe_name(name)
        return self.save(data, overwrite=overwrite)
