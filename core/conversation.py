from __future__ import annotations
from typing import Optional
from core.logger import logger
from core.persona import Persona
from core.config import AppConfig
from core.memory import MemoryManager
from core.rules import RulesManager


class ConversationManager:
    def __init__(self, config: AppConfig, persona: Persona, memory: MemoryManager, rules: RulesManager) -> None:
        self.config = config
        self.persona = persona
        self.memory = memory
        self.rules = rules
        self.conversational_mode = False

    def handle_text(self, text: str) -> str:
        if text.lower() == "let's chat":
            self.conversational_mode = True
            return self.persona.style_reply(
                f"Yay! Conversational mode activated, {self.persona.address_user()}!"
            )
        if text.lower() in {"sleep", "stop chatting"}:
            self.conversational_mode = False
            return self.persona.style_reply("Okay! I'll switch back to wake-word mode.")

        # Placeholder: echo back and record summary
        self.memory.add_conversation_turn("user", text)
        response = self.simple_rule_based_response(text)
        self.memory.add_conversation_turn("yui", response)
        self.memory.summarize_and_store()
        return self.persona.style_reply(response)

    def simple_rule_based_response(self, text: str) -> str:
        lower = text.lower()
        if "weather" in lower:
            return "I can fetch the latest weather for Ahmedabad. Ask me 'weather now'."
        if "hello" in lower or "hi" in lower:
            return f"Hello {self.persona.address_user()}! How can I brighten your day?"
        if "who are you" in lower:
            return "I'm Yui, your cheerful companion, inspired by Marin Kitagawa!"
        return "Got it! I'll keep learning from our chats."
