class Conversation:
    """
    Maintains the message history for a single AI chat session.
    Keeps the conversation state separate from UI and networking code.
    """

    def __init__(self, system_prompt: str = None):
        self._messages: list[dict] = []
        if system_prompt:
            self._messages.append({"role": "system", "content": system_prompt})

    def add_user_message(self, content: str):
        self._messages.append({"role": "user", "content": content})

    def add_assistant_message(self, content: str):
        self._messages.append({"role": "assistant", "content": content})

    def get_messages(self) -> list[dict]:
        return self._messages

    def reset(self, system_prompt: str = None):
        self._messages = []
        if system_prompt:
            self._messages.append({"role": "system", "content": system_prompt})