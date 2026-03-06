# QC Pipeline - Snakemake Workflow

This directory contains the Snakemake workflow for NGS Quality Control analysis.

## Workflow Overview

The pipeline performs the following QC steps:

1. **FastQC Analysis**: Quality control on raw FASTQ files
2. **Alignment QC**: Statistics on aligned BAM files
3. **Coverage Analysis**: Coverage depth and uniformity metrics
4. **MultiQC Report**: Aggregated QC report

## Usage

### Basic Usage

```bash
# Navigate to project root
cd /path/to/genomic-ai-project

# Run the pipeline
snakemake --snakefile pipelines/qc_pipeline/Snakefile --cores 4
```

### With Configuration File

```bash
snakemake --snakefile pipelines/qc_pipeline/Snakefile \
          --configfile config/qc_config.yaml \
          --cores 4
```

### Dry Run (Test without executing)

```bash
snakemake --snakefile pipelines/qc_pipeline/Snakefile --dry-run
```

### Run on HPC (Slurm)

```bash
snakemake --snakefile pipelines/qc_pipeline/Snakefile \
          --cluster "sbatch -t {resources.time} -c {resources.threads} -p {params.partition}" \
          --jobs 10
```

## Input Requirements

### FASTQ Files
Place your FASTQ files in: `data/raw/fastq/`
- Supported formats: `.fastq`, `.fq`, `.fastq.gz`, `.fq.gz`

### BAM Files
Place your BAM files in: `data/raw/bam/`
- Files should be indexed (`.bam.bai` files)

## Output

All output files will be in `data/qc_results/`:

- `fastqc/` - FastQC HTML and ZIP reports
- `alignment_qc/` - Alignment statistics
- `coverage/` - Coverage analysis summaries
- `multiqc_report.html` - Aggregated QC report

## Configuration

Edit `config/qc_config.yaml` to customize:
- Input/output paths
- Quality thresholds
- Coverage parameters
- HPC settings

## Requirements

- Snakemake >= 7.30.0
- FastQC
- MultiQC
- pysam (Python)
- Indexed BAM files

## TEST VERSION Notes

This is a TEST VERSION with basic functionality. Future enhancements:
- Contamination detection
- Batch effect analysis
- Advanced anomaly detection
- ML-based QC scoring
