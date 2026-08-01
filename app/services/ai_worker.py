from PySide6.QtCore import QThread, Signal


class AIWorker(QThread):
    """
    Runs an AI streaming request on a background thread so the UI
    stays responsive. Emits chunk_received for every piece of text
    as it arrives, and finished_streaming once the response is
    complete or has been stopped early.
    """

    chunk_received = Signal(str)
    finished_streaming = Signal()

    def __init__(self, provider, messages: list[dict]):
        super().__init__()
        self.provider = provider
        self.messages = messages
        self._stop_requested = False

    def stop(self):
        """Request the streaming loop to stop as soon as possible."""
        self._stop_requested = True

    def run(self):
        stream = self.provider.ask_stream(self.messages)

        for chunk in stream:
            if self._stop_requested:
                stream.close()
                break
            self.chunk_received.emit(chunk)

        self.finished_streaming.emit()