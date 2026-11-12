"""Server-side OpenAI-compatible chat client; credentials never leave this module."""

from __future__ import annotations

import json
import os
import socket
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ProviderError(RuntimeError):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


class OpenAICompatibleClient:
    def __init__(self, *, base_url: str, api_key: str, model: str, timeout_s: float = 20.0, opener=urlopen):
        if not base_url.strip() or not api_key.strip() or not model.strip():
            raise ValueError("base_url, api_key and model are required")
        if timeout_s <= 0 or timeout_s > 120:
            raise ValueError("timeout_s must be in (0, 120]")
        self.base_url = base_url.rstrip("/")
        self._api_key = api_key
        self.model = model
        self.timeout_s = timeout_s
        self._opener = opener

    @classmethod
    def from_environment(cls) -> "OpenAICompatibleClient | None":
        key = os.getenv("ASSISTANT_API_KEY", "").strip()
        if not key:
            return None
        base = os.getenv("ASSISTANT_API_BASE", "https://api.deepseek.com").strip()
        model = os.getenv("ASSISTANT_MODEL", "deepseek-chat").strip()
        try:
            timeout = float(os.getenv("ASSISTANT_TIMEOUT_S", "20"))
        except ValueError as error:
            raise ValueError("ASSISTANT_TIMEOUT_S must be numeric") from error
        return cls(base_url=base, api_key=key, model=model, timeout_s=timeout)

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.2,
            "max_tokens": 900,
        }
        request = Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with self._opener(request, timeout=self.timeout_s) as response:
                body = json.loads(response.read().decode("utf-8"))
        except (TimeoutError, socket.timeout) as error:
            raise ProviderError("PROVIDER_TIMEOUT") from error
        except HTTPError as error:
            raise ProviderError(f"PROVIDER_HTTP_{error.code}") from error
        except (URLError, OSError) as error:
            raise ProviderError("PROVIDER_UNAVAILABLE") from error
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ProviderError("PROVIDER_RESPONSE_INVALID") from error
        try:
            content = body["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise ProviderError("PROVIDER_RESPONSE_INVALID") from error
        if not isinstance(content, str) or not content.strip():
            raise ProviderError("PROVIDER_RESPONSE_EMPTY")
        return content.strip()[:8_000]
