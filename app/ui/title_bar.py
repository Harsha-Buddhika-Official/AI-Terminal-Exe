from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton, QSizePolicy
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QMouseEvent

from app.config import settings
from app.ui.styles.terminal_style import get_title_bar_stylesheet


class TitleBar(QWidget):
    minimize_clicked = Signal()
    maximize_clicked = Signal()
    close_clicked = Signal()

    def __init__(self, title: str = settings.APP_NAME, parent=None):
        super().__init__(parent)
        self.setObjectName("titleBar")
        self.setFixedHeight(settings.TITLE_BAR_HEIGHT)

        # CRITICAL: Without this, Qt won't actually paint the QSS
        # background-color on a plain QWidget subclass — it just shows
        # whatever is behind it, which renders as black in a translucent
        # window instead of correctly fading through the theme color.
        self.setAttribute(Qt.WA_StyledBackground, True)

        self._current_theme = settings.DEFAULT_THEME
        self._current_opacity = 1.0

        self.setStyleSheet(get_title_bar_stylesheet(self._current_opacity, self._current_theme))

        self._drag_position = None

        self._build_ui(title)
        self._connect_buttons()

    def _build_ui(self, title: str):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 0, 0, 0)
        layout.setSpacing(0)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("titleLabel")
        layout.addWidget(self.title_label)

        layout.addStretch()

        self.minimize_button = QPushButton("—")
        self.maximize_button = QPushButton("☐")
        self.close_button = QPushButton("✕")
        self.close_button.setObjectName("closeButton")

        for button in (self.minimize_button, self.maximize_button, self.close_button):
            button.setFixedSize(46, settings.TITLE_BAR_HEIGHT)
            button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
            button.setCursor(Qt.ArrowCursor)
            layout.addWidget(button)

    def _connect_buttons(self):
        self.minimize_button.clicked.connect(self.minimize_clicked.emit)
        self.maximize_button.clicked.connect(self.maximize_clicked.emit)
        self.close_button.clicked.connect(self.close_clicked.emit)

    def apply_opacity(self, opacity: float):
        self._current_opacity = opacity
        self.setStyleSheet(get_title_bar_stylesheet(self._current_opacity, self._current_theme))

    def apply_theme(self, theme: str):
        self._current_theme = theme
        self.setStyleSheet(get_title_bar_stylesheet(self._current_opacity, self._current_theme))

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self._drag_position = (
                event.globalPosition().toPoint() - self.window().frameGeometry().topLeft()
            )
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._drag_position is not None and event.buttons() == Qt.LeftButton:
            self.window().move(event.globalPosition().toPoint() - self._drag_position)
            event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent):
        self._drag_position = None