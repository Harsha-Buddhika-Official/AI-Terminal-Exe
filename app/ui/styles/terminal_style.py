from app.config import settings


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))


def _get_theme_colors(theme: str) -> dict:
    if theme == "light":
        return {
            "background": settings.LIGHT_COLOR_BACKGROUND,
            "title_bar": settings.LIGHT_COLOR_TITLE_BAR,
            "text": settings.LIGHT_COLOR_TEXT,
            "text_dim": settings.LIGHT_COLOR_TEXT_DIM,
            "border": settings.LIGHT_COLOR_BORDER,
            "button_hover": settings.LIGHT_COLOR_BUTTON_HOVER,
        }
    return {
        "background": settings.DARK_COLOR_BACKGROUND,
        "title_bar": settings.DARK_COLOR_TITLE_BAR,
        "text": settings.DARK_COLOR_TEXT,
        "text_dim": settings.DARK_COLOR_TEXT_DIM,
        "border": settings.DARK_COLOR_BORDER,
        "button_hover": settings.DARK_COLOR_BUTTON_HOVER,
    }


# def get_terminal_stylesheet(opacity: float = None, theme: str = None) -> str:
#     if opacity is None:
#         opacity = settings.TERMINAL_BACKGROUND_OPACITY
#     if theme is None:
#         theme = settings.DEFAULT_THEME

#     colors = _get_theme_colors(theme)
#     bg_r, bg_g, bg_b = _hex_to_rgb(colors["background"])
#     text_r, text_g, text_b = _hex_to_rgb(colors["text"])

#     return f"""
#         QTextEdit {{
#             background-color: rgba({bg_r}, {bg_g}, {bg_b}, {opacity});
#             color: rgba({text_r}, {text_g}, {text_b}, {opacity});
#             border: none;
#             font-family: '{settings.FONT_FAMILY}';
#             font-size: {settings.FONT_SIZE}pt;
#             padding: 8px;
#         }}
#     """

def get_terminal_stylesheet(opacity: float = None, theme: str = None) -> str:
    if opacity is None:
        opacity = settings.TERMINAL_BACKGROUND_OPACITY
    if theme is None:
        theme = settings.DEFAULT_THEME

    colors = _get_theme_colors(theme)
    bg_r, bg_g, bg_b = _hex_to_rgb(colors["background"])
    text_r, text_g, text_b = _hex_to_rgb(colors["text"])

    return f"""
        QTextEdit {{
            background-color: rgba({bg_r}, {bg_g}, {bg_b}, {opacity});
            color: rgba({text_r}, {text_g}, {text_b}, {opacity});
            border: none;
            outline: none;
            font-family: '{settings.FONT_FAMILY}';
            font-size: {settings.FONT_SIZE}pt;
            padding: 8px;
        }}
    """

def get_title_bar_stylesheet(opacity: float = None, theme: str = None) -> str:
    if opacity is None:
        opacity = settings.TERMINAL_BACKGROUND_OPACITY
    if theme is None:
        theme = settings.DEFAULT_THEME

    colors = _get_theme_colors(theme)
    bg_r, bg_g, bg_b = _hex_to_rgb(colors["title_bar"])
    text_r, text_g, text_b = _hex_to_rgb(colors["text_dim"])

    return f"""
        QWidget#titleBar {{
            background-color: rgba({bg_r}, {bg_g}, {bg_b}, {opacity});
            border: none;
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
            background-color: {colors["button_hover"]};
        }}
        QPushButton#closeButton:hover {{
            background-color: {settings.COLOR_CLOSE_HOVER};
            color: white;
        }}
    """

def get_main_window_stylesheet(opacity: float = None, theme: str = None) -> str:
    if opacity is None:
        opacity = settings.TERMINAL_BACKGROUND_OPACITY
    if theme is None:
        theme = settings.DEFAULT_THEME

    colors = _get_theme_colors(theme)
    r, g, b = _hex_to_rgb(colors["background"])

    return f"""
        QWidget#mainContainer {{
            background-color: rgba({r}, {g}, {b}, {opacity});
            border: none;
            outline: none;
        }}
    """