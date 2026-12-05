import json


def test_settings_sanitize_invalid_values_and_write_atomically(tmp_path, monkeypatch):
    import vyron.core.settings_manager as settings_module

    settings_file = tmp_path / "settings.json"
    settings_file.write_text(
        json.dumps({
            "left_stick_deadzone": 99,
            "right_stick_deadzone": "not-a-number",
            "auto_connect_last": "yes",
            "last_active_profile": ["bad"],
        }),
        encoding="utf-8",
    )
    monkeypatch.setattr(settings_module, "SETTINGS_FILE", settings_file)

    manager = settings_module.SettingsManager()
    assert manager.get("left_stick_deadzone") == 30
    assert manager.get("right_stick_deadzone") == 8
    assert manager.get("auto_connect_last") is True
    assert manager.get("last_active_profile") is None

    manager.set("left_stick_deadzone", 12)
    saved = json.loads(settings_file.read_text(encoding="utf-8"))
    assert saved["left_stick_deadzone"] == 12
    assert not list(tmp_path.glob("*.tmp"))
