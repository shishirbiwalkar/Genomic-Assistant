# Contributing

## Setup

```bash
# Create the conda environment
conda env create -f environment.yml
conda activate genomic-ai

# Install Python dependencies
pip install -r requirements.txt

# Verify
python -c "import xgboost, snakemake; print('OK')"
```

For HPC setup (SLURM), see `docs/HPC_SETUP.md`.

## Running the QC pipeline

```bash
# Local run (Snakemake)
snakemake --cores 4 --configfile config/qc_config.yaml

# Local run (Nextflow)
nextflow run pipelines/qc_pipeline/main.nf -profile local

# HPC (SLURM)
bash slurm_scripts/submit_qc.sh
```

## Running the variant classifier

```bash
# Feature extraction
python src/features/extract.py --vcf data/raw/variants.vcf --out data/features/

# Train (or load pre-trained model)
python src/models/train.py --features data/features/ --out models/

# Predict
python src/models/predict.py --features data/features/ --model models/classifier.pkl
```

## Code layout

| Path | What lives here |
|---|---|
| `src/qc/` | FastQC/MultiQC parsing, coverage calculations |
| `src/variant/` | VCF I/O, ClinVar annotation fetching |
| `src/features/` | Feature extraction pipeline |
| `src/models/` | XGBoost training + inference |
| `src/assistant/` | LLM query interface |
| `src/utils/` | Shared helpers |

## Adding a new feature to the classifier

1. Add the extraction logic to `src/features/`.
2. Update `config/feature_config.yaml` to toggle it on/off.
3. Re-run feature extraction and re-evaluate the model in `evals/`.
4. If AUC improves, commit the new model weights and update `evals/` with the updated metrics.

## Evaluation

```bash
python evals/evaluate.py --model models/classifier.pkl --test data/features/test_set.csv
```

Expected baseline: AUC > 0.85 on held-out ClinVar variants.

## Style

- Python: PEP 8, type hints on public functions.
- Snakemake rules: one rule per logical step, explicit `input`/`output`/`log`.
- Never hardcode paths — use `config/` YAML files.
- Never commit raw VCFs, BAMs, or large model binaries.
