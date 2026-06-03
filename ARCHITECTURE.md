# Architecture

This document describes the two systems inside this repository and how they connect.

---

## Overview

```
                      ┌─────────────────────────────────────────────────┐
                      │              GenomicAI Platform                  │
                      │                                                  │
  Raw FASTQ / VCF ───▶│  QC Pipeline  ──▶  Variant Classifier  ──▶  Report │
                      │  (Snakemake /      (XGBoost + feature          │
                      │   Nextflow)         extraction)                │
                      └─────────────────────────────────────────────────┘
```

Two loosely coupled systems:

1. **NGS QC Pipeline** — automated quality control for raw sequencing data
2. **Variant Pathogenicity Classifier** — ML-based interpretation of called variants

---

## 1. NGS QC Pipeline

**Entry point:** `pipelines/qc_pipeline/`

```
Raw FASTQs
    │
    ▼
FastQC / MultiQC          src/qc/           per-sample quality reports
    │
    ▼
Trim / Filter             scripts/           adapter removal, quality trimming
    │
    ▼
Alignment                 Snakemake / Nextflow   BWA-MEM or equivalent
    │
    ▼
BAM QC + Coverage         src/qc/           coverage depth, duplication rate
    │
    ▼
QC Report                 reports/           pass/fail per sample
```

**Configuration:** `config/` — tool paths, quality thresholds, reference genome paths.

**Profiles:** `profiles/` — execution profiles for local, HPC (SLURM), and cloud environments.

**SLURM:** `slurm_scripts/` — job submission wrappers for HPC clusters.

---

## 2. Variant Pathogenicity Classifier

**Entry point:** `src/models/`

```
VCF / variant table
    │
    ▼
Feature Extraction        src/features/     allele frequency, conservation scores,
    │                                       CADD, SIFT, PolyPhen annotations
    ▼
XGBoost Classifier        src/models/       binary: pathogenic / benign
    │
    ▼
Probability score + label
```

**Training data:** ClinVar pathogenic/benign variants (see `docs/DATA_VERSIONING.md`).

**Evaluation:** `evals/` — held-out test set metrics (AUC, precision/recall).

---

## 3. AI Assistant

**Entry point:** `src/assistant/`

A conversational layer that wraps the QC pipeline and classifier, letting users query results in plain English. Built on top of the LLM prompt templates in `prompts/`.

---

## Directory reference

| Path | Purpose |
|---|---|
| `pipelines/` | Snakemake + Nextflow workflow definitions |
| `src/qc/` | FastQC parsing, coverage analysis, MultiQC integration |
| `src/variant/` | VCF parsing, variant annotation fetching |
| `src/features/` | Feature extraction for the classifier |
| `src/models/` | XGBoost model training, evaluation, inference |
| `src/assistant/` | LLM-powered query interface |
| `src/utils/` | Shared utilities (file I/O, logging, config loading) |
| `config/` | Pipeline configuration YAML files |
| `profiles/` | Snakemake execution profiles (local, SLURM, cloud) |
| `prompts/` | LLM prompt templates |
| `evals/` | Model evaluation scripts and results |
| `reports/` | Generated QC and classifier output reports |
| `docs/` | Setup guides, data versioning, HPC instructions |
| `slurm_scripts/` | HPC job submission scripts |

---

## Data flow

```
data/
├── raw/          Input FASTQs and raw VCFs (not committed — see DATA_VERSIONING.md)
├── processed/    Post-QC BAMs, filtered VCFs
├── features/     Extracted feature matrices for the classifier
└── qc_results/   Per-sample QC JSON + summary tables
```

All intermediate data is reproducible from raw inputs using the pipeline. See `docs/DATA_VERSIONING.md` for data provenance and versioning policy.
