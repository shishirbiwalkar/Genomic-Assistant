from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.assistant.utils import utc_now_iso


@dataclass(frozen=True)
class AuditConfig:
    path: Path = Path("logs/assistant/audit.jsonl")


class Auditor:
    def __init__(self, cfg: AuditConfig = AuditConfig()):
        self.cfg = cfg

    def log_event(self, event: dict[str, Any]) -> None:
        self.cfg.path.parent.mkdir(parents=True, exist_ok=True)
        event = {"ts_utc": utc_now_iso(), **event}
        with self.cfg.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")

