from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QApplication,
    QSystemTrayIcon, QMenu
)
from PySide6.QtCore import Qt, QEvent
from PySide6.QtGui import QShortcut, QKeySequence, QIcon, QAction

from app.config import settings
from app.ui.title_bar import TitleBar
from app.ui.terminal_widget import TerminalWidget
from app.ui.styles.terminal_style import get_main_window_stylesheet
from app.services.openrouter_provider import OpenRouterProvider
from app.services.ai_worker import AIWorker
from app.services.conversation import Conversation
from app.utils.code_extractor import extract_code_blocks
from app.utils.resource_path import get_resource_path
from app.utils.edit_response import StreamingResponseFormatter


class MainWindow(QMainWindow):
    """
    Frameless application window, hidden from the taskbar and Alt+Tab.
    Accessible only via the system tray icon, which is visible for the
    entire lifetime of the app (not just when minimized).
    """

    def __init__(self):
        super().__init__()
        self.ai_mode = False
        self._waiting_for_response = False
        self._worker = None
        self._current_response = ""
        self._last_code_blocks = []
        self._resize_margin = 6
        self._current_opacity = settings.TERMINAL_BACKGROUND_OPACITY

        self.ai_provider = OpenRouterProvider(
            api_key=settings.OPENROUTER_API_KEY,
            model=settings.AI_MODEL,
        )
        self.conversation = Conversation()

        self._configure_window()
        self._build_ui()
        self._connect_signals()
        self._setup_shortcuts()
        self._setup_tray_icon()
        self._show_welcome_message()

    # ------------------------------------------------------------------
    # Window setup
    # ------------------------------------------------------------------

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
        self.title_bar.minimize_clicked.connect(self._minimize_to_tray)
        self.title_bar.maximize_clicked.connect(self._toggle_maximize)
        self.title_bar.close_clicked.connect(self.close)
        self.terminal.command_entered.connect(self._on_command_entered)

    def _setup_shortcuts(self):
        exit_shortcut = QShortcut(QKeySequence("Ctrl+E"), self)
        exit_shortcut.activated.connect(self.close)

        stop_shortcut = QShortcut(QKeySequence("Ctrl+Z"), self)
        stop_shortcut.activated.connect(self._stop_ai_response)

        hide_shortcut = QShortcut(QKeySequence("Ctrl+H"), self)
        hide_shortcut.activated.connect(self._minimize_to_tray)

        increase_opacity_shortcut = QShortcut(QKeySequence("Ctrl+="), self)
        increase_opacity_shortcut.activated.connect(lambda: self._adjust_opacity(settings.OPACITY_STEP))

        decrease_opacity_shortcut = QShortcut(QKeySequence("Ctrl+-"), self)
        decrease_opacity_shortcut.activated.connect(lambda: self._adjust_opacity(-settings.OPACITY_STEP))

    # ------------------------------------------------------------------
    # System tray
    # ------------------------------------------------------------------

    def _setup_tray_icon(self):
        self.tray_icon = QSystemTrayIcon(self)

        icon_path = get_resource_path("assets/icon.ico")
        self.tray_icon.setIcon(QIcon(icon_path))
        self.tray_icon.setToolTip(settings.APP_NAME)

        tray_menu = QMenu()

        show_action = QAction("Show", self)
        show_action.triggered.connect(self._restore_from_tray)
        tray_menu.addAction(show_action)

        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self._exit_from_tray)
        tray_menu.addAction(exit_action)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self._on_tray_icon_activated)

        self.tray_icon.show()

    def _on_tray_icon_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            if self.isVisible():
                self.hide()
            else:
                self._restore_from_tray()

    def _restore_from_tray(self):
        self.showNormal()
        self.activateWindow()
        self.raise_()

    def _minimize_to_tray(self):
        self.hide()

    def _exit_from_tray(self):
        self.tray_icon.hide()
        QApplication.quit()

    def closeEvent(self, event):
        self.tray_icon.hide()
        event.accept()
        QApplication.quit()

    # ------------------------------------------------------------------
    # Window controls
    # ------------------------------------------------------------------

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

    # ------------------------------------------------------------------
    # Frameless window resize (via event filter + native system resize)
    # ------------------------------------------------------------------

    def eventFilter(self, watched_object, event):
        if event.type() == QEvent.MouseMove:
            local_pos = self._map_event_pos_to_window(event)
            edge = self._get_resize_edge(local_pos)
            self._update_cursor_for_edge(edge)

        elif event.type() == QEvent.MouseButtonPress:
            if event.button() == Qt.LeftButton:
                local_pos = self._map_event_pos_to_window(event)
                edge = self._get_resize_edge(local_pos)
                if edge:
                    self._start_system_resize(edge)
                    return True

        return super().eventFilter(watched_object, event)

    def _map_event_pos_to_window(self, event):
        global_pos = event.globalPosition().toPoint()
        return self.mapFromGlobal(global_pos)

    def _get_resize_edge(self, pos):
        rect = self.rect()
        margin = self._resize_margin

        on_left = pos.x() <= margin
        on_right = pos.x() >= rect.width() - margin
        on_top = pos.y() <= margin
        on_bottom = pos.y() >= rect.height() - margin

        if on_top and on_left:
            return "top_left"
        if on_top and on_right:
            return "top_right"
        if on_bottom and on_left:
            return "bottom_left"
        if on_bottom and on_right:
            return "bottom_right"
        if on_left:
            return "left"
        if on_right:
            return "right"
        if on_top:
            return "top"
        if on_bottom:
            return "bottom"
        return None

    def _update_cursor_for_edge(self, edge):
        cursor_map = {
            "left": Qt.SizeHorCursor,
            "right": Qt.SizeHorCursor,
            "top": Qt.SizeVerCursor,
            "bottom": Qt.SizeVerCursor,
            "top_left": Qt.SizeFDiagCursor,
            "bottom_right": Qt.SizeFDiagCursor,
            "top_right": Qt.SizeBDiagCursor,
            "bottom_left": Qt.SizeBDiagCursor,
        }
        self.setCursor(cursor_map.get(edge, Qt.ArrowCursor))

    def _start_system_resize(self, edge):
        edge_map = {
            "left": Qt.Edge.LeftEdge,
            "right": Qt.Edge.RightEdge,
            "top": Qt.Edge.TopEdge,
            "bottom": Qt.Edge.BottomEdge,
            "top_left": Qt.Edge.TopEdge | Qt.Edge.LeftEdge,
            "top_right": Qt.Edge.TopEdge | Qt.Edge.RightEdge,
            "bottom_left": Qt.Edge.BottomEdge | Qt.Edge.LeftEdge,
            "bottom_right": Qt.Edge.BottomEdge | Qt.Edge.RightEdge,
        }
        edges = edge_map.get(edge)
        if edges is not None:
            self.windowHandle().startSystemResize(edges)

    # ------------------------------------------------------------------
    # Terminal welcome / commands
    # ------------------------------------------------------------------

    def _show_welcome_message(self):
        self.terminal.print_welcome([
            "Microsoft Windows [Version 10.0.26200.8875]\n"
            "(c) Microsoft Corporation. All rights reserved.",
        ])

    def _on_command_entered(self, user_text: str):
        command = user_text.strip().lower()

        if command == "exit":
            self.close()
            return

        if command in ("cls", "clear"):
            self.terminal.clear_terminal()
            return

        if command.startswith("copy "):
            self._handle_copy_command(command)
            return

        if self._waiting_for_response:
            self.terminal.print_output("Still waiting for the previous response...")
            self.terminal.show_prompt()
            return

        if not self.ai_mode:
            if command == "start":
                self.ai_mode = True
                self.terminal.print_output("Activated. Type your question below.")
                self.terminal.show_prompt()
                return

            self.terminal.print_output(f"'{user_text}' is not recognized as an internal or external command.")
            self.terminal.show_prompt()
            return

        self._send_to_ai(user_text)

    def _handle_copy_command(self, command: str):
        parts = command.split()

        if len(parts) != 2 or not parts[1].isdigit():
            self.terminal.print_output("Usage: copy <number>")
            self.terminal.show_prompt()
            return

        index = int(parts[1])

        if not self._last_code_blocks or index < 1 or index > len(self._last_code_blocks):
            self.terminal.print_output("No code block with that number.")
            self.terminal.show_prompt()
            return

        code = self._last_code_blocks[index - 1]["code"]
        QApplication.clipboard().setText(code)

        self.terminal.print_output(f"Code block {index} copied to clipboard.")
        self.terminal.show_prompt()

    # ------------------------------------------------------------------
    # AI streaming
    # ------------------------------------------------------------------

    def _send_to_ai(self, prompt: str):
        self._waiting_for_response = True
        self._current_response = ""
        self._stream_formatter = StreamingResponseFormatter()  # NEW
        self.terminal.set_input_enabled(False)

        self.conversation.add_user_message(prompt)

        self.terminal.print_output("", newline=False)

        self._worker = AIWorker(self.ai_provider, self.conversation.get_messages())
        self._worker.chunk_received.connect(self._on_ai_chunk)
        self._worker.finished_streaming.connect(self._on_ai_finished)
        self._worker.start()

    def _stop_ai_response(self):
        if self._worker is not None and self._worker.isRunning():
            self._worker.stop()

    def _on_ai_chunk(self, chunk: str):
        self._current_response += chunk  # keep raw version for history/code extraction

        ready_text = self._stream_formatter.feed(chunk)
        if ready_text:
            self.terminal.print_output(ready_text, newline=False)

    def _on_ai_finished(self):
        full_response = self._current_response

        if full_response.strip():
            remaining_text = self._stream_formatter.flush()
            if remaining_text:
                self.terminal.print_output(remaining_text)

            self.conversation.add_assistant_message(full_response)
            self._last_code_blocks = extract_code_blocks(full_response)

            if self._last_code_blocks:
                self.terminal.print_output("")
                for index, block in enumerate(self._last_code_blocks, start=1):
                    self.terminal.print_output(
                        f"[{index}] {block['language']} code block — type 'copy {index}' to copy it"
                    )
        else:
            self.terminal.print_output("[Response stopped]")

        self._waiting_for_response = False
        self.terminal.set_input_enabled(True)
        self.terminal.print_output("")
        self.terminal.show_prompt()