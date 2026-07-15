from typing import Any

import httpx

from app.config import Settings, SupportedLanguage
from app.prompt import build_system_prompt, build_user_message


class OllamaError(Exception):
    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class OllamaClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._base_url = settings.ollama_base_url.rstrip("/")

    async def is_ready(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self._base_url}/api/tags")
                response.raise_for_status()
                payload = response.json()
        except httpx.HTTPError:
            return False

        models = payload.get("models", [])
        model_names = {model.get("name", "") for model in models}
        target = self._settings.formatter_model
        return any(name == target or name.startswith(f"{target}:") for name in model_names)

    async def generate_formatted_text(self, *, text: str, language: SupportedLanguage) -> str:
        body: dict[str, Any] = {
            "model": self._settings.formatter_model,
            "messages": [
                {"role": "system", "content": build_system_prompt(language)},
                {"role": "user", "content": build_user_message(text)},
            ],
            "stream": False,
            "options": {
                "temperature": self._settings.formatter_temperature,
            },
        }

        try:
            async with httpx.AsyncClient(timeout=self._settings.formatter_request_timeout_seconds) as client:
                response = await client.post(f"{self._base_url}/api/chat", json=body)
                response.raise_for_status()
                payload = response.json()
        except httpx.TimeoutException as exc:
            raise OllamaError("Ollama request timed out.") from exc
        except httpx.HTTPStatusError as exc:
            raise OllamaError(
                f"Ollama returned HTTP {exc.response.status_code}.",
                status_code=exc.response.status_code,
            ) from exc
        except httpx.HTTPError as exc:
            raise OllamaError("Could not reach Ollama.") from exc

        message = payload.get("message", {})
        content = message.get("content", "")
        if not isinstance(content, str) or not content.strip():
            raise OllamaError("Ollama returned an empty response.")

        return content
