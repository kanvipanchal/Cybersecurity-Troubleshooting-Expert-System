"""Pure, read-only evaluators that test one symptom against a list of mock log events.

Nothing here touches the network, filesystem, or shell: it only inspects in-memory dicts.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from statistics import mean, pstdev
from typing import Any, Callable


@dataclass
class Outcome:
    satisfied: bool
    evidence_ids: list[str] = field(default_factory=list)
    detail: str = ""


OPS: dict[str, Callable[[Any, Any], bool]] = {
    "eq": lambda v, t: v == t,
    "ne": lambda v, t: v != t,
    "in": lambda v, t: v in t,
    "not_in": lambda v, t: v not in t,
    "startswith": lambda v, t: isinstance(v, str) and v.startswith(tuple(t)),
    "not_startswith": lambda v, t: isinstance(v, str) and not v.startswith(tuple(t)),
    "gte": lambda v, t: isinstance(v, (int, float)) and v >= t,
    "gt": lambda v, t: isinstance(v, (int, float)) and v > t,
    "lte": lambda v, t: isinstance(v, (int, float)) and v <= t,
    "lt": lambda v, t: isinstance(v, (int, float)) and v < t,
}


def _match(event: dict, where: dict) -> bool:
    for name, cond in where.items():
        if name not in event:
            return False
        value = event[name]
        if isinstance(cond, dict):
            if not all(OPS[op](value, target) for op, target in cond.items()):
                return False
        elif value != cond:
            return False
    return True


def _ts(event: dict) -> datetime:
    return datetime.fromisoformat(event["ts"])


def _select(logs: list[dict], p: dict) -> list[dict]:
    return [e for e in logs if e.get("type") == p["type"] and _match(e, p.get("where", {}))]


def match_events(logs, p) -> Outcome:
    hits, need = _select(logs, p), p.get("min_count", 1)
    ok = len(hits) >= need
    return Outcome(ok, [e["id"] for e in hits] if ok else [], f"Found {len(hits)} matching '{p['type']}' event(s); need at least {need}.")


def grouped_threshold(logs, p) -> Outcome:
    groups: dict[Any, list[dict]] = {}
    for e in _select(logs, p):
        groups.setdefault(e.get(p["group_by"]), []).append(e)
    if not groups:
        return Outcome(False, [], f"No '{p['type']}' events found.")
    key, events = max(groups.items(), key=lambda kv: len(kv[1]))
    need = p["min_count"]
    ok = len(events) >= need
    return Outcome(ok, [e["id"] for e in events] if ok else [], f"Busiest {p['group_by']} is {key} with {len(events)} '{p['type']}' events; need at least {need}.")


def success_after_failures(logs, p) -> Outcome:
    fails: dict[str, list[dict]] = {}
    for e in logs:
        if e.get("type") == "auth_failure":
            fails.setdefault(e.get("src_ip"), []).append(e)
    for ip, fl in fails.items():
        if len(fl) < p["min_failures"]:
            continue
        first = min(_ts(e) for e in fl)
        wins = [e for e in logs if e.get("type") == "auth_success" and e.get("src_ip") == ip and _ts(e) > first]
        if wins:
            ids = [e["id"] for e in fl] + [e["id"] for e in wins]
            return Outcome(True, ids, f"{ip} failed {len(fl)} times, then logged in as '{wins[0].get('user')}'.")
    return Outcome(False, [], "No source logged in after repeated failures.")


def periodic_beacon(logs, p) -> Outcome:
    groups: dict[Any, list[dict]] = {}
    for e in _select(logs, p):
        groups.setdefault(e.get(p["group_by"]), []).append(e)
    best = None
    for dst, events in groups.items():
        if len(events) < p["min_count"]:
            continue
        times = sorted(_ts(e).timestamp() for e in events)
        gaps = [b - a for a, b in zip(times, times[1:])]
        m = mean(gaps)
        jitter = pstdev(gaps) / m if m > 0 else 1.0
        if jitter <= p["max_jitter_ratio"] and (best is None or len(events) > len(best[1])):
            best = (dst, events, m, jitter)
    if not best:
        return Outcome(False, [], f"No destination has {p['min_count']}+ evenly spaced connections.")
    dst, events, m, jitter = best
    return Outcome(True, [e["id"] for e in events], f"{len(events)} connections to {dst} about every {m:.0f}s (jitter {jitter:.1%}).")


EVALUATORS: dict[str, Callable[[list[dict], dict], Outcome]] = {
    "match_events": match_events,
    "grouped_threshold": grouped_threshold,
    "success_after_failures": success_after_failures,
    "periodic_beacon": periodic_beacon,
}
