from app.config import settings


def get_terminal_stylesheet() -> str:
    return f"""
        QTextEdit {{
            background-color: {settings.COLOR_BACKGROUND};
            color: {settings.COLOR_TEXT};
            border: none;
            font-family: '{settings.FONT_FAMILY}';
            font-size: {settings.FONT_SIZE}pt;
            padding: 8px;
        }}
    """


def get_title_bar_stylesheet() -> str:
    return f"""
        QWidget#titleBar {{
            background-color: {settings.COLOR_TITLE_BAR};
            border-bottom: 1px solid {settings.COLOR_BORDER};
        }}
        QLabel#titleLabel {{
            color: {settings.COLOR_TEXT_DIM};
            font-family: '{settings.FONT_FAMILY}';
            font-size: {settings.TITLE_FONT_SIZE}pt;
        }}
        QPushButton {{
            background-color: transparent;
            color: {settings.COLOR_TEXT_DIM};
            border: none;
            font-family: 'Segoe UI';
            font-size: 10pt;
        }}
        QPushButton:hover {{
            background-color: {settings.COLOR_BUTTON_HOVER};
        }}
        QPushButton#closeButton:hover {{
            background-color: {settings.COLOR_CLOSE_HOVER};
            color: white;
        }}
    """


def get_main_window_stylesheet() -> str:
    return f"""
        QWidget#mainContainer {{
            background-color: {settings.COLOR_BACKGROUND};
            border: 1px solid {settings.COLOR_BORDER};
        }}
    """