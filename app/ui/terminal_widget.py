from PySide6.QtWidgets import QTextEdit
from PySide6.QtCore import Signal, Qt, QTimer
from PySide6.QtGui import QTextCursor, QColor, QPen, QPainter

from app.config import settings
from app.ui.styles.terminal_style import get_terminal_stylesheet


class TerminalWidget(QTextEdit):
    """
    Terminal-style text area.
    Displays a prompt, accepts input on the same line, and protects
    everything above the current prompt from being edited — same
    behavior as a real shell.

    Emits `command_entered` when the user presses Enter, so this
    widget has no knowledge of what a "command" actually does —
    that logic lives in main_window.py / core layer.
    """

    command_entered = Signal(str)

    # def __init__(self, parent=None):
    #     super().__init__(parent)
    #     self.setStyleSheet(get_terminal_stylesheet())
    #     self.setFrameStyle(0)
    #     self.setLineWrapMode(QTextEdit.WidgetWidth)

    #     self._prompt = settings.PROMPT_SYMBOL
    #     self._input_start_position = 0
    #     self._input_enabled = True

    # def __init__(self, parent=None):
    #     super().__init__(parent)
    #     self.setStyleSheet(get_terminal_stylesheet())
    #     self.setFrameStyle(0)
    #     self.setLineWrapMode(QTextEdit.WidgetWidth)

    #     self._prompt = settings.PROMPT_SYMBOL
    #     self._input_start_position = 0
    #     self._input_enabled = True
    #     self._current_opacity = settings.TERMINAL_BACKGROUND_OPACITY

    #     # Disable Qt's built-in caret so we can draw our own with opacity control
    #     self.setCursorWidth(0)

    #     self._caret_visible = True
    #     self._blink_timer = QTimer(self)
    #     self._blink_timer.timeout.connect(self._toggle_caret_blink)
    #     self._blink_timer.start(500)  # blink every 500ms, same as typical OS caret rate

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(get_terminal_stylesheet())
        self.setFrameStyle(0)
        self.setLineWrapMode(QTextEdit.WidgetWidth)

        self._prompt = settings.PROMPT_SYMBOL
        self._input_start_position = 0
        self._input_enabled = True
        self._current_opacity = settings.TERMINAL_BACKGROUND_OPACITY
        self._current_theme = settings.DEFAULT_THEME

        self.setCursorWidth(0)

        self._caret_visible = True
        self._blink_timer = QTimer(self)
        self._blink_timer.timeout.connect(self._toggle_caret_blink)
        self._blink_timer.start(500)

    def print_output(self, text: str, newline: bool = True):
        """Append text to the terminal (for AI responses, command output, etc.)."""
        self.moveCursor(QTextCursor.End)
        self.insertPlainText(text + ("\n" if newline else ""))
        self._scroll_to_bottom()

    def show_prompt(self):
        """Print the prompt and lock the position before it from editing."""
        self.moveCursor(QTextCursor.End)
        self.insertPlainText(self._prompt)
        self._input_start_position = self.textCursor().position()
        self._scroll_to_bottom()

    def print_welcome(self, lines: list[str]):
        for line in lines:
            self.print_output(line)
        self.print_output("")
        self.show_prompt()

    def clear_terminal(self):
        """Wipe all text and show a fresh prompt."""
        self.clear()
        self.show_prompt()

    def set_input_enabled(self, enabled: bool):
        """Lock or unlock user typing (used while waiting for AI response)."""
        self._input_enabled = enabled

    def _scroll_to_bottom(self):
        scrollbar = self.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def _current_input_text(self) -> str:
        cursor = self.textCursor()
        cursor.setPosition(self._input_start_position)
        cursor.movePosition(QTextCursor.End, QTextCursor.KeepAnchor)
        return cursor.selectedText()

    # def apply_opacity(self, opacity: float):
    #     self.setStyleSheet(get_terminal_stylesheet(opacity))

    # def apply_opacity(self, opacity: float):
    #     self.setStyleSheet(get_terminal_stylesheet(opacity))

    #     # QTextEdit's blinking cursor color comes from QPalette, not the
    #     # stylesheet's "color" property — so it must be updated separately
    #     # to actually fade along with the text.
    #     from app.config import settings

    #     r, g, b = self._hex_to_rgb_local(settings.COLOR_TEXT)
    #     cursor_color = QColor(r, g, b)
    #     cursor_color.setAlphaF(opacity)

    #     palette = self.palette()
    #     palette.setColor(QPalette.ColorRole.Text, cursor_color)
    #     palette.setColor(QPalette.ColorRole.WindowText, cursor_color)
    #     self.setPalette(palette)

    # def apply_opacity(self, opacity: float):
    #     self._current_opacity = opacity
    #     self.setStyleSheet(get_terminal_stylesheet(opacity))
    #     self.viewport().update()  # force repaint so the caret reflects new opacity immediately

    def apply_opacity(self, opacity: float):
        self._current_opacity = opacity
        self.setStyleSheet(get_terminal_stylesheet(opacity, self._current_theme))
        self.viewport().update()

    def apply_theme(self, theme: str):
        self._current_theme = theme
        self.setStyleSheet(get_terminal_stylesheet(self._current_opacity, theme))
        self.viewport().update()

    def _toggle_caret_blink(self):
        self._caret_visible = not self._caret_visible
        self.viewport().update()

    # def paintEvent(self, event):
    #     super().paintEvent(event)

    #     if not self.hasFocus() or not self._caret_visible:
    #         return

    #     cursor_rect = self.cursorRect()

    #     r, g, b = self._hex_to_rgb(settings.COLOR_TEXT)
    #     caret_color = QColor(r, g, b)
    #     caret_color.setAlphaF(self._current_opacity)

    #     painter = QPainter(self.viewport())
    #     pen = QPen(caret_color)
    #     pen.setWidth(2)
    #     painter.setPen(pen)
    #     painter.drawLine(cursor_rect.topLeft(), cursor_rect.bottomLeft())
    #     painter.end()

    def paintEvent(self, event):
        super().paintEvent(event)

        if not self.hasFocus() or not self._caret_visible:
            return

        cursor_rect = self.cursorRect()

        text_color_hex = settings.LIGHT_COLOR_TEXT if self._current_theme == "light" else settings.DARK_COLOR_TEXT
        r, g, b = self._hex_to_rgb(text_color_hex)
        caret_color = QColor(r, g, b)
        caret_color.setAlphaF(self._current_opacity)

        painter = QPainter(self.viewport())
        pen = QPen(caret_color)
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawLine(cursor_rect.topLeft(), cursor_rect.bottomLeft())
        painter.end()

    def _hex_to_rgb(self, hex_color: str) -> tuple[int, int, int]:
        hex_color = hex_color.lstrip("#")
        return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))

    def _hex_to_rgb_local(self, hex_color: str) -> tuple[int, int, int]:
        hex_color = hex_color.lstrip("#")
        return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))

    def keyPressEvent(self, event):
        cursor = self.textCursor()

        if event.key() == Qt.Key_E and event.modifiers() == Qt.ControlModifier:
            event.ignore()
            return

        if event.key() == Qt.Key_Z and event.modifiers() == Qt.ControlModifier:
            event.ignore()
            return

        if event.key() == Qt.Key_H and event.modifiers() == Qt.ControlModifier:
            event.ignore()
            return

        if event.key() == Qt.Key_I and event.modifiers() == Qt.ControlModifier:
            event.ignore()
            return

        if not self._input_enabled:
            return

        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            self._handle_enter()
            return

        # Hard boundary: if the cursor (or selection) touches anything at or
        # before the prompt start, block any edit key outright.
        if cursor.position() <= self._input_start_position or (
            cursor.hasSelection() and cursor.selectionStart() < self._input_start_position
        ):
            if event.key() in (Qt.Key_Backspace, Qt.Key_Delete):
                return
            # Typed characters while cursor is in the locked zone: snap to end first
            if event.text():
                self.moveCursor(QTextCursor.End)

        super().keyPressEvent(event)
    def _handle_enter(self):
        user_text = self._current_input_text()
        self.moveCursor(QTextCursor.End)
        self.insertPlainText("\n")
        self.command_entered.emit(user_text)