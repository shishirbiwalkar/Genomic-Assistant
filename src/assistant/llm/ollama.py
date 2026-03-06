from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import requests


@dataclass(frozen=True)
class OllamaConfig:
    base_url: str = "http://localhost:11434"
    model: str = "qwen2.5:7b-instruct"
    temperature: float = 0.2


class OllamaClient:
    def __init__(self, cfg: OllamaConfig):
        self.cfg = cfg

    def chat(self, messages: list[dict[str, Any]], response_format: dict[str, Any] | None = None) -> str:
        payload: dict[str, Any] = {
            "model": self.cfg.model,
            "messages": messages,
            "options": {"temperature": self.cfg.temperature},
            "stream": False,
        }
        # Ollama supports JSON mode in some models via prompt discipline; keep schema for our caller.
        if response_format is not None:
            payload["format"] = "json"
        r = requests.post(f"{self.cfg.base_url}/api/chat", json=payload, timeout=120)
        r.raise_for_status()
        data = r.json()
        return data["message"]["content"]

    def chat_json(self, messages: list[dict[str, Any]]) -> dict[str, Any]:
        content = self.chat(messages, response_format={"type": "json_object"})
        return json.loads(content)

