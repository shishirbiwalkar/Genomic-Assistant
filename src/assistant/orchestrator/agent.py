from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from src.assistant.llm.ollama import OllamaClient, OllamaConfig
from src.assistant.orchestrator.tools import TOOL_SCHEMAS, Tooling


@dataclass(frozen=True)
class AgentConfig:
    max_steps: int = 4


SYSTEM_PROMPT = """You are GenomicAI Assistant: a bioinformatics genomics research copilot.

You MUST follow these rules:
- Prefer calling tools to retrieve evidence and compute results.
- Never fabricate ClinVar records. If uncertain, call `search_clinvar`.
- When you answer, cite provenance: mention which tool outputs you used (doc_ids, gene-phenotype edges).

OUTPUT FORMAT (JSON ONLY):
Return either:
1) A tool call:
{"tool":"<tool_name>","args":{...}}

2) A final answer:
{"final":"...","citations":[{"source":"clinvar_variant_summary","ids":["clinvar:123", "..."]}]}

Available tools and their JSON parameter schemas:
{tools_json}
"""


class GenomicAgent:
    def __init__(
        self,
        tooling: Tooling,
        llm: OllamaClient | None = None,
        llm_cfg: OllamaConfig = OllamaConfig(),
        cfg: AgentConfig = AgentConfig(),
    ):
        self.tooling = tooling
        self.llm = llm or OllamaClient(llm_cfg)
        self.cfg = cfg

    def run(self, user_query: str) -> dict[str, Any]:
        tools_json = json.dumps(TOOL_SCHEMAS, indent=2)
        system = SYSTEM_PROMPT.format(tools_json=tools_json)

        messages: list[dict[str, Any]] = [
            {"role": "system", "content": system},
            {"role": "user", "content": user_query},
        ]

        citations: list[dict[str, Any]] = []

        for _ in range(self.cfg.max_steps):
            obj = self.llm.chat_json(messages)
            if "final" in obj:
                if "citations" not in obj:
                    obj["citations"] = citations
                return obj

            tool = obj.get("tool")
            args = obj.get("args", {}) or {}
            if tool == "search_clinvar":
                out = self.tooling.search_clinvar(**args)
                ids = [h["doc_id"] for h in out.get("hits", [])]
                if ids:
                    citations.append({"source": "clinvar_variant_summary", "ids": ids})
            elif tool == "gene_disease_associations":
                out = self.tooling.gene_disease_associations(**args)
                citations.append({"source": "clinvar_variant_summary", "ids": [f"gene:{out.get('gene','')}"]})
            else:
                out = {"error": f"Unknown tool: {tool}", "available_tools": [t["name"] for t in TOOL_SCHEMAS]}

            messages.append({"role": "assistant", "content": json.dumps(obj)})
            messages.append({"role": "tool", "content": json.dumps(out)})

        return {
            "final": "Reached max steps without finishing. Try a narrower query (gene symbol, phenotype, or variant ID).",
            "citations": citations,
        }

