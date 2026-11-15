"""Read-only access to the mock incident dataset."""
from __future__ import annotations

import json
from functools import lru_cache

from .knowledge_base import DATA_DIR


@lru_cache(maxsize=1)
def load_incidents() -> dict[str, dict]:
    items = json.loads((DATA_DIR / "incidents.json").read_text(encoding="utf-8"))
    return {i["id"]: i for i in items}
