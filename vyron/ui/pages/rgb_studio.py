import time
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QSlider, QPushButton, QColorDialog
from PySide6.QtGui import QColor
from vyron.core.animation_engine import AnimationEngine, EffectSettings

class RGBStudioPage(QWidget):
    effect_changed = Signal(str)
    preview_changed = Signal(str)
    def __init__(self, controller_manager):
        super().__init__()
        self.controller = controller_manager
        self.engine = AnimationEngine()
        self.settings = EffectSettings()
        # A profile can load before HID auto-connect has completed.
        self._pending_apply = False
        self._effect_was_applied = False
        self.controller.connection_changed.connect(self._on_controller_connection_changed)
        self.started_at = time.monotonic()
        self.timer = QTimer(self)
        self.timer.setInterval(50)
        self.timer.timeout.connect(self._tick)

        layout = QVBoxLayout(self)
        title = QLabel("RGB Studio")
        title.setObjectName("PageTitle")
        layout.addWidget(title)
        self.preview = QLabel("●  #00D9FF")
        self.preview.setObjectName("ColorPreview")
        layout.addWidget(self.preview)

        row = QHBoxLayout()
        row.addWidget(QLabel("Effect"))
        self.effect = QComboBox()
        self.effect.addItems(self.engine.EFFECTS)
        self.effect.currentTextChanged.connect(self._effect_changed)
        row.addWidget(self.effect, 1)
        layout.addLayout(row)

        self.color_btn = QPushButton("Choose color")
        self.color_btn.clicked.connect(self._choose_color)
        layout.addWidget(self.color_btn)

        self.speed = self._slider(layout, "Speed", 1, 100, 50)
        self.brightness = self._slider(layout, "Brightness", 0, 100, 85)

        self.apply_btn = QPushButton("Apply LED")
        self.apply_btn.setObjectName("PrimaryButton")
        self.apply_btn.clicked.connect(self._apply)
        off_btn = QPushButton("LED off")
        off_btn.clicked.connect(self._off)
        layout.addWidget(self.apply_btn)
        layout.addWidget(off_btn)
        self.status = QLabel("Connect a controller in Device Manager.")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        layout.addStretch()
        self._refresh_preview()

    def _slider(self, layout, label, low, high, value):
        layout.addWidget(QLabel(label))
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(low, high)
        slider.setValue(value)
        slider.valueChanged.connect(self._refresh_preview)
        layout.addWidget(slider)
        return slider

    def _effect_changed(self, value):
        # Selecting an effect changes the editor, not the live hardware state.
        # The Dashboard is updated only after Apply succeeds.
        self.settings.effect = value
        self._refresh_preview()

    def _choose_color(self):
        color = QColorDialog.getColor(QColor(self.settings.color), self, "Choose LED color")
        if color.isValid():
            self.settings.color = color.name().upper()
            self._refresh_preview()

    def _refresh_preview(self, *_):
        self.settings.speed = self.speed.value()
        self.settings.brightness = self.brightness.value()
        self.settings.effect = self.effect.currentText()
        color = self.engine.color_at(self.settings, 1.0)
        self.preview.setText(f"●  {color}")
        self.preview.setStyleSheet(f"color: {color}; font-size: 24px; font-weight: 700;")
        self.preview_changed.emit(color)

    def _rgb_from_hex(self, value):
        # AnimationEngine already applies brightness uniformly to every effect.
        value = value.lstrip("#")
        return tuple(int(value[i:i+2], 16) for i in (0, 2, 4))

    def _on_controller_connection_changed(self, connected, _label):
        if not connected:
            self.timer.stop()
            if self._effect_was_applied:
                self._pending_apply = True
                self.status.setText("Controller disconnected; the LED effect will resume after reconnecting.")
                self.effect_changed.emit("Disconnected")
            return
        if connected and self._pending_apply:
            # Wait one event-loop turn for the HID connection to finish initializing.
            QTimer.singleShot(0, self.apply_current_settings)

    def apply_current_settings(self):
        """Apply the selected RGB settings, or queue them until a controller connects."""
        self._refresh_preview()
        self.started_at = time.monotonic()
        if not self.controller.connected:
            self._pending_apply = True
            self.timer.stop()
            self.status.setText("RGB settings loaded. They will be applied when a controller connects.")
            return False
        self._pending_apply = False
        if self.settings.effect == "Static":
            color = self.engine.color_at(self.settings, 0)
            if not self.controller.set_rgb(self._rgb_from_hex(color)):
                self.status.setText("Static LED could not be applied.")
                return False
            self.timer.stop()
            self.status.setText("Static LED color applied.")
        else:
            self.timer.start()
            self.status.setText(f"{self.settings.effect} running.")
        self._effect_was_applied = True
        self.effect_changed.emit(self.settings.effect)
        return True

    def _apply(self):
        self.apply_current_settings()

    def _tick(self):
        if not self.controller.connected:
            self.timer.stop()
            self.status.setText("Controller disconnected; effect stopped.")
            return
        t = time.monotonic() - self.started_at
        color = self.engine.color_at(self.settings, t)
        self.preview.setText(f"●  {color}")
        self.preview.setStyleSheet(f"color: {color}; font-size: 24px; font-weight: 700;")
        self.preview_changed.emit(color)
        self.controller.set_rgb(self._rgb_from_hex(color))

    def _off(self):
        self.timer.stop()
        self._effect_was_applied = False
        self._pending_apply = False
        if self.controller.connected:
            self.controller.set_rgb((0, 0, 0))
            self.status.setText("Controller LED turned off.")
        else:
            self.status.setText("No controller connected; pending LED effect cancelled.")
        self.effect_changed.emit("Off")
