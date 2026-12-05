import json
import pytest
from vyron.core.profile_manager import ProfileManager


def test_profile_validation_roundtrip_shape():
    manager = ProfileManager()
    profile = {
        "name": "Forza Racing",
        "rgb": {"effect": "Rainbow", "color": "#22C9E8", "speed": 65, "brightness": 90},
        "controller": {"left_deadzone": 8, "right_deadzone": 10},
        "mapping": {"preset": "Racing"},
    }
    validated = manager.validate(profile)
    assert validated["name"] == "Forza Racing"
    assert validated["rgb"]["effect"] == "Rainbow"
    assert validated["controller"]["right_deadzone"] == 10
    assert validated["mapping"]["preset"] == "Racing"


def test_invalid_deadzone_is_rejected():
    manager = ProfileManager()
    with pytest.raises(ValueError):
        manager.validate({"name": "Bad", "controller": {"left_deadzone": 99}})


def test_invalid_color_is_rejected():
    manager = ProfileManager()
    with pytest.raises(ValueError):
        manager.validate({"name": "Bad", "rgb": {"color": "not-a-color"}})


@pytest.fixture
def isolated_profile_manager(tmp_path, monkeypatch):
    import vyron.core.profile_manager as profile_module
    manager = ProfileManager()
    monkeypatch.setattr(profile_module, "PROFILES_DIR", tmp_path)
    return manager


def _sample_profile(name, color="#22C9E8"):
    return {
        "name": name,
        "rgb": {"effect": "Fire", "color": color, "speed": 55, "brightness": 80},
        "controller": {"left_deadzone": 8, "right_deadzone": 8},
        "mapping": {"preset": "Default"},
    }


def test_save_refuses_silent_overwrite(isolated_profile_manager):
    manager = isolated_profile_manager
    manager.save(_sample_profile("Forza"))
    with pytest.raises(FileExistsError):
        manager.save(_sample_profile("Forza", "#FF0000"))
    assert manager.load("Forza")["rgb"]["color"] == "#22C9E8"


def test_overwrite_replaces_existing_profile(isolated_profile_manager):
    manager = isolated_profile_manager
    manager.save(_sample_profile("Forza"))
    manager.save(_sample_profile("Forza", "#FF0000"), overwrite=True)
    assert manager.load("Forza")["rgb"]["color"] == "#FF0000"
    assert manager.list_profiles() == ["Forza"]


def test_profile_names_are_case_insensitive_and_numbered(isolated_profile_manager):
    manager = isolated_profile_manager
    manager.save(_sample_profile("Forza"))
    assert manager.existing_name("forza") == "Forza"
    assert manager.next_available_name("FORZA") == "FORZA 1"
    manager.save(_sample_profile(manager.next_available_name("Forza")))
    assert manager.next_available_name("Forza") == "Forza 2"


def test_profile_names_preserve_unicode(isolated_profile_manager):
    manager = isolated_profile_manager
    saved = manager.save(_sample_profile("Für Elise – Nacht"))
    assert saved.stem == "Für Elise Nacht"
    assert manager.load("Für Elise Nacht")["name"] == "Für Elise Nacht"


def test_numbered_name_handles_max_length_base(isolated_profile_manager):
    manager = isolated_profile_manager
    name = "A" * 48
    manager.save(_sample_profile(name))
    numbered = manager.next_available_name(name)
    assert numbered.endswith(" 1")
    assert len(numbered) <= 48
    assert numbered != name
