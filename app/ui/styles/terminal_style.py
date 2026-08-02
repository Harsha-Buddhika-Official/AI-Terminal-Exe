from app.config import settings


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))


def get_terminal_stylesheet(opacity: float = None) -> str:
    if opacity is None:
        opacity = settings.TERMINAL_BACKGROUND_OPACITY

    bg_r, bg_g, bg_b = _hex_to_rgb(settings.COLOR_BACKGROUND)
    text_r, text_g, text_b = _hex_to_rgb(settings.COLOR_TEXT)

    return f"""
        QTextEdit {{
            background-color: rgba({bg_r}, {bg_g}, {bg_b}, {opacity});
            color: rgba({text_r}, {text_g}, {text_b}, {opacity});
            border: none;
            font-family: '{settings.FONT_FAMILY}';
            font-size: {settings.FONT_SIZE}pt;
            padding: 8px;
        }}
    """


def get_title_bar_stylesheet(opacity: float = None) -> str:
    if opacity is None:
        opacity = settings.TERMINAL_BACKGROUND_OPACITY

    bg_r, bg_g, bg_b = _hex_to_rgb(settings.COLOR_TITLE_BAR)
    text_r, text_g, text_b = _hex_to_rgb(settings.COLOR_TEXT_DIM)

    return f"""
        QWidget#titleBar {{
            background-color: rgba({bg_r}, {bg_g}, {bg_b}, {opacity});
            border-bottom: 1px solid {settings.COLOR_BORDER};
        }}
        QLabel#titleLabel {{
            color: rgba({text_r}, {text_g}, {text_b}, {opacity});
            font-family: '{settings.FONT_FAMILY}';
            font-size: {settings.TITLE_FONT_SIZE}pt;
        }}
        QPushButton {{
            background-color: transparent;
            color: rgba({text_r}, {text_g}, {text_b}, {opacity});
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


def get_main_window_stylesheet(opacity: float = None) -> str:
    if opacity is None:
        opacity = settings.TERMINAL_BACKGROUND_OPACITY

    r, g, b = _hex_to_rgb(settings.COLOR_BACKGROUND)

    return f"""
        QWidget#mainContainer {{
            background-color: rgba({r}, {g}, {b}, {opacity});
            border: 1px solid {settings.COLOR_BORDER};
        }}
    """