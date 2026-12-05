from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QListWidget, QHBoxLayout
from vyron.core.device_detector import DeviceDetector


class DeviceManagerPage(QWidget):
    device_selected = Signal(object)
    disconnect_requested = Signal()

    def __init__(self):
        super().__init__()
        self.detector = DeviceDetector()
        self.found = []
        layout = QVBoxLayout(self)
        title = QLabel("Device Manager")
        title.setObjectName("PageTitle")
        layout.addWidget(title)
        self.devices = QListWidget()
        layout.addWidget(self.devices)

        actions = QHBoxLayout()
        scan = QPushButton("Scan HID devices")
        scan.clicked.connect(self.scan)
        actions.addWidget(scan)
        connect = QPushButton("Connect selected")
        connect.setObjectName("PrimaryButton")
        connect.clicked.connect(self._connect_selected)
        actions.addWidget(connect)
        disconnect = QPushButton("Disconnect")
        disconnect.clicked.connect(self.disconnect_requested.emit)
        actions.addWidget(disconnect)
        layout.addLayout(actions)

        self.note = QLabel("Scan devices, select the active input endpoint, then connect. Scanning is read-only and does not send LED commands.")
        self.note.setWordWrap(True)
        layout.addWidget(self.note)
        layout.addStretch()
        self.scan()

    def _connect_selected(self):
        row = self.devices.currentRow()
        if 0 <= row < len(self.found):
            self.device_selected.emit(self.found[row])
        else:
            self.note.setText("Please select a controller endpoint first.")

    def scan(self):
        self.devices.clear()
        self.found, error = self.detector.scan()
        if error:
            self.note.setText(f"HID scan unavailable: {error}")
            return
        for d in self.found:
            state = f"LIVE INPUT · {d.input_report_length} B" if d.input_active else "NO INPUT DETECTED"
            self.devices.addItem(
                f"{state}  |  {d.product_string}  |  {d.vendor_id:04X}:{d.product_id:04X}  |  {d.path.decode(errors='replace')[-22:]}"
            )
        if not self.found:
            self.devices.addItem("No compatible controller found.")
            self.note.setText("No compatible HID controller found. Pair it via Bluetooth and scan again.")
        else:
            self.devices.setCurrentRow(0)
            active = sum(1 for d in self.found if d.input_active)
            self.note.setText(f"Found {len(self.found)} candidate HID endpoint(s); {active} delivered live input during scan. Select the LIVE INPUT endpoint for your controller, then Connect selected.")
