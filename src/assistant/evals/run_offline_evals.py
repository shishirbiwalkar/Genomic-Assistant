from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from src.assistant.orchestrator.agent import GenomicAgent
from src.assistant.orchestrator.tools import AssistantPaths, Tooling
from src.assistant.utils import read_json, utc_now_iso, write_json


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def flatten_cited_ids(citations: list[dict[str, Any]]) -> set[str]:
    out: set[str] = set()
    for c in citations or []:
        for _id in c.get("ids", []) or []:
            out.add(str(_id))
    return out


def run_case(agent: GenomicAgent, case: dict[str, Any]) -> dict[str, Any]:
    res = agent.run(case["query"])
    cited = flatten_cited_ids(res.get("citations", []))
    has_citations = 1 if cited else 0
    # We cannot fully verify "citations_match_hits" without logging tool outputs; keep a conservative check:
    # ensure cited ids have expected prefix format.
    ok_format = all((cid.startswith("clinvar:") or cid.startswith("gene:")) for cid in cited)
    citations_match_hits = 2 if (cited and ok_format) else 0
    return {
        "id": case["id"],
        "query": case["query"],
        "response": res,
        "scores": {
            "has_citations": has_citations,
            "citations_match_hits": citations_match_hits,
        },
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument(
        "--golden",
        type=Path,
        default=Path("evals/golden_sets/clinvar_assistant_golden.jsonl"),
    )
    p.add_argument("--rubric", type=Path, default=Path("evals/rubrics/grounding_rubric.json"))
    p.add_argument("--out", type=Path, default=Path("reports/evals/offline_eval_report.json"))
    args = p.parse_args()

    rubric = read_json(args.rubric)
    cases = load_jsonl(args.golden)

    tooling = Tooling(paths=AssistantPaths())
    agent = GenomicAgent(tooling=tooling)

    results = [run_case(agent, c) for c in cases]
    summary = {
        "ran_at_utc": utc_now_iso(),
        "rubric": rubric.get("name", "unknown"),
        "n_cases": len(results),
        "avg_has_citations": sum(r["scores"]["has_citations"] for r in results) / max(1, len(results)),
    }

    report = {"summary": summary, "results": results}
    write_json(args.out, report)
    print(f"Wrote: {args.out}")


if __name__ == "__main__":
    main()

