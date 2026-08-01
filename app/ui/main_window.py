from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout
from PySide6.QtCore import Qt

from app.config import settings
from app.ui.title_bar import TitleBar
from app.ui.terminal_widget import TerminalWidget
from app.ui.styles.terminal_style import get_main_window_stylesheet


class MainWindow(QMainWindow):
    """
    Frameless application window.
    Assembles the custom TitleBar and TerminalWidget, and wires
    title bar button signals to actual window behavior.
    """

    def __init__(self):
        super().__init__()
        self._configure_window()
        self._build_ui()
        self._connect_signals()
        self._show_welcome_message()

    def _configure_window(self):
        self.setWindowTitle(settings.APP_NAME)
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.resize(settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT)
        self.setMinimumSize(settings.WINDOW_MIN_WIDTH, settings.WINDOW_MIN_HEIGHT)

    def _build_ui(self):
        container = QWidget()
        container.setObjectName("mainContainer")
        container.setStyleSheet(get_main_window_stylesheet())

        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.title_bar = TitleBar(title=settings.APP_NAME)
        self.terminal = TerminalWidget()

        layout.addWidget(self.title_bar)
        layout.addWidget(self.terminal)

        self.setCentralWidget(container)

    def _connect_signals(self):
        self.title_bar.minimize_clicked.connect(self.showMinimized)
        self.title_bar.maximize_clicked.connect(self._toggle_maximize)
        self.title_bar.close_clicked.connect(self.close)
        self.terminal.command_entered.connect(self._on_command_entered)

    def _toggle_maximize(self):
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    def _show_welcome_message(self):
        self.terminal.print_welcome([
            "Microsoft Windows [Version 10.0.26200.8875] \n"
            "(c) Microsoft Corporation. All rights reserved.",
        ])

    def _on_command_entered(self, user_text: str):
        command = user_text.strip().lower()
        if command == "cls":
            self.close()
            return

        if command == "clear":
            self.terminal.clear_terminal()
            self._show_welcome_message()

        if command == "start":
            self.terminal.print_output("Now running the AI model...")

        else:
            self.terminal.print_output(f"You typed: {user_text}")
            self.terminal.show_prompt()