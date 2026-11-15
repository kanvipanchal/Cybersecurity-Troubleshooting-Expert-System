"""Loads and validates the rule base (data/rules.json)."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .evaluators import EVALUATORS, OPS

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


class KnowledgeBaseError(ValueError):
    pass


@dataclass(frozen=True)
class Rule:
    id: str
    goal: str
    conditions: tuple[str, ...]
    cf: float
    description: str


class KnowledgeBase:
    def __init__(self, path: Path = DATA_DIR / "rules.json"):
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.symptoms: dict[str, dict] = raw["symptoms"]
        self.goals: dict[str, dict] = raw["goals"]
        self.rules = [Rule(r["id"], r["goal"], tuple(r["if"]), float(r["cf"]), r.get("description", "")) for r in raw["rules"]]
        self._validate()

    def rules_for(self, goal: str) -> list[Rule]:
        return [r for r in self.rules if r.goal == goal]

    def _validate(self) -> None:
        for name, s in self.symptoms.items():
            if s["evaluator"] not in EVALUATORS:
                raise KnowledgeBaseError(f"Symptom '{name}': unknown evaluator '{s['evaluator']}'")
            for cond in s.get("params", {}).get("where", {}).values():
                if isinstance(cond, dict) and not set(cond) <= set(OPS):
                    raise KnowledgeBaseError(f"Symptom '{name}': unknown operator in {sorted(cond)}")
        deps: dict[str, set[str]] = {g: set() for g in self.goals}
        for r in self.rules:
            if r.goal not in self.goals:
                raise KnowledgeBaseError(f"Rule {r.id}: unknown goal '{r.goal}'")
            if not 0 <= r.cf <= 1:
                raise KnowledgeBaseError(f"Rule {r.id}: cf must be between 0 and 1")
            for c in r.conditions:
                if c not in self.symptoms and c not in self.goals:
                    raise KnowledgeBaseError(f"Rule {r.id}: unknown condition '{c}'")
                if c in self.goals:
                    deps[r.goal].add(c)
        # reject circular rule chains
        state: dict[str, int] = {}

        def visit(g: str) -> None:
            if state.get(g) == 1:
                raise KnowledgeBaseError(f"Circular rule chain through '{g}'")
            if state.get(g) == 2:
                return
            state[g] = 1
            for d in deps[g]:
                visit(d)
            state[g] = 2

        for g in self.goals:
            visit(g)
