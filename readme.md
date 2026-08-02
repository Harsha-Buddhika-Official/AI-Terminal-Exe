# Exams-exe

Exams-exe is a desktop application built with Python and PySide6 that provides a terminal-style interface for interacting with an AI model through OpenRouter.

## What this project does

This app presents a lightweight, windowed command prompt experience where you can:

- send prompts to an AI assistant from a terminal-like interface
- receive streaming responses in real time
- use keyboard shortcuts to control the window and AI output
- switch between dark and light themes
- adjust the terminal transparency

## Main features

- Frameless desktop window with a custom title bar
- Terminal-style text UI for chat-like interaction
- Real-time streaming AI responses
- Support for stopping a running response
- Theme switching and opacity control
- Integration with OpenRouter models using an API key

## Project structure

- `main.py` - application entry point
- `app/application.py` - starts the Qt application and opens the main window
- `app/ui/` - user interface components such as the window, terminal, and title bar
- `app/services/` - AI provider, conversation logic, and streaming worker
- `app/config/settings.py` - application settings and environment configuration
- `app/utils/` - helper utilities

## Requirements

- Python 3.10+
- PySide6
- requests
- python-dotenv

## Installation

1. Create and activate a virtual environment

```bash
python -m venv venv
venv\Scripts\activate
```

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the project root with:

```env
OPENROUTER_API_KEY=your_api_key_here
AI_MODEL=your_model_name_here
```

## Running the app

```bash
python main.py
```

## Keyboard shortcuts

- `Ctrl+E` - close the app
- `Ctrl+Z` - stop the current AI response
- `Ctrl+H` - hide the window
- `Ctrl+I` - toggle theme
- `Ctrl+=` - increase opacity
- `Ctrl+-` - decrease opacity

## Notes

This project is currently designed as a desktop AI terminal experience and depends on environment variables for model access.
