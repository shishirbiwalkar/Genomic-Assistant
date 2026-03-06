from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.assistant.retrieval.bm25 import SimpleBM25, load_jsonl


@dataclass(frozen=True)
class AssistantPaths:
    clinvar_docs_jsonl: Path = Path("data/index/clinvar_docs.jsonl")
    gene_phenotype_network: Path = Path("results/assistant/gene_phenotype_network.parquet")


class Tooling:
    def __init__(self, paths: AssistantPaths = AssistantPaths()):
        self.paths = paths
        self._bm25: SimpleBM25 | None = None
        self._docs: list[dict[str, Any]] | None = None

    def _ensure_bm25(self) -> None:
        if self._bm25 is not None:
            return
        docs = load_jsonl(self.paths.clinvar_docs_jsonl)
        self._docs = docs
        self._bm25 = SimpleBM25(docs, text_key="text")

    def search_clinvar(self, query: str, k: int = 5) -> dict[str, Any]:
        self._ensure_bm25()
        assert self._bm25 is not None
        hits = self._bm25.search(query, k=k)
        return {
            "query": query,
            "k": k,
            "hits": [
                {
                    "doc_id": h.doc_id,
                    "score": h.score,
                    "gene": h.doc.get("gene", ""),
                    "clinical_significance": h.doc.get("clinical_significance", ""),
                    "review_status": h.doc.get("review_status", ""),
                    "phenotypes": h.doc.get("phenotypes", ""),
                    "locus": h.doc.get("locus", ""),
                    "alleles": h.doc.get("alleles", ""),
                    "snippet": (h.doc.get("text", "")[:280] + "...") if len(h.doc.get("text", "")) > 280 else h.doc.get("text", ""),
                    "provenance": {"source": h.doc.get("source", "clinvar_variant_summary")},
                }
                for h in hits
            ],
        }

    def gene_disease_associations(self, gene: str, k: int = 10) -> dict[str, Any]:
        import pandas as pd

        path = self.paths.gene_phenotype_network
        if not path.exists():
            raise FileNotFoundError(
                f"Missing network file: {path}. Build it via src.assistant.analysis.gene_disease_network"
            )
        df = pd.read_parquet(path)
        gene = gene.strip().upper()
        sub = df[df["gene"].astype(str).str.upper() == gene].head(k)
        return {
            "gene": gene,
            "k": k,
            "associations": [
                {
                    "phenotype": r["phenotype"],
                    "score": float(r["score"]),
                    "gene_freq": int(r.get("gene_freq", 0)),
                    "phenotype_freq": int(r.get("phenotype_freq", 0)),
                    "n_edges": int(r.get("n_edges", 0)),
                    "provenance": {"source": "clinvar_variant_summary"},
                }
                for _, r in sub.iterrows()
            ],
        }


TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "name": "search_clinvar",
        "description": "Hybrid retrieval over ClinVar variant_summary-derived documents (BM25 baseline). Use to ground answers with ClinVar provenance.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query (gene, phenotype, variant, etc.)"},
                "k": {"type": "integer", "minimum": 1, "maximum": 20, "default": 5},
            },
            "required": ["query"],
        },
    },
    {
        "name": "gene_disease_associations",
        "description": "Return top gene-phenotype associations scored from ClinVar co-occurrence/correlation network.",
        "parameters": {
            "type": "object",
            "properties": {
                "gene": {"type": "string", "description": "HGNC gene symbol, e.g., BRCA1"},
                "k": {"type": "integer", "minimum": 1, "maximum": 50, "default": 10},
            },
            "required": ["gene"],
        },
    },
]

