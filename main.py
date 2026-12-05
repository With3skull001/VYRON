import sys
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication
from vyron.ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("VYRON")
    app.setOrganizationName("VYRON")
    app.setQuitOnLastWindowClosed(False)
    window = MainWindow()
    window.show()
    if "--start-minimized" in sys.argv or window.settings.get("start_minimized", False):
        if window.tray is not None:
            QTimer.singleShot(0, window.hide)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
