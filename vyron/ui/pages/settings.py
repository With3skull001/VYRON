from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QCheckBox, QMessageBox, QFrame, QComboBox, QSlider, QHBoxLayout, QFormLayout
from vyron.core.settings_manager import SettingsManager


class SettingsPage(QWidget):
    ui_settings_changed = Signal(dict)

    def __init__(self, settings=None):
        super().__init__(); self.settings = settings or SettingsManager()
        layout = QVBoxLayout(self); layout.setSpacing(12)
        title = QLabel('Settings'); title.setObjectName('PageTitle'); layout.addWidget(title)
        general = QFrame(); general.setObjectName('Panel'); gl = QVBoxLayout(general)
        gl.addWidget(QLabel('GENERAL', objectName='SectionLabel'))
        self._check(gl, 'Start with Windows', 'start_with_windows')
        self._check(gl, 'Start minimized to tray', 'start_minimized')
        self._check(gl, 'Auto-connect to last controller', 'auto_connect_last')
        self._check(gl, 'Automatically load last active profile', 'auto_load_last_profile')
        self._check(gl, 'Minimize to tray when closing', 'minimize_to_tray')
        layout.addWidget(general)
        appearance = QFrame(); appearance.setObjectName('Panel'); al = QVBoxLayout(appearance)
        al.addWidget(QLabel('APPEARANCE & ANIMATION', objectName='SectionLabel'))
        self._check(al, 'Enable UI animations', 'ui_animations', True)
        self._check(al, 'Animate page transitions', 'page_transitions', True)
        self._check(al, 'Animated VYRON glitch logo', 'glitch_enabled', True)
        self._check(al, 'Ambient background glow', 'ambient_glow', False)
        form = QFormLayout(); form.setSpacing(10)
        self.accent = QComboBox(); self.accent.addItem('Violet', '#7768FF'); self.accent.addItem('Cyan', '#22C9E8'); self.accent.addItem('Purple', '#B05AFF'); self.accent.addItem('Ice Blue', '#72A7FF'); self.accent.addItem('Emerald', '#36D6A0')
        self._set_combo(self.accent, self.settings.get('accent_color', '#7768FF'))
        self.accent.currentIndexChanged.connect(lambda _: self._save_ui('accent_color', self.accent.currentData()))
        form.addRow('Accent color', self.accent)
        self.speed = self._slider(50, 150, 'animation_speed', '%', 100); form.addRow('Animation speed', self.speed['row'])
        self.glitch = self._slider(1, 10, 'glitch_frequency', ' / 10', 3); form.addRow('Glitch frequency', self.glitch['row'])
        self.glow = self._slider(0, 100, 'glow_intensity', '%', 25); form.addRow('Glow intensity', self.glow['row'])
        al.addLayout(form); layout.addWidget(appearance)
        layout.addStretch(); layout.addWidget(QLabel('VYRON Controller Engine v1.0.2 Beta'))
        self._emit_ui()

    def _check(self, layout, label, key, ui=False):
        box = QCheckBox(label); box.setChecked(bool(self.settings.get(key, {'ui_animations': True, 'page_transitions': True, 'glitch_enabled': True, 'ambient_glow': False}.get(key, False))))
        box.toggled.connect(lambda value, k=key, b=box, u=ui or key in {'ui_animations','page_transitions','glitch_enabled','ambient_glow'}: self._save(k, value, b, u))
        layout.addWidget(box)

    def _slider(self, low, high, key, suffix, default):
        wrap = QWidget(); row = QHBoxLayout(wrap); row.setContentsMargins(0,0,0,0)
        slider = QSlider(Qt.Orientation.Horizontal); slider.setRange(low, high); slider.setValue(int(self.settings.get(key, default)))
        value = QLabel(f'{slider.value()}{suffix}'); value.setMinimumWidth(52)
        slider.valueChanged.connect(lambda v, k=key, s=suffix, lab=value: (lab.setText(f'{v}{s}'), self._save_ui(k, v)))
        row.addWidget(slider, 1); row.addWidget(value)
        return {'row': wrap, 'slider': slider}

    def _set_combo(self, combo, value):
        index = combo.findData(value)
        if index >= 0: combo.setCurrentIndex(index)

    def _save(self, key, value, checkbox, ui=False):
        try: self.settings.set(key, bool(value))
        except Exception as exc:
            checkbox.blockSignals(True); checkbox.setChecked(not value); checkbox.blockSignals(False)
            QMessageBox.warning(self, 'Settings error', f"Could not apply setting '{key}':\n{exc}")
        if ui: self._emit_ui()

    def _save_ui(self, key, value):
        try: self.settings.set(key, value)
        except Exception as exc: QMessageBox.warning(self, 'Settings error', f"Could not save '{key}':\n{exc}")
        self._emit_ui()

    def _emit_ui(self):
        keys = ('ui_animations','page_transitions','glitch_enabled','ambient_glow','accent_color','animation_speed','glitch_frequency','glow_intensity')
        self.ui_settings_changed.emit({k:self.settings.get(k) for k in keys})
