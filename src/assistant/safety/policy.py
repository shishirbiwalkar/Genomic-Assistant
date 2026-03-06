from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SafetyPolicy:
    """
    Minimal policy-as-code scaffold.

    Extend this to integrate Guardrails.ai / NeMo Guardrails:
    - tool allow-lists
    - required provenance rules
    - jailbreak/drift detection heuristics
    """

    require_citations: bool = True
    allowed_tools: tuple[str, ...] = ("search_clinvar", "gene_disease_associations")

    def validate_final(self, response: dict[str, Any]) -> list[str]:
        errors: list[str] = []
        if self.require_citations:
            citations = response.get("citations", [])
            if not citations:
                errors.append("Missing citations (policy requires provenance).")
        return errors

