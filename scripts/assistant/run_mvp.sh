#!/usr/bin/env bash
set -euo pipefail

# End-to-end: ClinVar -> parse -> index -> network -> evals

python -m src.assistant.data.clinvar_download --out-dir data/raw/clinvar
python -m src.assistant.data.clinvar_parse --variant-summary data/raw/clinvar/variant_summary.txt --out-dir data/processed/clinvar
python -m src.assistant.retrieval.index_clinvar --variants data/processed/clinvar/variants.parquet --out data/index/clinvar_docs.jsonl
python -m src.assistant.analysis.gene_disease_network --edges data/processed/clinvar/gene_phenotype_edges.parquet --out results/assistant/gene_phenotype_network.parquet --score npmi
python -m src.assistant.evals.run_offline_evals --golden evals/golden_sets/clinvar_assistant_golden.jsonl --rubric evals/rubrics/grounding_rubric.json --out reports/evals/offline_eval_report.json

echo "Done. Try:"
echo "  python scripts/assistant/demo_agent.py \"What phenotypes are most associated with CFTR?\" --pretty"

