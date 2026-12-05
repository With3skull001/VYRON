from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QSlider, QMessageBox
from vyron.backends.vigem_backend import ViGEmBackend, ViGEmError
from vyron.backends.base import Xbox360State
from vyron.core.mapping_engine import BUTTON_BITS, map_report
from vyron.core.settings_manager import SettingsManager

class VirtualControllerPage(QWidget):
    def __init__(self, settings=None):
        super().__init__()
        self.backend = ViGEmBackend()
        self.connected = False
        self.state = Xbox360State()
        self.settings = settings or SettingsManager()
        self.mapping_provider = None
        self._test_timer = QTimer(self)
        self._test_timer.setSingleShot(True)
        self._test_timer.timeout.connect(self._finish_auto_test)
        root = QVBoxLayout(self)
        title = QLabel("Virtual Controller")
        title.setObjectName("PageTitle")
        root.addWidget(title)
        card = QFrame(); card.setObjectName("Panel")
        box = QVBoxLayout(card)
        box.addWidget(QLabel("XBOX 360 / XINPUT BACKEND"))
        self.status = QLabel("Nicht verbunden – ViGEmBus wird beim Verbinden geprüft.")
        self.status.setWordWrap(True)
        box.addWidget(self.status)
        deadzone_title = QLabel("STICK DEADZONES")
        deadzone_title.setStyleSheet("color: #22C9E8; font-weight: 700; margin-top: 8px;")
        box.addWidget(deadzone_title)
        self.left_deadzone_label = QLabel()
        box.addWidget(self.left_deadzone_label)
        self.left_deadzone = self._deadzone_slider(
            box, "left_stick_deadzone", self.left_deadzone_label
        )
        self.right_deadzone_label = QLabel()
        box.addWidget(self.right_deadzone_label)
        self.right_deadzone = self._deadzone_slider(
            box, "right_stick_deadzone", self.right_deadzone_label
        )
        row = QHBoxLayout()
        self.connect_button = QPushButton("Connect Xbox Controller")
        self.connect_button.setObjectName("PrimaryButton")
        self.connect_button.clicked.connect(self.toggle_connection)
        row.addWidget(self.connect_button)
        box.addLayout(row)
        self.diagnostic_button = QPushButton("Run automatic report test (A + left stick)")
        self.diagnostic_button.clicked.connect(self.run_auto_test)
        box.addWidget(self.diagnostic_button)
        box.addWidget(QLabel("Test buttons"))
        buttons = QHBoxLayout()
        for name in ("A", "B", "X", "Y", "LB", "RB", "Start", "Back"):
            button = QPushButton(name)
            button.setCheckable(True)
            button.pressed.connect(lambda n=name: self.set_button(n, True))
            button.released.connect(lambda n=name: self.set_button(n, False))
            buttons.addWidget(button)
        box.addLayout(buttons)
        box.addWidget(QLabel("Left stick X"))
        self.lx = self._slider(box, self.update_axes)
        box.addWidget(QLabel("Left stick Y"))
        self.ly = self._slider(box, self.update_axes)
        box.addWidget(QLabel("Right stick X"))
        self.rx = self._slider(box, self.update_axes)
        box.addWidget(QLabel("Right stick Y"))
        self.ry = self._slider(box, self.update_axes)
        root.addWidget(card)
        root.addStretch()

    def _deadzone_slider(self, layout, key, label):
        slider = QSlider(Qt.Horizontal)
        slider.setRange(0, 30)
        slider.setSingleStep(1)
        slider.setValue(int(self.settings.get(key, 8)))
        slider.valueChanged.connect(
            lambda value, k=key, target=label: self._set_deadzone(k, target, value)
        )
        self._update_deadzone_label(key, label, slider.value())
        layout.addWidget(slider)
        return slider

    def _update_deadzone_label(self, key, label, value):
        name = "Left stick" if key == "left_stick_deadzone" else "Right stick"
        label.setText(f"{name} deadzone: {value}%")

    def _set_deadzone(self, key, label, value):
        self.settings.set(key, int(value))
        self._update_deadzone_label(key, label, value)

    def _slider(self, layout, callback):
        slider = QSlider(Qt.Horizontal)
        slider.setRange(-100, 100)
        slider.setValue(0)
        slider.valueChanged.connect(callback)
        layout.addWidget(slider)
        return slider

    def toggle_connection(self):
        if self.connected:
            self.backend.disconnect()
            self.connected = False
            self.status.setText("Virtueller Xbox-Controller getrennt.")
            self.connect_button.setText("Connect Xbox Controller")
            return
        try:
            self.backend.connect()
            self.connected = True
            self.status.setText("Virtueller Xbox-360-Controller verbunden. Windows sollte ihn als XInput-Gerät erkennen.")
            self.connect_button.setText("Disconnect Xbox Controller")
        except ViGEmError as exc:
            self.status.setText(f"Verbindung fehlgeschlagen: {exc}")
        except Exception as exc:
            self.status.setText(f"Unerwarteter Fehler: {exc}")

    def run_auto_test(self):
        if not self.connected:
            self.status.setText("Bitte zuerst den virtuellen Xbox-Controller verbinden.")
            return
        self.state.buttons = BUTTON_BITS["A"]
        self.state.left_x = 32767
        self.state.left_y = 0
        try:
            self.backend.update(self.state)
            diag = self.backend.diagnostics()
            self.status.setText(
                "Automatiktest sendet: A gedrückt + Left Stick X = 100%. "
                f"Attached={diag['attached']}, UserIndex={diag['user_index']}, "
                f"Reportgröße={diag['report_size']} Byte. "
                "Bitte jetzt im Gamepad Tester beobachten; Rücksetzung in 2 Sekunden."
            )
            self._test_timer.start(2000)
        except Exception as exc:
            self.state = Xbox360State()
            self.status.setText(f"Automatiktest fehlgeschlagen: {type(exc).__name__}: {exc}")

    def _finish_auto_test(self):
        self.state = Xbox360State()
        try:
            self.backend.update(self.state)
            diag = self.backend.diagnostics()
            self.status.setText(
                "Automatiktest beendet; Neutral-Report gesendet. "
                f"Attached={diag['attached']}, UserIndex={diag['user_index']}, "
                f"UserIndexResult={diag.get('user_index_result')}, "
                f"Reportgröße={diag['report_size']} Byte."
            )
        except Exception as exc:
            self.status.setText(f"Fehler beim Zurücksetzen: {type(exc).__name__}: {exc}")

    def set_button(self, name, pressed):
        bit = BUTTON_BITS.get(name, 0)
        if pressed:
            self.state.buttons |= bit
        else:
            self.state.buttons &= ~bit
        self._send()

    def update_axes(self, *_):
        self.state.left_x = round(self.lx.value() / 100 * 32767)
        self.state.left_y = round(-self.ly.value() / 100 * 32767)
        self.state.right_x = round(self.rx.value() / 100 * 32767)
        self.state.right_y = round(-self.ry.value() / 100 * 32767)
        self._send()

    def _send(self):
        if self.connected:
            try:
                self.backend.update(self.state)
                self.status.setText(
                    f"Report gesendet: buttons=0x{self.state.buttons:04X}, "
                    f"LT={self.state.left_trigger}, RT={self.state.right_trigger}, "
                    f"LX={self.state.left_x}, LY={self.state.left_y}, "
                    f"RX={self.state.right_x}, RY={self.state.right_y}"
                )
            except Exception as exc:
                self.status.setText(f"Report-Fehler: {type(exc).__name__}: {exc}")


    def release_physical_inputs(self):
        """Send a neutral virtual report after the physical source disconnects or changes."""
        self.state = Xbox360State()
        if self.connected:
            try:
                self.backend.update(self.state)
            except Exception as exc:
                self.status.setText(f"Could not release virtual inputs: {type(exc).__name__}: {exc}")

    def handle_physical_report(self, decoded):
        """Route a decoded physical HID report to the virtual Xbox controller."""
        if not self.connected:
            return
        try:
            active_mapping = self.mapping_provider() if self.mapping_provider else None
            self.state = map_report(
                decoded,
                mapping=active_mapping,
                left_deadzone=self.settings.get("left_stick_deadzone", 8) / 100.0,
                right_deadzone=self.settings.get("right_stick_deadzone", 8) / 100.0,
            )
            self.backend.update(self.state)
            self.status.setText(
                "Physical input routed to virtual Xbox controller. "
                f"Buttons=0x{self.state.buttons:04X}, "
                f"LX={self.state.left_x}, LY={self.state.left_y}, "
                f"RX={self.state.right_x}, RY={self.state.right_y}, "
                f"LT={self.state.left_trigger}, RT={self.state.right_trigger}"
            )
        except Exception as exc:
            self.status.setText(
                f"Input-Routing fehlgeschlagen: {type(exc).__name__}: {exc}"
            )

    def closeEvent(self, event):
        self._test_timer.stop()
        self.backend.disconnect()
        super().closeEvent(event)
