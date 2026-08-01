from abc import ABC, abstractmethod


class AIProviderBase(ABC):
    """
    Abstract interface all AI providers must implement.
    Keeps the rest of the app decoupled from which specific
    provider/API is actually being used.
    """

    @abstractmethod
    def ask(self, prompt: str) -> str:
        """Send a prompt to the AI and return the text response."""
        raise NotImplementedError