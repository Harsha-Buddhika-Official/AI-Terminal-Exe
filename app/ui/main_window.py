from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout
from PySide6.QtCore import Qt, QEvent
from PySide6.QtGui import QShortcut, QKeySequence

from app.config import settings
from app.ui.title_bar import TitleBar
from app.ui.terminal_widget import TerminalWidget
from app.ui.styles.terminal_style import get_main_window_stylesheet
from app.ui.window_resize_handler import WindowResizeHandler
from app.core.tray_manager import TrayManager
from app.core.command_router import CommandRouter
from app.core.ai_controller import AIController


class MainWindow(QMainWindow):
    """
    Frameless application window. Assembles the UI, wires signals to
    the appropriate controller/manager, and delegates all behavior
    logic to dedicated classes instead of implementing it here.
    """

    def __init__(self):
        super().__init__()
        self._current_opacity = settings.TERMINAL_BACKGROUND_OPACITY
        self._resize_handler = WindowResizeHandler(self)
        self._current_theme = settings.DEFAULT_THEME  

        self._configure_window()
        self._build_ui()

        self.ai_controller = AIController(self.terminal)
        self.command_router = CommandRouter(self, self.ai_controller)
        self.tray_manager = TrayManager(self)

        self._connect_signals()
        self._setup_shortcuts()
        self._show_welcome_message()

    def _configure_window(self):
        self.setWindowTitle(settings.APP_NAME)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT)
        self.setMinimumSize(settings.WINDOW_MIN_WIDTH, settings.WINDOW_MIN_HEIGHT)
        self.setMouseTracking(True)

    def _build_ui(self):
        self.container = QWidget()
        self.container.setObjectName("mainContainer")
        self.container.setAttribute(Qt.WA_StyledBackground, True)  # ADD THIS
        self.container.setStyleSheet(get_main_window_stylesheet())

        layout = QVBoxLayout(self.container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.title_bar = TitleBar(title=settings.APP_NAME)
        self.terminal = TerminalWidget()

        layout.addWidget(self.title_bar)
        layout.addWidget(self.terminal)

        self.setCentralWidget(self.container)

        self.container.setMouseTracking(True)
        self.title_bar.setMouseTracking(True)
        self.terminal.setMouseTracking(True)

        self.container.installEventFilter(self)
        self.title_bar.installEventFilter(self)
        self.terminal.installEventFilter(self)

    def _connect_signals(self):
        self.title_bar.minimize_clicked.connect(lambda: self.hide())
        self.title_bar.maximize_clicked.connect(self._toggle_maximize)
        self.title_bar.close_clicked.connect(self.close)
        self.terminal.command_entered.connect(self.command_router.handle)

    def _setup_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+E"), self).activated.connect(self.close)
        QShortcut(QKeySequence("Ctrl+Z"), self).activated.connect(self.ai_controller.stop_response)
        QShortcut(QKeySequence("Ctrl+H"), self).activated.connect(lambda: self.hide())
        QShortcut(QKeySequence("Ctrl+I"), self).activated.connect(self._toggle_theme)
        QShortcut(QKeySequence("Ctrl+="), self).activated.connect(
            lambda: self._adjust_opacity(settings.OPACITY_STEP)
        )
        QShortcut(QKeySequence("Ctrl+-"), self).activated.connect(
            lambda: self._adjust_opacity(-settings.OPACITY_STEP)
        )

    def closeEvent(self, event):
        self.tray_manager.hide()
        event.accept()
        from PySide6.QtWidgets import QApplication
        QApplication.quit()

    def _toggle_maximize(self):
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    def _adjust_opacity(self, delta: float):
        new_opacity = round(self._current_opacity + delta, 2)
        new_opacity = max(settings.OPACITY_MIN, min(settings.OPACITY_MAX, new_opacity))
        self._current_opacity = new_opacity

        self.terminal.apply_opacity(new_opacity)
        self.title_bar.apply_opacity(new_opacity)
        self.container.setStyleSheet(get_main_window_stylesheet(new_opacity))

    def _toggle_theme(self):
        self._current_theme = "light" if self._current_theme == "dark" else "dark"

        self.terminal.apply_theme(self._current_theme)
        self.title_bar.apply_theme(self._current_theme)
        self.container.setStyleSheet(
            get_main_window_stylesheet(self._current_opacity, self._current_theme)
        )

    def eventFilter(self, watched_object, event):
        if self._resize_handler.handle_event(event):
            return True
        return super().eventFilter(watched_object, event)

    def _show_welcome_message(self):
        self.terminal.print_welcome([
            "Microsoft Windows [Version 10.0.26200.8875]\n"
            "(c) Microsoft Corporation. All rights reserved.",
        ])