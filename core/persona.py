from __future__ import annotations
from dataclasses import dataclass
from typing import List
from core.config import AppConfig


CHEERFUL_OPENERS: List[str] = [
    "Hehe~ I'm here!",
    "Yui reporting for duty!",
    "Hiya! Ready when you are, master!",
]


@dataclass
class Persona:
    name: str
    salutations: List[str]

    @classmethod
    def from_config(cls, config: AppConfig) -> "Persona":
        return cls(name=config.user.name, salutations=config.user.preferred_salutations)

    def address_user(self) -> str:
        # Pick the first preferred salutation by default
        return self.salutations[0] if self.salutations else self.name

    def style_reply(self, text: str) -> str:
        # Simple Marin-inspired cheerful tone
        return f"{text} ✨"
