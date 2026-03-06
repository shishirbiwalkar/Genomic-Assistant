"""Genomics Assistant (RAG + tool-calling + evals).

This package adds a product-oriented layer on top of the existing pipelines:
- dataset ingestion/provenance (ClinVar first)
- correlation / co-occurrence genomics analyses
- hybrid retrieval (BM25 now; dense optional)
- structured prompts (JSON tool schemas)
- offline eval harness (golden sets + rubrics)
"""

__all__ = ["__version__"]

__version__ = "0.1.0"

