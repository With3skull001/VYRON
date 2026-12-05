from copy import deepcopy

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPushButton,
    QCheckBox, QGridLayout, QGroupBox, QSizePolicy
)

from vyron.core.mapping_engine import (
    DEFAULT_MAPPING, TARGET_BUTTONS, PRESETS, normalize_mapping_config,
)

DPAD_TARGETS = ["None", "DPad Up", "DPad Down", "DPad Left", "DPad Right"]


class ButtonMappingPage(QWidget):
    mapping_changed = Signal(dict)

    def __init__(self):
        super().__init__()
        self._config = normalize_mapping_config({})
        self._loading = False
        self.button_boxes = {}
        self.dpad_boxes = {}

        outer = QVBoxLayout(self)
        outer.setContentsMargins(2, 2, 2, 2)
        outer.setSpacing(16)

        title = QLabel("Mapping Studio")
        title.setObjectName("PageTitle")
        outer.addWidget(title)

        intro = QLabel(
            "Customize how your physical controller controls the virtual Xbox 360 pad. "
            "Changes are applied to the live input route."
        )
        intro.setWordWrap(True)
        intro.setObjectName("MutedText")
        outer.addWidget(intro)

        preset_card = QGroupBox("Mapping preset")
        preset_row = QHBoxLayout(preset_card)
        preset_row.setContentsMargins(16, 20, 16, 14)
        preset_row.setSpacing(12)
        preset_row.addWidget(QLabel("Preset"))
        self.profile = QComboBox()
        self.profile.addItems(["Default", "Shooter", "Racing", "Custom"])
        self.profile.setMinimumHeight(40)
        self.profile.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.profile.currentTextChanged.connect(self._preset_changed)
        preset_row.addWidget(self.profile, 1)
        self.reset_button = QPushButton("Reset to preset")
        self.reset_button.setMinimumHeight(40)
        self.reset_button.clicked.connect(self.reset_preset)
        preset_row.addWidget(self.reset_button)
        outer.addWidget(preset_card)

        # Arrange mappings as separate, shorter cards. This avoids one tall,
        # compressed list and gives each control enough horizontal/vertical room.
        top_row = QHBoxLayout()
        top_row.setSpacing(14)

        face_card = QGroupBox("Face buttons")
        face_grid = QGridLayout(face_card)
        face_grid.setContentsMargins(16, 22, 16, 16)
        face_grid.setHorizontalSpacing(14)
        face_grid.setVerticalSpacing(12)
        face_grid.setColumnStretch(1, 1)
        face_grid.setColumnStretch(3, 1)
        face_sources = ("Cross", "Circle", "Square", "Triangle")
        for index, source in enumerate(face_sources):
            row, col = divmod(index, 2)
            cell_col = col * 2
            label = QLabel(source)
            label.setMinimumWidth(58)
            combo = self._combo(TARGET_BUTTONS)
            combo.currentTextChanged.connect(self._controls_changed)
            self.button_boxes[source] = combo
            face_grid.addWidget(label, row, cell_col)
            face_grid.addWidget(combo, row, cell_col + 1)
        top_row.addWidget(face_card, 3)

        dpad_card = QGroupBox("D-Pad")
        dpad_grid = QGridLayout(dpad_card)
        dpad_grid.setContentsMargins(16, 22, 16, 16)
        dpad_grid.setHorizontalSpacing(12)
        dpad_grid.setVerticalSpacing(12)
        dpad_grid.setColumnStretch(1, 1)
        for index, direction in enumerate(("Up", "Down", "Left", "Right")):
            row, col = divmod(index, 2)
            label = QLabel(direction)
            label.setMinimumWidth(42)
            combo = self._combo(DPAD_TARGETS)
            combo.currentTextChanged.connect(self._controls_changed)
            self.dpad_boxes[direction] = combo
            dpad_grid.addWidget(label, row, col * 2)
            dpad_grid.addWidget(combo, row, col * 2 + 1)
        top_row.addWidget(dpad_card, 2)
        outer.addLayout(top_row)

        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(14)

        aux_card = QGroupBox("Shoulder, stick & system buttons")
        aux_grid = QGridLayout(aux_card)
        aux_grid.setContentsMargins(16, 22, 16, 16)
        aux_grid.setHorizontalSpacing(14)
        aux_grid.setVerticalSpacing(10)
        aux_grid.setColumnStretch(1, 1)
        aux_grid.setColumnStretch(3, 1)
        aux_sources = ("L1", "R1", "L3", "R3", "Options", "Share")
        for index, source in enumerate(aux_sources):
            row, col = divmod(index, 2)
            label = QLabel(source)
            label.setMinimumWidth(62)
            combo = self._combo(TARGET_BUTTONS)
            combo.currentTextChanged.connect(self._controls_changed)
            self.button_boxes[source] = combo
            aux_grid.addWidget(label, row, col * 2)
            aux_grid.addWidget(combo, row, col * 2 + 1)
        bottom_row.addWidget(aux_card, 3)

        options_card = QGroupBox("Stick & trigger options")
        options_layout = QVBoxLayout(options_card)
        options_layout.setContentsMargins(16, 22, 16, 16)
        options_layout.setSpacing(16)
        self.invert_left_y = QCheckBox("Invert left stick Y")
        self.invert_right_y = QCheckBox("Invert right stick Y")
        self.swap_triggers = QCheckBox("Swap L2 and R2")
        for control in (self.invert_left_y, self.invert_right_y, self.swap_triggers):
            control.setMinimumHeight(28)
            control.stateChanged.connect(self._controls_changed)
            options_layout.addWidget(control)
        options_layout.addStretch(1)
        bottom_row.addWidget(options_card, 2)
        outer.addLayout(bottom_row)

        footer = QHBoxLayout()
        self.status = QLabel("Default mapping active.")
        self.status.setWordWrap(True)
        self.status.setObjectName("MutedText")
        footer.addWidget(self.status, 1)
        self.apply_button = QPushButton("Apply mapping")
        self.apply_button.setObjectName("PrimaryButton")
        self.apply_button.setMinimumHeight(44)
        self.apply_button.setMinimumWidth(190)
        self.apply_button.clicked.connect(self.apply_mapping)
        footer.addWidget(self.apply_button)
        outer.addLayout(footer)
        outer.addStretch(1)

        self.set_mapping_config(self._config, emit=False)

    @staticmethod
    def _combo(items):
        combo = QComboBox()
        combo.addItems(items)
        combo.setMinimumHeight(40)
        combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        return combo

    def get_mapping_config(self):
        return deepcopy(self._config)

    def set_mapping_config(self, config, emit=True):
        self._config = normalize_mapping_config(config)
        self._loading = True
        preset = self._config.get("preset", "Default")
        if self.profile.findText(preset) < 0:
            preset = "Custom"
        self.profile.setCurrentText(preset)
        for source, combo in self.button_boxes.items():
            combo.setCurrentText(self._config["buttons"].get(source, "None"))
        for direction, combo in self.dpad_boxes.items():
            combo.setCurrentText(self._config["dpad"].get(direction, f"DPad {direction}"))
        self.invert_left_y.setChecked(self._config["invert_left_y"])
        self.invert_right_y.setChecked(self._config["invert_right_y"])
        self.swap_triggers.setChecked(self._config["swap_triggers"])
        self._loading = False
        if emit:
            self.apply_mapping()

    def _preset_changed(self, preset):
        if self._loading:
            return
        if preset == "Custom":
            self._controls_changed()
            return
        self.set_mapping_config(deepcopy(PRESETS[preset]), emit=True)

    def reset_preset(self):
        preset = self.profile.currentText()
        if preset == "Custom":
            preset = "Default"
        self.set_mapping_config(PRESETS[preset], emit=True)

    def _controls_changed(self, *_):
        if self._loading:
            return
        self._config = {
            "preset": self.profile.currentText(),
            "buttons": {source: combo.currentText() for source, combo in self.button_boxes.items()},
            "dpad": {direction: combo.currentText() for direction, combo in self.dpad_boxes.items()},
            "invert_left_y": self.invert_left_y.isChecked(),
            "invert_right_y": self.invert_right_y.isChecked(),
            "swap_triggers": self.swap_triggers.isChecked(),
        }
        if self.profile.currentText() != "Custom":
            self._loading = True
            self.profile.setCurrentText("Custom")
            self._loading = False
            self._config["preset"] = "Custom"
        self.apply_mapping()

    def apply_mapping(self):
        self._config = normalize_mapping_config(self._config)
        self.mapping_changed.emit(self.get_mapping_config())
        self.status.setText("Mapping applied to the live virtual-controller input route.")
