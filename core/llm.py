from __future__ import annotations
import httpx
from typing import List, Dict, Any
from core.config import AppConfig


class OllamaLLM:
    def __init__(self, config: AppConfig) -> None:
        self.endpoint = config.models.llm.endpoint.rstrip("/")
        self.model = config.models.llm.model

    async def chat(self, messages: List[Dict[str, str]], temperature: float = 0.6) -> str:
        payload = {"model": self.model, "messages": messages, "options": {"temperature": temperature}}
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(f"{self.endpoint}/v1/chat/completions", json=payload)
            r.raise_for_status()
            data = r.json()
            return data["choices"][0]["message"]["content"]
