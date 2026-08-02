import sys
import os


def get_resource_path(relative_path: str) -> str:
    """
    Resolves a resource path correctly whether running as a plain
    Python script (dev mode) or as a PyInstaller-packaged executable.
    """
    if hasattr(sys, "_MEIPASS"):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)