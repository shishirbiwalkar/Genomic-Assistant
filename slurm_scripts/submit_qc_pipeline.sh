#!/bin/bash
#SBATCH --account=YOUR_ACCOUNT_NAME
#SBATCH --partition=standard
#SBATCH --time=24:00:00
#SBATCH --mem=16G
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --job-name=qc_pipeline
#SBATCH --output=logs/qc_pipeline_%j.out
#SBATCH --error=logs/qc_pipeline_%j.err

# Setup
cd $SLURM_SUBMIT_DIR
source ~/.bashrc

# Load modules
module load java python || true

# Activate conda environment
conda activate genomic-ai || source activate genomic-ai

# Run Nextflow pipeline
nextflow run pipelines/qc_pipeline/main.nf \
    -profile slurm \
    --config_file config/qc_config.yaml \
    --fastq_dir data/raw/fastq \
    --bam_dir data/raw/bam \
    --output_dir data/qc_results

echo "Pipeline completed!"
