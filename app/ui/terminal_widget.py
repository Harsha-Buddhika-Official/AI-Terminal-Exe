from PySide6.QtWidgets import QTextEdit
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QTextCursor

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

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(get_terminal_stylesheet())
        self.setFrameStyle(0)
        self.setLineWrapMode(QTextEdit.WidgetWidth)

        self._prompt = settings.PROMPT_SYMBOL
        self._input_start_position = 0
        self._input_enabled = True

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

    def apply_opacity(self, opacity: float):
        self.setStyleSheet(get_terminal_stylesheet(opacity))

    def keyPressEvent(self, event):
        cursor = self.textCursor()

        # These shortcuts must always work, regardless of input lock state.
        # We ignore() them here so Qt's shortcut system (QShortcut in
        # main_window.py) receives them instead of this widget swallowing them.
        if event.key() == Qt.Key_E and event.modifiers() == Qt.ControlModifier:
            event.ignore()
            return

        if event.key() == Qt.Key_Z and event.modifiers() == Qt.ControlModifier:
            event.ignore()
            return

        if event.key() == Qt.Key_H and event.modifiers() == Qt.ControlModifier:
            event.ignore()
            return

        if not self._input_enabled:
            return  # block all other typing while waiting for a response

        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            self._handle_enter()
            return

        if event.key() == Qt.Key_Backspace:
            if cursor.position() <= self._input_start_position:
                return  # prevent deleting into the prompt or locked text

        if cursor.position() < self._input_start_position:
            if event.key() == Qt.Key_Delete:
                return
            if event.text():
                self.moveCursor(QTextCursor.End)

        super().keyPressEvent(event)

    def _handle_enter(self):
        user_text = self._current_input_text()
        self.moveCursor(QTextCursor.End)
        self.insertPlainText("\n")
        self.command_entered.emit(user_text)