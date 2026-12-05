from dataclasses import dataclass
from colorsys import hsv_to_rgb
import math
import random

@dataclass
class EffectSettings:
    effect: str = "Static"
    color: str = "#00D9FF"
    speed: int = 50
    brightness: int = 85
    colors: tuple = ("#00D9FF", "#A855F7", "#FF00AA")

class AnimationEngine:
    """Pure color-generation logic. Hardware writing is handled by controller adapters."""
    EFFECTS = ("Static", "Breathing", "Rainbow", "Color Flow", "Fire",
               "Pulse", "Strobe", "Police", "Random")

    @staticmethod
    def _hex(rgb):
        return "#{:02X}{:02X}{:02X}".format(*[max(0, min(255, int(v))) for v in rgb])

    def color_at(self, settings: EffectSettings, t: float):
        speed = max(1, min(100, settings.speed)) / 50.0
        brightness = max(0, min(100, settings.brightness)) / 100.0
        effect = settings.effect
        if effect == "Static":
            return self._scale(settings.color, brightness)
        if effect in ("Rainbow", "Color Flow"):
            h = (t * 0.12 * speed) % 1.0
            rgb = tuple(v * 255 * brightness for v in hsv_to_rgb(h, 1, 1))
            return self._hex(rgb)
        if effect in ("Breathing", "Pulse"):
            wave = (math.sin(t * speed * (1.1 if effect == "Breathing" else 3.0)) + 1) / 2
            factor = (0.08 + 0.92 * wave) * brightness
            return self._scale(settings.color, factor)
        if effect == "Strobe":
            return self._scale(settings.color, brightness) if int(t * speed * 8) % 2 == 0 else "#000000"
        if effect == "Police":
            return self._hex((255 * brightness, 0, 0)) if int(t * speed * 4) % 2 == 0 else self._hex((0, 0, 255 * brightness))
        if effect == "Random":
            rng = random.Random(int(t * speed * 3))
            return self._hex(tuple(rng.randint(0, 255) * brightness for _ in range(3)))
        if effect == "Fire":
            rng = random.Random(int(t * speed * 12))
            return self._hex((255 * brightness, rng.randint(35, 145) * brightness, rng.randint(0, 12) * brightness))
        return self._scale(settings.color, brightness)

    def _scale(self, color, factor):
        color = color.lstrip("#")
        rgb = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
        return self._hex(tuple(v * factor for v in rgb))
