from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from src.assistant.retrieval.bm25 import save_jsonl


def build_docs_from_variants(df: pd.DataFrame) -> list[dict]:
    docs: list[dict] = []
    for _, row in df.iterrows():
        vid = str(row.get("VariationID", "")).strip()
        gene = str(row.get("GeneSymbol", "")).strip()
        name = str(row.get("Name", "")).strip()
        sig = str(row.get("ClinicalSignificance", "")).strip()
        review = str(row.get("ReviewStatus", "")).strip()
        phenotype = str(row.get("PhenotypeList", "")).strip()
        chrom = str(row.get("Chromosome", "")).strip()
        start = row.get("Start", "")
        ref = str(row.get("ReferenceAllele", "")).strip()
        alt = str(row.get("AlternateAllele", "")).strip()

        parts = [
            f"ClinVar VariationID {vid}",
            f"Gene {gene}" if gene else "",
            f"Name {name}" if name else "",
            f"ClinicalSignificance {sig}" if sig else "",
            f"ReviewStatus {review}" if review else "",
            f"Phenotypes {phenotype}" if phenotype else "",
            f"Genomic {chrom}:{start} {ref}>{alt}" if chrom and str(start) and ref and alt else "",
        ]
        text = ". ".join([p for p in parts if p])
        docs.append(
            {
                "doc_id": f"clinvar:{vid}" if vid else f"clinvar:row:{len(docs)}",
                "source": "clinvar_variant_summary",
                "variation_id": vid,
                "gene": gene,
                "clinical_significance": sig,
                "review_status": review,
                "phenotypes": phenotype,
                "locus": f"{chrom}:{start}" if chrom and str(start) else "",
                "alleles": f"{ref}>{alt}" if ref and alt else "",
                "text": text,
            }
        )
    return docs


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument(
        "--variants",
        type=Path,
        default=Path("data/processed/clinvar/variants.parquet"),
        help="ClinVar variants parquet produced by assistant.data.clinvar_parse",
    )
    p.add_argument(
        "--out",
        type=Path,
        default=Path("data/index/clinvar_docs.jsonl"),
        help="Output JSONL for retrieval indexing",
    )
    p.add_argument("--limit", type=int, default=0, help="Optional row limit (0 = all)")
    args = p.parse_args()

    df = pd.read_parquet(args.variants)
    if args.limit and args.limit > 0:
        df = df.head(args.limit)
    docs = build_docs_from_variants(df)
    save_jsonl(args.out, docs)
    print(f"Wrote: {args.out} ({len(docs):,} docs)")


if __name__ == "__main__":
    main()

