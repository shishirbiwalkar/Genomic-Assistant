# QC Pipeline - Nextflow Workflow

This directory contains the Nextflow workflow for NGS Quality Control analysis using DSL2.

## Workflow Overview

The pipeline performs the same QC steps as the Snakemake version:
1. **FastQC Analysis**: Quality control on raw FASTQ files
2. **Alignment QC**: Statistics on aligned BAM files
3. **Coverage Analysis**: Coverage depth and uniformity metrics
4. **MultiQC Report**: Aggregated QC report

## Nextflow vs Snakemake

Both workflows perform the same analysis, but use different workflow engines:
- **Snakemake**: Rule-based, Python-like syntax
- **Nextflow**: Process-based, DSL2 modules, better for HPC/distributed computing

## Prerequisites

- Nextflow >= 23.04.0
- Java 8 or higher
- FastQC
- MultiQC
- Python 3 with pysam

## Installation

```bash
# Install Nextflow (if not already installed)
curl -s https://get.nextflow.io | bash

# Or via Conda
conda install -c bioconda nextflow
```

## Usage

### Basic Usage

```bash
# Navigate to project root
cd /path/to/genomic-ai-project

# Run the pipeline
nextflow run pipelines/qc_pipeline/main.nf
```

### With Custom Parameters

```bash
nextflow run pipelines/qc_pipeline/main.nf \
    --fastq_dir data/raw/fastq \
    --bam_dir data/raw/bam \
    --output_dir data/qc_results \
    --config_file config/qc_config.yaml
```

### Run on HPC (Slurm)

```bash
nextflow run pipelines/qc_pipeline/main.nf \
    -profile slurm \
    --config_file config/qc_config.yaml
```

### Resume from Checkpoint

```bash
nextflow run pipelines/qc_pipeline/main.nf -resume
```

## Configuration

### Edit `nextflow.config`

Update the Slurm profile for your HPC cluster:
```groovy
slurm {
    process {
        executor = 'slurm'
        queue = 'standard'
        clusterOptions = '-A your_account'  // Add your account
    }
}
```

### Profiles

- `standard`: Local execution (default)
- `slurm`: HPC/Slurm cluster execution
- `conda`: Use Conda environments
- `docker`: Use Docker containers

## Output

All output files will be in the specified output directory (default: `data/qc_results/`):

- `fastqc/` - FastQC HTML and ZIP reports
- `alignment_qc/` - Alignment statistics
- `coverage/` - Coverage analysis summaries
- `multiqc_report.html` - Aggregated QC report
- `work/` - Nextflow working directory (temporary files)
- `reports/` - Execution reports and traces

## Workflow Reports

Nextflow generates several useful reports:

- **Execution Report**: `reports/execution_report.html`
- **Execution Trace**: `reports/execution_trace.txt`
- **Timeline**: `reports/execution_timeline.html`
- **DAG**: `reports/execution_dag.svg` (workflow visualization)

## Advantages of Nextflow

1. **Better HPC integration**: Native support for Slurm, PBS, SGE, etc.
2. **Automatic resume**: Can resume from checkpoint after failure
3. **Reproducibility**: Automatic versioning and containerization
4. **Scalability**: Easy to scale across clusters
5. **Built-in reports**: Execution timeline, resource usage, etc.

## TEST VERSION Notes

This is a TEST VERSION with basic functionality. Future enhancements:
- More sophisticated error handling
- Resource optimization
- Containerization with Singularity
- Advanced monitoring and logging

## Comparison: Snakemake vs Nextflow

| Feature | Snakemake | Nextflow |
|---------|-----------|----------|
| Syntax | Rule-based, Python-like | Process-based, Groovy/DSL2 |
| HPC Support | Good | Excellent |
| Resume | Manual | Automatic |
| Reports | External tools | Built-in |
| Learning Curve | Easier for Python users | Steeper |
| Community | Large bioinformatics | Growing, very active |

For learning purposes, having both allows you to:
- Compare workflow engines
- Understand different paradigms
- Choose the best tool for future projects
