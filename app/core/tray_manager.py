from PySide6.QtWidgets import QSystemTrayIcon, QMenu, QApplication
from PySide6.QtGui import QIcon, QAction

from app.config import settings
from app.utils.resource_path import get_resource_path


class TrayManager:
    """
    Owns the system tray icon, its context menu, and the show/hide/exit
    behavior triggered from it. Keeps MainWindow decoupled from tray
    implementation details.
    """

    def __init__(self, window):
        self.window = window
        self.tray_icon = QSystemTrayIcon(window)
        self._setup()

    def _setup(self):
        icon_path = get_resource_path("assets/icon.ico")
        self.tray_icon.setIcon(QIcon(icon_path))
        self.tray_icon.setToolTip(settings.APP_NAME)

        menu = QMenu()

        show_action = QAction("Show", self.window)
        show_action.triggered.connect(self.restore_window)
        menu.addAction(show_action)

        exit_action = QAction("Exit", self.window)
        exit_action.triggered.connect(self.exit_application)
        menu.addAction(exit_action)

        self.tray_icon.setContextMenu(menu)
        self.tray_icon.activated.connect(self._on_activated)
        self.tray_icon.show()

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            if self.window.isVisible():
                self.window.hide()
            else:
                self.restore_window()

    def restore_window(self):
        self.window.showNormal()
        self.window.activateWindow()
        self.window.raise_()

    def hide(self):
        self.tray_icon.hide()

    def exit_application(self):
        self.tray_icon.hide()
        QApplication.quit()