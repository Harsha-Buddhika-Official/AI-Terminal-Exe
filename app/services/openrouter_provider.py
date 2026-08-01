import requests
import json

from app.services.ai_provider_base import AIProviderBase


class OpenRouterProvider(AIProviderBase):
    API_URL = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    def ask(self, prompt: str) -> str:
        """Non-streaming version, kept for cases where a full response is needed at once."""
        try:
            response = requests.post(
                url=self.API_URL,
                headers=self._headers(),
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=30,
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]

        except requests.exceptions.RequestException as error:
            return f"[Error] Request failed: {error}"
        except (KeyError, IndexError):
            return "[Error] Unexpected response format from AI provider."

    def ask_stream(self, messages: list[dict]):
        try:
            response = requests.post(
                url=self.API_URL,
                headers=self._headers(),
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": True,
                },
                stream=True,
                timeout=60,
            )

            if response.status_code != 200:
                error_body = response.text
                yield f"[Error] API returned {response.status_code}: {error_body}"
                return

            for line in response.iter_lines():
                if not line:
                    continue

                decoded_line = line.decode("utf-8")

                if not decoded_line.startswith("data: "):
                    continue

                data_str = decoded_line[len("data: "):]

                if data_str.strip() == "[DONE]":
                    break

                try:
                    chunk = json.loads(data_str)
                    delta = chunk["choices"][0]["delta"]
                    content = delta.get("content")
                    if content:
                        yield content
                except (json.JSONDecodeError, KeyError, IndexError):
                    continue

        except requests.exceptions.RequestException as error:
            yield f"[Error] Request failed: {error}"

    def _headers(self):
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }