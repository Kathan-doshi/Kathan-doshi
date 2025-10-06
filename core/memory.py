from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict
from pathlib import Path
import json
from core.logger import logger
from core.config import AppConfig


@dataclass
class MemoryManager:
    config: AppConfig
    conversation_log: List[Dict[str, str]] = field(default_factory=list)

    def db_path(self) -> Path:
        return Path(self.config.paths.data_dir) / "memory" / "journal.json"

    def facts_path(self) -> Path:
        return Path(self.config.paths.data_dir) / "memory" / "facts.json"

    def add_conversation_turn(self, speaker: str, text: str) -> None:
        self.conversation_log.append({"speaker": speaker, "text": text})

    def summarize_and_store(self) -> None:
        # Placeholder summary algorithm; replace with LLM summarization later
        last_user = next((t["text"] for t in reversed(self.conversation_log) if t["speaker"] == "user"), "")
        summary = f"User mentioned: {last_user[:100]}"
        self._save_json(self.db_path(), {"summary": summary, "log": self.conversation_log[-10:]})
        # Extract trivial facts: look for 'I like X'
        facts = self._load_json(self.facts_path()) or {"likes": []}
        for turn in self.conversation_log[-3:]:
            text = turn["text"].lower()
            if turn["speaker"] == "user" and "i like " in text:
                item = text.split("i like ", 1)[1].split(" ")[0]
                if item and item not in facts["likes"]:
                    facts["likes"].append(item)
        self._save_json(self.facts_path(), facts)

    def _save_json(self, path: Path, data) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2))

    def _load_json(self, path: Path):
        if path.exists():
            try:
                return json.loads(path.read_text())
            except Exception:
                logger.warning("Failed to load JSON at {}", path)
        return None
