from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class NetworkConfig:
    min_edges_per_gene: int = 5
    min_edges_per_phenotype: int = 5
    score: Literal["pmi", "npmi", "phi"] = "npmi"


def _contingency(n11: int, n10: int, n01: int, n00: int) -> float:
    # Phi coefficient for 2x2 contingency.
    denom = (n11 + n10) * (n01 + n00) * (n11 + n01) * (n10 + n00)
    if denom <= 0:
        return 0.0
    return (n11 * n00 - n10 * n01) / np.sqrt(denom)


def build_gene_phenotype_network(
    edges: pd.DataFrame, cfg: NetworkConfig
) -> pd.DataFrame:
    """
    Builds a scored bipartite edge list from ClinVar-derived gene–phenotype links.

    Input edges columns: GeneSymbol, Phenotype, VariationID (VariationID optional).
    Output columns: gene, phenotype, n_edges, score, gene_freq, phenotype_freq
    """
    e = edges.copy()
    e = e.rename(columns={"GeneSymbol": "gene", "Phenotype": "phenotype"})
    e = e[["gene", "phenotype"]].dropna()
    e["gene"] = e["gene"].astype(str).str.strip()
    e["phenotype"] = e["phenotype"].astype(str).str.strip()
    e = e[(e["gene"] != "") & (e["phenotype"] != "")]
    e = e.drop_duplicates()

    gene_freq = e.groupby("gene", as_index=False).size().rename(columns={"size": "gene_freq"})
    pheno_freq = (
        e.groupby("phenotype", as_index=False)
        .size()
        .rename(columns={"size": "phenotype_freq"})
    )
    e = e.merge(gene_freq, on="gene", how="left").merge(pheno_freq, on="phenotype", how="left")

    e = e[(e["gene_freq"] >= cfg.min_edges_per_gene) & (e["phenotype_freq"] >= cfg.min_edges_per_phenotype)]

    pair_counts = (
        e.groupby(["gene", "phenotype"], as_index=False)
        .size()
        .rename(columns={"size": "n_edges"})
    )
    pair_counts = pair_counts.merge(gene_freq, on="gene", how="left").merge(
        pheno_freq, on="phenotype", how="left"
    )

    # Co-occurrence is from unique gene-phenotype links, so n_edges is typically 1 after dedupe.
    # Still, we keep n_edges for future extensions (e.g., count unique variants).
    N = len(e)
    if N <= 0:
        pair_counts["score"] = []
        return pair_counts

    p_g = pair_counts["gene_freq"] / N
    p_p = pair_counts["phenotype_freq"] / N
    p_gp = pair_counts["n_edges"] / N

    eps = 1e-12
    if cfg.score in ("pmi", "npmi"):
        pmi = np.log((p_gp + eps) / ((p_g * p_p) + eps))
        if cfg.score == "pmi":
            score = pmi
        else:
            score = pmi / (-np.log(p_gp + eps))
        pair_counts["score"] = score
    else:
        # Approximate phi using N and marginals (treating each edge as an "event").
        n11 = pair_counts["n_edges"].astype(int).to_numpy()
        n10 = (pair_counts["gene_freq"] - pair_counts["n_edges"]).astype(int).to_numpy()
        n01 = (pair_counts["phenotype_freq"] - pair_counts["n_edges"]).astype(int).to_numpy()
        n00 = (N - (n11 + n10 + n01)).astype(int)
        pair_counts["score"] = [_contingency(a, b, c, d) for a, b, c, d in zip(n11, n10, n01, n00)]

    return pair_counts.sort_values("score", ascending=False).reset_index(drop=True)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument(
        "--edges",
        type=Path,
        default=Path("data/processed/clinvar/gene_phenotype_edges.parquet"),
    )
    p.add_argument("--out", type=Path, default=Path("results/assistant/gene_phenotype_network.parquet"))
    p.add_argument("--min-edges-per-gene", type=int, default=5)
    p.add_argument("--min-edges-per-phenotype", type=int, default=5)
    p.add_argument("--score", choices=["pmi", "npmi", "phi"], default="npmi")
    args = p.parse_args()

    edges = pd.read_parquet(args.edges)
    cfg = NetworkConfig(
        min_edges_per_gene=args.min_edges_per_gene,
        min_edges_per_phenotype=args.min_edges_per_phenotype,
        score=args.score,
    )
    out = build_gene_phenotype_network(edges, cfg)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    out.to_parquet(args.out, index=False)
    print(f"Wrote: {args.out} ({len(out):,} edges)")


if __name__ == "__main__":
    main()

