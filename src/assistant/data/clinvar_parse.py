from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


CLINVAR_COLUMNS = [
    "VariationID",
    "Type",
    "Name",
    "GeneID",
    "GeneSymbol",
    "ClinicalSignificance",
    "ClinSigSimple",
    "ReviewStatus",
    "PhenotypeIDS",
    "PhenotypeList",
    "Origin",
    "Assembly",
    "Chromosome",
    "Start",
    "Stop",
    "ReferenceAllele",
    "AlternateAllele",
]


def load_variant_summary(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, sep="\t", low_memory=False)
    # Keep a stable, useful subset if present (ClinVar adds columns over time).
    keep = [c for c in CLINVAR_COLUMNS if c in df.columns]
    df = df[keep + [c for c in df.columns if c not in keep]]
    return df


def normalize_gene_symbol(s: pd.Series) -> pd.Series:
    s = s.fillna("").astype(str).str.strip()
    # ClinVar sometimes uses multiple genes separated by ';' (or '-'); keep first for now.
    s = s.str.split(";", n=1).str[0].str.split(",", n=1).str[0]
    return s


def explode_phenotypes(df: pd.DataFrame) -> pd.DataFrame:
    if "PhenotypeList" not in df.columns:
        return pd.DataFrame(columns=["VariationID", "GeneSymbol", "Phenotype"])
    out = df[["VariationID", "GeneSymbol", "PhenotypeList"]].copy()
    out["GeneSymbol"] = normalize_gene_symbol(out["GeneSymbol"])
    out["Phenotype"] = (
        out["PhenotypeList"]
        .fillna("")
        .astype(str)
        .str.split(";")
    )
    out = out.explode("Phenotype")
    out["Phenotype"] = out["Phenotype"].astype(str).str.strip()
    out = out[(out["GeneSymbol"] != "") & (out["Phenotype"] != "")]
    return out.drop(columns=["PhenotypeList"])


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument(
        "--variant-summary",
        type=Path,
        default=Path("data/raw/clinvar/variant_summary.txt"),
        help="Path to expanded ClinVar variant_summary.txt",
    )
    p.add_argument(
        "--out-dir",
        type=Path,
        default=Path("data/processed/clinvar"),
        help="Output directory for processed artifacts",
    )
    args = p.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    df = load_variant_summary(args.variant_summary)

    # A compact table for retrieval + analysis
    out_variants = args.out_dir / "variants.parquet"
    df.to_parquet(out_variants, index=False)

    # Gene–phenotype edges for network/correlation analysis
    edges = explode_phenotypes(df)
    out_edges = args.out_dir / "gene_phenotype_edges.parquet"
    edges.to_parquet(out_edges, index=False)

    print(f"Wrote: {out_variants}")
    print(f"Wrote: {out_edges}")


if __name__ == "__main__":
    main()

