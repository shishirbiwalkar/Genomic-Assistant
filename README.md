# GenomicAI: NGS QC Pipeline & Variant Pathogenicity Classifier

A comprehensive AI-powered genomics analysis project combining:
- **Automated NGS Quality Control** (Option 2) - Built with Snakemake/Nextflow
- **AI-Powered Variant Pathogenicity Classifier** (Option 1) - ML-based variant interpretation

## 🎯 Project Goals

This project addresses two critical pain points in genomics/bioinformatics:

1. **Automated NGS QC**: Streamline quality control with reproducible workflows
2. **Variant Interpretation**: AI-powered classification of variant pathogenicity

## 📋 Current Status: TEST VERSION

This is a working prototype with test-level pipelines:
- ✅ Project structure and environments
- ✅ QC Pipelines (Snakemake + Nextflow)
- ✅ Variant data collection and feature extraction
- ✅ ML classifier (XGBoost test version)

## 📁 Project Structure

```
genomic-ai-project/
├── data/              # Data storage (raw, processed, features, qc_results)
├── pipelines/         # Snakemake/Nextflow workflows
├── src/              # Source code (qc, variant, features, models)
├── notebooks/        # Jupyter notebooks for analysis
├── scripts/          # Utility scripts
├── config/           # Configuration files
├── tests/            # Unit tests
└── docs/             # Documentation
```

## 🚀 Getting Started

### Step 1: Install Dependencies

#### Option A: Using the Installation Script (Recommended)
```bash
cd genomic-ai-project
./scripts/install_dependencies.sh
```

#### Option B: Manual Installation

1. **Create conda environment:**
   ```bash
   conda env create -f environment.yml
   conda activate genomic-ai
   ```

2. **Install Python packages:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify installation:**
   ```bash
   python -c "import snakemake; print('Snakemake:', snakemake.__version__)"
   fastqc --version
   multiqc --version
   ```

### Quick Run (pipeline → features → model)
```bash
# 1) QC (Snakemake example)
snakemake --snakefile pipelines/qc_pipeline/Snakefile --configfile config/qc_config.yaml --cores 4

# 2) Data prep (ClinVar + gnomAD parsed/merged → training data)
python src/variant/prepare_training_data.py --config config/model_config.yaml --skip-download

# 3) Feature extraction
python src/features/feature_extractor.py \
  --input data/processed/variants_merged.parquet \
  --output data/features/variant_features.parquet \
  --config config/model_config.yaml

# 4) Train model
python src/models/train_classifier.py --config config/model_config.yaml
```

### Step 2: Configure Paths

Edit configuration files in `config/`:
- `qc_config.yaml` - QC pipeline settings
- `model_config.yaml` - Model training settings

## 📊 Data Sources

- **ClinVar**: Variant pathogenicity labels
- **gnomAD**: Population allele frequencies  
- **SRA/ENA**: Public NGS datasets for QC
- **ENCODE**: Functional annotations

## 🔧 Technologies

- **Workflows**: Snakemake, Nextflow
- **ML**: scikit-learn, XGBoost
- **Genomics**: pysam, pyvcf
- **HPC**: Indiana University HPC ready

## 🧠 GenomicAI Assistant (RAG + Correlation Networks)

This repo also contains a **tech-savvy, product-oriented assistant layer** that turns real genomics datasets into:
- **Novel co-occurrence/correlation insights** (gene–phenotype network scored with NPMI/PMI/phi)
- **Hybrid search** over ClinVar-derived documents (BM25 baseline; dense rerankers can be added later)
- **Structured prompts** (JSON tool schemas + system prompt templates)
- **Automated evals** (golden set + rubric; citation/grounding checks)
- **Safety hooks** (prompt discipline + provenance requirements; extendable to Guardrails/NeMo, jailbreak/drift tests)

### Data source (niche dataset from existing study)

- **ClinVar `variant_summary.txt.gz`** (NCBI FTP): used to build
  - a retrieval corpus (`data/index/clinvar_docs.jsonl`)
  - a scored gene–phenotype association network (`results/assistant/gene_phenotype_network.parquet`)

### Quickstart (Assistant MVP)

Install dependencies (conda or pip as in the existing instructions), then run:

```bash
cd genomic-ai-project
./scripts/assistant/run_mvp.sh
python scripts/assistant/demo_agent.py "What phenotypes are most associated with CFTR?" --pretty
```

### Repo locations

- `src/assistant/`: assistant modules (download/parse, analysis, retrieval, agent, evals)
- `prompts/assistant/`: structured prompt templates + tool schemas
- `evals/`: golden sets + rubrics
- `reports/evals/`: eval outputs (generated)

## 👤 Author

Your Name
