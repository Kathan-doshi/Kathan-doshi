from __future__ import annotations
from typing import List, Optional
from core.config import AppConfig, ProactiveRule


class RulesManager:
    def __init__(self, config: AppConfig) -> None:
        self.config = config

    def list_rules(self) -> List[ProactiveRule]:
        return self.config.proactive_rules

    def get(self, rule_id: str) -> Optional[ProactiveRule]:
        return self.config.get_rule(rule_id)

    def enable(self, rule_id: str) -> bool:
        rule = self.get(rule_id)
        if not rule:
            return False
        rule.enabled = True
        self.config.save()
        return True

    def disable(self, rule_id: str) -> bool:
        rule = self.get(rule_id)
        if not rule:
            return False
        rule.enabled = False
        self.config.save()
        return True

    def grant(self, rule_id: str) -> bool:
        rule = self.get(rule_id)
        if not rule:
            return False
        rule.permission_granted = True
        self.config.save()
        return True

    def revoke(self, rule_id: str) -> bool:
        rule = self.get(rule_id)
        if not rule:
            return False
        rule.permission_granted = False
        self.config.save()
        return True
