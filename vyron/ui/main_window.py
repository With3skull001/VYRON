from pathlib import Path
import sys

from PySide6.QtCore import QTimer, Qt, QPropertyAnimation, QEasingCurve
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QStackedWidget,
    QLabel, QSystemTrayIcon, QMenu, QApplication, QSizePolicy
)
from PySide6.QtGui import QIcon, QAction, QPixmap, QPainter, QPainterPath, QColor, QLinearGradient, QPen

from vyron.core.controller_manager import ControllerManager
from vyron.core.settings_manager import SettingsManager
from .pages.dashboard import DashboardPage
from .pages.rgb_studio import RGBStudioPage
from .pages.profiles import ProfilesPage
from .pages.device_manager import DeviceManagerPage
from .pages.input_tester import InputTesterPage
from .pages.button_mapping import ButtonMappingPage
from .pages.settings import SettingsPage
from .pages.virtual_controller import VirtualControllerPage


class GlitchBrand(QWidget):
    """Configurable, lightweight VYRON wordmark animation."""
    def __init__(self, parent=None, settings=None):
        super().__init__(parent)
        self.setMinimumHeight(76)
        self.setMaximumHeight(84)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.settings = settings
        self._phase = 0
        self._enabled = True
        self._glitch_frequency = 3
        self._timer = QTimer(self)
        self._timer.setInterval(48)
        self._timer.timeout.connect(self._animate)
        self._timer.start()

    def apply_settings(self, values=None):
        values = values or {}
        enabled = bool(values.get("ui_animations", True) and values.get("glitch_enabled", True))
        self._enabled = enabled
        speed = max(50, min(150, int(values.get("animation_speed", 100))))
        self._timer.setInterval(max(25, int(48 * 100 / speed)))
        if enabled and not self._timer.isActive(): self._timer.start()
        elif not enabled and self._timer.isActive(): self._timer.stop()
        self._glitch_frequency = max(1, min(10, int(values.get("glitch_frequency", 3))))
        self.update()

    def _animate(self):
        self._phase = (self._phase + 1) % 120
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()
        font = painter.font()
        font.setFamily("Segoe UI")
        font.setBold(True)
        font.setLetterSpacing(font.SpacingType.AbsoluteSpacing, 3.2)
        font.setPixelSize(max(29, min(38, int(rect.height() * 0.49))))
        painter.setFont(font)
        text = "VYRON"
        align = Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter

        # Brief bursts only; frequency is user-configurable and never runs constantly.
        interval = max(18, 120 - getattr(self, "_glitch_frequency", 3) * 9)
        burst = (self._phase % interval) in (0, 1)
        jitter = ((self._phase * 7) % 5) - 2

        if burst and self._enabled:
            painter.save()
            painter.setPen(QColor(34, 201, 232, 220))
            painter.drawText(rect.adjusted(-5 + jitter, -1, -5 + jitter, 1), align, text)
            painter.setPen(QColor(176, 90, 255, 215))
            painter.drawText(rect.adjusted(5 - jitter, 1, 5 - jitter, -1), align, text)
            painter.restore()

            # Multiple offset scan slices produce a stronger digital tearing effect.
            slices = [
                (0.18, 0.27, -8, QColor("#22C9E8")),
                (0.39, 0.46, 7, QColor("#B05AFF")),
                (0.62, 0.69, -5, QColor("#22C9E8")),
                (0.79, 0.84, 6, QColor("#B05AFF")),
            ]
            for top, bottom, shift, color in slices:
                painter.save()
                y = int(rect.height() * top)
                h = max(2, int(rect.height() * (bottom - top)))
                painter.setClipRect(0, y, rect.width(), h)
                painter.setPen(color)
                painter.drawText(rect.adjusted(shift, 0, shift, 0), align, text)
                painter.restore()

            # Short dark cut lines add a digital signal-break impression.
            painter.setPen(QPen(QColor(9, 13, 24, 210), 2))
            painter.drawLine(int(rect.width() * 0.17), int(rect.height() * 0.31), int(rect.width() * 0.83), int(rect.height() * 0.31))
            painter.drawLine(int(rect.width() * 0.24), int(rect.height() * 0.73), int(rect.width() * 0.76), int(rect.height() * 0.73))

        gradient = QLinearGradient(0, 0, rect.width(), 0)
        gradient.setColorAt(0.0, QColor("#FFFFFF"))
        gradient.setColorAt(0.55, QColor("#F4F2FF"))
        gradient.setColorAt(1.0, QColor("#D8D0FF"))
        painter.setPen(QPen(gradient, 1))
        painter.drawText(rect, align, text)
        painter.end()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = SettingsManager()
        self._allow_exit = False
        self.setWindowTitle("VYRON – Controller Engine")
        self.resize(1240, 800)
        self.setMinimumSize(940, 620)
        self.base_dir = Path(__file__).resolve().parents[1]
        icon_path = self.base_dir / "resources" / "icons" / "vyron.ico"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        root = QWidget(); self.setCentralWidget(root)
        outer = QHBoxLayout(root); outer.setContentsMargins(0, 0, 0, 0); outer.setSpacing(0)
        sidebar = QWidget(); sidebar.setObjectName("Sidebar"); sidebar.setFixedWidth(232)
        side = QVBoxLayout(sidebar)
        brand = GlitchBrand(settings=self.settings)
        self.brand = brand
        subtitle = QLabel("C O N T R O L L E R   E N G I N E")
        subtitle.setObjectName("BrandSubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        side.addWidget(brand)
        side.addWidget(subtitle)
        side.addSpacing(24)

        self.controller_manager = ControllerManager()
        self.stack = QStackedWidget()
        rgb_page = RGBStudioPage(self.controller_manager)
        virtual_page = VirtualControllerPage(self.settings)
        mapping_page = ButtonMappingPage()
        profiles_page = ProfilesPage(rgb_page, virtual_page, mapping_page, self.settings)
        self.profiles_page = profiles_page
        settings_page = SettingsPage(self.settings)
        settings_page.ui_settings_changed.connect(self._apply_ui_settings)
        pages = [
            ("Dashboard", DashboardPage()),
            ("RGB Studio", rgb_page),
            ("Virtual Controller", virtual_page),
            ("Profiles", profiles_page),
            ("Device Manager", DeviceManagerPage()),
            ("Input Tester", InputTesterPage()),
            ("Mapping Studio", mapping_page),
            ("Settings", settings_page),
        ]
        self.device_page = next(page for label, page in pages if label == "Device Manager")
        self.virtual_page = virtual_page
        self.virtual_page.mapping_provider = mapping_page.get_mapping_config
        # VirtualControllerPage reads the latest mapping config for every physical report.
        self.rgb_page = rgb_page
        self.dashboard_page = pages[0][1]
        self.input_page = next(page for label, page in pages if label == "Input Tester")
        self.dashboard_page.set_active_effect(self.rgb_page.settings.effect)
        self.rgb_page.effect_changed.connect(self.dashboard_page.set_active_effect)
        self.rgb_page.preview_changed.connect(self.dashboard_page.set_rgb_color)
        self.controller_manager.connection_changed.connect(lambda connected, label: self.dashboard_page.set_physical_status(connected, label))
        self.virtual_page.connect_button.clicked.connect(lambda: QTimer.singleShot(100, self._sync_virtual_status))
        self.profiles_page.list.currentItemChanged.connect(lambda current, _previous: self.dashboard_page.set_profile(current.text() if current else None))

        for label, page in pages:
            button = QPushButton(label); button.setObjectName("NavButton"); button.setCheckable(True)
            button.clicked.connect(lambda checked=False, p=page, b=button: self.navigate(p, b))
            side.addWidget(button); self.stack.addWidget(page)
            if label == "Dashboard":
                self.navigate(page, button)

        # Route each physical report to the virtual controller before any dashboard
        # presentation work; the dashboard itself coalesces visual updates to 30 Hz.
        self.input_page.report_received.connect(self.virtual_page.handle_physical_report)
        self.input_page.report_received.connect(self.dashboard_page.update_report)
        self.device_page.device_selected.connect(self._select_device)
        self.device_page.disconnect_requested.connect(self._disconnect_physical)
        self.controller_manager.status_changed.connect(self._set_status)
        self.controller_manager.connection_changed.connect(self._physical_connection_changed)

        side.addStretch()
        credit = QLabel("VYRON v1.0.2 BETA\nOne Controller. Total Control.")
        credit.setObjectName("SidebarFooter"); side.addWidget(credit)
        content_host = QWidget()
        content_host.setObjectName("ContentHost")
        content_layout = QVBoxLayout(content_host)
        content_layout.setContentsMargins(18, 14, 18, 16)
        content_layout.setSpacing(0)
        content_layout.addWidget(self.stack)
        outer.addWidget(sidebar)
        outer.addWidget(content_host, 1)
        self._page_opacity = None
        self._page_animation = None
        self.setStyleSheet(self._stylesheet())
        self._apply_ui_settings({k: self.settings.get(k) for k in ("ui_animations", "page_transitions", "glitch_enabled", "ambient_glow", "accent_color", "animation_speed", "glitch_frequency", "glow_intensity")})
        self._create_tray(icon_path)

        # Restore in a single ordered startup pass. Fixed independent timers could race:
        # profile loading might run before HID auto-connect has finished.
        QTimer.singleShot(700, self._restore_startup_state)

    def _restore_startup_state(self):
        if self.settings.get("auto_connect_last", True):
            self._auto_connect_last()
        if self.settings.get("auto_load_last_profile", True):
            self._auto_load_last_profile()

    def _make_tray_icon(self):
        """Create a crisp VYRON V mark so the tray icon is never blank/generic."""
        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#090D18"))
        painter.drawRoundedRect(3, 3, 58, 58, 14, 14)
        path = QPainterPath()
        path.moveTo(13, 15)
        path.lineTo(24, 15)
        path.lineTo(32, 39)
        path.lineTo(41, 15)
        path.lineTo(52, 15)
        path.lineTo(36, 51)
        path.lineTo(27, 51)
        path.closeSubpath()
        gradient = QLinearGradient(13, 15, 52, 51)
        gradient.setColorAt(0.0, QColor("#22C9E8"))
        gradient.setColorAt(0.52, QColor("#7768FF"))
        gradient.setColorAt(1.0, QColor("#B05AFF"))
        painter.setBrush(gradient)
        painter.drawPath(path)
        painter.end()
        return QIcon(pixmap)

    def _create_tray(self, icon_path):
        self.tray = None
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        icon = QIcon(str(icon_path)) if icon_path.exists() else self._make_tray_icon()
        if icon.isNull():
            icon = self._make_tray_icon()
        self.setWindowIcon(icon)
        self.tray = QSystemTrayIcon(icon, self)
        self.tray.setToolTip("VYRON – Controller Engine")
        menu = QMenu()
        show_action = QAction("Open VYRON", self)
        show_action.triggered.connect(self.show_from_tray)
        exit_action = QAction("Exit VYRON", self)
        exit_action.triggered.connect(self.exit_application)
        menu.addAction(show_action)
        menu.addSeparator()
        menu.addAction(exit_action)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._tray_activated)
        self.tray.show()

    def _auto_load_last_profile(self):
        profile_name = self.settings.get("last_active_profile")
        if not profile_name:
            return
        try:
            self.profiles_page.refresh(select_name=profile_name)
            matches = self.profiles_page.list.findItems(
                str(profile_name), Qt.MatchFlag.MatchExactly
            )
            if not matches:
                self.device_page.note.setText(
                    f"Auto-load profile: '{profile_name}' was not found."
                )
                return
            self.profiles_page.list.setCurrentItem(matches[0])
            self.profiles_page.load_profile()
            self.profiles_page.status.setText(
                f"Last active profile '{profile_name}' loaded automatically."
            )
        except Exception as exc:
            self.device_page.note.setText(
                f"Auto-load profile failed: {type(exc).__name__}: {exc}"
            )

    def _tray_activated(self, reason):
        if reason in (QSystemTrayIcon.ActivationReason.Trigger, QSystemTrayIcon.ActivationReason.DoubleClick):
            self.show_from_tray()

    def show_from_tray(self):
        self.showNormal(); self.raise_(); self.activateWindow()

    def exit_application(self):
        self._allow_exit = True
        self.close()
        app = QApplication.instance()
        if app is not None:
            app.quit()

    def _device_record(self, info):
        path = info.path
        if isinstance(path, str):
            path_hex = path.encode("utf-8", errors="replace").hex()
        else:
            path_hex = bytes(path).hex()
        return {
            "path_hex": path_hex,
            "vendor_id": int(info.vendor_id),
            "product_id": int(info.product_id),
            "product_string": info.product_string,
            "manufacturer_string": info.manufacturer_string,
        }

    def _select_device(self, info):
        # Stop the previous reader and release any held virtual buttons before switching.
        self.input_page.stop_reader()
        self.virtual_page.release_physical_inputs()
        if self.controller_manager.connected:
            # Emit the disconnect transition so RGB can queue its active effect
            # and resume it automatically when the newly selected device opens.
            self.controller_manager.disconnect()
        ok = self.controller_manager.connect_device(info)
        if ok:
            self.settings.set("last_device", self._device_record(info))
            self.input_page.set_controller_path(info.path, info.product_string)
        if self.device_page is not None:
            self.device_page.note.setText(
                f"Connected to {info.product_string} ({info.vendor_id:04X}:{info.product_id:04X})."
                if ok else "Connection failed. Check the status message and try another endpoint."
            )

    def _auto_connect_last(self):
        record = self.settings.get("last_device")
        if not isinstance(record, dict):
            return
        try:
            devices, error = self.device_page.detector.scan()
            if error:
                self.device_page.note.setText(f"Auto-connect scan failed: {error}")
                return
            target_path = bytes.fromhex(record.get("path_hex", ""))
            match = next((d for d in devices if target_path and d.path == target_path), None)
            if match is None:
                vid, pid = int(record.get("vendor_id", -1)), int(record.get("product_id", -1))
                product = str(record.get("product_string", "")).casefold()
                candidates = [d for d in devices if d.vendor_id == vid and d.product_id == pid]
                match = next((d for d in candidates if d.product_string.casefold() == product), None)
                if match is None and len(candidates) == 1:
                    match = candidates[0]
            if match is None:
                self.device_page.note.setText("Auto-connect: previously used controller was not found. Select it in Device Manager.")
                return
            self._select_device(match)
            if self.controller_manager.connected:
                if not self.virtual_page.connected:
                    self.virtual_page.toggle_connection()
                self.device_page.note.setText(f"Auto-connected to {match.product_string}; virtual Xbox controller is ready.")
        except Exception as exc:
            self.device_page.note.setText(f"Auto-connect failed: {type(exc).__name__}: {exc}")

    def _physical_connection_changed(self, connected, _label):
        self.dashboard_page.set_physical_status(connected, _label)
        if not connected:
            self.input_page.stop_reader()
            self.virtual_page.release_physical_inputs()

    def _disconnect_physical(self):
        self.input_page.stop_reader()
        self.virtual_page.release_physical_inputs()
        self.controller_manager.disconnect()

    def _sync_virtual_status(self):
        self.dashboard_page.set_virtual_status(self.virtual_page.connected)

    def _apply_ui_settings(self, values):
        self.brand.apply_settings(values)
        accent = values.get("accent_color") or "#7768FF"
        self.dashboard_page.set_appearance(accent, True)
        if values.get("page_transitions", True) and values.get("ui_animations", True):
            self._transitions_enabled = True
        else:
            self._transitions_enabled = False
        stylesheet = self._stylesheet().replace("#7768FF", accent)
        if values.get("ambient_glow", False):
            intensity = max(0, min(100, int(values.get("glow_intensity", 25))))
            alpha = int(20 + intensity * 0.75)
            glow = f"#ContentHost {{ background: qradialgradient(cx:0.88, cy:0.08, radius:1.15, fx:0.88, fy:0.08, stop:0 rgba(119,104,255,{alpha}), stop:0.55 rgba(34,201,232,{int(alpha*0.22)}), stop:1 #090D18); }}"
            stylesheet += "\n" + glow
        self.setStyleSheet(stylesheet)

    def _set_status(self, message):
        page = self.stack.widget(0)
        if hasattr(page, "device_label"):
            page.device_label.setText(message)

    def closeEvent(self, event):
        # The close button follows the user's setting exactly.
        # If tray minimization is enabled and a tray is available, keep VYRON alive.
        minimize_on_close = (
            not self._allow_exit
            and bool(self.settings.get("minimize_to_tray", False))
            and self.tray is not None
            and self.tray.isVisible()
        )
        if minimize_on_close:
            self.hide()
            self.tray.showMessage(
                "VYRON",
                "VYRON läuft weiter im Infobereich.",
                QSystemTrayIcon.MessageIcon.Information,
                2500,
            )
            event.ignore()
            return

        # Otherwise perform a real shutdown. QuitOnLastWindowClosed is disabled
        # for tray support, so explicitly quit the Qt event loop after cleanup.
        if self.tray is not None:
            self.tray.hide()
        if hasattr(self, "input_page"):
            self.input_page.stop_reader()
        if hasattr(self, "virtual_page"):
            self.virtual_page.backend.disconnect()
            self.virtual_page.connected = False
        self.controller_manager.close()
        event.accept()

        app = QApplication.instance()
        if app is not None:
            QTimer.singleShot(0, app.quit)

    def navigate(self, page, button):
        if self.stack.currentWidget() is page:
            for nav in self.findChildren(QPushButton, "NavButton"):
                nav.setChecked(nav is button)
            return
        self.stack.setCurrentWidget(page)
        for nav in self.findChildren(QPushButton, "NavButton"):
            nav.setChecked(nav is button)

        # Short, low-cost fade on page changes; no perpetual animation.
        if not getattr(self, "_transitions_enabled", True):
            self.stack.setGraphicsEffect(None)
            return
        from PySide6.QtWidgets import QGraphicsOpacityEffect
        if self._page_animation is not None:
            self._page_animation.stop()
        effect = QGraphicsOpacityEffect(self.stack)
        self.stack.setGraphicsEffect(effect)
        effect.setOpacity(0.12)
        animation = QPropertyAnimation(effect, b"opacity", self)
        speed = max(50, min(150, int(self.settings.get("animation_speed", 100))))
        animation.setDuration(max(140, int(320 * 100 / speed)))
        animation.setStartValue(0.12)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        animation.finished.connect(lambda: self.stack.setGraphicsEffect(None))
        self._page_animation = animation
        animation.start()

    def _stylesheet(self):
        return """
        QMainWindow, QWidget {
            background: #090D18;
            color: #E8ECF5;
            font-family: "Segoe UI";
            font-size: 10pt;
        }
        QLabel {
            background: transparent;
            border: none;
        }
        #Sidebar {
            background: #070A12;
            border-right: 1px solid #202A3D;
        }
        #BrandSubtitle {
            color: #22C9E8;
            font-size: 8pt;
            font-weight: 800;
            letter-spacing: 1px;
            padding: 2px 4px 8px 4px;
        }
        #SidebarFooter {
            color: #8491AA;
            padding: 14px 12px;
            font-size: 8pt;
            border-top: 1px solid #202A3D;
        }
        #ContentHost {
            background: #090D18;
        }
        #PageTitle {
            color: #F2F4FF;
            font-size: 23pt;
            font-weight: 800;
            padding: 8px 0 15px 0;
        }
        #MutedText {
            color: #9AA7BD;
        }
        #NavButton {
            text-align: left;
            padding: 12px 14px;
            margin: 2px 10px;
            border: 1px solid transparent;
            border-radius: 9px;
            color: #AEB8CB;
            background: transparent;
        }
        #NavButton:hover {
            background: #141D2D;
            border-color: #26344B;
            color: #FFFFFF;
        }
        #NavButton:checked {
            background: #211B3D;
            color: #35D4EE;
            font-weight: 700;
            border: 1px solid #3D326B;
            border-left: 3px solid #7768FF;
        }
        #StatusCard {
            background: #101827;
            border: 1px solid #293750;
            border-radius: 12px;
        }
        #StatusValue { color: #F2F4FF; font-size: 11pt; font-weight: 700; }
        #SectionLabel { color: #22C9E8; font-size: 8pt; font-weight: 800; letter-spacing: 1px; }
        #Panel {
            background: #111A2B;
            border: 1px solid #293750;
            border-radius: 14px;
            padding: 18px;
        }
        QGroupBox {
            background: #0D1422;
            border: 1px solid #293750;
            border-radius: 11px;
            margin-top: 13px;
            padding: 12px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 13px;
            padding: 0 6px;
            color: #35CDE8;
            font-weight: 700;
        }
        QPushButton {
            background: #151F32;
            border: 1px solid #2B3A55;
            border-radius: 9px;
            padding: 9px 13px;
        }
        QPushButton:hover {
            background: #202D46;
            border-color: #35CDE8;
        }
        QPushButton:pressed {
            background: #29214B;
            border-color: #7768FF;
        }
        QPushButton:checked {
            background: #30245B;
            border-color: #7768FF;
        }
        #PrimaryButton {
            background: #7768FF;
            color: #FFFFFF;
            font-weight: 800;
            padding: 12px 16px;
            border: 1px solid #8B7EFF;
            border-radius: 9px;
        }
        #PrimaryButton:hover {
            background: #897BFF;
            border-color: #22C9E8;
        }
        QComboBox, QListWidget {
            background: #111A2B;
            border: 1px solid #2B3A55;
            border-radius: 8px;
            padding: 7px 9px;
            selection-background-color: #30245B;
        }
        QComboBox:hover, QListWidget:hover {
            border-color: #526687;
        }
        QComboBox::drop-down {
            border: 0;
            width: 25px;
        }
        QSlider {
            background: transparent;
        }
        QSlider::groove:horizontal {
            height: 6px;
            background: transparent;
            border: 1px solid #35435C;
            border-radius: 3px;
        }
        QSlider::handle:horizontal {
            background: #22C9E8;
            width: 15px;
            margin: -5px 0;
            border-radius: 7px;
        }
        QCheckBox {
            spacing: 10px;
            padding: 7px;
        }
        QCheckBox::indicator {
            width: 17px;
            height: 17px;
            border: 1px solid #52617A;
            border-radius: 5px;
            background: #111A2B;
        }
        QCheckBox::indicator:checked {
            background: #7768FF;
            border-color: #22C9E8;
        }
        QProgressBar {
            background: #111A2B;
            border: 1px solid #2B3A55;
            border-radius: 6px;
            text-align: center;
        }
        QProgressBar::chunk {
            background: #7768FF;
            border-radius: 5px;
        }
        QScrollBar:vertical {
            background: #090D18;
            width: 9px;
            margin: 2px;
        }
        QScrollBar::handle:vertical {
            background: #35435C;
            min-height: 28px;
            border-radius: 4px;
        }
        QScrollBar::handle:vertical:hover {
            background: #7768FF;
        }
        """
