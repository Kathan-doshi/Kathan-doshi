from core.config import AppConfig
from core.logger import logger
from core.persona import Persona
from core.conversation import ConversationManager
from core.rules import RulesManager
from core.memory import MemoryManager


def run() -> None:
    config = AppConfig.load()
    logger.info("Yui starting up. Hello, {name}!", name=config.user.name)

    persona = Persona.from_config(config)
    memory = MemoryManager(config)
    rules = RulesManager(config)
    convo = ConversationManager(config, persona, memory, rules)

    # For now, run a simple REPL loop. Audio/vision loops come later.
    logger.info("Type 'exit' to quit. Type 'let's chat' to enter conversational mode.")
    while True:
        try:
            text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text:
            continue
        if text.lower() in {"exit", "quit"}:
            break
        response = convo.handle_text(text)
        print(f"Yui: {response}")

    logger.info("Goodbye!")
