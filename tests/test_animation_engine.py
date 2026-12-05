from vyron.core.animation_engine import AnimationEngine, EffectSettings


def test_static_brightness_is_applied_by_engine():
    engine = AnimationEngine()
    settings = EffectSettings(effect="Static", color="#FFFFFF", brightness=50)
    assert engine.color_at(settings, 0) == "#7F7F7F"


def test_zero_brightness_is_black_for_all_effects():
    engine = AnimationEngine()
    for effect in engine.EFFECTS:
        settings = EffectSettings(effect=effect, color="#FFFFFF", brightness=0)
        assert engine.color_at(settings, 0.37) == "#000000"


def test_fire_brightness_is_not_left_in_blue_channel():
    engine = AnimationEngine()
    full = EffectSettings(effect="Fire", color="#FFFFFF", brightness=100)
    off = EffectSettings(effect="Fire", color="#FFFFFF", brightness=0)
    assert engine.color_at(full, 0.13) != "#000000"
    assert engine.color_at(off, 0.13) == "#000000"
