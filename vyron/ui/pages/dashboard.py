from PySide6.QtCore import Qt, QPointF, QTimer
from PySide6.QtGui import QPainter, QColor, QPen
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QGridLayout,
    QProgressBar, QGroupBox, QSizePolicy
)


class DPadIndicator(QWidget):
    """Compact directional cross that highlights cardinal and diagonal D-pad input."""
    DIRECTIONS = {
        "Up": {"Up"}, "Up-Right": {"Up", "Right"}, "Right": {"Right"},
        "Down-Right": {"Down", "Right"}, "Down": {"Down"},
        "Down-Left": {"Down", "Left"}, "Left": {"Left"},
        "Up-Left": {"Up", "Left"}, "Neutral": set(),
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.direction = "Neutral"
        self.setMinimumSize(118, 118)
        self.setMaximumSize(150, 150)

    def set_direction(self, direction):
        direction = str(direction)
        if direction != self.direction:
            self.direction = direction
            self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        cx, cy = self.width() / 2, self.height() / 2
        arm, thickness, gap = 30, 24, 3
        active = self.DIRECTIONS.get(self.direction, set())
        base = QColor("#263650")
        lit = QColor("#22C9E8")
        parts = {
            "Up": (cx-thickness/2, cy-arm-gap, thickness, arm),
            "Down": (cx-thickness/2, cy+gap, thickness, arm),
            "Left": (cx-arm-gap, cy-thickness/2, arm, thickness),
            "Right": (cx+gap, cy-thickness/2, arm, thickness),
        }
        for name, rect in parts.items():
            painter.setPen(QPen(lit if name in active else QColor("#52627E"), 1.5))
            painter.setBrush(lit if name in active else base)
            painter.drawRoundedRect(*[int(v) for v in rect], 5, 5)
        painter.setPen(QColor("#FFFFFF" if active else "#AAB6CA"))
        painter.setBrush(lit if active else base)
        painter.drawRoundedRect(int(cx-thickness/2), int(cy-thickness/2),
                                thickness, thickness, 5, 5)
        painter.end()


class LiveInputTester(QWidget):
    """Compact dashboard view of the same physical input data as Input Tester."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._latest_report = None
        self._display_timer = QTimer(self)
        self._display_timer.setInterval(33)
        self._display_timer.setSingleShot(True)
        self._display_timer.timeout.connect(self._render_latest_report)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        axes = QHBoxLayout()
        self.stick_labels = {}
        for key, name in (("left", "LEFT STICK"), ("right", "RIGHT STICK")):
            group = QFrame()
            group.setObjectName("StatusCard")
            box = QVBoxLayout(group)
            title = QLabel(name)
            title.setObjectName("SectionLabel")
            box.addWidget(title)
            values = QHBoxLayout()
            x_label, y_label = QLabel("X: +0.000"), QLabel("Y: +0.000")
            x_label.setObjectName("StatusValue")
            y_label.setObjectName("StatusValue")
            values.addWidget(x_label)
            values.addWidget(y_label)
            box.addLayout(values)
            self.stick_labels[key] = (x_label, y_label)
            axes.addWidget(group)
        layout.addLayout(axes)

        triggers = QHBoxLayout()
        self.trigger_bars = {}
        for key, name in (("l2", "L2 Trigger"), ("r2", "R2 Trigger")):
            # Match the standalone Input Tester exactly: QGroupBox + QVBoxLayout
            # + default-text-visible QProgressBar with the same range and format.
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

        button_group = QFrame()
        button_group.setObjectName("StatusCard")
        button_layout = QVBoxLayout(button_group)
        title = QLabel("BUTTONS")
        title.setObjectName("SectionLabel")
        button_layout.addWidget(title)
        stick_row = QHBoxLayout()
        stick_row.setSpacing(28)
        self.left_stick = StickIndicator("LEFT STICK")
        self.right_stick = StickIndicator("RIGHT STICK")
        stick_row.addStretch(1)
        stick_row.addWidget(self.left_stick, 1)
        stick_row.addWidget(self.right_stick, 1)
        stick_row.addStretch(1)
        button_layout.addLayout(stick_row)

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(9)
        self.button_labels = {}
        names = [
            "Square", "Cross", "Circle", "Triangle", "L1", "R1",
            "L2 digital", "R2 digital", "L3", "R3", "Share", "Options",
            "PS", "Touchpad",
        ]
        for index, name in enumerate(names):
            label = QLabel(f"○  {name}")
            label.setObjectName("MutedText")
            label.setMinimumWidth(105)
            self.button_labels[name] = label
            grid.addWidget(label, index // 4, index % 4)
        self.dpad = QLabel("D-Pad: Neutral")
        self.dpad.setObjectName("StatusValue")
        self.dpad_indicator = DPadIndicator()
        dpad_row = QHBoxLayout()
        dpad_row.addWidget(self.dpad)
        dpad_row.addStretch(1)
        dpad_row.addWidget(self.dpad_indicator)
        button_layout.addLayout(dpad_row)
        button_layout.addLayout(grid)
        layout.addWidget(button_group, 1)

    def update_report(self, report):
        # Keep every report for the virtual controller, but render dashboard UI
        # at a bounded 30 Hz so high-rate HID input cannot flood the Qt event queue.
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
                desired = f"D-Pad: {pressed}"
                if self.dpad.text() != desired:
                    self.dpad.setText(desired)
                self.dpad_indicator.set_direction(pressed)
            elif name in self.button_labels:
                label = self.button_labels[name]
                desired_text = f"{'●' if pressed else '○'}  {name}"
                if label.text() != desired_text:
                    label.setText(desired_text)
                    label.setStyleSheet(
                        "color: #42D9F5; font-weight: 700;" if pressed else ""
                    )



class StickIndicator(QWidget):
    """Live circular analog-stick indicator for the dashboard."""
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.title = title
        self.x_value = 0.0
        self.y_value = 0.0
        self.setMinimumSize(125, 125)
        self.setMaximumHeight(160)

    def set_values(self, x_value, y_value):
        try:
            next_x = max(-1.0, min(1.0, float(x_value)))
            next_y = max(-1.0, min(1.0, float(y_value)))
            if abs(next_x - self.x_value) < 0.002 and abs(next_y - self.y_value) < 0.002:
                return
            self.x_value, self.y_value = next_x, next_y
        except (TypeError, ValueError):
            self.x_value = self.y_value = 0.0
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        width, height = self.width(), self.height()
        center_x = width / 2
        center_y = height / 2 + 5
        radius = min(width * 0.31, (height - 28) * 0.34, 48)

        painter.setPen(QColor("#22C9E8"))
        painter.drawText(0, 0, width, 20, Qt.AlignmentFlag.AlignHCenter, self.title)

        painter.setPen(QPen(QColor("#35445D"), 1))
        painter.drawLine(QPointF(center_x - radius, center_y), QPointF(center_x + radius, center_y))
        painter.drawLine(QPointF(center_x, center_y - radius), QPointF(center_x, center_y + radius))
        painter.setBrush(QColor("#101A2A"))
        painter.setPen(QPen(QColor("#52627E"), 2))
        painter.drawEllipse(QPointF(center_x, center_y), radius, radius)
        painter.setPen(QPen(QColor("#35445D"), 1, Qt.PenStyle.DashLine))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(QPointF(center_x, center_y), radius * 0.5, radius * 0.5)

        dot_x = center_x + self.x_value * radius * 0.78
        # The decoder maps upward physical movement to a negative Y value.
        # Screen coordinates grow downward, so add the signed HID Y value.
        dot_y = center_y + self.y_value * radius * 0.78
        painter.setPen(QPen(QColor("#22C9E8"), 2))
        painter.setBrush(QColor("#6474A0"))
        painter.drawEllipse(QPointF(dot_x, dot_y), 8, 8)
        painter.setPen(QColor("#AAB6CA"))
        painter.drawText(0, height - 18, width, 16, Qt.AlignmentFlag.AlignHCenter,
                         f"X {self.x_value:+.2f}   Y {self.y_value:+.2f}")
        painter.end()


class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        self.rgb_color = "#22C9E8"
        self.active_effect = "Static"
        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        title = QLabel("Dashboard")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        cards = QGridLayout()
        cards.setSpacing(12)
        self.physical = self._status_card("PHYSICAL CONTROLLER", "Not connected")
        self.virtual = self._status_card("VIRTUAL XBOX", "Not connected")
        self.profile = self._status_card("ACTIVE PROFILE", "Default / none")
        self.effect = self._status_card("RGB EFFECT", "Static")
        for column, item in enumerate((self.physical, self.virtual, self.profile, self.effect)):
            cards.addWidget(item["frame"], 0, column)
        layout.addLayout(cards)

        body = QHBoxLayout()
        body.setSpacing(14)
        input_card = QFrame()
        input_card.setObjectName("Panel")
        input_layout = QVBoxLayout(input_card)
        heading = QLabel("LIVE INPUT TESTER")
        heading.setObjectName("SectionLabel")
        input_layout.addWidget(heading)
        self.input_status = QLabel("Connect a controller in Device Manager to see live input.")
        self.input_status.setObjectName("MutedText")
        input_layout.addWidget(self.input_status)
        self.input_tester = LiveInputTester()
        input_layout.addWidget(self.input_tester, 1)

        rgb_card = QFrame()
        rgb_card.setObjectName("Panel")
        rgb_card.setMinimumWidth(210)
        rgb_layout = QVBoxLayout(rgb_card)
        rgb_layout.addWidget(QLabel("RGB PREVIEW", objectName="SectionLabel"))
        self.rgb_swatch = QFrame()
        self.rgb_swatch.setMinimumHeight(110)
        self.rgb_swatch.setObjectName("RgbSwatch")
        rgb_layout.addWidget(self.rgb_swatch)
        self.rgb_name = QLabel("Static")
        self.rgb_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        rgb_layout.addWidget(self.rgb_name)
        self.rgb_note = QLabel("Preview of the active lighting profile")
        self.rgb_note.setObjectName("MutedText")
        self.rgb_note.setWordWrap(True)
        self.rgb_note.setAlignment(Qt.AlignmentFlag.AlignCenter)
        rgb_layout.addWidget(self.rgb_note)
        body.addWidget(input_card, 3)
        body.addWidget(rgb_card, 1)
        layout.addLayout(body, 1)

    def _status_card(self, heading, value):
        frame = QFrame()
        frame.setObjectName("StatusCard")
        box = QVBoxLayout(frame)
        box.setContentsMargins(12, 10, 12, 10)
        box.setSpacing(5)
        top = QLabel(heading)
        top.setObjectName("SectionLabel")
        label = QLabel(value)
        label.setObjectName("StatusValue")
        label.setWordWrap(True)
        box.addWidget(top)
        box.addWidget(label)
        return {"frame": frame, "label": label}

    def set_active_effect(self, effect):
        self.active_effect = str(effect)
        self.effect["label"].setText(self.active_effect)
        self.rgb_name.setText(self.active_effect)
        self._refresh_rgb_swatch()

    def set_physical_status(self, connected, label=""):
        self.physical["label"].setText(
            label if connected and label else ("Connected" if connected else "Not connected")
        )
        self.input_status.setText(
            f"Receiving live input from {label}." if connected and label
            else ("Controller connected. Waiting for input…" if connected
                  else "Connect a controller in Device Manager to see live input.")
        )

    def set_virtual_status(self, connected):
        self.virtual["label"].setText(
            "Xbox 360 / XInput ready" if connected else "Not connected"
        )

    def set_profile(self, name):
        self.profile["label"].setText(name or "No active profile")

    def update_report(self, report):
        self.input_tester.update_report(report)
        self.input_tester.left_stick.set_values(
            report.get("left_x", 0), report.get("left_y", 0)
        )
        self.input_tester.right_stick.set_values(
            report.get("right_x", 0), report.get("right_y", 0)
        )
        self.input_status.setText("Live input received")

    def set_appearance(self, accent, rgb_enabled=True):
        self._refresh_rgb_swatch()

    def set_rgb_color(self, color):
        self.rgb_color = color if isinstance(color, str) and color.startswith("#") else "#22C9E8"
        self._refresh_rgb_swatch()

    def _refresh_rgb_swatch(self):
        palettes = {
            "Fire": ("#6B1608", "#E04412", "#FF8A1C", "#FFD35A"),
            "Police": ("#D71935", "#D71935", "#173BCE", "#173BCE"),
            "Rainbow": ("#FF3434", "#FFD43B", "#38D878", "#397BFF", "#A64DFF"),
            "Color Flow": ("#22C9E8", "#397BFF", "#7768FF", "#B05AFF"),
            "Strobe": (self.rgb_color, self.rgb_color, "#111827", "#111827"),
            "Static": (self.rgb_color, self.rgb_color, self.rgb_color),
            "Breathing": (self.rgb_color, self.rgb_color, self.rgb_color),
            "Pulse": (self.rgb_color, self.rgb_color, self.rgb_color),
            "Random": ("#F0446B", "#F6B73C", "#39C98A", "#527BFF", "#A85BEE"),
        }
        stops = palettes.get(self.active_effect, (self.rgb_color, self.rgb_color))
        count = len(stops)
        gradient = ", ".join(
            f"stop:{i/(count-1):.2f} {color}" for i, color in enumerate(stops)
        ) if count > 1 else f"stop:0 {stops[0]}, stop:1 {stops[0]}"
        self.rgb_swatch.setStyleSheet(
            "QFrame#RgbSwatch { border-radius: 12px; border: 1px solid #35435C; "
            f"background: qlineargradient(x1:0,y1:0,x2:1,y2:0, {gradient}); }}"
        )
