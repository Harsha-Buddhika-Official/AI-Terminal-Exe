import os
import sys
from dotenv import load_dotenv


def _get_env_path():
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, ".env")
    return os.path.join(os.path.abspath("."), ".env")


load_dotenv(dotenv_path=_get_env_path())

APP_NAME = "Command Prompt"
APP_VERSION = "1.0.0"

WINDOW_WIDTH = 900
WINDOW_HEIGHT = 550
WINDOW_MIN_WIDTH = 500
WINDOW_MIN_HEIGHT = 350

TITLE_BAR_HEIGHT = 36

# COLOR_BACKGROUND = "#0C0C0C"
# COLOR_TITLE_BAR = "#1A1A1A"
# COLOR_TEXT = "#CCCCCC"
# COLOR_TEXT_DIM = "#808080"
# COLOR_ACCENT = "#569CD6"
# COLOR_BORDER = "#2D2D2D"
# COLOR_CLOSE_HOVER = "#E81123"
# COLOR_BUTTON_HOVER = "#2D2D2D"

# Dark theme (existing)
DARK_COLOR_BACKGROUND = "#0C0C0C"
DARK_COLOR_TITLE_BAR = "#1A1A1A"
DARK_COLOR_TEXT = "#CCCCCC"
DARK_COLOR_TEXT_DIM = "#808080"
DARK_COLOR_BORDER = "#2D2D2D"
DARK_COLOR_BUTTON_HOVER = "#2D2D2D"

# Light theme (new)
LIGHT_COLOR_BACKGROUND = "#F3F3F3"
LIGHT_COLOR_TITLE_BAR = "#E8E8E8"
LIGHT_COLOR_TEXT = "#1A1A1A"
LIGHT_COLOR_TEXT_DIM = "#5A5A5A"
LIGHT_COLOR_BORDER = "#CCCCCC"
LIGHT_COLOR_BUTTON_HOVER = "#D8D8D8"

COLOR_CLOSE_HOVER = "#E81123"  # keep same across both themes
COLOR_ACCENT = "#569CD6"

DEFAULT_THEME = "dark"

FONT_FAMILY = "Consolas"
FONT_SIZE = 12
TITLE_FONT_SIZE = 10

PROMPT_SYMBOL = "> "

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

if not OPENROUTER_API_KEY:
    raise ValueError(
        "OPENROUTER_API_KEY not found. Make sure you have a .env file "
        "in the project root with: OPENROUTER_API_KEY=your_key_here"
    )

AI_MODEL = os.getenv("AI_MODEL")

if not AI_MODEL:
    raise ValueError(
        "AI_MODEL not found. Make sure you have a .env file "
        "in the project root with: AI_MODEL=your_model_here"
    )

TERMINAL_BACKGROUND_OPACITY = 0.1
OPACITY_MIN = 0.1
OPACITY_MAX = 1.0
OPACITY_STEP = 0.5