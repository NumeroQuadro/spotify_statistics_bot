"""File-based storage for analytics results."""
from __future__ import annotations

import asyncio
import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict


@dataclass
class AnalyticsStore:
    """Simple JSON file storage with TTL semantics."""

    ttl_seconds: int
    root_dir: Path
    _lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    async def set(self, user_id: str, payload: Dict[str, Any]) -> None:
        async with self._lock:
            self.root_dir.mkdir(parents=True, exist_ok=True)
            record = {"created_at": time.time(), "payload": payload}
            target = self.root_dir / f"{user_id}.json"
            target.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
            await self._purge_locked()

    async def get(self, user_id: str) -> Dict[str, Any] | None:
        async with self._lock:
            await self._purge_locked()
            target = self.root_dir / f"{user_id}.json"
            if not target.exists():
                return None
            record = json.loads(target.read_text(encoding="utf-8"))
            return record.get("payload")

    async def _purge_locked(self) -> None:
        if not self.root_dir.exists():
            return
        now = time.time()
        for file in self.root_dir.glob("*.json"):
            try:
                record = json.loads(file.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                file.unlink(missing_ok=True)
                continue
            created_at = record.get("created_at", 0)
            if now - created_at > self.ttl_seconds:
                file.unlink(missing_ok=True)


store: AnalyticsStore | None = None


def configure_store(ttl_minutes: int, root_dir: Path | None = None) -> AnalyticsStore:
    global store
    directory = root_dir or Path("storage") / "analytics"
    store = AnalyticsStore(ttl_seconds=ttl_minutes * 60, root_dir=directory)
    return store


async def get_store() -> AnalyticsStore:
    if store is None:
        raise RuntimeError("Analytics store has not been configured")
    return store
