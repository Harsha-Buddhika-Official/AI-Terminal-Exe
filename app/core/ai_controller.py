from app.services.openrouter_provider import OpenRouterProvider
from app.services.ai_worker import AIWorker
from app.services.conversation import Conversation
from app.utils.code_extractor import extract_code_blocks
from app.utils.edit_response import StreamingResponseFormatter
from app.config import settings


class AIController:
    """
    Owns AI request orchestration: sending prompts, streaming responses,
    formatting output, managing conversation history, and code-block
    copy support. Keeps all AI-related state and logic out of MainWindow.
    """

    def __init__(self, terminal):
        self.terminal = terminal
        self.provider = OpenRouterProvider(
            api_key=settings.OPENROUTER_API_KEY,
            model=settings.AI_MODEL,
        )
        self.conversation = Conversation()

        self._worker = None
        self._waiting_for_response = False
        self._current_response = ""
        self._last_code_blocks = []
        self._stream_formatter = None

    def is_waiting_for_response(self) -> bool:
        return self._waiting_for_response

    def send_prompt(self, prompt: str):
        self._waiting_for_response = True
        self._current_response = ""
        self._stream_formatter = StreamingResponseFormatter()
        self.terminal.set_input_enabled(False)

        self.conversation.add_user_message(prompt)
        self.terminal.print_output("", newline=False)

        self._worker = AIWorker(self.provider, self.conversation.get_messages())
        self._worker.chunk_received.connect(self._on_chunk)
        self._worker.finished_streaming.connect(self._on_finished)
        self._worker.start()

    def stop_response(self):
        if self._worker is not None and self._worker.isRunning():
            self._worker.stop()

    def _on_chunk(self, chunk: str):
        self._current_response += chunk
        ready_text = self._stream_formatter.feed(chunk)
        if ready_text:
            self.terminal.print_output(ready_text, newline=False)

    def _on_finished(self):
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

    def handle_copy_command(self, command: str):
        from PySide6.QtWidgets import QApplication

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