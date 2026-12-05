from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar,
    QGridLayout, QGroupBox
)
from PySide6.QtCore import Qt, Signal, QTimer
from vyron.core.input_reader import HidInputReader


class InputTesterPage(QWidget):
    report_received = Signal(dict)

    def __init__(self):
        super().__init__()
        self.reader = None
        self._last_buttons = {}
        self._latest_report = None
        self._display_timer = QTimer(self)
        self._display_timer.setInterval(16)
        self._display_timer.setSingleShot(True)
        self._display_timer.timeout.connect(self._render_latest_report)
        layout = QVBoxLayout(self)
        title = QLabel("Input Tester")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        self.status = QLabel("Connect a controller in Device Manager, then open Input Tester.")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)

        sticks = QHBoxLayout()
        self.stick_labels = {}
        for key, name in (("left", "Left Stick"), ("right", "Right Stick")):
            group = QGroupBox(name)
            grid = QGridLayout(group)
            x_label, y_label = QLabel("X: 0.000"), QLabel("Y: 0.000")
            grid.addWidget(x_label, 0, 0)
            grid.addWidget(y_label, 0, 1)
            self.stick_labels[key] = (x_label, y_label)
            sticks.addWidget(group)
        layout.addLayout(sticks)

        triggers = QHBoxLayout()
        self.trigger_bars = {}
        for key, name in (("l2", "L2 Trigger"), ("r2", "R2 Trigger")):
            group = QGroupBox(name)
            box = QVBoxLayout(group)
            bar = QProgressBar()
            bar.setRange(0, 255)
            bar.setValue(0)
            bar.setFormat("%v / 255")
            box.addWidget(bar)
            self.trigger_bars[key] = bar
            triggers.addWidget(group)
        layout.addLayout(triggers)

        button_group = QGroupBox("Buttons")
        button_layout = QGridLayout(button_group)
        self.button_labels = {}
        names = [
            "Square", "Cross", "Circle", "Triangle", "L1", "R1",
            "L2 digital", "R2 digital", "L3", "R3", "Share", "Options",
            "PS", "Touchpad",
        ]
        for index, name in enumerate(names):
            label = QLabel(f"○  {name}")
            label.setMinimumWidth(130)
            self.button_labels[name] = label
            button_layout.addWidget(label, index // 4, index % 4)
        self.dpad = QLabel("D-Pad: Neutral")
        button_layout.addWidget(self.dpad, 4, 0, 1, 4)
        layout.addWidget(button_group)
        layout.addStretch()

    def set_controller_path(self, path, label="Controller"):
        self.stop_reader()
        if path is None:
            self.status.setText("No controller selected.")
            return
        self.reader = HidInputReader(path, self)
        self.reader.report_received.connect(self.update_report)
        self.reader.reader_status.connect(self.status.setText)
        self.reader.start()
        self.status.setText(f"Starting live input for {label}...")

    def stop_reader(self):
        if self.reader is not None:
            self.reader.stop()
            self.reader = None

    def update_report(self, report):
        # Forward every HID report immediately; throttle only visual widget updates.
        self.report_received.emit(report)
        self._latest_report = report
        if not self._display_timer.isActive():
            self._display_timer.start()

    def _render_latest_report(self):
        report = self._latest_report
        if report is None:
            self._display_timer.stop()
            return
        self.stick_labels["left"][0].setText(f"X: {report['left_x']:+.3f}")
        self.stick_labels["left"][1].setText(f"Y: {report['left_y']:+.3f}")
        self.stick_labels["right"][0].setText(f"X: {report['right_x']:+.3f}")
        self.stick_labels["right"][1].setText(f"Y: {report['right_y']:+.3f}")
        self.trigger_bars["l2"].setValue(report["l2"])
        self.trigger_bars["r2"].setValue(report["r2"])
        for name, pressed in report["buttons"].items():
            if name == "D-Pad":
                self.dpad.setText(f"D-Pad: {pressed}")
            elif name in self.button_labels:
                label = self.button_labels[name]
                desired_text = f"{'●' if pressed else '○'}  {name}"
                if label.text() != desired_text:
                    label.setText(desired_text)
                    label.setStyleSheet(
                        "color: #42D9F5; font-weight: 700;" if pressed else ""
                    )


    def closeEvent(self, event):
        self.stop_reader()
        super().closeEvent(event)
