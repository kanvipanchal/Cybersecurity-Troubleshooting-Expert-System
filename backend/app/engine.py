"""Backward-chaining inference engine.

Start from a hypothesis (goal). To prove a goal, find a rule that concludes it and try to prove each
of the rule's conditions. A condition is either a base symptom (tested against the logs) or another
goal (proved recursively). Every step is recorded in a trace so the UI can show the reasoning.
"""
from __future__ import annotations

from typing import Any

from .evaluators import EVALUATORS
from .knowledge_base import KnowledgeBase


class UnknownGoalError(ValueError):
    pass


class _Session:
    def __init__(self, kb: KnowledgeBase, logs: list[dict]):
        self.kb, self.logs = kb, logs
        self.trace: list[dict] = []
        self.memo: dict[str, tuple[bool, float, set[str]]] = {}
        self.stack: set[str] = set()
        self.fired: dict[str, str] = {}
        self.unmet: list[str] = []

    def _log(self, depth: int, kind: str, title: str, detail: str = "", status: str = "info", evidence=()) -> None:
        self.trace.append({"step": len(self.trace) + 1, "depth": depth, "kind": kind, "title": title,
                           "detail": detail, "status": status, "evidence_ids": sorted(evidence)})

    def prove(self, name: str, depth: int) -> tuple[bool, float, set[str]]:
        if name in self.memo:
            ok, cf, ev = self.memo[name]
            self._log(depth, "MEMO", f"Already established: {name}", "Reusing an earlier result.", "proven" if ok else "failed", ev)
            return self.memo[name]
        if name in self.kb.symptoms:
            result = self._prove_symptom(name, depth)
        else:
            result = self._prove_goal(name, depth)
        self.memo[name] = result
        return result

    def _prove_symptom(self, name: str, depth: int):
        s = self.kb.symptoms[name]
        out = EVALUATORS[s["evaluator"]](self.logs, s.get("params", {}))
        self._log(depth, "CHECK", f"Check: {s['description']}", out.detail, "proven" if out.satisfied else "failed", out.evidence_ids)
        if not out.satisfied:
            self.unmet.append(name)
        return out.satisfied, 1.0 if out.satisfied else 0.0, set(out.evidence_ids)

    def _prove_goal(self, name: str, depth: int):
        g = self.kb.goals[name]
        rules = self.kb.rules_for(name)
        self._log(depth, "GOAL", f"Hypothesis: {g['label']}", f"{len(rules)} rule(s) could prove this. I need one where every condition holds.")
        result: tuple[bool, float, set[str]] = (False, 0.0, set())
        for rule in rules:
            self._log(depth + 1, "RULE", f"Try {rule.id}: needs {' + '.join(rule.conditions)}", rule.description)
            cfs: list[float] = []
            evidence: set[str] = set()
            failed = None
            for cond in rule.conditions:
                ok, cf, ev = self.prove(cond, depth + 2)
                if not ok:
                    failed = cond
                    break
                cfs.append(cf)
                evidence |= ev
            if failed:
                self._log(depth + 1, "FAIL", f"{rule.id} rejected", f"'{failed}' could not be established.", "failed")
                continue
            cf = round(rule.cf * min(cfs), 2)
            self._log(depth + 1, "CONCLUDE", f"{rule.id} fired: {g['label']} is supported", f"Confidence {cf:.0%}.", "proven", evidence)
            self.fired[name] = rule.id
            result = (True, cf, evidence)
            break
        if not result[0]:
            self._log(depth, "FAIL", f"Hypothesis rejected: {g['label']}", "No rule had all of its conditions met by this log set.", "failed")
        return result


class InferenceEngine:
    def __init__(self, kb: KnowledgeBase):
        self.kb = kb

    def diagnose(self, goal: str, logs: list[dict]) -> dict[str, Any]:
        if goal not in self.kb.goals:
            raise UnknownGoalError(goal)
        session = _Session(self.kb, logs)
        proven, cf, evidence = session.prove(goal, 0)
        g = self.kb.goals[goal]
        summary = (f"{g['label']} is supported by the logs ({cf:.0%} confidence)." if proven
                   else f"The logs do not support '{g['label']}'. No rule had all of its conditions met.")
        return {
            "goal": goal, "goal_label": g["label"], "severity": g["severity"], "mitre": g.get("mitre", []),
            "proven": proven, "confidence": cf if proven else 0.0, "rule_applied": session.fired.get(goal),
            "summary": summary, "evidence_event_ids": sorted(evidence) if proven else [],
            "unmet_symptoms": [] if proven else [self.kb.symptoms[s]["description"] for s in dict.fromkeys(session.unmet)],
            "trace": session.trace, "remediation": g["remediation"] if proven else [],
        }
