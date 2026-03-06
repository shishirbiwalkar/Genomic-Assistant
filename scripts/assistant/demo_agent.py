from __future__ import annotations

import argparse
import json

from src.assistant.orchestrator.agent import GenomicAgent
from src.assistant.orchestrator.tools import Tooling


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("query", type=str, help="User question for the genomics assistant")
    p.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = p.parse_args()

    agent = GenomicAgent(tooling=Tooling())
    out = agent.run(args.query)
    if args.pretty:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()

