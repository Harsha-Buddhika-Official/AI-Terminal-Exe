import sys
from PySide6.QtWidgets import QApplication

from app.ui.main_window import MainWindow


class Application:
    """Wraps QApplication setup and the main window lifecycle."""

    def __init__(self):
        self.qt_app = QApplication(sys.argv)
        self.main_window = MainWindow()

    def run(self) -> int:
        self.main_window.show()
        return self.qt_app.exec()